#!/usr/bin/env python3
"""Unit and integration tests for Wave 2: 17 SFX, 6 procedural BGM beds, sidechain ducking, and SVG/JPG thumbnail packs."""
from __future__ import annotations

import array
import json
import math
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "skills" / "templatevid" / "scripts"
RUN_PY = SCRIPTS_DIR / "run.py"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p2-w2"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audio as tv_audio  # noqa: E402
import thumbnail as tv_thumb  # noqa: E402


def _write_wav(samples: array.array, dest: Path, sample_rate: int = tv_audio.SAMPLE_RATE) -> None:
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


def _rms(samples: array.array) -> float:
    if not samples:
        return 0.0
    return math.sqrt(sum(x * x for x in samples) / len(samples))


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestWave2AudioEngine(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="audio-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_17_sfx_and_aliases_are_deterministic_and_clean(self) -> None:
        self.assertEqual(len(tv_audio.VALID_SFX), 17)
        for kind in sorted(tv_audio.VALID_SFX):
            a = tv_audio.synth_sfx(kind, seed=123)
            b = tv_audio.synth_sfx(kind, seed=123)
            self.assertGreater(len(a), 1000, f"SFX {kind} too short")
            self.assertEqual(a, b, f"SFX {kind} not deterministic")
            peak = max(abs(x) for x in a)
            self.assertGreater(peak, 0.05, f"SFX {kind} too quiet")
            self.assertLessEqual(peak, 0.95, f"SFX {kind} near/at clip")

        for alias, target in tv_audio.SFX_ALIASES.items():
            self.assertIn(target, tv_audio.VALID_SFX)
            self.assertEqual(
                tv_audio.synth_sfx(alias, seed=9),
                tv_audio.synth_sfx(target, seed=9),
                f"Alias {alias} mismatch {target}",
            )

    def test_6_procedural_bgm_beds_are_deterministic(self) -> None:
        self.assertEqual(len(tv_audio.VALID_BGM), 6)
        for style in sorted(tv_audio.VALID_BGM):
            a = tv_audio.synth_bgm(style, 2.0, seed=7)
            b = tv_audio.synth_bgm(style, 2.0, seed=7)
            self.assertEqual(len(a), 2 * tv_audio.SAMPLE_RATE)
            self.assertEqual(a, b, f"BGM {style} not deterministic")
            peak = max(abs(x) for x in a)
            self.assertGreater(peak, 0.1, f"BGM {style} silent")
            self.assertLessEqual(peak, 0.35, f"BGM {style} too loud")

    def test_sidechain_ducking_attenuates_bed_under_speech_by_at_least_6db(self) -> None:
        sr = tv_audio.SAMPLE_RATE
        dur = 3.6
        bed = array.array("f", [0.25] * int(sr * dur))
        voice = array.array("f", [0.0] * int(sr * dur))
        # Speech energy from 0.5s to 1.6s, silence from 2.2s to 3.2s
        for i in range(int(0.5 * sr), int(1.6 * sr)):
            voice[i] = 0.45 * math.sin(2.0 * math.pi * 320.0 * i / sr)

        ducked = tv_audio.apply_sidechain_ducking(bed, voice, sample_rate=sr, duck_db=-9.0)
        rms_speech = _rms(ducked[int(0.8 * sr) : int(1.5 * sr)])
        rms_silence = _rms(ducked[int(2.4 * sr) : int(3.2 * sr)])
        self.assertGreater(rms_silence, 0.1)
        drop_db = 20.0 * math.log10(max(1e-9, rms_speech) / rms_silence)
        self.assertLessEqual(drop_db, -6.0, f"Expected >= 6 dB ducking, got {drop_db:.2f} dB")

    def test_prepare_audio_bgm_procedural_and_file_and_negative_validation(self) -> None:
        out = self.tmp / "out"
        out.mkdir()
        voice_wav = self.tmp / "voice.wav"
        sr = tv_audio.SAMPLE_RATE
        v_samples = array.array("f", (0.4 * math.sin(2.0 * math.pi * 340.0 * i / sr) for i in range(int(1.2 * sr))))
        _write_wav(v_samples, voice_wav)

        # 1. Procedural BGM string with voice (ducked=True)
        job1 = {
            "seconds": 3.0,
            "bgm": "bento_warm",
            "scenes": [{"start": 0.0, "voice": "voice.wav"}],
        }
        self.assertTrue(tv_audio.prepare_audio(job1, self.tmp, out))
        self.assertTrue(Path(job1["audio"]).is_file())
        self.assertEqual(job1["bgmReport"]["kind"], "procedural")
        self.assertEqual(job1["bgmReport"]["style"], "bento_warm")
        self.assertTrue(job1["bgmReport"]["ducked"])
        self.assertEqual(job1["bgmReport"]["duckDb"], -9.0)

        # 2. Procedural BGM dict without voice (ducked=False)
        out2 = self.tmp / "out2"
        out2.mkdir()
        job2 = {
            "seconds": 2.5,
            "bgm": {"style": "cyber_grid", "gain": 0.25, "duckDb": -10.0},
            "scenes": [{"start": 0.0}],
        }
        self.assertTrue(tv_audio.prepare_audio(job2, self.tmp, out2))
        self.assertFalse(job2["bgmReport"]["ducked"])
        self.assertEqual(job2["bgmReport"]["gain"], 0.25)

        # 3. Local BGM file loop/trim
        bgm_wav = self.tmp / "loop-bgm.wav"
        b_samples = array.array("f", (0.2 * math.sin(2.0 * math.pi * 220.0 * i / sr) for i in range(int(0.8 * sr))))
        _write_wav(b_samples, bgm_wav)
        out3 = self.tmp / "out3"
        out3.mkdir()
        job3 = {
            "seconds": 2.5,
            "bgm": {"path": "loop-bgm.wav", "gain": 0.3, "duckDb": -12.0},
            "scenes": [{"start": 0.0, "voice": "voice.wav"}],
        }
        self.assertTrue(tv_audio.prepare_audio(job3, self.tmp, out3))
        self.assertEqual(job3["bgmReport"]["kind"], "file")
        self.assertTrue(job3["bgmReport"]["ducked"])

        # 4. Negative cases
        for bad_bgm in (
            "unknown_bgm",
            {"style": "cyber_grid", "gain": 0.0},
            {"style": "cyber_grid", "gain": 1.5},
            {"style": "cyber_grid", "duckDb": -30.0},
            {"style": "cyber_grid", "duckDb": 2.0},
            {"path": "does-not-exist.wav"},
        ):
            with self.assertRaises(SystemExit, msg=f"Should reject bgm={bad_bgm!r}"):
                tv_audio.prepare_audio({"seconds": 2.0, "bgm": bad_bgm, "scenes": [{"start": 0.0}]}, self.tmp, out3)

        # 5. Default without bgm stays untouched
        job_silent = {"seconds": 3.0, "scenes": [{"start": 0.0}]}
        self.assertFalse(tv_audio.prepare_audio(job_silent, self.tmp, out3))
        self.assertNotIn("bgmReport", job_silent)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
class TestWave2ThumbnailPack(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="thumbpack-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _make_sample_image(self, dest: Path) -> None:
        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=size=640x360:duration=0.1",
                "-frames:v", "1", str(dest),
            ],
            check=True,
        )

    def _make_tiered_mp4(self, dest: Path) -> None:
        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "color=c=black:size=320x180:rate=24:duration=1.0",
                "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=2.5",
                "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
                "-map", "[v]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                str(dest),
            ],
            check=True,
        )

    def test_vector_pack_16x9_and_9x16_valid_svg_and_vietnamese(self) -> None:
        for aspect, (ew, eh) in (("16:9", (1280, 720)), ("9:16", (1080, 1920))):
            out_dir = self.tmp / f"vec-{aspect.replace(':', 'x')}"
            manifest = tv_thumb.build_thumbnail_pack(
                out_dir,
                topic="Bí mật đằng sau 133 mẫu hoạt hình",
                badge="1080P · $0 API",
                subline="Chỉnh sửa chữ trực tiếp trong SVG",
                aspect=aspect,
                palette={"background": "#101828", "surface": "#1d2939", "accent": "#facc15"},
            )
            self.assertEqual((manifest["width"], manifest["height"]), (ew, eh))
            self.assertEqual(len(manifest["hooks"]), 5)
            self.assertEqual(len(manifest["variants"]), 3)
            self.assertTrue((out_dir / "preview.html").is_file())
            self.assertTrue((out_dir / "choices.txt").is_file())
            self.assertTrue((out_dir / "thumbnail-pack.json").is_file())
            for lbl in ("A", "B", "C"):
                svg_path = out_dir / f"{lbl}.svg"
                text = svg_path.read_text(encoding="utf-8")
                self.assertIn("layer-headline", text)
                root_el = ET.fromstring(text)
                self.assertEqual(root_el.attrib.get("width"), str(ew))
                self.assertEqual(root_el.attrib.get("height"), str(eh))
                joined_text = " ".join(
                    (el.text or "").strip() for el in root_el.iter() if el.tag.endswith("text")
                )
                self.assertIn("Bí mật đằng sau 133 mẫu hoạt hình", joined_text)

    def test_image_and_video_packs_embed_data_uris_and_skip_black(self) -> None:
        img = self.tmp / "bg.jpg"
        self._make_sample_image(img)
        out_img = self.tmp / "from-img"
        m_img = tv_thumb.build_thumbnail_pack(
            out_img,
            topic="Thử ảnh nền cục bộ",
            image_path=img,
        )
        self.assertEqual(m_img["source"], "image")
        self.assertIn("data:image/jpeg;base64,", (out_img / "A.svg").read_text(encoding="utf-8"))

        vid = self.tmp / "tiered.mp4"
        self._make_tiered_mp4(vid)
        out_vid = self.tmp / "from-vid"
        m_vid = tv_thumb.build_thumbnail_pack(
            out_vid,
            topic="Thử khung từ video",
            video_path=vid,
        )
        self.assertEqual(m_vid["source"], "video")
        self.assertIn("data:image/jpeg;base64,", (out_vid / "A.svg").read_text(encoding="utf-8"))
        for v in m_vid["variants"]:
            self.assertGreaterEqual(v["timestamp"], 1.0, f"Should skip black 0..1s segment: {v}")

    def test_negative_validation_and_no_overwrite(self) -> None:
        existing = self.tmp / "exists"
        existing.mkdir()
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.build_thumbnail_pack(existing, topic="Trùng thư mục")
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.build_thumbnail_pack(self.tmp / "empty-topic", topic="   ")
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.build_thumbnail_pack(self.tmp / "bad-aspect", topic="Ok", aspect="4:3")
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.build_thumbnail_pack(
                self.tmp / "both-src",
                topic="Ok",
                video_path=self.tmp / "a.mp4",
                image_path=self.tmp / "a.jpg",
            )

    def test_cli_thumb_pack_with_optional_jpg(self) -> None:
        out_dir = self.tmp / "cli-pack"
        has_pw = (ROOT / ".templatevid" / "node_modules" / "playwright-core" / "package.json").is_file()
        cmd = [
            sys.executable, "-B", "-X", "utf8", str(RUN_PY),
            "thumb-pack",
            "--topic", "Tại sao mã thuần tạo video đẹp hơn",
            "--template", "vox-halftone",
            "--badge", "1080P",
            "--out", str(out_dir),
        ]
        if has_pw:
            cmd.append("--jpg")
        res = sp.run(cmd, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        self.assertIn("THUMB_PACK=OK", res.stdout)
        for lbl in ("A", "B", "C"):
            self.assertTrue((out_dir / f"{lbl}.svg").is_file())
            if has_pw:
                jpg = out_dir / f"{lbl}.jpg"
                self.assertTrue(jpg.is_file())
                raw = sp.check_output(
                    ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "json", str(jpg)]
                )
                s0 = json.loads(raw)["streams"][0]
                self.assertEqual((int(s0["width"]), int(s0["height"])), (1280, 720))


if __name__ == "__main__":
    unittest.main()
