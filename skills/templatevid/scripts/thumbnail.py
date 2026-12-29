"""Automatic non-black, detail-scored thumbnail extractor using FFmpeg/FFprobe.

Pure Python standard library + FFmpeg/FFprobe. Never overwrites existing thumbnails unless requested.
"""
from __future__ import annotations

import fnmatch
import json
import math
import os
import re
import subprocess as sp
from pathlib import Path
from typing import Any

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
