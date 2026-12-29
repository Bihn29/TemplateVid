"""Automatic non-black, detail-scored thumbnail extractor using FFmpeg/FFprobe.

Pure Python standard library + FFmpeg/FFprobe. Never overwrites existing thumbnails unless requested.
"""
from __future__ import annotations

import base64
import fnmatch
import json
import math
import os
import re
import shutil
import subprocess as sp
import unicodedata
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

PROTECTED_OUTPUT_PATTERNS = (
    "scene-*.jpg",
    "scene-*.jpeg",
    "scene-*.png",
    "video.mp4",
    "video-*.mp4",
    "thumbnail.json",
    "storyboard.*",
    "subtitles.*",
    "approval.json",
    "render-report.json",
    "audio-*",
    "partial-*.mp4",
)
VALID_THUMB_SUFFIXES = frozenset({".jpg", ".jpeg", ".png"})
VALID_THUMB_IMAGE_INPUTS = {
    ".jpg": "jpeg",
    ".jpeg": "jpeg",
    ".png": "png",
    ".webp": "webp",
}
VALID_THUMB_LAYOUTS = ("editorial-split", "bold-bottom", "center-badge")
THUMB_ASPECT_SIZES: dict[str, tuple[int, int]] = {
    "16:9": (1280, 720),
    "9:16": (1080, 1920),
}
HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


class ThumbnailError(RuntimeError):
    """Raised when thumbnail selection, extraction, or verification fails."""


def _is_protected_name(name: str) -> bool:
    low = name.lower()
    return any(fnmatch.fnmatch(low, pat) for pat in PROTECTED_OUTPUT_PATTERNS)


def resolve_safe_thumbnail_path(out_dir: Path, raw_name: Any) -> Path:
    """Validate and confine a thumbnail filename strictly inside out_dir."""
    if not isinstance(raw_name, str) or not raw_name.strip():
        raise ThumbnailError("Tên tệp thumbnail không hợp lệ.")
    name = raw_name.strip()
    if (
        "/" in name
        or "\\" in name
        or ":" in name
        or "\x00" in name
        or name.startswith(".")
        or name in (".", "..")
        or Path(name).name != name
    ):
        raise ThumbnailError(
            f"Tên tệp thumbnail phải nằm trực tiếp trong thư mục đầu ra (không đường dẫn/..): {raw_name!r}"
        )
    if Path(name).suffix.lower() not in VALID_THUMB_SUFFIXES:
        raise ThumbnailError(f"Định dạng ảnh bìa chưa hỗ trợ: {Path(name).suffix} (dùng .jpg hoặc .png).")
    if _is_protected_name(name):
        raise ThumbnailError(f"Không được dùng tên tệp đầu ra được bảo vệ cho thumbnail: {name!r}")
    if out_dir.is_symlink():
        raise ThumbnailError(f"Thư mục đầu ra không được là symlink: {out_dir}")
    out_res = out_dir.resolve()
    candidate = out_dir / name
    if candidate.is_symlink() or (candidate.exists() and candidate.is_dir()):
        raise ThumbnailError(f"Đường dẫn thumbnail không hợp lệ: {candidate}")
    dest_res = candidate.resolve()
    if dest_res.parent != out_res or not dest_res.is_relative_to(out_res):
        raise ThumbnailError(f"Đường dẫn thumbnail thoát khỏi thư mục đầu ra: {raw_name!r}")
    return dest_res


def _probe_video(video_path: Path) -> tuple[int, int, float]:
    if not video_path.is_file() or video_path.stat().st_size == 0:
        raise ThumbnailError(f"Thiếu hoặc rỗng tệp video: {video_path}")
    try:
        raw = sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration:stream=codec_type,width,height",
                "-of",
                "json",
                str(video_path),
            ]
        )
        info = json.loads(raw)
    except Exception as exc:
        raise ThumbnailError(f"Không đọc được metadata video bằng ffprobe: {exc}") from exc
    streams = info.get("streams") or []
    vstream = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"), None)
    if vstream is None:
        raise ThumbnailError("Tệp video không có luồng hình ảnh.")
    w = int(vstream.get("width") or 0)
    h = int(vstream.get("height") or 0)
    dur = float((info.get("format") or {}).get("duration") or 0.0)
    if w <= 0 or h <= 0 or not math.isfinite(dur) or dur <= 0.0:
        raise ThumbnailError(f"Thông số video không hợp lệ ({w}x{h}, {dur}s).")
    return w, h, dur


def _decode_thumb_rgb(video_path: Path, timestamp: float, sample_w: int = 160) -> tuple[int, int, bytes]:
    probe = sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-ss",
            f"{max(0.0, timestamp):.4f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            "-vf",
            f"scale={sample_w}:-2",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        capture_output=True,
    )
    if probe.returncode != 0 or not probe.stdout:
        return 0, 0, b""
    # Compute exact scaled dimensions from ffprobe aspect ratio
    vw, vh, _ = _probe_video(video_path)
    sh = max(2, int(round(sample_w * vh / vw / 2.0)) * 2)
    expected = sample_w * sh * 3
    data = probe.stdout
    if len(data) != expected:
        # Handle slight rounding difference in ffmpeg scale=-2
        if sample_w > 0 and len(data) % (sample_w * 3) == 0:
            sh = len(data) // (sample_w * 3)
        else:
            return 0, 0, b""
    return sample_w, sh, data


def _score_rgb_frame(w: int, h: int, rgb: bytes, *, bonus: float = 0.0) -> dict[str, Any]:
    pixels = w * h
    if pixels <= 0 or len(rgb) < pixels * 3:
        return {"score": -1000.0, "mean_luma": 0.0, "std_luma": 0.0, "edge_energy": 0.0, "dark_ratio": 1.0, "colorfulness": 0.0}

    lumas = [0.0] * pixels
    dark_count = 0
    sum_l = 0.0
    sum_rg = 0.0
    sum_yb = 0.0
    sum_rg2 = 0.0
    sum_yb2 = 0.0

    for i in range(pixels):
        r = rgb[i * 3]
        g = rgb[i * 3 + 1]
        b = rgb[i * 3 + 2]
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        lumas[i] = y
        sum_l += y
        if y < 16.0:
            dark_count += 1
        rg = r - g
        yb = 0.5 * (r + g) - b
        sum_rg += rg
        sum_yb += yb
        sum_rg2 += rg * rg
        sum_yb2 += yb * yb

    mean_l = sum_l / pixels
    var_l = sum((y - mean_l) ** 2 for y in lumas) / pixels
    std_l = math.sqrt(max(0.0, var_l))
    dark_ratio = dark_count / pixels

    mean_rg = sum_rg / pixels
    mean_yb = sum_yb / pixels
    std_rg = math.sqrt(max(0.0, sum_rg2 / pixels - mean_rg * mean_rg))
    std_yb = math.sqrt(max(0.0, sum_yb2 / pixels - mean_yb * mean_yb))
    colorfulness = math.sqrt(std_rg ** 2 + std_yb ** 2) + 0.3 * math.sqrt(mean_rg ** 2 + mean_yb ** 2)

    edge_sum = 0.0
    edge_cnt = 0
    for yy in range(h - 1):
        row = yy * w
        nxt = (yy + 1) * w
        for xx in range(w - 1):
            edge_sum += abs(lumas[row + xx + 1] - lumas[row + xx]) + abs(lumas[nxt + xx] - lumas[row + xx])
            edge_cnt += 1
    edge_energy = edge_sum / max(1, edge_cnt)

    # Composite quality score
    base_score = edge_energy * 2.2 + std_l * 1.1 + colorfulness * 0.45
    if dark_ratio > 0.85 or mean_l < 18.0:
        base_score -= 500.0
    elif dark_ratio > 0.65:
        base_score -= 120.0
    if std_l < 5.0:
        base_score -= 220.0
    if mean_l > 238.0:
        base_score -= 180.0
    # Slight reward for comfortable mid-range exposure
    exposure_bonus = max(0.0, 20.0 - abs(mean_l - 125.0) * 0.2)
    final_score = (base_score + exposure_bonus) * (1.0 + bonus)

    return {
        "score": round(final_score, 3),
        "mean_luma": round(mean_l, 2),
        "std_luma": round(std_l, 2),
        "edge_energy": round(edge_energy, 2),
        "dark_ratio": round(dark_ratio, 3),
        "colorfulness": round(colorfulness, 2),
    }


def _build_candidates(duration: float, scenes: list[dict[str, Any]] | None) -> list[tuple[float, float]]:
    """Return deterministic (timestamp_s, bonus) candidate pairs avoiding fade edges."""
    safe_lo = min(0.2, duration * 0.08)
    safe_hi = max(safe_lo, duration - min(0.2, duration * 0.08))
    candidates: list[tuple[float, float]] = []

    if scenes:
        ordered = sorted(
            (s for s in scenes if isinstance(s, dict) and isinstance(s.get("start"), (int, float))),
            key=lambda s: float(s["start"]),
        )
        for i, sc in enumerate(ordered):
            s0 = max(0.0, float(sc["start"]))
            s1 = float(ordered[i + 1]["start"]) if i + 1 < len(ordered) else duration
            s1 = min(duration, s1)
            if s1 <= s0:
                continue
            bonus = 0.08 if i == 0 else (0.04 if i == len(ordered) // 2 else 0.0)
            for frac in (0.4, 0.65):
                t = max(safe_lo, min(safe_hi, s0 + (s1 - s0) * frac))
                candidates.append((round(t, 3), bonus))

    # Always include evenly spaced deterministic samples across the whole video
    sample_count = 8 if duration >= 2.0 else 6
    for i in range(sample_count):
        frac = (i + 0.5) / sample_count
        t = max(safe_lo, min(safe_hi, duration * frac))
        candidates.append((round(t, 3), 0.0))

    dedup: dict[float, float] = {}
    for t, b in candidates:
        if t not in dedup or b > dedup[t]:
            dedup[t] = b
    items = sorted(dedup.items())
    # Cap at 12 candidates deterministically
    if len(items) > 12:
        step = (len(items) - 1) / 11.0
        items = [items[int(round(i * step))] for i in range(12)]
    return items


def extract_thumbnail(
    video_path: Path,
    dest_path: Path,
    *,
    scenes: list[dict[str, Any]] | None = None,
    at: float | None = None,
    scene: int | None = None,
    overwrite: bool = False,
    allowed_dir: Path | None = None,
) -> dict[str, Any]:
    """Select the best visual frame (or explicit timestamp/scene) and export a verified thumbnail."""
    vw, vh, dur = _probe_video(video_path)
    if dest_path.is_symlink() or (dest_path.exists() and dest_path.is_dir()):
        raise ThumbnailError(f"Đường dẫn thumbnail không hợp lệ (symlink hoặc thư mục): {dest_path}")
    if allowed_dir is not None:
        if allowed_dir.is_symlink():
            raise ThumbnailError(f"Thư mục được phép không được là symlink: {allowed_dir}")
        allowed_res = allowed_dir.resolve()
        dest_parent_res = dest_path.parent.resolve()
        dest = dest_path.resolve()
        if not dest.is_relative_to(allowed_res) or dest_parent_res != allowed_res:
            raise ThumbnailError(f"Đường dẫn thumbnail phải nằm trực tiếp trong {allowed_res}: {dest_path}")
        if _is_protected_name(dest.name):
            raise ThumbnailError(f"Không được ghi đè tệp đầu ra được bảo vệ: {dest.name}")
    else:
        dest = dest_path.resolve()
        if _is_protected_name(dest.name):
            raise ThumbnailError(f"Không được ghi đè tệp đầu ra được bảo vệ: {dest.name}")

    if dest == video_path.resolve():
        raise ThumbnailError("Đường dẫn thumbnail không được trùng với tệp video nguồn.")
    if dest.exists() and not overwrite:
        raise ThumbnailError(f"Ảnh bìa đã tồn tại: {dest}. Chọn đường dẫn khác hoặc bật --overwrite.")
    if dest.suffix.lower() not in VALID_THUMB_SUFFIXES:
        raise ThumbnailError(f"Định dạng ảnh bìa chưa hỗ trợ: {dest.suffix} (dùng .jpg hoặc .png).")
    report_path = dest.parent / "thumbnail.json"
    if report_path.is_symlink() or (report_path.exists() and report_path.is_dir()):
        raise ThumbnailError(f"Đường dẫn báo cáo thumbnail.json không hợp lệ: {report_path}")

    candidates_report: list[dict[str, Any]] = []
    if at is not None:
        if isinstance(at, bool) or not isinstance(at, (int, float)) or not math.isfinite(float(at)):
            raise ThumbnailError("Mốc thời gian thumbnail không hợp lệ.")
        t_val = float(at)
        if not (0.0 <= t_val <= dur):
            raise ThumbnailError(f"Mốc thời gian thumbnail ({t_val:.2f}s) nằm ngoài video (0..{dur:.2f}s).")
        chosen_t = t_val
        selection_mode = "explicit_time"
        cw, ch, rgb = _decode_thumb_rgb(video_path, chosen_t)
        metrics = _score_rgb_frame(cw, ch, rgb)
        candidates_report.append({"timestamp": round(chosen_t, 3), **metrics})
        chosen_score = metrics["score"]
    elif scene is not None:
        if not scenes or isinstance(scene, bool) or not isinstance(scene, int) or not (1 <= scene <= len(scenes)):
            raise ThumbnailError(f"Chỉ số cảnh thumbnail không hợp lệ: {scene!r}")
        s0 = float(scenes[scene - 1]["start"])
        s1 = float(scenes[scene]["start"]) if scene < len(scenes) else dur
        chosen_t = max(0.0, min(dur - 0.01, s0 + (s1 - s0) * 0.45))
        selection_mode = "explicit_scene"
        cw, ch, rgb = _decode_thumb_rgb(video_path, chosen_t)
        metrics = _score_rgb_frame(cw, ch, rgb)
        candidates_report.append({"timestamp": round(chosen_t, 3), **metrics})
        chosen_score = metrics["score"]
    else:
        selection_mode = "auto"
        best_t = min(0.5, dur * 0.5)
        best_score = -1e9
        for cand_t, bonus in _build_candidates(dur, scenes):
            cw, ch, rgb = _decode_thumb_rgb(video_path, cand_t)
            metrics = _score_rgb_frame(cw, ch, rgb, bonus=bonus)
            candidates_report.append({"timestamp": cand_t, **metrics})
            if metrics["score"] > best_score:
                best_score = metrics["score"]
                best_t = cand_t
        chosen_t = best_t
        chosen_score = best_score

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.parent / f".tmp-thumb-{os.getpid()}{dest.suffix.lower()}"
    cmd = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-v",
        "error",
        "-ss",
        f"{max(0.0, chosen_t):.4f}",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
    ]
    if dest.suffix.lower() in (".jpg", ".jpeg"):
        cmd += ["-q:v", "2"]
    cmd.append(str(tmp_path))

    try:
        sp.run(cmd, check=True)
        if not tmp_path.is_file() or tmp_path.stat().st_size == 0:
            raise ThumbnailError("FFmpeg không xuất được tệp ảnh bìa.")
        os.replace(tmp_path, dest)
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass

    # Verify extracted thumbnail matches video dimensions
    try:
        probe_out = sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=width,height",
                "-of",
                "json",
                str(dest),
            ]
        )
        pinfo = json.loads(probe_out)
        s0 = (pinfo.get("streams") or [{}])[0]
        tw = int(s0.get("width") or 0)
        th = int(s0.get("height") or 0)
    except Exception as exc:
        raise ThumbnailError(f"Không kiểm tra được ảnh bìa đã xuất: {exc}") from exc
    if tw != vw or th != vh:
        raise ThumbnailError(f"Kích thước ảnh bìa ({tw}x{th}) không khớp video ({vw}x{vh}).")

    report = {
        "path": str(dest),
        "timestamp": round(chosen_t, 3),
        "score": round(chosen_score, 3),
        "width": tw,
        "height": th,
        "selection_mode": selection_mode,
        "candidates": candidates_report,
    }
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return report


def _safe_hex(value: Any, fallback: str) -> str:
    if isinstance(value, str) and HEX_COLOR_RE.fullmatch(value.strip()):
        return value.strip()
    return fallback


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    vals = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255.0
        vals.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def _pick_readable_text(bg_hex: str) -> str:
    return "#0f172a" if _relative_luminance(bg_hex) > 0.42 else "#f8fafc"


def _wrap_headline(text: str, max_chars: int, max_lines: int = 3) -> list[str]:
    clean = " ".join(unicodedata.normalize("NFC", str(text or "")).split())
    if not clean:
        return [""]
    lines: list[str] = []
    for word in clean.split(" "):
        if not lines:
            lines.append(word)
        elif len(lines[-1]) + 1 + len(word) <= max_chars:
            lines[-1] += " " + word
        else:
            lines.append(word)
    if len(lines) <= max_lines:
        return lines
    kept = lines[: max_lines - 1]
    tail = " ".join(lines[max_lines - 1 :])
    if len(tail) > max_chars:
        tail = tail[: max(1, max_chars - 1)].rstrip() + "…"
    kept.append(tail)
    return kept


def _normalize_hooks(topic: str, hooks: list[str] | None) -> list[str]:
    base = " ".join(unicodedata.normalize("NFC", str(topic or "")).split())
    low = base.casefold()
    out: list[str] = []
    for h in hooks or []:
        s = " ".join(unicodedata.normalize("NFC", str(h or "")).split())
        if s and s not in out:
            out.append(s)
    fallbacks = [base]
    if not low.startswith(("bí mật", "bi mat")):
        fallbacks.append(f"Bí mật về {base}" if len(base) <= 44 else base)
    if not low.startswith(("hiểu nhanh", "hieu nhanh")):
        fallbacks.append(f"Hiểu nhanh: {base}" if len(base) <= 42 else base)
    if not base.endswith("?") and not low.startswith(("tại sao", "tai sao")):
        fallbacks.append(f"Tại sao {base}?")
    if not low.startswith(("góc nhìn", "goc nhin")):
        fallbacks.append(f"Góc nhìn mới: {base}")
    if not low.startswith(("sự thật", "su that")):
        fallbacks.append(f"Sự thật về {base}")
    if not low.startswith(("tóm tắt", "tom tat")):
        fallbacks.append(f"Tóm tắt: {base}")
    for fb in fallbacks:
        if len(out) >= 5:
            break
        if fb and fb not in out:
            out.append(fb)
    return out[:5]


def _encode_image_data_uri(image_path: Path) -> str:
    if not image_path.is_file() or image_path.stat().st_size == 0:
        raise ThumbnailError(f"Thiếu hoặc rỗng tệp ảnh nền: {image_path}")
    fmt = VALID_THUMB_IMAGE_INPUTS.get(image_path.suffix.lower())
    if not fmt:
        raise ThumbnailError(f"Định dạng ảnh nền chưa hỗ trợ: {image_path.suffix} (dùng .jpg, .png hoặc .webp).")
    raw = image_path.read_bytes()
    return f"data:image/{fmt};base64,{base64.b64encode(raw).decode('ascii')}"


def _extract_video_frame_uris(
    video_path: Path,
    at: list[float] | None,
    count: int = 3,
) -> tuple[list[str], list[float]]:
    _, _, dur = _probe_video(video_path)
    if at is not None:
        if len(at) != count:
            raise ThumbnailError(f"Tham số --at cần đúng {count} mốc giây.")
        times = []
        for val in at:
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
                raise ThumbnailError("Mốc thời gian --at không hợp lệ.")
            fv = float(val)
            if not (0.0 <= fv < dur):
                raise ThumbnailError(f"Mốc thời gian {fv:.2f}s nằm ngoài thời lượng video (0..{dur:.2f}s).")
            times.append(round(fv, 3))
    else:
        scored: list[tuple[float, float]] = []
        for cand_t, bonus in _build_candidates(dur, None):
            cw, ch, rgb = _decode_thumb_rgb(video_path, cand_t)
            if cw <= 0 or ch <= 0:
                continue
            m = _score_rgb_frame(cw, ch, rgb, bonus=bonus)
            scored.append((m["score"], cand_t))
        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        picked: list[float] = []
        min_gap = max(0.35, dur * 0.14)
        for _, cand_t in scored:
            if all(abs(cand_t - prev) >= min_gap for prev in picked):
                picked.append(cand_t)
            if len(picked) >= count:
                break
        if len(picked) < count:
            for _, cand_t in scored:
                if cand_t not in picked:
                    picked.append(cand_t)
                if len(picked) >= count:
                    break
        if not picked:
            raise ThumbnailError("Không trích được khung hình hợp lệ từ video.")
        while len(picked) < count:
            picked.append(picked[-1])
        times = sorted(round(t, 3) for t in picked[:count])

    uris: list[str] = []
    for t in times:
        jpg = sp.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-ss",
                f"{max(0.0, t):.4f}",
                "-i",
                str(video_path),
                "-map",
                "0:v:0",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                "-f",
                "image2pipe",
                "-vcodec",
                "mjpeg",
                "pipe:1",
            ]
        )
        if not jpg:
            raise ThumbnailError(f"Không trích được khung JPEG tại {t:.2f}s.")
        uris.append("data:image/jpeg;base64," + base64.b64encode(jpg).decode("ascii"))
    return uris, times


def _render_svg_variant(
    layout: str,
    *,
    width: int,
    height: int,
    headline: str,
    badge: str,
    subline: str,
    palette: dict[str, Any] | None,
    image_data_uri: str | None,
    variant_label: str,
) -> str:
    pal = palette if isinstance(palette, dict) else {}
    bg_main = _safe_hex(pal.get("background"), "#0f172a")
    surface = _safe_hex(pal.get("surface"), "#1e293b")
    accent = _safe_hex(pal.get("accent"), "#facc15")
    text_main = _pick_readable_text(bg_main)
    badge_text = _pick_readable_text(accent)
    is_portrait = height > width
    font_family = '"Segoe UI", "Inter", Arial, sans-serif'

    if layout == "editorial-split" and not is_portrait:
        head_wrap_chars = 14
    elif is_portrait:
        head_wrap_chars = 18
    else:
        head_wrap_chars = 22
    esc_headline = _wrap_headline(headline, max_chars=head_wrap_chars, max_lines=3)
    esc_badge = xml_escape(unicodedata.normalize("NFC", badge.strip())) if badge.strip() else ""
    esc_sub = xml_escape(unicodedata.normalize("NFC", subline.strip())) if subline.strip() else ""
    safe_label = xml_escape(variant_label)

    # Background + optional image layer
    bg_parts = [
        f'<defs>',
        f'  <linearGradient id="bgGrad-{safe_label}" x1="0" y1="0" x2="1" y2="1">',
        f'    <stop offset="0%" stop-color="{bg_main}"/>',
        f'    <stop offset="100%" stop-color="{surface}"/>',
        f'  </linearGradient>',
        f'  <linearGradient id="scrimBottom-{safe_label}" x1="0" y1="0" x2="0" y2="1">',
        f'    <stop offset="0%" stop-color="#050814" stop-opacity="0.08"/>',
        f'    <stop offset="52%" stop-color="#050814" stop-opacity="0.45"/>',
        f'    <stop offset="100%" stop-color="#050814" stop-opacity="0.92"/>',
        f'  </linearGradient>',
        f'  <linearGradient id="scrimCenter-{safe_label}" x1="0" y1="0" x2="0" y2="1">',
        f'    <stop offset="0%" stop-color="#050814" stop-opacity="0.58"/>',
        f'    <stop offset="50%" stop-color="#050814" stop-opacity="0.72"/>',
        f'    <stop offset="100%" stop-color="#050814" stop-opacity="0.80"/>',
        f'  </linearGradient>',
        f'</defs>',
        f'<g id="layer-bg">',
        f'  <rect width="{width}" height="{height}" fill="url(#bgGrad-{safe_label})"/>',
    ]

    if layout == "editorial-split":
        if is_portrait:
            split_y = int(height * 0.44)
            if image_data_uri:
                bg_parts.append(
                    f'  <clipPath id="imgClip-{safe_label}"><rect x="64" y="64" width="{width - 128}" height="{split_y - 64}" rx="32"/></clipPath>'
                )
                bg_parts.append(
                    f'  <image href="{image_data_uri}" x="64" y="64" width="{width - 128}" height="{split_y - 64}" preserveAspectRatio="xMidYMid slice" clip-path="url(#imgClip-{safe_label})"/>'
                )
            else:
                bg_parts.append(f'  <rect x="64" y="64" width="{width - 128}" height="{split_y - 64}" rx="32" fill="{surface}" stroke="{accent}" stroke-opacity="0.5" stroke-width="4"/>')
                bg_parts.append(f'  <circle cx="{int(width * 0.72)}" cy="{int(split_y * 0.48)}" r="155" fill="{accent}" fill-opacity="0.22"/>')
                bg_parts.append(f'  <circle cx="{int(width * 0.34)}" cy="{int(split_y * 0.62)}" r="90" fill="{accent}" fill-opacity="0.45"/>')
            bg_parts.append(f'  <rect x="64" y="{split_y + 38}" width="110" height="10" rx="5" fill="{accent}"/>')
        else:
            split_x = int(width * 0.56)
            if image_data_uri:
                bg_parts.append(
                    f'  <clipPath id="imgClip-{safe_label}"><rect x="{split_x + 28}" y="44" width="{width - split_x - 72}" height="{height - 88}" rx="28"/></clipPath>'
                )
                bg_parts.append(
                    f'  <image href="{image_data_uri}" x="{split_x + 28}" y="44" width="{width - split_x - 72}" height="{height - 88}" preserveAspectRatio="xMidYMid slice" clip-path="url(#imgClip-{safe_label})"/>'
                )
            else:
                bg_parts.append(f'  <rect x="{split_x + 28}" y="44" width="{width - split_x - 72}" height="{height - 88}" rx="28" fill="{surface}" stroke="{accent}" stroke-opacity="0.5" stroke-width="4"/>')
                bg_parts.append(f'  <circle cx="{split_x + 260}" cy="{int(height * 0.42)}" r="150" fill="{accent}" fill-opacity="0.20"/>')
                bg_parts.append(f'  <rect x="{split_x + 115}" y="{int(height * 0.55)}" width="280" height="24" rx="12" fill="{accent}" fill-opacity="0.85"/>')
                bg_parts.append(f'  <rect x="{split_x + 115}" y="{int(height * 0.62)}" width="190" height="18" rx="9" fill="{text_main}" fill-opacity="0.45"/>')
            bg_parts.append(f'  <rect x="68" y="88" width="96" height="10" rx="5" fill="{accent}"/>')
    elif layout == "bold-bottom":
        if image_data_uri:
            bg_parts.append(
                f'  <image href="{image_data_uri}" x="0" y="0" width="{width}" height="{height}" preserveAspectRatio="xMidYMid slice"/>'
            )
            bg_parts.append(f'  <rect width="{width}" height="{height}" fill="url(#scrimBottom-{safe_label})"/>')
            text_main = "#f8fafc"
        else:
            bg_parts.append(f'  <circle cx="{int(width * 0.82)}" cy="{int(height * 0.22)}" r="{int(min(width, height) * 0.34)}" fill="{accent}" fill-opacity="0.22"/>')
            bg_parts.append(f'  <circle cx="{int(width * 0.16)}" cy="{int(height * 0.16)}" r="{int(min(width, height) * 0.16)}" fill="{accent}" fill-opacity="0.12"/>')
            bg_parts.append(f'  <rect x="0" y="{int(height * 0.58)}" width="{width}" height="{height - int(height * 0.58)}" fill="{surface}" fill-opacity="0.88"/>')
        bg_parts.append(f'  <rect x="0" y="{height - 16}" width="{width}" height="16" fill="{accent}"/>')
    else:  # center-badge
        if image_data_uri:
            bg_parts.append(
                f'  <image href="{image_data_uri}" x="0" y="0" width="{width}" height="{height}" preserveAspectRatio="xMidYMid slice"/>'
            )
            bg_parts.append(f'  <rect width="{width}" height="{height}" fill="url(#scrimCenter-{safe_label})"/>' )
            text_main = "#f8fafc"
        else:
            bg_parts.append(f'  <circle cx="{width // 2}" cy="{height // 2}" r="{int(min(width, height) * 0.44)}" fill="{accent}" fill-opacity="0.14"/>')
            bg_parts.append(f'  <circle cx="{width // 2}" cy="{height // 2}" r="{int(min(width, height) * 0.30)}" fill="{accent}" fill-opacity="0.10"/>')
        pad = 48 if is_portrait else 38
        bg_parts.append(
            f'  <rect x="{pad}" y="{pad}" width="{width - pad * 2}" height="{height - pad * 2}" rx="34" fill="none" stroke="{accent}" stroke-opacity="0.65" stroke-width="5"/>'
        )
    bg_parts.append("</g>")

    # Badge, headline, subline positions (generous clearance below badge pill for Vietnamese diacritics)
    b_size = 30 if is_portrait else 24
    b_h = b_size + 28
    if layout == "editorial-split":
        if is_portrait:
            anchor = "start"
            tx = 64
            badge_y = int(height * 0.44) + 92
            head_size = 80
            head_y = badge_y + (b_h + int(head_size * 1.15) if esc_badge else int(head_size * 0.95))
            sub_y = head_y + len(esc_headline) * int(head_size * 1.2) + 28
        else:
            anchor = "start"
            tx = 68
            badge_y = 128
            head_size = 64
            head_y = badge_y + (b_h + int(head_size * 1.18) if esc_badge else int(head_size * 0.95))
            sub_y = head_y + (len(esc_headline) - 1) * int(head_size * 1.22) + 74
    elif layout == "bold-bottom":
        anchor = "start"
        tx = 68
        head_size = 84 if is_portrait else 76
        sub_y = height - (130 if is_portrait else 74)
        head_block_h = len(esc_headline) * int(head_size * 1.18)
        head_y = sub_y - (78 if esc_sub else 34) - head_block_h + int(head_size * 0.85)
        badge_y = head_y - int(head_size * 0.88) - (b_h + 34 if esc_badge else 0)
    else:  # center-badge
        anchor = "middle"
        tx = width // 2
        head_size = 84 if is_portrait else 78
        head_block_h = len(esc_headline) * int(head_size * 1.18)
        head_y = (height - head_block_h) // 2 + int(head_size * 0.86)
        badge_y = head_y - int(head_size * 0.9) - (b_h + 36 if esc_badge else 0)
        sub_y = head_y + (len(esc_headline) - 1) * int(head_size * 1.18) + 84

    badge_parts = ['<g id="layer-badge">']
    if esc_badge:
        b_w = max(160, int(len(badge.strip()) * b_size * 0.68) + 52)
        bx = tx - b_w // 2 if anchor == "middle" else tx
        badge_parts.append(f'  <rect x="{bx}" y="{badge_y}" width="{b_w}" height="{b_h}" rx="12" fill="{accent}"/>')
        badge_parts.append(
            f'  <text x="{bx + b_w // 2}" y="{badge_y + b_h // 2 + int(b_size * 0.34)}" text-anchor="middle" '
            f'font-family=\'{font_family}\' font-size="{b_size}" font-weight="800" fill="{badge_text}" letter-spacing="1.2">{esc_badge}</text>'
        )
    badge_parts.append("</g>")

    head_parts = ['<g id="layer-headline">']
    step = int(head_size * 1.2)
    for i, line in enumerate(esc_headline):
        y = head_y + i * step
        head_parts.append(
            f'  <text x="{tx}" y="{y}" text-anchor="{anchor}" '
            f'font-family=\'{font_family}\' font-size="{head_size}" font-weight="900" fill="{text_main}">{xml_escape(line)}</text>'
        )
    head_parts.append("</g>")

    sub_parts = ['<g id="layer-sub">']
    if esc_sub:
        s_size = 34 if is_portrait else 28
        sub_parts.append(
            f'  <text x="{tx}" y="{sub_y}" text-anchor="{anchor}" '
            f'font-family=\'{font_family}\' font-size="{s_size}" font-weight="600" fill="{text_main}" fill-opacity="0.86">{esc_sub}</text>'
        )
    sub_parts.append("</g>")

    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            *bg_parts,
            *badge_parts,
            *head_parts,
            *sub_parts,
            "</svg>",
            "",
        ]
    )


def _rasterize_svgs_to_jpg(
    items: list[tuple[Path, Path]],
    *,
    width: int,
    height: int,
    render_root: Path,
) -> None:
    node = shutil.which("node")
    if not node:
        raise ThumbnailError("Cần Node.js để xuất JPG từ SVG (--jpg).")
    render_cjs = Path(__file__).resolve().parent / "render.cjs"
    pw_pkg = render_root / "node_modules" / "playwright-core" / "package.json"
    if not pw_pkg.is_file():
        raise ThumbnailError(
            "Thiếu Playwright Core trong .templatevid/. Hãy chạy `run.py setup` trước hoặc bỏ cờ `--jpg`."
        )
    payload = {
        "width": width,
        "height": height,
        "items": [{"svg": str(s), "jpg": str(j)} for s, j in items],
    }
    proc = sp.run(
        [node, str(render_cjs), str(render_root), "svg2jpg"],
        input=json.dumps(payload).encode("utf-8"),
        capture_output=True,
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise ThumbnailError(f"Không xuất được JPG từ SVG: {err or 'lỗi Chromium'}")
    for _, jpg_path in items:
        if not jpg_path.is_file() or jpg_path.stat().st_size == 0:
            raise ThumbnailError(f"Tệp JPG không được tạo: {jpg_path}")
        raw = sp.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "json", str(jpg_path)]
        )
        s0 = (json.loads(raw).get("streams") or [{}])[0]
        if int(s0.get("width") or 0) != width or int(s0.get("height") or 0) != height:
            raise ThumbnailError(
                f"Kích thước JPG ({s0.get('width')}x{s0.get('height')}) không khớp ({width}x{height}): {jpg_path.name}"
            )


def build_thumbnail_pack(
    out_dir: Path,
    *,
    topic: str,
    hooks: list[str] | None = None,
    badge: str = "",
    subline: str = "",
    aspect: str = "16:9",
    palette: dict[str, Any] | None = None,
    video_path: Path | None = None,
    image_path: Path | None = None,
    at: list[float] | None = None,
    layouts: tuple[str, ...] = VALID_THUMB_LAYOUTS,
    export_jpg: bool = False,
    render_root: Path | None = None,
) -> dict[str, Any]:
    """Generate 3 contrasting editable SVG thumbnail variants (+ optional JPGs) and preview.html."""
    clean_topic = " ".join(unicodedata.normalize("NFC", str(topic or "")).split())
    if not clean_topic:
        raise ThumbnailError("Cần chủ đề (--topic) không rỗng để tạo bộ thumbnail.")
    if aspect not in THUMB_ASPECT_SIZES:
        raise ThumbnailError(f"Tỷ lệ không hợp lệ: {aspect!r} (chọn 16:9 hoặc 9:16).")
    if video_path is not None and image_path is not None:
        raise ThumbnailError("Chỉ chọn một nguồn nền: --video hoặc --image.")
    if ".." in out_dir.parts or out_dir.is_symlink() or out_dir.exists():
        raise ThumbnailError(f"Thư mục đầu ra không hợp lệ hoặc đã tồn tại (không ghi đè): {out_dir}")
    if len(layouts) != 3 or any(l not in VALID_THUMB_LAYOUTS for l in layouts):
        raise ThumbnailError(f"Cần 3 bố cục hợp lệ trong {VALID_THUMB_LAYOUTS}.")

    width, height = THUMB_ASPECT_SIZES[aspect]
    hook_list = _normalize_hooks(clean_topic, hooks)

    frame_uris: list[str | None]
    frame_times: list[float] = []
    source_kind = "vector"
    if image_path is not None:
        uri = _encode_image_data_uri(image_path.resolve())
        frame_uris = [uri, uri, uri]
        source_kind = "image"
    elif video_path is not None:
        uris, frame_times = _extract_video_frame_uris(video_path.resolve(), at, count=3)
        frame_uris = list(uris)
        source_kind = "video"
    else:
        frame_uris = [None, None, None]

    created_new = False
    try:
        out_dir.mkdir(parents=True, exist_ok=False)
        created_new = True
        variants: list[dict[str, Any]] = []
        svg_jpg_pairs: list[tuple[Path, Path]] = []

        for idx, label in enumerate(("A", "B", "C")):
            layout = layouts[idx]
            headline = hook_list[idx]
            svg_text = _render_svg_variant(
                layout,
                width=width,
                height=height,
                headline=headline,
                badge=badge,
                subline=subline,
                palette=palette,
                image_data_uri=frame_uris[idx],
                variant_label=label,
            )
            svg_path = out_dir / f"{label}.svg"
            svg_path.write_text(svg_text, encoding="utf-8", newline="\n")
            jpg_path = out_dir / f"{label}.jpg"
            svg_jpg_pairs.append((svg_path, jpg_path))
            variants.append(
                {
                    "id": label,
                    "layout": layout,
                    "hook": headline,
                    "svg": f"{label}.svg",
                    "jpg": f"{label}.jpg" if export_jpg else None,
                    "timestamp": frame_times[idx] if frame_times else None,
                }
            )

        if export_jpg:
            root_dir = render_root if render_root is not None else (Path.cwd() / ".templatevid")
            _rasterize_svgs_to_jpg(svg_jpg_pairs, width=width, height=height, render_root=root_dir)

        choices_lines = [
            f"Chủ đề: {clean_topic}",
            f"Tỷ lệ: {aspect} ({width}x{height})",
            f"Nguồn nền: {source_kind}",
            "",
            "5 câu hook gợi ý:",
            *[f"  {i + 1}. {h}" for i, h in enumerate(hook_list)],
            "",
            "3 phương án bố cục:",
            *[
                f"  {v['id']}. [{v['layout']}] {v['hook']}"
                + (f" (t={v['timestamp']}s)" if v["timestamp"] is not None else "")
                for v in variants
            ],
            "",
        ]
        (out_dir / "choices.txt").write_text("\n".join(choices_lines), encoding="utf-8", newline="\n")

        cards = []
        for v in variants:
            img_src = v["jpg"] or v["svg"]
            jpg_link = f' · <a href="{v["jpg"]}">{v["jpg"]}</a>' if v["jpg"] else ""
            cards.append(
                f'<article><a href="{v["svg"]}"><img src="{img_src}" alt="{v["id"]}"></a>'
                f'<h3>{v["id"]} · {xml_escape(v["layout"])}</h3>'
                f'<p>{xml_escape(v["hook"])}</p>'
                f'<small><a href="{v["svg"]}">{v["svg"]}</a>{jpg_link}</small></article>'
            )
        hook_items = "".join(f"<li>{xml_escape(h)}</li>" for h in hook_list)
        preview_html = (
            '<!doctype html><html lang="vi"><head><meta charset="utf-8">'
            f'<title>Thumbnail Pack — {xml_escape(clean_topic)}</title>'
            '<style>body{margin:0;padding:28px;background:#0b1120;color:#f8fafc;font:16px/1.5 "Segoe UI",Arial,sans-serif}'
            'h1{margin:0 0 8px;font-size:24px}p.meta{margin:0 0 20px;color:#94a3b8}'
            '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}'
            'article{background:#111827;border:1px solid #1f2937;border-radius:12px;padding:12px}'
            'img{width:100%;height:auto;border-radius:8px;display:block;background:#000}'
            'h3{margin:10px 0 4px;font-size:15px;color:#facc15}article p{margin:0 0 6px;font-size:14px}'
            'a{color:#60a5fa;text-decoration:none}ol{color:#cbd5e1;padding-left:20px}</style></head>'
            f'<body><h1>{xml_escape(clean_topic)}</h1>'
            f'<p class="meta">{aspect} ({width}×{height}) · nguồn: {source_kind}</p>'
            f'<section class="grid">{"".join(cards)}</section>'
            f'<h2>5 câu hook</h2><ol>{hook_items}</ol></body></html>\n'
        )
        (out_dir / "preview.html").write_text(preview_html, encoding="utf-8", newline="\n")

        manifest = {
            "topic": clean_topic,
            "aspect": aspect,
            "width": width,
            "height": height,
            "source": source_kind,
            "badge": badge.strip(),
            "subline": subline.strip(),
            "hooks": hook_list,
            "variants": variants,
            "preview": "preview.html",
            "choices": "choices.txt",
        }
        (out_dir / "thumbnail-pack.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        return manifest
    except Exception:
        if created_new and out_dir.is_dir():
            shutil.rmtree(out_dir, ignore_errors=True)
        raise
