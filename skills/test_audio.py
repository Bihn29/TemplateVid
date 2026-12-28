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


if __name__ == "__main__":
    unittest.main()
