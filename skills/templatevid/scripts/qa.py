"""FFmpeg/FFprobe quality assurance checks for rendered TemplateVid MP4 outputs."""
from __future__ import annotations

import json
import math
import re
import subprocess as sp
from pathlib import Path
from typing import Any

BLACK_RE = re.compile(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+black_duration:([0-9.]+)")
FREEZE_START_RE = re.compile(r"lavfi\.freezedetect\.freeze_start:\s*([0-9.]+)")
FREEZE_END_RE = re.compile(r"lavfi\.freezedetect\.freeze_end:\s*([0-9.]+)")
SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9.]+)")
SILENCE_END_RE = re.compile(r"silence_end:\s*([0-9.]+)")
MAX_VOL_RE = re.compile(r"max_volume:\s*(-?[0-9.]+|-inf)\s*dB")
MEAN_VOL_RE = re.compile(r"mean_volume:\s*(-?[0-9.]+|-inf)\s*dB")
LOUDNORM_JSON_RE = re.compile(r"\{[^{}]*\"input_i\"[^{}]*\}", re.S)


def measure_mp4_loudness(mp4_path: Path, *, target_i: float = -16.0, target_tp: float = -1.5, target_lra: float = 11.0) -> dict[str, Any]:
    """Measure integrated loudness (LUFS) and true peak (dBTP) of an MP4 audio stream."""
    proc = sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "info",
            "-i",
            str(mp4_path),
            "-vn",
            "-af",
            f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise MP4QAError(f"Không đo được LUFS trên MP4: {proc.stderr[-300:].strip()}")
    matches = LOUDNORM_JSON_RE.findall(proc.stderr)
    if not matches:
        raise MP4QAError("FFmpeg không trả JSON đo LUFS trên MP4.")
    raw = json.loads(matches[-1])

    def _pnum(key: str) -> float | None:
        v = str(raw.get(key, "")).strip().lower()
        if v in ("-inf", "inf", "nan", ""):
            return None
        try:
            f = float(v)
        except ValueError:
            return None
        return f if math.isfinite(f) else None

    return {
        "input_i": _pnum("input_i"),
        "input_tp": _pnum("input_tp"),
        "input_lra": _pnum("input_lra"),
    }


class MP4QAError(RuntimeError):
    """Raised when a rendered MP4 fails automated FFmpeg QA checks."""


def _parse_intervals(start_re: re.Pattern[str], end_re: re.Pattern[str], log: str, total_dur: float) -> list[tuple[float, float]]:
    starts: list[float] = []
    intervals: list[tuple[float, float]] = []
    for line in log.splitlines():
        ms = start_re.search(line)
        if ms:
            starts.append(float(ms.group(1)))
            continue
        me = end_re.search(line)
        if me and starts:
            s = starts.pop(0)
            e = float(me.group(1))
            if e > s:
                intervals.append((s, min(e, total_dur)))
    while starts:
        s = starts.pop(0)
        if total_dur > s:
            intervals.append((s, total_dur))
    return intervals


def _subtract_intervals(base: list[tuple[float, float]], mask: list[tuple[float, float]]) -> list[tuple[float, float]]:
    current = list(base)
    for m0, m1 in mask:
        nxt: list[tuple[float, float]] = []
        for a, b in current:
            if m1 <= a or m0 >= b:
                nxt.append((a, b))
            else:
                if a < m0:
                    nxt.append((a, m0))
                if b > m1:
                    nxt.append((m1, b))
        current = nxt
    return current


def _static_windows(scene_windows: list[dict[str, Any]] | None, total_dur: float) -> list[tuple[float, float]]:
    if not scene_windows:
        return []
    out: list[tuple[float, float]] = []
    ordered = sorted((s for s in scene_windows if isinstance(s, dict) and isinstance(s.get("start"), (int, float))), key=lambda s: float(s["start"]))
    for i, sc in enumerate(ordered):
        if sc.get("static"):
            s0 = max(0.0, float(sc["start"]) - 0.25)
            s1 = float(ordered[i + 1]["start"]) if i + 1 < len(ordered) else total_dur
            s1 = min(total_dur, s1 + 0.25)
            if s1 > s0:
                out.append((s0, s1))
    return out


def verify_mp4(
    mp4_path: Path,
    *,
    expected_seconds: float,
    expected_width: int,
    expected_height: int,
    expect_audio: bool = False,
    expect_speech: bool = False,
    allow_static_scenes: bool = False,
    scene_windows: list[dict[str, Any]] | None = None,
    duration_tolerance: float = 0.15,
    black_ratio_limit: float = 0.35,
    freeze_ratio_limit: float = 0.75,
    max_freeze_seconds: float | None = None,
    check_loudness: bool = False,
    target_lufs: float = -16.0,
    lufs_tolerance: float = 3.0,
    max_true_peak_dbtp: float = -0.5,
) -> dict[str, Any]:
    """Inspect a rendered MP4 using ffprobe and ffmpeg filters; raise MP4QAError on failure."""
    if not mp4_path.is_file() or mp4_path.stat().st_size == 0:
        raise MP4QAError(f"Thiếu hoặc rỗng tệp MP4: {mp4_path}")

    try:
        probe_raw = sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration:stream=codec_type,width,height",
                "-of",
                "json",
                str(mp4_path),
            ]
        )
        info = json.loads(probe_raw)
    except Exception as exc:
        raise MP4QAError(f"Không đọc được metadata MP4 bằng ffprobe: {exc}") from exc

    streams = info.get("streams") or []
    kinds = sorted({s.get("codec_type") for s in streams if isinstance(s, dict) and s.get("codec_type")})
    vstream = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "video"), None)
    if vstream is None:
        raise MP4QAError("MP4 thiếu luồng hình ảnh (video).")

    actual_w = int(vstream.get("width") or 0)
    actual_h = int(vstream.get("height") or 0)
    if actual_w != expected_width or actual_h != expected_height:
        raise MP4QAError(
            f"Sai kích thước khung hình MP4: thực tế {actual_w}x{actual_h}, mong đợi {expected_width}x{expected_height}."
        )

    try:
        actual_dur = float((info.get("format") or {})["duration"])
    except (KeyError, TypeError, ValueError) as exc:
        raise MP4QAError("Không xác định được thời lượng MP4.") from exc
    if not math.isfinite(actual_dur) or abs(actual_dur - expected_seconds) > duration_tolerance:
        raise MP4QAError(
            f"Sai thời lượng MP4: thực tế {actual_dur:.3f}s, mong đợi {expected_seconds:.3f}s (sai số cho phép ±{duration_tolerance}s)."
        )

    has_audio = "audio" in kinds
    if (expect_audio or expect_speech) and not has_audio:
        raise MP4QAError("MP4 thiếu luồng âm thanh (audio).")

    # Full decode + video black/freeze detection
    vf_chain = "blackdetect=d=0.4:pix_th=0.08,freezedetect=n=-60dB:d=1.0"
    dec = sp.run(
        ["ffmpeg", "-v", "info", "-xerror", "-i", str(mp4_path), "-vf", vf_chain, "-an", "-f", "null", "-"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if dec.returncode != 0:
        raise MP4QAError(f"Lỗi giải mã khung hình MP4: {dec.stderr[-300:].strip()}")

    black_intervals = [(float(a), float(b)) for a, b, _ in BLACK_RE.findall(dec.stderr)]
    black_seconds = round(sum(max(0.0, b - a) for a, b in black_intervals), 3)
    longest_black = max((max(0.0, b - a) for a, b in black_intervals), default=0.0)
    if (actual_dur > 0 and black_seconds / actual_dur > black_ratio_limit) or longest_black >= min(1.5, actual_dur * 0.5):
        raise MP4QAError(
            f"Phát hiện màn hình đen bất thường ({black_seconds:.2f}s / {actual_dur:.2f}s, đoạn dài nhất {longest_black:.2f}s)."
        )

    freeze_intervals = _parse_intervals(FREEZE_START_RE, FREEZE_END_RE, dec.stderr, actual_dur)
    static_mask = _static_windows(scene_windows, actual_dur)
    unexpected_freezes = [] if allow_static_scenes else _subtract_intervals(freeze_intervals, static_mask)
    freeze_seconds = round(sum(max(0.0, b - a) for a, b in unexpected_freezes), 3)
    longest_freeze = max((max(0.0, b - a) for a, b in unexpected_freezes), default=0.0)
    freeze_limit = max_freeze_seconds if max_freeze_seconds is not None else min(2.5, max(1.0, actual_dur * 0.7))
    if not allow_static_scenes and (
        longest_freeze >= freeze_limit or (actual_dur > 0 and freeze_seconds / actual_dur >= freeze_ratio_limit)
    ):
        raise MP4QAError(
            f"Phát hiện đứng hình ngoài cảnh tĩnh chủ động ({freeze_seconds:.2f}s / {actual_dur:.2f}s, đoạn dài nhất {longest_freeze:.2f}s)."
        )

    max_vol_db: float | None = None
    mean_vol_db: float | None = None
    silence_ratio: float | None = None

    if has_audio and expect_speech:
        aud_run = sp.run(
            [
                "ffmpeg",
                "-v",
                "info",
                "-xerror",
                "-i",
                str(mp4_path),
                "-vn",
                "-af",
                "volumedetect,silencedetect=n=-50dB:d=1.0",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if aud_run.returncode != 0:
            raise MP4QAError(f"Lỗi giải mã âm thanh MP4: {aud_run.stderr[-300:].strip()}")

        mm = MAX_VOL_RE.search(aud_run.stderr)
        mn = MEAN_VOL_RE.search(aud_run.stderr)
        if mm:
            max_vol_db = float("-inf") if mm.group(1) == "-inf" else float(mm.group(1))
        if mn:
            mean_vol_db = float("-inf") if mn.group(1) == "-inf" else float(mn.group(1))

        sil_intervals = _parse_intervals(SILENCE_START_RE, SILENCE_END_RE, aud_run.stderr, actual_dur)
        sil_total = sum(max(0.0, b - a) for a, b in sil_intervals)
        silence_ratio = round(sil_total / actual_dur, 3) if actual_dur > 0 else 0.0

        if (max_vol_db is not None and max_vol_db <= -50.0) or (mean_vol_db is not None and mean_vol_db <= -65.0):
            raise MP4QAError(
                f"Đường âm thanh bị im lặng khi cần lời (max={max_vol_db} dB, mean={mean_vol_db} dB)."
            )
        if silence_ratio >= 0.92:
            raise MP4QAError(f"Tỷ lệ im lặng quá cao khi cần lời ({silence_ratio * 100:.1f}%).")

    loudness_info: dict[str, Any] | None = None
    if has_audio and check_loudness:
        loudness_info = measure_mp4_loudness(mp4_path, target_i=target_lufs)
        tp = loudness_info.get("input_tp")
        li = loudness_info.get("input_i")
        if tp is not None and tp > max_true_peak_dbtp:
            raise MP4QAError(f"True Peak MP4 vượt ngưỡng ({tp:.2f} dBTP > {max_true_peak_dbtp:.2f} dBTP).")
        if li is not None and li > -65.0 and abs(li - target_lufs) > lufs_tolerance:
            raise MP4QAError(
                f"Độ lớn âm thanh MP4 lệch mục tiêu LUFS ({li:.2f} vs {target_lufs:.2f}, sai số ±{lufs_tolerance:.1f})."
            )

    return {
        "duration": round(actual_dur, 3),
        "width": actual_w,
        "height": actual_h,
        "streams": kinds,
        "black_seconds": black_seconds,
        "freeze_seconds": freeze_seconds,
        "max_volume_db": max_vol_db,
        "mean_volume_db": mean_vol_db,
        "silence_ratio": silence_ratio,
        "loudness": loudness_info,
    }
