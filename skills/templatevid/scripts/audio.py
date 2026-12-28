"""Deterministic voice-scene sync and procedural SFX mixer for TemplateVid.

Uses Python standard library + FFmpeg/FFprobe (no external Python packages).
"""
from __future__ import annotations

import array
import json
import math
import random
import subprocess as sp
from pathlib import Path
from typing import Any

SAMPLE_RATE = 48000
VALID_SFX = frozenset({"whoosh", "soft-whoosh", "pop", "click", "tick", "chime", "rise", "paper"})


def ffprobe_info(path: Path) -> dict[str, Any]:
    out = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(out)


def decode_mono_f32(path: Path, sample_rate: int = SAMPLE_RATE) -> array.array:
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-ar",
            str(sample_rate),
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    samples = array.array("f")
    samples.frombytes(raw)
    return samples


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
    name = kind if kind in VALID_SFX else "whoosh"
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

    # rise
    dur = 0.48
    n = int(sample_rate * dur)
    for i in range(n):
        t = i / sample_rate
        phase = 2.0 * math.pi * (240.0 * t + 680.0 * t * t)
        env = max(0.0, math.sin(math.pi * i / max(1, n - 1))) ** 1.4
        out.append(math.sin(phase) * env * 0.18)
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


def encode_m4a(samples: array.array, dest: Path, sample_rate: int = SAMPLE_RATE) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    sp.run(
        [
            "ffmpeg",
            "-y",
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


def prepare_audio(job: dict[str, Any], project_dir: Path, out_dir: Path) -> bool:
    """Resolve voice clips, sync scene timings if requested, and mix SFX.

    Mutates ``job`` in place (updating ``scenes[*].start``, ``seconds``, and ``audio``)
    only when per-scene ``voice``, ``sfx`` events, or ``autoSfx`` are present.
    Returns True if a mixed audio track was generated.
    """
    scenes = job.get("scenes") or []
    has_scene_voice = any(isinstance(s, dict) and s.get("voice") for s in scenes)
    sfx_events = list(job.get("sfx") or [])
    auto_sfx = bool(job.get("autoSfx", False))

    if not has_scene_voice and not sfx_events and not auto_sfx:
        return False

    # 1. Decode per-scene voice clips and align scene start times if needed
    voice_clips: list[tuple[int, float, array.array]] = []
    if has_scene_voice:
        gap = float(job.get("voiceGap", 0.35))
        lead_in = float(job.get("voiceLeadIn", 0.25))
        cursor = lead_in
        auto_align = bool(job.get("syncVoice", True))

        for idx, scene in enumerate(scenes):
            vrel = scene.get("voice")
            if not vrel:
                if auto_align and idx > 0 and scene.get("start", 0) < cursor:
                    scene["start"] = round(cursor, 3)
                cursor = max(cursor, float(scene.get("start", cursor))) + gap
                continue

            vpath = (project_dir / vrel).resolve()
            if not vpath.is_file():
                raise SystemExit(f"Thiếu tệp giọng đọc: {vpath}")
            clip = trim_silence(decode_mono_f32(vpath))
            _normalize_peak(clip, 0.78)
            clip_dur = len(clip) / SAMPLE_RATE

            if auto_align:
                start_t = 0.0 if idx == 0 else round(cursor, 3)
                scene["start"] = start_t
                voice_start = lead_in if idx == 0 else start_t + 0.12
            else:
                voice_start = float(scene.get("start", cursor))

            voice_clips.append((idx, voice_start, clip))
            cursor = voice_start + clip_dur + gap

        min_seconds = round(cursor + 0.25, 2)
        if float(job.get("seconds", 0)) < min_seconds:
            job["seconds"] = min_seconds

    seconds = float(job["seconds"])
    total_samples = max(1, int(math.ceil(seconds * SAMPLE_RATE)))
    track = array.array("f", [0.0]) * total_samples

    # 2. Mix master audio track if provided
    if job.get("audio"):
        master_path = Path(job["audio"])
        if not master_path.is_absolute():
            master_path = (project_dir / master_path).resolve()
        if not master_path.is_file():
            raise SystemExit(f"Thiếu {master_path}")
        master = decode_mono_f32(master_path)
        _normalize_peak(master, 0.78)
        _mix_into(track, 0.0, master, 1.0)

    # 3. Mix per-scene voice clips
    for _, voice_start, clip in voice_clips:
        _mix_into(track, voice_start, clip, 1.0)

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
    has_voice = bool(voice_clips or job.get("audio"))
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
    mix_path = out_dir / "audio-mix.m4a"
    encode_m4a(track, mix_path)
    job["audio"] = str(mix_path)
    return True
