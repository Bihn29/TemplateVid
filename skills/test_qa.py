#!/usr/bin/env python3
"""Unit and FFmpeg integration tests for TemplateVid MP4 QA checks (qa.py)."""
from __future__ import annotations

import shutil
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent / "templatevid" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import qa as tv_qa  # noqa: E402


def _ffmpeg(*args: str) -> None:
    sp.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
class TestMP4QA(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _make_moving_mp4(self, name: str, *, duration: float = 2.0, size: str = "320x180", audio_expr: str | None = None) -> Path:
        out = self.tmp / name
        args = ["-f", "lavfi", "-i", f"testsrc2=size={size}:rate=24:duration={duration}"]
        if audio_expr:
            args += ["-f", "lavfi", "-i", audio_expr, "-shortest", "-c:a", "aac", "-b:a", "96k"]
        args += ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(out)]
        _ffmpeg(*args)
        return out

    def _make_solid_mp4(self, name: str, color: str, *, duration: float = 2.0, size: str = "320x180") -> Path:
        out = self.tmp / name
        _ffmpeg(
            "-f", "lavfi", "-i", f"color=c={color}:size={size}:rate=24:duration={duration}",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(out),
        )
        return out

    def test_positive_moving_with_audio_and_silent_ok_when_no_audio_expected(self) -> None:
        av = self._make_moving_mp4("av.mp4", duration=2.0, audio_expr="sine=frequency=440:duration=2")
        rep = tv_qa.verify_mp4(
            av, expected_seconds=2.0, expected_width=320, expected_height=180, expect_audio=True, expect_speech=True
        )
        self.assertEqual(rep["width"], 320)
        self.assertEqual(rep["height"], 180)
        self.assertIn("audio", rep["streams"])
        self.assertGreater(rep["max_volume_db"], -20.0)

        vonly = self._make_moving_mp4("vonly.mp4", duration=2.0)
        rep2 = tv_qa.verify_mp4(
            vonly, expected_seconds=2.0, expected_width=320, expected_height=180, expect_audio=False
        )
        self.assertEqual(rep2["streams"], ["video"])

    def test_negative_black_video_fails(self) -> None:
        black = self._make_solid_mp4("black.mp4", "black", duration=2.0)
        with self.assertRaises(tv_qa.MP4QAError) as ctx:
            tv_qa.verify_mp4(black, expected_seconds=2.0, expected_width=320, expected_height=180)
        self.assertIn("đen", str(ctx.exception))

    def test_freeze_detection_distinguishes_intentional_static_scenes(self) -> None:
        frozen = self._make_solid_mp4("frozen.mp4", "#336699", duration=2.0)
        # Unexpected freeze must fail
        with self.assertRaises(tv_qa.MP4QAError) as ctx:
            tv_qa.verify_mp4(frozen, expected_seconds=2.0, expected_width=320, expected_height=180)
        self.assertIn("đứng hình", str(ctx.exception))

        # Marked intentional static scene must pass
        rep1 = tv_qa.verify_mp4(
            frozen,
            expected_seconds=2.0,
            expected_width=320,
            expected_height=180,
            scene_windows=[{"start": 0.0, "static": True}],
        )
        self.assertEqual(rep1["freeze_seconds"], 0.0)

        # Global allow_static_scenes must also pass
        rep2 = tv_qa.verify_mp4(
            frozen, expected_seconds=2.0, expected_width=320, expected_height=180, allow_static_scenes=True
        )
        self.assertEqual(rep2["freeze_seconds"], 0.0)

    def test_negative_missing_audio_or_silent_speech_fails(self) -> None:
        vonly = self._make_moving_mp4("noaudio.mp4", duration=2.0)
        with self.assertRaises(tv_qa.MP4QAError) as ctx1:
            tv_qa.verify_mp4(vonly, expected_seconds=2.0, expected_width=320, expected_height=180, expect_audio=True)
        self.assertIn("âm thanh", str(ctx1.exception))

        silent = self._make_moving_mp4("silent.mp4", duration=2.0, audio_expr="anullsrc=r=48000:cl=mono:d=2")
        with self.assertRaises(tv_qa.MP4QAError) as ctx2:
            tv_qa.verify_mp4(
                silent, expected_seconds=2.0, expected_width=320, expected_height=180, expect_audio=True, expect_speech=True
            )
        self.assertIn("im lặng", str(ctx2.exception))

    def test_negative_wrong_duration_and_dimensions_fail(self) -> None:
        av = self._make_moving_mp4("short.mp4", duration=2.0, size="320x180")
        with self.assertRaises(tv_qa.MP4QAError):
            tv_qa.verify_mp4(av, expected_seconds=4.0, expected_width=320, expected_height=180)
        with self.assertRaises(tv_qa.MP4QAError):
            tv_qa.verify_mp4(av, expected_seconds=2.0, expected_width=640, expected_height=360)


if __name__ == "__main__":
    unittest.main()
