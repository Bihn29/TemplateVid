"""Deterministic multi-source voice normalization, scene sync, two-pass LUFS loudnorm, and procedural SFX mixer.

Uses Python standard library + FFmpeg/FFprobe (no external Python packages).
Only accepts built-in AI voice outputs or user-provided external audio files.
Never overwrites or modifies source audio files.
"""
from __future__ import annotations

import array
import json
import math
import os
import random
import re
import subprocess as sp
import wave
from pathlib import Path
from typing import Any

SAMPLE_RATE = 48000
VALID_SFX = frozenset(
    {
        "whoosh",
        "soft-whoosh",
        "pop",
        "click",
        "tick",
        "chime",
        "rise",
        "paper",
        "keystroke",
        "marker",
        "riser",
        "sub_drop",
        "radar_ping",
        "data_tick",
        "glitch",
        "shutter",
        "stamp",
    }
)
SFX_ALIASES: dict[str, str] = {
    "paper_flip": "paper",
    "ui_click": "click",
    "typewriter": "keystroke",
    "highlighter": "marker",
    "impact": "sub_drop",
    "stomp": "sub_drop",
}
VALID_BGM = frozenset(
    {
        "editorial_pulse",
        "minimal_pad",
        "cyber_grid",
        "docu_drone",
        "bento_warm",
        "finance_drive",
    }
)
CHORD_PROGRESSIONS: dict[str, list[list[float]]] = {
    "editorial_pulse": [
        [220.0, 261.63, 329.63, 392.0],
        [174.61, 220.0, 261.63, 349.23],
        [196.0, 246.94, 293.66, 392.0],
        [164.81, 196.0, 246.94, 329.63],
    ],
    "minimal_pad": [
        [130.81, 196.0, 246.94, 293.66],
        [110.0, 164.81, 220.0, 261.63],
    ],
    "cyber_grid": [
        [110.0, 164.81, 220.0, 246.94],
        [87.31, 130.81, 174.61, 220.0],
        [98.0, 146.83, 196.0, 246.94],
    ],
    "docu_drone": [
        [73.42, 110.0, 146.83, 220.0],
        [65.41, 98.0, 146.83, 196.0],
    ],
    "bento_warm": [
        [261.63, 329.63, 392.0, 493.88],
        [220.0, 261.63, 329.63, 392.0],
        [174.61, 220.0, 261.63, 329.63],
        [196.0, 246.94, 293.66, 392.0],
    ],
    "finance_drive": [
        [146.83, 220.0, 293.66, 349.23],
        [130.81, 196.0, 261.63, 329.63],
        [116.54, 174.61, 233.08, 293.66],
        [130.81, 196.0, 261.63, 329.63],
    ],
}
VALID_VOICE_SOURCES = frozenset({"user", "ai", "local"})
SUPPORTED_AUDIO_SUFFIXES = frozenset({".wav", ".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".webm"})
DEFAULT_TARGET_I = -16.0
DEFAULT_TARGET_TP = -1.5
DEFAULT_TARGET_LRA = 11.0
LOUDNORM_JSON_RE = re.compile(r"\{[^{}]*\"input_i\"[^{}]*\}", re.S)


def ffprobe_info(path: Path) -> dict[str, Any]:
    out = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,format_name:stream=codec_type,sample_rate,channels",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(out)


def _probe_audio_stream(path: Path, label: str = "âm thanh") -> tuple[float, dict[str, Any]]:
    if not path.is_file():
        raise SystemExit(f"Thiếu tệp {label}: {path}")
    if path.stat().st_size == 0:
        raise SystemExit(f"Tệp {label} rỗng: {path}")
    try:
        info = ffprobe_info(path)
    except Exception as exc:
        raise SystemExit(f"Không đọc được tệp {label}: {path}") from exc
    streams = info.get("streams") or []
    astream = next((s for s in streams if isinstance(s, dict) and s.get("codec_type") == "audio"), None)
    if astream is None:
        raise SystemExit(f"Không tìm thấy đường âm thanh trong tệp: {path}")
    try:
        dur = float((info.get("format") or {})["duration"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"Không xác định được thời lượng tệp {label}: {path}") from exc
    if not (math.isfinite(dur) and dur > 0.0):
        raise SystemExit(f"Thời lượng tệp {label} không hợp lệ: {path}")
    return dur, astream


def _scrub_samples(samples: array.array) -> array.array:
    for i, v in enumerate(samples):
        if not math.isfinite(v):
            samples[i] = 0.0
    return samples


def decode_mono_f32(
    path: Path,
    sample_rate: int = SAMPLE_RATE,
    *,
    trim_start: float | None = None,
    trim_end: float | None = None,
) -> array.array:
    """Decode any FFmpeg-supported audio file to clean mono float32 PCM, ignoring cover art/video streams."""
    cmd = ["ffmpeg", "-v", "error", "-nostdin"]
    if trim_start is not None and trim_start > 0.0:
        cmd += ["-ss", f"{trim_start:.6f}"]
    cmd += ["-i", str(path), "-vn", "-sn", "-dn"]
    if trim_end is not None:
        if trim_start is not None and trim_start > 0.0:
            dur = max(0.0, trim_end - trim_start)
            cmd += ["-t", f"{dur:.6f}"]
        else:
            cmd += ["-to", f"{trim_end:.6f}"]
    cmd += ["-ar", str(sample_rate), "-ac", "1", "-f", "f32le", "-"]
    raw = sp.check_output(cmd)
    samples = array.array("f")
    samples.frombytes(raw)
    return _scrub_samples(samples)


def trim_silence(
    samples: array.array,
    threshold: float = 0.004,
    lead_pad: int = 2400,
    tail_pad: int = 7200,
) -> array.array:
    """Trim leading/trailing silence while preserving the final syllable tail."""
    n = len(samples)
    if n == 0:
        return samples
    first = -1
    for i, v in enumerate(samples):
        if abs(v) > threshold:
            first = i
            break
    if first < 0:
        return samples
    last = first
    for i in range(n - 1, first - 1, -1):
        if abs(samples[i]) > threshold:
            last = i
            break
    start = max(0, first - lead_pad)
    end = min(n, last + tail_pad)
    return samples[start:end]


def _moving_average(vals: list[float], radius: int) -> list[float]:
    n = len(vals)
    if radius <= 0 or n == 0:
        return vals
    prefix = [0.0] * (n + 1)
    for i, v in enumerate(vals):
        prefix[i + 1] = prefix[i] + v
    out = [0.0] * n
    for i in range(n):
        lo = max(0, i - radius)
        hi = min(n, i + radius + 1)
        out[i] = (prefix[hi] - prefix[lo]) / (hi - lo)
    return out


def synth_sfx(kind: str, sample_rate: int = SAMPLE_RATE, seed: int = 17) -> array.array:
    """Synthesize a deterministic procedural SFX clip as mono float32 samples."""
    raw = str(kind or "").lower().strip()
    canonical = SFX_ALIASES.get(raw, raw)
    name = canonical if canonical in VALID_SFX else "whoosh"
    rng = random.Random(seed)
    out = array.array("f")

    if name in ("whoosh", "soft-whoosh"):
        dur = 0.45 if name == "whoosh" else 0.55
        n = int(sample_rate * dur)
        noise = [rng.gauss(0.0, 1.0) for _ in range(n)]
        smooth = _moving_average(noise, 10 if name == "whoosh" else 18)
        scale = 0.22 if name == "whoosh" else 0.14
        for i, v in enumerate(smooth):
            env = math.sin(math.pi * i / max(1, n - 1)) ** 2
            out.append(v * env * scale)
        return out

    if name == "paper":
        dur = 0.32
        n = int(sample_rate * dur)
        noise = [rng.gauss(0.0, 1.0) for _ in range(n)]
        smooth = _moving_average(noise, 4)
        for i, v in enumerate(smooth):
            t = i / sample_rate
            env = max(0.0, math.sin(math.pi * i / max(1, n - 1))) ** 1.5 * math.exp(-3.5 * t)
            out.append((v - 0.5 * noise[i]) * env * 0.16)
        return out

    if name == "pop":
        dur = 0.18
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            phase = 2.0 * math.pi * (420.0 * t - 900.0 * t * t)
            env = min(1.0, t * 260.0) * math.exp(-26.0 * t)
            out.append(math.sin(phase) * env * 0.26)
        return out

    if name == "click":
        dur = 0.06
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-90.0 * t)
            val = (math.sin(2.0 * math.pi * 1800.0 * t) + 0.5 * math.sin(2.0 * math.pi * 3200.0 * t)) * env
            out.append(val * 0.20)
        return out

    if name == "tick":
        dur = 0.08
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-65.0 * t)
            out.append(math.sin(2.0 * math.pi * 1250.0 * t) * env * 0.18)
        return out

    if name == "chime":
        dur = 0.65
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            env = min(1.0, t * 180.0) * math.exp(-5.5 * t)
            val = (
                math.sin(2.0 * math.pi * 880.0 * t)
                + 0.45 * math.sin(2.0 * math.pi * 1320.0 * t)
                + 0.2 * math.sin(2.0 * math.pi * 1760.0 * t)
            )
            out.append(val * env * 0.16)
        return out

    if name == "keystroke":
        dur = 0.065
        n = int(sample_rate * dur)
        noise = [rng.gauss(0.0, 1.0) for _ in range(n)]
        smooth = _moving_average(noise, 2)
        for i, v in enumerate(smooth):
            t = i / sample_rate
            burst = (noise[i] - v) * math.exp(-150.0 * t)
            body = math.sin(2.0 * math.pi * 920.0 * t) * math.exp(-125.0 * t) * 0.35
            out.append(max(-0.9, min(0.9, (burst * 0.45 + body) * 0.55)))
        return out

    if name == "marker":
        dur = 0.28
        n = int(sample_rate * dur)
        noise = [rng.gauss(0.0, 1.0) for _ in range(n)]
        smooth = _moving_average(noise, 3)
        for i in range(n):
            frac = i / max(1, n - 1)
            env = math.sin(math.pi * frac) ** 0.75
            out.append(max(-0.9, min(0.9, (noise[i] - smooth[i]) * env * 0.18)))
        return out

    if name == "riser":
        dur = 0.85
        n = int(sample_rate * dur)
        noise = [rng.gauss(0.0, 1.0) for _ in range(n)]
        smooth = _moving_average(noise, 6)
        phase = 0.0
        for i in range(n):
            frac = i / max(1, n - 1)
            freq = 140.0 * (4.2 ** (frac ** 1.7))
            phase += 2.0 * math.pi * freq / sample_rate
            env = (frac ** 1.55) * ((1.0 - frac) ** 0.12)
            shimmer = smooth[i] * (frac ** 2.1) * 0.32
            out.append(max(-0.9, min(0.9, (math.sin(phase) * 0.55 + shimmer) * env * 0.32)))
        return out

    if name == "sub_drop":
        dur = 0.58
        n = int(sample_rate * dur)
        phase = 0.0
        for i in range(n):
            t = i / sample_rate
            freq = 44.0 + 125.0 * math.exp(-19.0 * t)
            phase += 2.0 * math.pi * freq / sample_rate
            punch = rng.gauss(0.0, 1.0) * math.exp(-85.0 * t) * 0.22
            sig = math.tanh((math.sin(phase) * math.exp(-6.2 * t) + punch) * 1.35)
            out.append(sig * 0.48)
        return out

    if name == "radar_ping":
        dur = 0.52
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-7.5 * t) * (1.0 - math.exp(-250.0 * t))
            out.append(math.sin(2.0 * math.pi * 1480.0 * t) * env * 0.28)
        return out

    if name == "data_tick":
        dur = 0.05
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            env = math.exp(-150.0 * t)
            out.append(math.sin(2.0 * math.pi * 2450.0 * t) * env * 0.24)
        return out

    if name == "glitch":
        dur = 0.14
        n = int(sample_rate * dur)
        for i in range(n):
            t = i / sample_rate
            f = 320.0 + 900.0 * ((t * 37.0) % 1.0)
            sq = 1.0 if math.sin(2.0 * math.pi * f * t) >= 0.0 else -1.0
            out.append(sq * math.exp(-18.0 * t) * 0.18)
        return out

    if name == "shutter":
        dur = 0.14
        n = int(sample_rate * dur)
        delay = int(0.045 * sample_rate)
        raw_n = [rng.gauss(0.0, 1.0) for _ in range(n)]
        for i in range(n):
            t = i / sample_rate
            c1 = raw_n[i] * math.exp(-160.0 * t)
            c2 = 0.0
            if i >= delay:
                t2 = (i - delay) / sample_rate
                c2 = raw_n[i - delay] * math.exp(-170.0 * t2)
            out.append(max(-0.9, min(0.9, (c1 + c2) * 0.24)))
        return out

    if name == "stamp":
        dur = 0.26
        n = int(sample_rate * dur)
        phase = 0.0
        for i in range(n):
            t = i / sample_rate
            freq = 65.0 + 180.0 * math.exp(-38.0 * t)
            phase += 2.0 * math.pi * freq / sample_rate
            thud = math.sin(phase) * math.exp(-16.0 * t)
            snap = rng.gauss(0.0, 1.0) * math.exp(-95.0 * t) * 0.42
            out.append(math.tanh((thud + snap) * 1.4) * 0.42)
        return out

    # rise
    dur = 0.48
    n = int(sample_rate * dur)
    for i in range(n):
        t = i / sample_rate
        phase = 2.0 * math.pi * (240.0 * t + 680.0 * t * t)
        env = max(0.0, math.sin(math.pi * i / max(1, n - 1))) ** 1.4
        out.append(math.sin(phase) * env * 0.18)
    return out


def synth_bgm(
    style: str,
    duration: float,
    sample_rate: int = SAMPLE_RATE,
    seed: int = 7,
) -> array.array:
    """Synthesize a deterministic procedural ambient BGM bed as mono float32 samples.

    Synthesizes internally at 16 kHz and linearly upsamples to ``sample_rate`` so long
    durations stay fast in pure Python while keeping harmonic content warm and clear
    of narrator speech sibilance.
    """
    st = str(style or "").lower().strip()
    if st not in VALID_BGM:
        raise SystemExit(
            f"Phong cách nhạc nền không hợp lệ: {style!r} "
            f"(chọn một trong: {', '.join(sorted(VALID_BGM))})."
        )
    if not (math.isfinite(duration) and duration > 0.0):
        raise SystemExit(f"Thời lượng nhạc nền không hợp lệ: {duration!r}")

    out_n = max(1, int(math.ceil(duration * sample_rate)))
    chords = CHORD_PROGRESSIONS[st]
    active_arp = st in ("editorial_pulse", "cyber_grid", "finance_drive", "bento_warm")
    bar_dur = 4.8 if st in ("minimal_pad", "docu_drone") else 3.2

    internal_sr = min(sample_rate, 16000)
    int_n = max(2, int(math.ceil(duration * internal_sr)) + 1)
    bar_n = max(1, int(round(bar_dur * internal_sr)))
    num_bars = (int_n + bar_n - 1) // bar_n

    buf = [0.0] * int_n
    two_pi_over_sr = (2.0 * math.pi) / internal_sr
    rng = random.Random(seed)
    phase_jit = [rng.uniform(0.0, 2.0 * math.pi) for _ in range(8)]

    for b_idx in range(num_bars):
        chord = chords[b_idx % len(chords)]
        start = b_idx * bar_n
        seg_len = min(bar_n, int_n - start)
        if seg_len <= 0:
            break
        inv_len = 0.28 / len(chord)
        att_n = max(1, int(0.45 * internal_sr))
        rel_n = max(1, int(0.55 * internal_sr))
        rel_start = max(att_n, bar_n - rel_n)

        freqs = [(f * two_pi_over_sr, f * (1.002 if i % 2 == 0 else 0.998) * two_pi_over_sr, phase_jit[i % len(phase_jit)]) for i, f in enumerate(chord)]
        sin = math.sin
        for k in range(seg_len):
            if k < att_n:
                env = k / att_n
            elif k >= rel_start:
                env = max(0.0, (bar_n - k) / max(1, bar_n - rel_start))
            else:
                env = 1.0
            s = 0.0
            for w1, w2, ph in freqs:
                s += (sin(w1 * k) + 0.55 * sin(w2 * k + ph)) * inv_len
            buf[start + k] += s * env

        if active_arp:
            step_n = max(1, bar_n // 8)
            exp = math.exp
            decay_k = 9.5 / internal_sr
            for s_idx in range(8):
                st_i = start + s_idx * step_n
                if st_i >= int_n:
                    break
                plen = min(int(step_n * 0.85), int_n - st_i)
                arp_w = chord[s_idx % len(chord)] * 2.0 * two_pi_over_sr
                for pk in range(plen):
                    buf[st_i + pk] += sin(arp_w * pk) * exp(-pk * decay_k) * 0.075

    # Gentle warm lowpass via moving average
    buf = _moving_average(buf, 3)

    # Upsample linearly from internal_sr -> sample_rate
    out = array.array("f")
    if internal_sr == sample_rate:
        out.extend(buf[:out_n])
    else:
        ratio = (int_n - 2) / max(1, out_n - 1)
        for i in range(out_n):
            pos = i * ratio
            idx = int(pos)
            frac = pos - idx
            out.append(buf[idx] + (buf[idx + 1] - buf[idx]) * frac)

    # Smooth fade-in and fade-out
    fade_in = min(int(0.5 * sample_rate), out_n // 4)
    fade_out = min(int(0.9 * sample_rate), out_n // 3)
    if fade_in > 1:
        inv_fi = 1.0 / fade_in
        for i in range(fade_in):
            out[i] *= i * inv_fi
    if fade_out > 1:
        inv_fo = 1.0 / fade_out
        for i in range(fade_out):
            out[out_n - 1 - i] *= i * inv_fo

    _normalize_peak(out, 0.30)
    return out


def apply_sidechain_ducking(
    bed: array.array,
    voice: array.array,
    *,
    sample_rate: int = SAMPLE_RATE,
    duck_db: float = -9.0,
    threshold: float = 0.015,
    attack_ms: float = 40.0,
    release_ms: float = 280.0,
) -> array.array:
    """Attenuate ``bed`` smoothly whenever ``voice`` contains speech energy."""
    n = len(bed)
    if n == 0 or not voice or duck_db >= 0.0:
        return array.array("f", bed)

    duck_gain = 10.0 ** (duck_db / 20.0)
    hop = max(1, sample_rate // 100)  # 10 ms control frames
    n_frames = (n + hop - 1) // hop
    v_len = len(voice)

    att_coeff = math.exp(-1.0 / max(1.0, (attack_ms / 1000.0) * (sample_rate / hop)))
    rel_coeff = math.exp(-1.0 / max(1.0, (release_ms / 1000.0) * (sample_rate / hop)))

    env_frames = [1.0] * (n_frames + 1)
    cur_g = 1.0
    for fi in range(n_frames):
        s0 = fi * hop
        s1 = min(v_len, s0 + hop)
        if s1 > s0:
            sq = 0.0
            for k in range(s0, s1):
                val = voice[k]
                sq += val * val
            rms = math.sqrt(sq / (s1 - s0))
        else:
            rms = 0.0
        target = duck_gain if rms >= threshold else 1.0
        coeff = att_coeff if target < cur_g else rel_coeff
        cur_g = target + coeff * (cur_g - target)
        env_frames[fi] = cur_g
    env_frames[n_frames] = cur_g

    out = array.array("f", [0.0]) * n
    inv_hop = 1.0 / hop
    for i in range(n):
        fi = i // hop
        frac = (i - fi * hop) * inv_hop
        g0 = env_frames[fi]
        g1 = env_frames[fi + 1]
        out[i] = bed[i] * (g0 + (g1 - g0) * frac)
    return out


def _mix_into(track: array.array, start_s: float, clip: array.array, gain: float) -> None:
    if not clip or gain <= 0:
        return
    offset = max(0, int(round(start_s * SAMPLE_RATE)))
    limit = min(len(track), offset + len(clip))
    for i in range(offset, limit):
        track[i] += clip[i - offset] * gain


def _normalize_peak(samples: array.array, target_peak: float = 0.85) -> None:
    peak = 0.0
    for v in samples:
        a = abs(v)
        if a > peak:
            peak = a
    if peak > 1e-6:
        scale = target_peak / peak
        for i in range(len(samples)):
            samples[i] *= scale


def _write_wav_f32_or_s16(samples: array.array, dest: Path, sample_rate: int = SAMPLE_RATE) -> None:
    """Write mono samples to a temporary 16-bit PCM WAV file for FFmpeg two-pass processing."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    pcm = array.array(
        "h",
        (max(-32767, min(32767, int(round(v * 32767.0)))) for v in samples),
    )
    if os.sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def encode_m4a(samples: array.array, dest: Path, sample_rate: int = SAMPLE_RATE) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    sp.run(
        [
            "ffmpeg",
            "-y",
            "-nostdin",
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(sample_rate),
            "-ac",
            "1",
            "-i",
            "-",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            str(dest),
        ],
        input=samples.tobytes(),
        check=True,
    )


def _parse_float_metric(raw: Any) -> float | None:
    if raw is None:
        return None
    s = str(raw).strip().lower()
    if s in ("-inf", "inf", "nan", ""):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def measure_loudness(
    path: Path,
    *,
    target_i: float = DEFAULT_TARGET_I,
    target_tp: float = DEFAULT_TARGET_TP,
    target_lra: float = DEFAULT_TARGET_LRA,
) -> dict[str, Any]:
    """Run FFmpeg loudnorm measurement pass (pass 1) and return parsed EBU R128 JSON metrics."""
    if not path.is_file():
        raise SystemExit(f"Thiếu tệp âm thanh để đo LUFS: {path}")
    af = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    proc = sp.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "info",
            "-i",
            str(path),
            "-vn",
            "-sn",
            "-dn",
            "-af",
            af,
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
        raise SystemExit(f"FFmpeg loudnorm lượt 1 thất bại: {proc.stderr[-300:].strip()}")
    matches = LOUDNORM_JSON_RE.findall(proc.stderr)
    if not matches:
        raise SystemExit("FFmpeg không trả JSON đo LUFS ở lượt 1.")
    return json.loads(matches[-1])


def loudnorm_two_pass(
    src_path: Path,
    dst_path: Path,
    *,
    target_i: float = DEFAULT_TARGET_I,
    target_tp: float = DEFAULT_TARGET_TP,
    target_lra: float = DEFAULT_TARGET_LRA,
    sample_rate: int = SAMPLE_RATE,
    channels: int = 1,
    max_dur_drift: float = 0.12,
    lufs_tolerance: float = 2.0,
    tp_tolerance: float = 0.6,
) -> dict[str, Any]:
    """Normalize audio loudness using two-pass FFmpeg loudnorm while protecting source, duration, and sync."""
    src_res = src_path.resolve()
    dst_res = dst_path.resolve()
    if src_res == dst_res:
        raise SystemExit("Từ chối ghi đè tệp âm thanh nguồn khi chạy loudnorm.")

    src_dur, _ = _probe_audio_stream(src_res, label="âm thanh nguồn")
    dst_res.parent.mkdir(parents=True, exist_ok=True)

    m1 = measure_loudness(src_res, target_i=target_i, target_tp=target_tp, target_lra=target_lra)
    input_i = _parse_float_metric(m1.get("input_i"))
    input_tp = _parse_float_metric(m1.get("input_tp"))
    input_lra = _parse_float_metric(m1.get("input_lra"))
    input_thresh = _parse_float_metric(m1.get("input_thresh"))
    target_offset = _parse_float_metric(m1.get("target_offset"))

    tmp_pcm = dst_res.parent / f".tmp-ln-{os.getpid()}.raw"
    tmp_out = dst_res.parent / f".tmp-ln-{os.getpid()}.m4a"
    try:
        # Completely silent or near-silent input: do not amplify noise floor.
        if input_i is None or input_i <= -70.0 or input_tp is None or input_lra is None or input_thresh is None:
            sp.run(
                [
                    "ffmpeg",
                    "-y",
                    "-nostdin",
                    "-v",
                    "error",
                    "-i",
                    str(src_res),
                    "-vn",
                    "-sn",
                    "-dn",
                    "-ar",
                    str(sample_rate),
                    "-ac",
                    str(channels),
                    "-c:a",
                    "aac",
                    "-b:a",
                    "160k",
                    str(tmp_out),
                ],
                check=True,
            )
            os.replace(tmp_out, dst_res)
            dst_dur, _ = _probe_audio_stream(dst_res, label="âm thanh sau chuẩn hóa")
            return {
                "applied": False,
                "verified": True,
                "reason": "silent_input",
                "target_i": target_i,
                "target_tp": target_tp,
                "target_lra": target_lra,
                "input_i": input_i,
                "input_tp": input_tp,
                "input_lra": input_lra,
                "output_i": input_i,
                "output_tp": input_tp,
                "output_lra": input_lra,
                "normalization_type": "none",
                "src_duration": round(src_dur, 4),
                "dst_duration": round(dst_dur, 4),
                "duration_drift": round(abs(dst_dur - src_dur), 4),
            }

        offset_val = target_offset if target_offset is not None else 0.0
        af_pass2 = (
            f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
            f":measured_I={input_i}:measured_LRA={input_lra}"
            f":measured_TP={input_tp}:measured_thresh={input_thresh}"
            f":offset={offset_val}:linear=true:print_format=json,"
            f"aresample={sample_rate}"
        )
        p2 = sp.run(
            [
                "ffmpeg",
                "-y",
                "-nostdin",
                "-v",
                "info",
                "-i",
                str(src_res),
                "-vn",
                "-sn",
                "-dn",
                "-af",
                af_pass2,
                "-ar",
                str(sample_rate),
                "-ac",
                str(channels),
                "-f",
                "f32le",
                str(tmp_pcm),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if p2.returncode != 0:
            raise SystemExit(f"FFmpeg loudnorm lượt 2 thất bại: {p2.stderr[-300:].strip()}")
        m2_matches = LOUDNORM_JSON_RE.findall(p2.stderr)
        m2 = json.loads(m2_matches[-1]) if m2_matches else {}
        norm_type = str(m2.get("normalization_type") or "linear")

        # Exact sample-count lock to preserve timeline sync (trim filter tail or zero-pad slightly)
        raw_bytes = tmp_pcm.read_bytes()
        pcm = array.array("f")
        pcm.frombytes(raw_bytes)
        _scrub_samples(pcm)
        expected_frames = max(1, int(round(src_dur * sample_rate)))
        expected_len = expected_frames * channels
        if len(pcm) > expected_len:
            pcm = pcm[:expected_len]
        elif len(pcm) < expected_len:
            pcm.extend([0.0] * (expected_len - len(pcm)))

        sp.run(
            [
                "ffmpeg",
                "-y",
                "-nostdin",
                "-v",
                "error",
                "-f",
                "f32le",
                "-ar",
                str(sample_rate),
                "-ac",
                str(channels),
                "-i",
                "-",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                str(tmp_out),
            ],
            input=pcm.tobytes(),
            check=True,
        )
        os.replace(tmp_out, dst_res)
    finally:
        for tmp_f in (tmp_pcm, tmp_out):
            if tmp_f.exists():
                try:
                    tmp_f.unlink()
                except OSError:
                    pass

    # Verification pass on encoded output file
    dst_dur, _ = _probe_audio_stream(dst_res, label="âm thanh sau chuẩn hóa")
    drift = abs(dst_dur - src_dur)
    if drift > max_dur_drift:
        raise SystemExit(
            f"Chuẩn hóa loudnorm làm lệch thời lượng ({src_dur:.3f}s -> {dst_dur:.3f}s, lệch {drift:.3f}s)."
        )

    m_verify = measure_loudness(dst_res, target_i=target_i, target_tp=target_tp, target_lra=target_lra)
    out_i = _parse_float_metric(m_verify.get("input_i"))
    out_tp = _parse_float_metric(m_verify.get("input_tp"))
    out_lra = _parse_float_metric(m_verify.get("input_lra"))

    if out_tp is not None and out_tp > target_tp + tp_tolerance:
        raise SystemExit(
            f"Chuẩn hóa loudnorm vượt ngưỡng True Peak ({out_tp:.2f} dBTP > {target_tp + tp_tolerance:.2f} dBTP)."
        )
    if out_i is not None and norm_type == "linear":
        eff_tol = lufs_tolerance if src_dur >= 2.5 else max(lufs_tolerance, 3.0)
        if abs(out_i - target_i) > eff_tol:
            raise SystemExit(
                f"Chuẩn hóa loudnorm chưa đạt mục tiêu LUFS ({out_i:.2f} vs {target_i:.2f}, sai số cho phép ±{eff_tol:.1f})."
            )

    return {
        "applied": True,
        "verified": True,
        "target_i": target_i,
        "target_tp": target_tp,
        "target_lra": target_lra,
        "input_i": input_i,
        "input_tp": input_tp,
        "input_lra": input_lra,
        "output_i": out_i,
        "output_tp": out_tp,
        "output_lra": out_lra,
        "normalization_type": norm_type,
        "src_duration": round(src_dur, 4),
        "dst_duration": round(dst_dur, 4),
        "duration_drift": round(drift, 4),
    }


def _resolve_loudnorm_config(job: dict[str, Any]) -> dict[str, Any]:
    raw_top = job.get("loudnorm")
    raw_nested = (job.get("audioConfig") or {}).get("loudnorm") if isinstance(job.get("audioConfig"), dict) else None
    cfg = raw_top if raw_top is not None else raw_nested

    if cfg is False:
        return {"enabled": False, "targetI": DEFAULT_TARGET_I, "targetTP": DEFAULT_TARGET_TP, "targetLRA": DEFAULT_TARGET_LRA}
    if cfg is None or cfg is True:
        return {"enabled": True, "targetI": DEFAULT_TARGET_I, "targetTP": DEFAULT_TARGET_TP, "targetLRA": DEFAULT_TARGET_LRA}
    if not isinstance(cfg, dict):
        raise SystemExit("Cấu hình loudnorm phải là boolean hoặc đối tượng JSON.")

    enabled = bool(cfg.get("enabled", True))
    target_i = float(cfg.get("targetI", DEFAULT_TARGET_I))
    target_tp = float(cfg.get("targetTP", DEFAULT_TARGET_TP))
    target_lra = float(cfg.get("targetLRA", DEFAULT_TARGET_LRA))
    if not (-36.0 <= target_i <= -5.0):
        raise SystemExit("loudnorm.targetI phải nằm trong [-36, -5] LUFS.")
    if not (-9.0 <= target_tp <= 0.0):
        raise SystemExit("loudnorm.targetTP phải nằm trong [-9, 0] dBTP.")
    if not (1.0 <= target_lra <= 20.0):
        raise SystemExit("loudnorm.targetLRA phải nằm trong [1, 20] LU.")
    return {"enabled": enabled, "targetI": target_i, "targetTP": target_tp, "targetLRA": target_lra}


def _parse_seconds(val: Any) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float, str)):
        raise SystemExit("Thời lượng không hợp lệ.")
    try:
        s = float(val)
    except ValueError as exc:
        raise SystemExit("Thời lượng không hợp lệ.") from exc
    if not (math.isfinite(s) and 0.0 < s <= 3600.0):
        raise SystemExit("Thời lượng không hợp lệ.")
    return s


def _parse_nonneg(val: Any, label: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float, str)):
        raise SystemExit(f"{label} không hợp lệ.")
    try:
        v = float(val)
    except ValueError as exc:
        raise SystemExit(f"{label} không hợp lệ.") from exc
    if not (math.isfinite(v) and v >= 0.0):
        raise SystemExit(f"{label} không hợp lệ.")
    return v


def _load_words_inline_or_file(raw_source: Any, project_dir: Path) -> list[dict[str, Any]]:
    if isinstance(raw_source, list):
        return raw_source
    if isinstance(raw_source, dict):
        if isinstance(raw_source.get("words"), list):
            return raw_source["words"]
        if isinstance(raw_source.get("wordTimestamps"), list):
            return raw_source["wordTimestamps"]
        if isinstance(raw_source.get("segments"), list):
            out: list[dict[str, Any]] = []
            for seg in raw_source["segments"]:
                if isinstance(seg, dict) and isinstance(seg.get("words"), list):
                    out.extend(seg["words"])
            return out
        raise SystemExit("Định dạng dữ liệu words không hợp lệ.")
    if isinstance(raw_source, str):
        p = Path(raw_source.strip())
        if not raw_source.strip():
            raise SystemExit("Đường dẫn tệp words không được để trống.")
        if not p.is_absolute():
            p = (project_dir / p).resolve()
        if not p.is_file():
            raise SystemExit(f"Thiếu tệp words: {p}")
        text = p.read_text(encoding="utf-8-sig")
        if p.suffix.lower() == ".jsonl":
            return [json.loads(ln) for ln in text.splitlines() if ln.strip()]
        return _load_words_inline_or_file(json.loads(text), project_dir)
    raise SystemExit("Nguồn words không hợp lệ.")


def _adjust_words_for_trim(
    raw_words: Any,
    *,
    trim_start: float | None,
    trim_end: float | None,
    raw_dur: float,
    clip_dur: float,
    project_dir: Path,
    label: str,
) -> list[dict[str, Any]]:
    items = _load_words_inline_or_file(raw_words, project_dir)
    ts = trim_start or 0.0
    te = trim_end if trim_end is not None else raw_dur
    adjusted: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict) or "start" not in item or "end" not in item:
            raise SystemExit(f"{label}[{idx}] thiếu start/end.")
        ws = _parse_nonneg(item["start"], f"{label}[{idx}].start")
        we = _parse_nonneg(item["end"], f"{label}[{idx}].end")
        if we <= ws:
            raise SystemExit(f"{label}[{idx}] có end ({we:.3f}s) <= start ({ws:.3f}s).")
        if ws < ts - 0.01:
            raise SystemExit(
                f"Cấu hình mâu thuẫn: {label}[{idx}] bắt đầu tại {ws:.3f}s < trimStart ({ts:.3f}s)."
            )
        if we > te + 0.05:
            raise SystemExit(
                f"Cấu hình mâu thuẫn: {label}[{idx}] kết thúc tại {we:.3f}s > trimEnd ({te:.3f}s)."
            )
        ns = max(0.0, ws - ts)
        ne = min(clip_dur, we - ts) if we > te else max(ns + 0.005, we - ts)
        if ne <= ns:
            raise SystemExit(f"Cấu hình mâu thuẫn: {label}[{idx}] bị rỗng sau khi cắt trimStart/trimEnd.")
        nw = dict(item)
        nw["start"] = round(ns, 4)
        nw["end"] = round(ne, 4)
        adjusted.append(nw)
    return adjusted


def _apply_word_sync_trim_policy(spec: dict[str, Any], has_words: bool, label: str) -> bool:
    """Prevent trimSilence from silently shifting word timestamps; reject explicit conflicts."""
    if not has_words:
        return False
    if spec.get("trimSilenceExplicit") and spec.get("trimSilence"):
        raise SystemExit(
            f"Cấu hình mâu thuẫn ({label}): không thể bật trimSilence=true khi có mốc từ "
            "vì cắt khoảng lặng sẽ làm lệch timestamps. Đặt trimSilence=false hoặc bỏ trimSilence."
        )
    if spec.get("trimSilence"):
        spec["trimSilence"] = False
        return True
    return False


def _parse_voice_spec(raw: Any, project_dir: Path, *, default_trim_silence: bool = True) -> dict[str, Any]:
    """Normalize a single voice input spec (string path or dict descriptor)."""
    if isinstance(raw, str):
        path_str = raw.strip()
        if not path_str:
            raise SystemExit("Đường dẫn tệp giọng đọc không được để trống.")
        spec: dict[str, Any] = {
            "path": path_str,
            "source": "user",
            "trimStart": None,
            "trimEnd": None,
            "gain": 1.0,
            "trimSilence": default_trim_silence,
            "trimSilenceExplicit": False,
            "words": None,
        }
    elif isinstance(raw, dict):
        path_str = str(raw.get("path") or "").strip()
        if not path_str:
            raise SystemExit("Đối tượng giọng đọc thiếu trường path.")
        source = str(raw.get("source") or "user").strip().lower()
        if source not in VALID_VOICE_SOURCES:
            raise SystemExit(f"Nguồn giọng không hợp lệ: {source!r} (chỉ hỗ trợ {', '.join(sorted(VALID_VOICE_SOURCES))}).")
        trim_start_raw = raw.get("trimStart")
        trim_end_raw = raw.get("trimEnd")
        trim_start = _parse_nonneg(trim_start_raw, "trimStart") if trim_start_raw is not None else None
        trim_end = _parse_nonneg(trim_end_raw, "trimEnd") if trim_end_raw is not None else None
        if trim_start is not None and trim_end is not None and trim_end <= trim_start:
            raise SystemExit("trimEnd phải lớn hơn trimStart.")
        gain_raw = raw.get("gain", 1.0)
        gain = _parse_nonneg(gain_raw, "gain")
        if gain > 4.0:
            raise SystemExit("gain giọng đọc quá lớn (tối đa 4.0).")
        raw_words = raw.get("words") if raw.get("words") is not None else raw.get("wordTimestamps")
        spec = {
            "path": path_str,
            "source": source,
            "trimStart": trim_start,
            "trimEnd": trim_end,
            "gain": gain,
            "trimSilence": bool(raw.get("trimSilence", default_trim_silence)),
            "trimSilenceExplicit": "trimSilence" in raw,
            "words": raw_words,
        }
        if "start" in raw and raw["start"] is not None:
            spec["start"] = _parse_nonneg(raw["start"], "voiceSegment.start")
        if "scene" in raw and raw["scene"] is not None:
            if isinstance(raw["scene"], bool) or not isinstance(raw["scene"], int) or raw["scene"] < 0:
                raise SystemExit("voiceSegment.scene phải là số nguyên >= 0.")
            spec["scene"] = raw["scene"]
    else:
        raise SystemExit("Định dạng đầu vào giọng đọc không hợp lệ (dùng chuỗi đường dẫn, đối tượng hoặc danh sách).")

    vpath = Path(spec["path"])
    vpath = vpath.resolve() if vpath.is_absolute() else (project_dir / vpath).resolve()
    if vpath.suffix.lower() not in SUPPORTED_AUDIO_SUFFIXES:
        raise SystemExit(
            f"Định dạng âm thanh chưa được hỗ trợ: {vpath.suffix} "
            f"(hỗ trợ {', '.join(sorted(SUPPORTED_AUDIO_SUFFIXES))})."
        )
    spec["resolved"] = vpath
    return spec


def _parse_voice_list(raw: Any, project_dir: Path) -> list[dict[str, Any]]:
    if raw is None or raw == "":
        return []
    if isinstance(raw, list):
        return [_parse_voice_spec(item, project_dir) for item in raw]
    return [_parse_voice_spec(raw, project_dir)]


def _decode_voice_spec(spec: dict[str, Any]) -> tuple[array.array, dict[str, Any]]:
    vpath: Path = spec["resolved"]
    raw_dur, astream = _probe_audio_stream(vpath, label="giọng đọc")
    ts = spec["trimStart"]
    te = spec["trimEnd"]
    if ts is not None and ts >= raw_dur:
        raise SystemExit(f"trimStart ({ts}s) vượt quá thời lượng tệp giọng ({raw_dur:.2f}s): {vpath.name}")
    if te is not None and te > raw_dur + 0.05:
        raise SystemExit(f"trimEnd ({te}s) vượt quá thời lượng tệp giọng ({raw_dur:.2f}s): {vpath.name}")

    clip = decode_mono_f32(vpath, trim_start=ts, trim_end=te)
    if len(clip) == 0:
        raise SystemExit(f"Không giải mã được mẫu âm thanh từ tệp: {vpath.name}")
    if spec["trimSilence"]:
        clip = trim_silence(clip)
    _normalize_peak(clip, 0.78)
    gain = float(spec["gain"])
    if abs(gain - 1.0) > 1e-6:
        for i in range(len(clip)):
            clip[i] = max(-0.98, min(0.98, clip[i] * gain))

    meta = {
        "path": str(vpath),
        "name": vpath.name,
        "source": spec["source"],
        "format": vpath.suffix.lower().lstrip("."),
        "originalSampleRate": int(astream.get("sample_rate") or 0) if str(astream.get("sample_rate") or "").isdigit() else None,
        "originalChannels": int(astream.get("channels") or 0) if str(astream.get("channels") or "").isdigit() else None,
        "originalDuration": round(raw_dur, 4),
        "normalizedDuration": round(len(clip) / SAMPLE_RATE, 4),
    }
    return clip, meta


def _probe_master_audio(master_path: Path) -> float:
    dur, _ = _probe_audio_stream(master_path, label="âm thanh")
    return dur


def _pick_safe_out_path(out_dir: Path, base_name: str, source_paths: list[Path]) -> Path:
    stem = Path(base_name).stem
    suffix = Path(base_name).suffix
    candidate = out_dir / base_name
    if not any(p == candidate for p in source_paths):
        return candidate
    idx_suffix = 1
    while True:
        alt = out_dir / f"{stem}-{idx_suffix}{suffix}"
        if not any(p == alt for p in source_paths):
            return alt
        idx_suffix += 1


def _parse_bgm_spec(raw: Any, project_dir: Path) -> dict[str, Any] | None:
    if raw is None or raw is False or raw == "":
        return None
    if isinstance(raw, bool):
        return None
    if isinstance(raw, str):
        st = raw.strip().lower()
        if st not in VALID_BGM:
            raise SystemExit(
                f"Phong cách nhạc nền không hợp lệ: {raw!r} "
                f"(chọn một trong: {', '.join(sorted(VALID_BGM))})."
            )
        return {
            "kind": "procedural",
            "style": st,
            "path": None,
            "gain": 0.45,
            "duckDb": -9.0,
            "seed": 7,
        }
    if not isinstance(raw, dict):
        raise SystemExit("Cấu hình bgm phải là chuỗi tên phong cách hoặc đối tượng.")

    gain_raw = raw.get("gain", 0.45)
    if isinstance(gain_raw, bool) or not isinstance(gain_raw, (int, float)) or not math.isfinite(float(gain_raw)):
        raise SystemExit("bgm.gain phải là số hợp lệ.")
    gain = float(gain_raw)
    if not (0.0 < gain <= 1.0):
        raise SystemExit(f"bgm.gain phải nằm trong (0, 1.0], nhận {gain}.")

    duck_raw = raw.get("duckDb", -9.0)
    if isinstance(duck_raw, bool) or not isinstance(duck_raw, (int, float)) or not math.isfinite(float(duck_raw)):
        raise SystemExit("bgm.duckDb phải là số hợp lệ.")
    duck_db = float(duck_raw)
    if not (-24.0 <= duck_db <= 0.0):
        raise SystemExit(f"bgm.duckDb phải nằm trong [-24.0, 0.0], nhận {duck_db}.")

    if raw.get("path"):
        p_raw = str(raw["path"]).strip()
        p = Path(p_raw)
        resolved = p.resolve() if p.is_absolute() else (project_dir / p).resolve()
        if not resolved.is_file():
            raise SystemExit(f"Thiếu tệp nhạc nền: {resolved}")
        if resolved.suffix.lower() not in SUPPORTED_AUDIO_SUFFIXES:
            raise SystemExit(f"Định dạng nhạc nền chưa hỗ trợ: {resolved.suffix}")
        _probe_audio_stream(resolved, label="nhạc nền")
        return {
            "kind": "file",
            "style": None,
            "path": resolved,
            "gain": gain,
            "duckDb": duck_db,
            "seed": 7,
        }

    st_raw = raw.get("style")
    if not isinstance(st_raw, str) or st_raw.strip().lower() not in VALID_BGM:
        raise SystemExit(
            f"bgm.style không hợp lệ: {st_raw!r} "
            f"(chọn một trong: {', '.join(sorted(VALID_BGM))})."
        )
    seed_raw = raw.get("seed", 7)
    if isinstance(seed_raw, bool) or not isinstance(seed_raw, int):
        raise SystemExit("bgm.seed phải là số nguyên.")
    return {
        "kind": "procedural",
        "style": st_raw.strip().lower(),
        "path": None,
        "gain": gain,
        "duckDb": duck_db,
        "seed": seed_raw,
    }


def _load_bgm_file_bed(path: Path, total_samples: int, sample_rate: int = SAMPLE_RATE) -> array.array:
    clip = decode_mono_f32(path, sample_rate=sample_rate)
    if not clip:
        raise SystemExit(f"Không giải mã được tệp nhạc nền: {path.name}")
    _normalize_peak(clip, 0.35)
    out = array.array("f")
    while len(out) < total_samples:
        need = total_samples - len(out)
        out.extend(clip[:need])
    fade_in = min(int(0.4 * sample_rate), total_samples // 4)
    fade_out = min(int(0.8 * sample_rate), total_samples // 3)
    if fade_in > 1:
        inv_fi = 1.0 / fade_in
        for i in range(fade_in):
            out[i] *= i * inv_fi
    if fade_out > 1:
        inv_fo = 1.0 / fade_out
        for i in range(fade_out):
            out[total_samples - 1 - i] *= i * inv_fo
    return out


def _finalize_track_to_m4a(
    track: array.array,
    dest: Path,
    ln_cfg: dict[str, Any],
) -> dict[str, Any]:
    if not ln_cfg["enabled"]:
        encode_m4a(track, dest)
        return {"applied": False, "verified": False, "reason": "disabled"}

    tmp_wav = dest.parent / f".tmp-mix-{os.getpid()}.wav"
    try:
        _write_wav_f32_or_s16(track, tmp_wav, SAMPLE_RATE)
        return loudnorm_two_pass(
            tmp_wav,
            dest,
            target_i=ln_cfg["targetI"],
            target_tp=ln_cfg["targetTP"],
            target_lra=ln_cfg["targetLRA"],
            sample_rate=SAMPLE_RATE,
            channels=1,
        )
    finally:
        if tmp_wav.exists():
            try:
                tmp_wav.unlink()
            except OSError:
                pass


def prepare_audio(job: dict[str, Any], project_dir: Path, out_dir: Path, *, lock_seconds: bool = False) -> bool:
    """Resolve multi-source voice clips, sync scene timings, mix SFX, and run two-pass LUFS loudnorm.

    Mutates ``job`` in place (updating ``scenes[*].start``, ``seconds``, ``audio``,
    ``voiceMeta``, ``loudnormReport``, and ``_voice_spans``) only when audio processing runs.
    Returns True if an output audio file was generated in ``out_dir``.
    """
    if "seconds" not in job:
        raise SystemExit("Thời lượng không hợp lệ.")
    supplied_seconds = _parse_seconds(job["seconds"])
    gap = _parse_nonneg(job.get("voiceGap", 0.35), "voiceGap")
    clip_gap = _parse_nonneg(job.get("voiceClipGap", 0.12), "voiceClipGap")
    lead_in = _parse_nonneg(job.get("voiceLeadIn", 0.25), "voiceLeadIn")
    ln_cfg = _resolve_loudnorm_config(job)

    master_spec: dict[str, Any] | None = None
    master_path: Path | None = None
    master_dur = 0.0
    job_has_top_words = job.get("words") is not None or job.get("wordTimestamps") is not None
    if job.get("audio"):
        master_spec = _parse_voice_spec(job["audio"], project_dir, default_trim_silence=False)
        _apply_word_sync_trim_policy(master_spec, job_has_top_words, "audio")
        master_path = master_spec["resolved"]
        master_dur = _probe_master_audio(master_path)
        eff_master_dur = (
            (master_spec["trimEnd"] if master_spec["trimEnd"] is not None else master_dur)
            - (master_spec["trimStart"] or 0.0)
        )
        if eff_master_dur <= 0.0:
            raise SystemExit("Đoạn âm thanh master sau cắt rỗng.")
        if eff_master_dur > supplied_seconds + 1e-6:
            raise SystemExit("Lời dài hơn phim. Căn lại cảnh để giữ đủ lời.")
        if master_spec["trimStart"] is not None or master_spec["trimEnd"] is not None:
            job["_master_audio_trim"] = {
                "trimStart": master_spec["trimStart"] or 0.0,
                "trimEnd": master_spec["trimEnd"] if master_spec["trimEnd"] is not None else master_dur,
                "rawDuration": master_dur,
            }

    scenes = job.get("scenes") or []
    raw_segments = job.get("voiceSegments") or []
    if raw_segments and not isinstance(raw_segments, list):
        raise SystemExit("voiceSegments phải là danh sách.")
    voice_segments = [_parse_voice_spec(seg, project_dir) for seg in raw_segments]

    has_scene_voice = any(isinstance(s, dict) and s.get("voice") for s in scenes)
    sfx_events = list(job.get("sfx") or [])
    auto_sfx = bool(job.get("autoSfx", False))
    bgm_spec = _parse_bgm_spec(job.get("bgm"), project_dir)

    if not has_scene_voice and not voice_segments and not sfx_events and not auto_sfx and bgm_spec is None:
        # Master-only audio: run non-destructive two-pass loudnorm into out_dir when enabled
        if master_path is not None and ln_cfg["enabled"]:
            out_res = out_dir.resolve()
            out_res.mkdir(parents=True, exist_ok=True)
            norm_path = _pick_safe_out_path(out_res, "audio-norm.m4a", [master_path])
            if master_spec and (
                master_spec["trimStart"] is not None
                or master_spec["trimEnd"] is not None
                or abs(float(master_spec["gain"]) - 1.0) > 1e-6
            ):
                clip, meta = _decode_voice_spec(master_spec)
                report = _finalize_track_to_m4a(clip, norm_path, ln_cfg)
                job["voiceMeta"] = [meta]
            else:
                report = loudnorm_two_pass(
                    master_path,
                    norm_path,
                    target_i=ln_cfg["targetI"],
                    target_tp=ln_cfg["targetTP"],
                    target_lra=ln_cfg["targetLRA"],
                    sample_rate=SAMPLE_RATE,
                    channels=1,
                )
                job["voiceMeta"] = [
                    {
                        "path": str(master_path),
                        "name": master_path.name,
                        "source": master_spec["source"] if master_spec else "user",
                        "format": master_path.suffix.lower().lstrip("."),
                    }
                ]
            job["audio"] = str(norm_path)
            job["loudnormReport"] = report
            job["_voice_spans"] = [
                {
                    "sceneIndex": None,
                    "voiceStart": 0.0,
                    "voiceEnd": round(report["dst_duration"], 4),
                    "duration": round(report["dst_duration"], 4),
                    "source": master_spec["source"] if master_spec else "user",
                    "path": str(master_path),
                }
            ]
            return True
        return False

    mix_dir = out_dir.resolve()
    source_paths: list[Path] = []
    if master_path is not None:
        source_paths.append(master_path)

    voice_clips: list[tuple[int | None, float, array.array]] = []
    voice_spans: list[dict[str, Any]] = []
    voice_meta: list[dict[str, Any]] = []
    planned_starts: dict[int, float] = {}

    # 1. Decode per-scene voice clips (single or multi-clip list) and align scene start times if requested
    if has_scene_voice:
        cursor = lead_in
        max_voice_end = 0.0
        auto_align = bool(job.get("syncVoice", True))

        for idx, scene in enumerate(scenes):
            if not isinstance(scene, dict):
                continue
            specs = _parse_voice_list(scene.get("voice"), project_dir)
            if not specs:
                if auto_align and idx > 0 and scene.get("start", 0) < cursor:
                    planned_starts[idx] = round(cursor, 3)
                s_start = _parse_nonneg(planned_starts.get(idx, scene.get("start", cursor)), "start")
                cursor = max(cursor, s_start) + gap
                continue

            combined = array.array("f")
            scene_inline_words: list[dict[str, Any]] = []
            offset_in_scene = 0.0
            clip_sources: list[str] = []
            scene_has_rel_words = (not bool(scene.get("wordTimestampsAbsolute", False))) and (
                scene.get("words") is not None or scene.get("wordTimestamps") is not None
            )
            if scene_has_rel_words and len(specs) > 1:
                for ci, spec in enumerate(specs):
                    if spec["trimStart"] is not None or spec["trimEnd"] is not None:
                        raise SystemExit(
                            f"Cấu hình mâu thuẫn (cảnh #{idx + 1}): dùng nhiều tệp voice có trimStart/trimEnd "
                            "nhưng mốc từ lại đặt chung ở cấp cảnh. Hãy gắn words vào từng tệp voice hoặc bỏ trim."
                        )
                    if spec.get("trimSilenceExplicit") and spec.get("trimSilence"):
                        raise SystemExit(
                            f"Cấu hình mâu thuẫn (cảnh #{idx + 1}): không thể bật trimSilence=true khi có mốc từ cấp cảnh."
                        )

            single_trim_start: float | None = None
            single_trim_end: float | None = None
            single_raw_dur: float | None = None
            for ci, spec in enumerate(specs):
                source_paths.append(spec["resolved"])
                clip_has_words = spec.get("words") is not None
                auto_disabled = _apply_word_sync_trim_policy(
                    spec,
                    scene_has_rel_words or clip_has_words,
                    f"scenes[{idx}].voice[{ci}]",
                )
                part, meta = _decode_voice_spec(spec)
                if auto_disabled:
                    meta["trimSilenceAutoDisabled"] = True
                voice_meta.append(meta)
                clip_sources.append(spec["source"])
                part_dur = len(part) / SAMPLE_RATE
                if len(specs) == 1:
                    single_trim_start = spec["trimStart"]
                    single_trim_end = spec["trimEnd"]
                    single_raw_dur = meta.get("originalDuration")
                if ci > 0 and clip_gap > 0.0:
                    gap_samples = int(round(clip_gap * SAMPLE_RATE))
                    combined.extend([0.0] * gap_samples)
                    offset_in_scene += clip_gap
                if clip_has_words:
                    adj_words = _adjust_words_for_trim(
                        spec["words"],
                        trim_start=spec["trimStart"],
                        trim_end=spec["trimEnd"],
                        raw_dur=float(meta.get("originalDuration") or part_dur),
                        clip_dur=part_dur,
                        project_dir=project_dir,
                        label=f"scenes[{idx}].voice[{ci}].words",
                    )
                    for w in adj_words:
                        nw = dict(w)
                        nw["start"] = round(float(w["start"]) + offset_in_scene, 4)
                        nw["end"] = round(float(w["end"]) + offset_in_scene, 4)
                        scene_inline_words.append(nw)
                combined.extend(part)
                offset_in_scene += part_dur

            _normalize_peak(combined, 0.78)
            clip_dur = len(combined) / SAMPLE_RATE

            if auto_align:
                start_t = 0.0 if idx == 0 else round(cursor, 3)
                planned_starts[idx] = start_t
                voice_start = lead_in if idx == 0 else start_t + 0.12
            else:
                voice_start = _parse_nonneg(scene.get("start", cursor), "start")

            voice_clips.append((idx, voice_start, combined))
            voice_end = voice_start + clip_dur
            span: dict[str, Any] = {
                "sceneIndex": idx,
                "voiceStart": round(voice_start, 4),
                "voiceEnd": round(voice_end, 4),
                "duration": round(clip_dur, 4),
                "source": clip_sources[0] if len(set(clip_sources)) == 1 else "mixed",
                "paths": [str(s["resolved"]) for s in specs],
            }
            if len(specs) == 1 and (single_trim_start is not None or single_trim_end is not None):
                span["trimStart"] = single_trim_start or 0.0
                span["trimEnd"] = single_trim_end if single_trim_end is not None else single_raw_dur
                span["rawDuration"] = single_raw_dur
            if scene_inline_words:
                span["inlineWords"] = scene_inline_words
            voice_spans.append(span)
            if voice_end > max_voice_end:
                max_voice_end = voice_end
            cursor = voice_end + gap

        end_cursor = cursor if auto_align else (max_voice_end + gap)
        min_seconds = round(end_cursor + 0.25, 2)
        if supplied_seconds < min_seconds:
            if lock_seconds:
                raise SystemExit(
                    f"Xung đột thời lượng: lời thực tế cần {min_seconds}s nhưng người dùng đã khóa "
                    f"{supplied_seconds}s. Hãy rút gọn lời hoặc tăng seconds."
                )
            job["seconds"] = min_seconds

        for idx, start_t in planned_starts.items():
            scenes[idx]["start"] = start_t

    # 1b. Decode project-level multi-source voiceSegments
    if voice_segments:
        max_seg_end = 0.0
        for s_idx, spec in enumerate(voice_segments):
            source_paths.append(spec["resolved"])
            seg_has_words = spec.get("words") is not None
            auto_disabled = _apply_word_sync_trim_policy(spec, seg_has_words, f"voiceSegments[{s_idx}]")
            clip, meta = _decode_voice_spec(spec)
            if auto_disabled:
                meta["trimSilenceAutoDisabled"] = True
            voice_meta.append(meta)
            seg_start = float(spec.get("start", 0.0))
            seg_scene = spec.get("scene")
            seg_dur = len(clip) / SAMPLE_RATE
            seg_end = seg_start + seg_dur
            voice_clips.append((seg_scene, seg_start, clip))
            span = {
                "sceneIndex": seg_scene,
                "voiceStart": round(seg_start, 4),
                "voiceEnd": round(seg_end, 4),
                "duration": round(seg_dur, 4),
                "source": spec["source"],
                "paths": [str(spec["resolved"])],
            }
            if seg_has_words:
                span["inlineWords"] = _adjust_words_for_trim(
                    spec["words"],
                    trim_start=spec["trimStart"],
                    trim_end=spec["trimEnd"],
                    raw_dur=float(meta.get("originalDuration") or seg_dur),
                    clip_dur=seg_dur,
                    project_dir=project_dir,
                    label=f"voiceSegments[{s_idx}].words",
                )
            voice_spans.append(span)
            if seg_end > max_seg_end:
                max_seg_end = seg_end

        min_seg_seconds = round(max_seg_end + 0.25, 2)
        cur_seconds = _parse_seconds(job["seconds"])
        if cur_seconds < min_seg_seconds:
            if lock_seconds:
                raise SystemExit(
                    f"Xung đột thời lượng: voiceSegments cần {min_seg_seconds}s nhưng người dùng đã khóa "
                    f"{cur_seconds}s. Hãy rút gọn lời hoặc tăng seconds."
                )
            job["seconds"] = min_seg_seconds

    seconds = _parse_seconds(job["seconds"])
    mix_dir.mkdir(parents=True, exist_ok=True)
    if bgm_spec is not None and bgm_spec["path"] is not None:
        source_paths.append(bgm_spec["path"])
    mix_path = _pick_safe_out_path(mix_dir, "audio-mix.m4a", source_paths)

    total_samples = max(1, int(math.ceil(seconds * SAMPLE_RATE)))
    voice_track = array.array("f", [0.0]) * total_samples

    # 2. Mix master audio track if provided
    if master_path is not None and master_spec is not None:
        master = decode_mono_f32(master_path, trim_start=master_spec["trimStart"], trim_end=master_spec["trimEnd"])
        _normalize_peak(master, 0.78)
        m_gain = float(master_spec["gain"])
        if abs(m_gain - 1.0) > 1e-6:
            for i in range(len(master)):
                master[i] = max(-0.98, min(0.98, master[i] * m_gain))
        _mix_into(voice_track, 0.0, master, 1.0)
        voice_meta.insert(
            0,
            {
                "path": str(master_path),
                "name": master_path.name,
                "source": master_spec["source"],
                "format": master_path.suffix.lower().lstrip("."),
                "normalizedDuration": round(len(master) / SAMPLE_RATE, 4),
            },
        )
        voice_spans.insert(
            0,
            {
                "sceneIndex": None,
                "voiceStart": 0.0,
                "voiceEnd": round(len(master) / SAMPLE_RATE, 4),
                "duration": round(len(master) / SAMPLE_RATE, 4),
                "source": master_spec["source"],
                "paths": [str(master_path)],
            },
        )

    # 3. Mix per-scene & segment voice clips into voice_track
    for _, voice_start, clip in voice_clips:
        _mix_into(voice_track, voice_start, clip, 1.0)

    has_voice = bool(voice_clips or master_path is not None)
    track = array.array("f", voice_track)

    # 3b. Synthesize or load optional BGM bed with true sidechain ducking under voice
    bgm_report: dict[str, Any] | None = None
    if bgm_spec is not None:
        if bgm_spec["kind"] == "procedural":
            bgm_track = synth_bgm(bgm_spec["style"], seconds, SAMPLE_RATE, seed=bgm_spec["seed"])
        else:
            bgm_track = _load_bgm_file_bed(bgm_spec["path"], total_samples, SAMPLE_RATE)
        if len(bgm_track) < total_samples:
            bgm_track.extend([0.0] * (total_samples - len(bgm_track)))
        elif len(bgm_track) > total_samples:
            bgm_track = bgm_track[:total_samples]
        ducked = False
        if has_voice:
            bgm_track = apply_sidechain_ducking(
                bgm_track,
                voice_track,
                sample_rate=SAMPLE_RATE,
                duck_db=bgm_spec["duckDb"],
            )
            ducked = True
        _mix_into(track, 0.0, bgm_track, bgm_spec["gain"])
        bgm_report = {
            "enabled": True,
            "kind": bgm_spec["kind"],
            "style": bgm_spec["style"],
            "path": str(bgm_spec["path"]) if bgm_spec["path"] is not None else None,
            "gain": bgm_spec["gain"],
            "ducked": ducked,
            "duckDb": bgm_spec["duckDb"] if ducked else 0.0,
        }

    # 4. Auto-place subtle transition SFX if requested
    if auto_sfx:
        style_sfx = (job.get("style") or {}).get("audio", {}).get("sfx") or ["whoosh", "pop"]
        for idx, scene in enumerate(scenes):
            t = float(scene.get("start", 0.0))
            if idx == 0 and t == 0.0:
                continue
            kind = style_sfx[idx % len(style_sfx)]
            sfx_events.append({"at": t, "type": kind, "gain": 0.45})

    # 5. Mix SFX events (kept gentle under narration)
    sfx_ceiling = 0.35 if has_voice else 0.75
    for idx, ev in enumerate(sfx_events):
        if not isinstance(ev, dict):
            continue
        at = float(ev.get("at", 0.0))
        if not (0.0 <= at < seconds):
            continue
        kind = str(ev.get("type", "whoosh"))
        gain = min(sfx_ceiling, max(0.0, float(ev.get("gain", 0.45))))
        clip = synth_sfx(kind, seed=17 + idx)
        _mix_into(track, at, clip, gain)

    _normalize_peak(track, 0.88)
    report = _finalize_track_to_m4a(track, mix_path, ln_cfg)
    job["audio"] = str(mix_path)
    job["loudnormReport"] = report
    if bgm_report is not None:
        job["bgmReport"] = bgm_report
    if voice_meta:
        job["voiceMeta"] = voice_meta
    if voice_spans:
        job["_voice_spans"] = voice_spans
    return True
