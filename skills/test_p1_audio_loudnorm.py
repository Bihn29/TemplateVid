#!/usr/bin/env python3
"""Integration tests for P1.3 (multi-source audio normalization) and P1.6 (two-pass FFmpeg loudnorm)."""
from __future__ import annotations

import array
import hashlib
import math
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "skills" / "templatevid" / "scripts"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p1-audio"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audio as tv_audio  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_wav(samples: array.array, dest: Path, sr: int = tv_audio.SAMPLE_RATE, channels: int = 1) -> None:
    pcm = array.array("h", (max(-32767, min(32767, int(round(v * 32767.0)))) for v in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _speech_like_signal(duration_s: float, amplitude: float, sr: int = tv_audio.SAMPLE_RATE) -> array.array:
    """Synthetic deterministic bursty signal approximating speech dynamics."""
    n = int(sr * duration_s)
    out = array.array("f")
    for i in range(n):
        t = i / sr
        env = 0.25 + 0.75 * abs(math.sin(2.0 * math.pi * 2.1 * t)) ** 1.5
        val = (
            0.55 * math.sin(2.0 * math.pi * 240.0 * t)
            + 0.30 * math.sin(2.0 * math.pi * 520.0 * t)
            + 0.15 * math.sin(2.0 * math.pi * 980.0 * t)
        )
        out.append(max(-0.99, min(0.99, amplitude * env * val)))
    return out


def _write_pulse_wav(dest: Path, duration_s: float = 3.0, pulse_at_s: float = 1.5, pulse_len_s: float = 0.12) -> None:
    sr = tv_audio.SAMPLE_RATE
    n = int(sr * duration_s)
    s0 = int(sr * pulse_at_s)
    s1 = min(n, int(sr * (pulse_at_s + pulse_len_s)))
    samples = array.array("f", [0.002 * math.sin(2.0 * math.pi * 200.0 * i / sr) for i in range(n)])
    for i in range(s0, s1):
        t = i / sr
        samples[i] = 0.35 * math.sin(2.0 * math.pi * 880.0 * t)
    _write_wav(samples, dest, sr=sr)


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
class TestP1AudioAndLoudnorm(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_two_pass_loudnorm_quiet_and_loud_preserve_duration_sync_and_source(self) -> None:
        for label, amp in (("quiet", 0.04), ("loud", 0.92)):
            src = self.tmp / f"{label}.wav"
            dst = self.tmp / f"{label}-norm.m4a"
            _write_wav(_speech_like_signal(3.5, amp), src)
            before_hash = _sha256(src)

            rep = tv_audio.loudnorm_two_pass(src, dst, target_i=-16.0, target_tp=-1.5, target_lra=11.0)
            self.assertTrue(rep["applied"])
            self.assertTrue(rep["verified"])
            self.assertLessEqual(rep["duration_drift"], 0.12)
            self.assertIsNotNone(rep["output_i"])
            self.assertIsNotNone(rep["output_tp"])
            self.assertLessEqual(rep["output_tp"], -0.9)
            if rep["normalization_type"] == "linear":
                self.assertAlmostEqual(rep["output_i"], -16.0, delta=2.0)
            self.assertEqual(_sha256(src), before_hash, "Source file must never be modified")

        # Verify pulse timing sync is preserved within ±0.03s
        pulse_src = self.tmp / "pulse.wav"
        pulse_dst = self.tmp / "pulse-norm.m4a"
        _write_pulse_wav(pulse_src, duration_s=3.0, pulse_at_s=1.5, pulse_len_s=0.15)
        tv_audio.loudnorm_two_pass(pulse_src, pulse_dst, target_i=-16.0, target_tp=-1.5)
        decoded = tv_audio.decode_mono_f32(pulse_dst)
        sr = tv_audio.SAMPLE_RATE
        peak_idx = max(range(len(decoded)), key=lambda i: abs(decoded[i]))
        peak_t = peak_idx / sr
        self.assertGreaterEqual(peak_t, 1.47, f"Pulse shifted too early: {peak_t:.3f}s")
        self.assertLessEqual(peak_t, 1.68, f"Pulse shifted too late: {peak_t:.3f}s")

    def test_silent_audio_and_same_path_protection(self) -> None:
        silent_src = self.tmp / "silent.wav"
        silent_dst = self.tmp / "silent-out.m4a"
        _write_wav(array.array("f", [0.0]) * (tv_audio.SAMPLE_RATE * 2), silent_src)
        rep = tv_audio.loudnorm_two_pass(silent_src, silent_dst)
        self.assertFalse(rep["applied"])
        self.assertEqual(rep["reason"], "silent_input")
        self.assertTrue(silent_dst.is_file())

        with self.assertRaises(SystemExit):
            tv_audio.loudnorm_two_pass(silent_src, silent_src)

    def test_multi_source_voice_inputs_wav_mp3_m4a_stereo_and_master_norm(self) -> None:
        # 1. Stereo WAV (user source)
        s_wav = self.tmp / "clip-stereo.wav"
        mono = _speech_like_signal(1.1, 0.25)
        stereo = array.array("f")
        for v in mono:
            stereo.append(v)
            stereo.append(v * 0.8)
        _write_wav(stereo, s_wav, channels=2)

        # 2. MP3 encoded via FFmpeg (ai source)
        s_mp3 = self.tmp / "clip-ai.mp3"
        sp.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(s_wav), "-c:a", "libmp3lame", "-b:a", "96k", str(s_mp3)],
            check=True,
        )

        # 3. M4A (user source)
        s_m4a = self.tmp / "clip-m4a.m4a"
        tv_audio.encode_m4a(_speech_like_signal(0.9, 0.3), s_m4a)

        h_wav, h_mp3, h_m4a = _sha256(s_wav), _sha256(s_mp3), _sha256(s_m4a)
        out = self.tmp / "out"
        job = {
            "seconds": 2.0,
            "scenes": [
                {
                    "start": 0.0,
                    "voice": [
                        {"path": "clip-stereo.wav", "source": "user", "trimStart": 0.1, "trimEnd": 0.9, "gain": 1.1},
                        {"path": "clip-ai.mp3", "source": "ai", "trimStart": 0.0, "trimEnd": 0.7},
                    ],
                },
                {
                    "start": 1.0,
                    "voice": {"path": "clip-m4a.m4a", "source": "user"},
                },
            ],
        }
        mixed = tv_audio.prepare_audio(job, self.tmp, out)
        self.assertTrue(mixed)
        self.assertTrue(Path(job["audio"]).is_file())
        self.assertEqual(len(job["voiceMeta"]), 3)
        self.assertEqual({m["source"] for m in job["voiceMeta"]}, {"user", "ai"})
        self.assertTrue(job["loudnormReport"]["verified"])
        self.assertEqual(len(job["_voice_spans"]), 2)
        self.assertEqual(_sha256(s_wav), h_wav)
        self.assertEqual(_sha256(s_mp3), h_mp3)
        self.assertEqual(_sha256(s_m4a), h_m4a)

        # Master-only audio normalizes cleanly to out/audio-norm.m4a without modifying source
        out_m = self.tmp / "out-master"
        master_job = {"seconds": 3.6, "audio": "clip-stereo.wav", "scenes": [{"start": 0.0}]}
        self.assertTrue(tv_audio.prepare_audio(master_job, self.tmp, out_m))
        self.assertEqual(Path(master_job["audio"]).name, "audio-norm.m4a")
        self.assertNotEqual(Path(master_job["audio"]).resolve(), s_wav.resolve())
        self.assertEqual(_sha256(s_wav), h_wav)

    def test_negative_invalid_voice_specs_rejected(self) -> None:
        s_wav = self.tmp / "ok.wav"
        _write_wav(_speech_like_signal(1.0, 0.3), s_wav)
        out = self.tmp / "out-neg"

        bad_jobs = [
            {"seconds": 2.0, "scenes": [{"start": 0.0, "voice": {"path": "ok.wav", "trimStart": 0.8, "trimEnd": 0.4}}]},
            {"seconds": 2.0, "scenes": [{"start": 0.0, "voice": {"path": "ok.wav", "source": "paid-cloud"}}]},
            {"seconds": 2.0, "scenes": [{"start": 0.0, "voice": "missing.wav"}]},
            {"seconds": 2.0, "scenes": [{"start": 0.0, "voice": "bad.txt"}]},
        ]
        for idx, bj in enumerate(bad_jobs):
            with self.assertRaises(SystemExit, msg=f"bad_job[{idx}] should fail"):
                tv_audio.prepare_audio(bj, self.tmp, out)

    def test_scene_voice_with_words_does_not_auto_trim_silence_and_handles_trim_start(self) -> None:
        import subtitles as tv_sub

        # Voice clip: 0.6s leading silence + tone pulse at 0.60s..0.95s + 0.35s tail silence
        sr = tv_audio.SAMPLE_RATE
        n = int(sr * 1.3)
        samples = array.array("f", [0.0] * n)
        for i in range(int(sr * 0.60), int(sr * 0.95)):
            samples[i] = 0.4 * math.sin(2.0 * math.pi * 660.0 * i / sr)
        v_path = self.tmp / "lead-silence.wav"
        _write_wav(samples, v_path, sr=sr)

        # Case 1: scene.words without trimSilence -> auto-disables trimSilence so pulse stays at voiceStart + 0.60s
        out1 = self.tmp / "out-notrim"
        job1 = {
            "seconds": 3.0,
            "voiceLeadIn": 0.25,
            "scenes": [
                {
                    "start": 0.0,
                    "voice": "lead-silence.wav",
                    "caption": "Chào.",
                    "words": [{"word": "Chào.", "start": 0.60, "end": 0.95}],
                }
            ],
        }
        self.assertTrue(tv_audio.prepare_audio(job1, self.tmp, out1))
        self.assertTrue(job1["voiceMeta"][0].get("trimSilenceAutoDisabled"))
        track1 = tv_sub.build_subtitle_track(job1, aspect="9:16", project_dir=self.tmp)
        assert track1 is not None
        w1 = track1["cues"][0]["words"][0]
        self.assertAlmostEqual(w1["start"], 0.85, delta=0.02)
        self.assertAlmostEqual(w1["end"], 1.20, delta=0.02)
        dec1 = tv_audio.decode_mono_f32(Path(job1["audio"]))
        first_loud_1 = next(i for i, v in enumerate(dec1) if abs(v) > 0.08) / sr
        self.assertAlmostEqual(first_loud_1, w1["start"], delta=0.04)

        # Case 2: trimStart=0.50 shifts both audio AND word timestamps by -0.50s
        out2 = self.tmp / "out-trimstart"
        job2 = {
            "seconds": 3.0,
            "voiceLeadIn": 0.25,
            "scenes": [
                {
                    "start": 0.0,
                    "voice": {"path": "lead-silence.wav", "trimStart": 0.50},
                    "caption": "Đúng.",
                    "words": [{"word": "Đúng.", "start": 0.60, "end": 0.95}],
                }
            ],
        }
        self.assertTrue(tv_audio.prepare_audio(job2, self.tmp, out2))
        track2 = tv_sub.build_subtitle_track(job2, aspect="9:16", project_dir=self.tmp)
        assert track2 is not None
        w2 = track2["cues"][0]["words"][0]
        self.assertAlmostEqual(w2["start"], 0.35, delta=0.02)
        self.assertAlmostEqual(w2["end"], 0.70, delta=0.02)
        dec2 = tv_audio.decode_mono_f32(Path(job2["audio"]))
        first_loud_2 = next(i for i, v in enumerate(dec2) if abs(v) > 0.08) / sr
        self.assertAlmostEqual(first_loud_2, w2["start"], delta=0.04)

        # Case 3: Conflicting configurations must be rejected clearly
        # 3a: explicit trimSilence=true with words
        with self.assertRaises(SystemExit) as ctx_a:
            tv_audio.prepare_audio(
                {
                    "seconds": 3.0,
                    "scenes": [
                        {
                            "start": 0.0,
                            "voice": {"path": "lead-silence.wav", "trimSilence": True},
                            "words": [{"word": "Lệch", "start": 0.60, "end": 0.95}],
                        }
                    ],
                },
                self.tmp,
                self.tmp / "out-c1",
            )
        self.assertIn("mâu thuẫn", str(ctx_a.exception))

        # 3b: trimStart cuts off word
        j_cut = {
            "seconds": 3.0,
            "scenes": [
                {
                    "start": 0.0,
                    "voice": {"path": "lead-silence.wav", "trimStart": 0.80},
                    "words": [{"word": "Cắt", "start": 0.60, "end": 0.95}],
                }
            ],
        }
        tv_audio.prepare_audio(j_cut, self.tmp, self.tmp / "out-c2")
        with self.assertRaises(tv_sub.SubtitleError) as ctx_b:
            tv_sub.build_subtitle_track(j_cut, aspect="9:16", project_dir=self.tmp)
        self.assertIn("trimStart", str(ctx_b.exception))

        # 3c: multi-clip scene voice with trimStart + scene-level words rejected
        with self.assertRaises(SystemExit) as ctx_c:
            tv_audio.prepare_audio(
                {
                    "seconds": 4.0,
                    "scenes": [
                        {
                            "start": 0.0,
                            "voice": [
                                {"path": "lead-silence.wav", "trimStart": 0.2},
                                {"path": "lead-silence.wav"},
                            ],
                            "words": [{"word": "Hai", "start": 0.60, "end": 0.95}],
                        }
                    ],
                },
                self.tmp,
                self.tmp / "out-c3",
            )
        self.assertIn("mâu thuẫn", str(ctx_c.exception))

        # 3d: clip-level words cut by trimEnd rejected immediately in audio.py
        with self.assertRaises(SystemExit) as ctx_d:
            tv_audio.prepare_audio(
                {
                    "seconds": 3.0,
                    "scenes": [
                        {
                            "start": 0.0,
                            "voice": {
                                "path": "lead-silence.wav",
                                "trimEnd": 0.70,
                                "words": [{"word": "Cuối", "start": 0.55, "end": 0.95}],
                            },
                        }
                    ],
                },
                self.tmp,
                self.tmp / "out-c4",
            )
        self.assertIn("trimEnd", str(ctx_d.exception))


if __name__ == "__main__":
    unittest.main()
