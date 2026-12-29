#!/usr/bin/env python3
"""Unit and FFmpeg integration tests for TemplateVid voice & SFX audio sync."""
from __future__ import annotations

import array
import math
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent / "templatevid" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import audio as tv_audio  # noqa: E402


def _make_tone(duration_s: float, freq: float = 440.0, pad_silence_s: float = 0.0) -> array.array:
    sr = tv_audio.SAMPLE_RATE
    pad = array.array("f", [0.0]) * int(sr * pad_silence_s)
    n = int(sr * duration_s)
    body = array.array("f", (0.5 * math.sin(2.0 * math.pi * freq * i / sr) for i in range(n)))
    return pad + body + pad


def _write_wav(samples: array.array, dest: Path, sample_rate: int = tv_audio.SAMPLE_RATE) -> None:
    import wave

    pcm = array.array(
        "h",
        (max(-32767, min(32767, int(round(v * 32767.0)))) for v in samples),
    )
    if sys.byteorder != "little":
        pcm.byteswap()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


class TestTemplateVidAudio(unittest.TestCase):
    def test_all_procedural_sfx_are_deterministic_and_non_empty(self) -> None:
        for kind in sorted(tv_audio.VALID_SFX):
            a = tv_audio.synth_sfx(kind, seed=42)
            b = tv_audio.synth_sfx(kind, seed=42)
            self.assertGreater(len(a), 1000, f"SFX {kind} too short")
            self.assertEqual(a, b, f"SFX {kind} not deterministic")
            peak = max(abs(x) for x in a)
            self.assertGreater(peak, 0.01, f"SFX {kind} silent")
            self.assertLessEqual(peak, 1.0, f"SFX {kind} clipped")

    def test_silent_job_is_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            job = {
                "seconds": 10,
                "scenes": [{"start": 0, "title": "A"}, {"start": 5, "title": "B"}],
            }
            mixed = tv_audio.prepare_audio(job, p, p)
            self.assertFalse(mixed)
            self.assertNotIn("audio", job)
            self.assertEqual(job["seconds"], 10)

    def test_voice_sync_and_sfx_mix_produces_valid_m4a(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            # Create two voice clips with leading/trailing silence
            v1 = p / "v1.m4a"
            v2 = p / "v2.m4a"
            tv_audio.encode_m4a(_make_tone(1.2, 330.0, pad_silence_s=0.3), v1)
            tv_audio.encode_m4a(_make_tone(1.5, 440.0, pad_silence_s=0.3), v2)

            job = {
                "seconds": 2.0,  # Intentionally shorter than total voice -> must expand
                "autoSfx": True,
                "style": {"audio": {"sfx": ["paper", "pop"]}},
                "sfx": [{"at": 0.5, "type": "chime", "gain": 0.9}],  # Should be ducked under voice
                "scenes": [
                    {"start": 0, "title": "Scene 1", "voice": "v1.m4a"},
                    {"start": 1, "title": "Scene 2", "voice": "v2.m4a"},
                ],
            }
            mixed = tv_audio.prepare_audio(job, p, out)
            self.assertTrue(mixed)
            self.assertEqual(job["scenes"][0]["start"], 0.0)
            self.assertGreater(job["scenes"][1]["start"], 1.3)
            self.assertGreater(job["seconds"], 3.0)

            mix_path = Path(job["audio"])
            self.assertTrue(mix_path.is_file())
            info = tv_audio.ffprobe_info(mix_path)
            self.assertTrue(any(s["codec_type"] == "audio" for s in info["streams"]))
            dur = float(info["format"]["duration"])
            self.assertAlmostEqual(dur, job["seconds"], delta=0.15)

    def test_master_audio_longer_than_job_seconds_raises_before_writing_with_autosfx(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            master = p / "master.wav"
            _write_wav(_make_tone(2.4, 440.0), master)

            job = {
                "seconds": 1.0,
                "audio": "master.wav",
                "autoSfx": True,
                "scenes": [{"start": 0.0, "title": "A"}, {"start": 0.5, "title": "B"}],
            }
            with self.assertRaises(SystemExit):
                tv_audio.prepare_audio(job, p, out)
            self.assertFalse((out / "audio-mix.m4a").exists())

    def test_master_audio_longer_than_job_seconds_raises_before_writing_with_sfx(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            master = p / "master.wav"
            _write_wav(_make_tone(2.4, 440.0), master)

            job = {
                "seconds": 1.0,
                "audio": "master.wav",
                "sfx": [{"at": 0.2, "type": "pop", "gain": 0.4}],
                "scenes": [{"start": 0.0, "title": "A"}],
            }
            with self.assertRaises(SystemExit):
                tv_audio.prepare_audio(job, p, out)
            self.assertFalse((out / "audio-mix.m4a").exists())

    def test_equal_duration_master_wav_preserves_tail_signal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            master = p / "master.wav"
            _write_wav(_make_tone(1.0, 440.0), master)

            job = {
                "seconds": 1.0,
                "audio": "master.wav",
                "sfx": [{"at": 0.05, "type": "click", "gain": 0.3}],
                "scenes": [{"start": 0.0, "title": "A"}],
            }
            mixed = tv_audio.prepare_audio(job, p, out)
            self.assertTrue(mixed)
            mix_path = Path(job["audio"])
            self.assertTrue(mix_path.is_file())

            decoded = tv_audio.decode_mono_f32(mix_path)
            sr = tv_audio.SAMPLE_RATE
            tail_window = decoded[int(0.85 * sr) : int(0.98 * sr)]
            self.assertGreater(len(tail_window), 100)
            self.assertGreater(max(abs(x) for x in tail_window), 0.05)

    def test_sync_voice_false_long_early_scene_auto_extends_and_preserves_tail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            v1 = p / "v1.wav"
            v2 = p / "v2.wav"
            _write_wav(_make_tone(3.0, 330.0), v1)
            _write_wav(_make_tone(0.4, 550.0), v2)

            job = {
                "seconds": 1.5,
                "syncVoice": False,
                "scenes": [
                    {"start": 0.0, "title": "Scene 1", "voice": "v1.wav"},
                    {"start": 0.5, "title": "Scene 2", "voice": "v2.wav"},
                ],
            }
            mixed = tv_audio.prepare_audio(job, p, out)
            self.assertTrue(mixed)
            self.assertEqual(job["scenes"][0]["start"], 0.0)
            self.assertEqual(job["scenes"][1]["start"], 0.5)
            self.assertGreaterEqual(job["seconds"], 3.5)

            mix_path = Path(job["audio"])
            self.assertTrue(mix_path.is_file())
            decoded = tv_audio.decode_mono_f32(mix_path)
            sr = tv_audio.SAMPLE_RATE
            tail_window = decoded[int(2.6 * sr) : int(2.95 * sr)]
            self.assertGreater(len(tail_window), 100)
            self.assertGreater(max(abs(x) for x in tail_window), 0.05)

    def test_locked_seconds_conflict_raises_without_mutating_or_writing_mix(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            v1 = p / "v1.m4a"
            tv_audio.encode_m4a(_make_tone(1.8, 330.0), v1)

            job_locked = {
                "seconds": 1.5,
                "scenes": [
                    {"start": 0.0, "title": "Scene 1", "voice": "v1.m4a"},
                    {"start": 0.6, "title": "Scene 2"},
                ],
            }
            with self.assertRaises(SystemExit) as ctx:
                tv_audio.prepare_audio(job_locked, p, out, lock_seconds=True)
            self.assertIn("Xung đột thời lượng", str(ctx.exception))
            self.assertEqual(job_locked["seconds"], 1.5)
            self.assertEqual(job_locked["scenes"][0]["start"], 0.0)
            self.assertEqual(job_locked["scenes"][1]["start"], 0.6)
            self.assertNotIn("audio", job_locked)
            self.assertFalse((out / "audio-mix.m4a").exists())

            # Without lock_seconds, default auto-extend behavior remains intact
            job_unlocked = {
                "seconds": 1.5,
                "scenes": [
                    {"start": 0.0, "title": "Scene 1", "voice": "v1.m4a"},
                    {"start": 0.6, "title": "Scene 2"},
                ],
            }
            mixed = tv_audio.prepare_audio(job_unlocked, p, out, lock_seconds=False)
            self.assertTrue(mixed)
            self.assertGreater(job_unlocked["seconds"], 1.5)
            self.assertTrue((out / "audio-mix.m4a").is_file())


if __name__ == "__main__":
    unittest.main()
