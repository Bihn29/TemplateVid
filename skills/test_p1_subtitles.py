#!/usr/bin/env python3
"""Unit tests for P1.4 (word-level subtitle sync + fallback) and P1.5 (SRT/VTT UTF-8 export & validation)."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "skills" / "templatevid" / "scripts"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p1-subtitles"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import subtitles as tv_sub  # noqa: E402


class _LocalTmpTestCase(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestP1Subtitles(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_sentence_breaks_keep_short_sentences_and_word_times(self):
        text = "Giữa đêm mưa, ai đã thắp đèn trên sông? Ai vậy? Kiến con chèo theo vệt sáng ấy về nhà."
        words = [dict(word=w, start=i, end=i + 0.8) for i, w in enumerate(text.split())]
        track = tv_sub.build_subtitle_track(dict(seconds=25, words=words, subtitles={"maxWordsPerCue": 8}))
        cues = track["cues"]
        self.assertEqual([c["plainText"] for c in cues],
                         ["Giữa đêm mưa,", "ai đã thắp đèn trên sông?", "Ai vậy?",
                          "Kiến con chèo theo vệt", "sáng ấy về nhà."])
        self.assertEqual([(c["start"], c["end"]) for c in cues],
                         [(0, 2.8), (3, 8.8), (9, 10.8), (11, 15.8), (16, 19.8)])

    def test_real_timestamps_inline_relative_with_voice_span_and_export(self) -> None:
        job = {
            "seconds": 4.0,
            "_voice_spans": [{"sceneIndex": 0, "voiceStart": 0.25, "voiceEnd": 2.15, "duration": 1.9}],
            "scenes": [
                {
                    "start": 0.0,
                    "caption": "Vì sao máy bay tiết kiệm xăng?",
                    "words": [
                        {"word": "Vì", "start": 0.0, "end": 0.22},
                        {"word": "sao", "start": 0.22, "end": 0.45},
                        {"word": "máy", "start": 0.45, "end": 0.72},
                        {"word": "bay", "start": 0.72, "end": 0.98},
                        {"word": "tiết", "start": 0.98, "end": 1.25},
                        {"word": "kiệm", "start": 1.25, "end": 1.55},
                        {"word": "xăng?", "start": 1.55, "end": 1.9},
                    ],
                }
            ],
        }
        track = tv_sub.build_subtitle_track(job, aspect="9:16", project_dir=self.tmp)
        self.assertIsNotNone(track)
        assert track is not None
        self.assertEqual(track["timingMode"], "real")
        self.assertFalse(track["estimated"])
        first_word = track["cues"][0]["words"][0]
        self.assertAlmostEqual(first_word["start"], 0.25, places=3)
        self.assertAlmostEqual(track["cues"][-1]["words"][-1]["end"], 2.15, places=3)

        files = tv_sub.write_subtitle_outputs(track, self.tmp / "out")
        val = tv_sub.validate_subtitle_files(
            files["srt"], files["vtt"], video_seconds=4.0, max_lines=2, max_chars_per_line=36
        )
        self.assertEqual(val["cueCount"], len(track["cues"]))
        srt_text = files["srt"].read_text(encoding="utf-8")
        vtt_text = files["vtt"].read_text(encoding="utf-8")
        self.assertIn("Vì sao", srt_text)
        self.assertIn("NOTE timingMode=real", vtt_text)

    def test_real_timestamps_from_whisper_style_json_file(self) -> None:
        ts_path = self.tmp / "words.json"
        ts_path.write_text(
            json.dumps(
                {
                    "segments": [
                        {
                            "words": [
                                {"word": "Một", "start": 0.2, "end": 0.5},
                                {"word": "chiếc", "start": 0.5, "end": 0.85},
                                {"word": "lá", "start": 0.83, "end": 1.15},  # tiny 0.02s float overlap clamped
                                {"word": "xanh.", "start": 1.15, "end": 1.6},
                            ]
                        }
                    ]
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        job = {"seconds": 3.0, "wordTimestamps": "words.json", "scenes": [{"start": 0.0}]}
        track = tv_sub.build_subtitle_track(job, aspect="16:9", project_dir=self.tmp)
        assert track is not None
        self.assertEqual(track["timingMode"], "real")
        words = track["cues"][0]["words"]
        self.assertGreaterEqual(words[2]["start"], words[1]["end"])
        self.assertEqual(words[3]["word"], "xanh.")

    def test_estimated_fallback_and_mixed_mode_marked_explicitly(self) -> None:
        job_est = {
            "seconds": 6.0,
            "scenes": [
                {"start": 0.0, "caption": "Đây là câu mở đầu rất tự nhiên, để kiểm tra nhịp đọc tiếng Việt đầy đủ dấu."},
                {"start": 3.0, "caption": "Cảnh hai giải thích cơ chế hoạt động ngắn gọn và dễ hiểu."},
            ],
        }
        track_916 = tv_sub.build_subtitle_track(job_est, aspect="9:16", project_dir=self.tmp)
        track_169 = tv_sub.build_subtitle_track(job_est, aspect="16:9", project_dir=self.tmp)
        assert track_916 is not None and track_169 is not None
        self.assertEqual(track_916["timingMode"], "estimated")
        self.assertTrue(track_916["estimated"])
        self.assertIn("Ước lượng", track_916["timingNote"])
        self.assertEqual(track_916["maxCharsPerLine"], 36)
        self.assertEqual(track_169["maxCharsPerLine"], 52)
        self.assertGreaterEqual(len(track_916["cues"]), len(track_169["cues"]))

        f916 = tv_sub.write_subtitle_outputs(track_916, self.tmp / "916")
        tv_sub.validate_subtitle_files(f916["srt"], f916["vtt"], video_seconds=6.0, max_lines=2, max_chars_per_line=36)
        self.assertIn("timingMode=estimated", f916["vtt"].read_text(encoding="utf-8"))

        # Mixed mode: scene 0 real, scene 1 estimated
        job_mixed = {
            "seconds": 6.0,
            "scenes": [
                {
                    "start": 0.0,
                    "caption": "Xin chào.",
                    "wordTimestampsAbsolute": True,
                    "words": [{"word": "Xin", "start": 0.1, "end": 0.4}, {"word": "chào.", "start": 0.4, "end": 0.9}],
                },
                {"start": 3.0, "caption": "Phần này dùng thời điểm ước lượng."},
            ],
        }
        track_mix = tv_sub.build_subtitle_track(job_mixed, aspect="9:16", project_dir=self.tmp)
        assert track_mix is not None
        self.assertEqual(track_mix["timingMode"], "mixed")
        self.assertTrue(track_mix["estimated"])
        self.assertEqual(track_mix["cues"][0]["timingMode"], "real")
        self.assertEqual(track_mix["cues"][-1]["timingMode"], "estimated")

    def test_negative_invalid_timestamps_and_corrupt_srt_vtt_rejected(self) -> None:
        # Reversed timestamps
        with self.assertRaises(tv_sub.SubtitleError):
            tv_sub.build_subtitle_track(
                {
                    "seconds": 3.0,
                    "words": [{"word": "A", "start": 1.0, "end": 1.4}, {"word": "B", "start": 0.8, "end": 1.2}],
                    "scenes": [{"start": 0.0}],
                }
            )
        # Large overlap (>0.05s)
        with self.assertRaises(tv_sub.SubtitleError):
            tv_sub.build_subtitle_track(
                {
                    "seconds": 3.0,
                    "words": [{"word": "A", "start": 0.5, "end": 1.2}, {"word": "B", "start": 0.9, "end": 1.5}],
                    "scenes": [{"start": 0.0}],
                }
            )
        # Exceeds video duration
        with self.assertRaises(tv_sub.SubtitleError):
            tv_sub.build_subtitle_track(
                {
                    "seconds": 2.0,
                    "words": [{"word": "Tràn", "start": 1.5, "end": 2.6}],
                    "scenes": [{"start": 0.0}],
                }
            )
        # Missing timestamps file
        with self.assertRaises(tv_sub.SubtitleError):
            tv_sub.build_subtitle_track(
                {"seconds": 2.0, "wordTimestamps": "khong-ton-tai.json", "scenes": [{"start": 0.0}]},
                project_dir=self.tmp,
            )

        # Overlapping / overflowing SRT + VTT rejected by validator
        bad_srt = self.tmp / "bad.srt"
        bad_vtt = self.tmp / "bad.vtt"
        bad_srt.write_text(
            "1\n00:00:00,000 --> 00:00:01,500\nDòng một\n\n2\n00:00:01,000 --> 00:00:02,000\nChồng rồi\n",
            encoding="utf-8",
        )
        bad_vtt.write_text(
            "WEBVTT\n\n1\n00:00:00.000 --> 00:00:01.500\nDòng một\n\n2\n00:00:01.000 --> 00:00:02.000\nChồng rồi\n",
            encoding="utf-8",
        )
        with self.assertRaises(tv_sub.SubtitleValidationError):
            tv_sub.validate_subtitle_files(bad_srt, bad_vtt, video_seconds=3.0)

        # Over-long line rejected
        long_line = "một dòng rất dài vượt quá giới hạn ký tự cho phép trên khung dọc chín mười sáu"
        long_srt = self.tmp / "long.srt"
        long_vtt = self.tmp / "long.vtt"
        long_srt.write_text(f"1\n00:00:00,000 --> 00:00:01,500\n{long_line}\n", encoding="utf-8")
        long_vtt.write_text(f"WEBVTT\n\n1\n00:00:00.000 --> 00:00:01.500\n{long_line}\n", encoding="utf-8")
        with self.assertRaises(tv_sub.SubtitleValidationError):
            tv_sub.validate_subtitle_files(long_srt, long_vtt, video_seconds=3.0, max_lines=2, max_chars_per_line=36)

    def test_master_audio_trim_shifts_top_level_words_and_rejects_cutoff(self) -> None:
        job = {
            "seconds": 3.0,
            "_master_audio_trim": {"trimStart": 0.4, "trimEnd": 2.0, "rawDuration": 2.5},
            "words": [
                {"word": "Xin", "start": 0.5, "end": 0.8},
                {"word": "chào.", "start": 0.8, "end": 1.2},
            ],
            "scenes": [{"start": 0.0}],
        }
        track = tv_sub.build_subtitle_track(job, aspect="9:16", project_dir=self.tmp)
        assert track is not None
        words = track["cues"][0]["words"]
        self.assertAlmostEqual(words[0]["start"], 0.1, places=3)
        self.assertAlmostEqual(words[1]["end"], 0.8, places=3)

        bad_job = dict(job, words=[{"word": "Sớm", "start": 0.1, "end": 0.6}])
        with self.assertRaises(tv_sub.SubtitleError):
            tv_sub.build_subtitle_track(bad_job, aspect="9:16", project_dir=self.tmp)


if __name__ == "__main__":
    unittest.main()
