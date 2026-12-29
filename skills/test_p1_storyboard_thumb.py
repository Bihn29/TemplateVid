#!/usr/bin/env python3
"""Unit and FFmpeg integration tests for P1.7 (storyboard + character lock + 2-step approval) and P1.8 (auto thumbnail)."""
from __future__ import annotations

import json
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "skills" / "templatevid" / "scripts"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p1-sb-thumb"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import storyboard as tv_sb  # noqa: E402
import thumbnail as tv_thumb  # noqa: E402


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestP1StoryboardAndApproval(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _base_job(self) -> dict:
        return {
            "template": "san-khau-giay",
            "aspect": "9:16",
            "seconds": 10.0,
            "scenes": [
                {"start": 0.0, "title": "Mở", "caption": "Chiếc đèn giấy bật sáng."},
                {"start": 5.0, "title": "Giữa", "caption": "Bé Mây bước qua cầu tre."},
            ],
            "storyboard": {
                "title": "Đèn giấy mùa thu",
                "hook": "Vì sao chiếc đèn giấy này tự xoay khi không có gió?",
                "characters": [
                    {
                        "id": "be-may",
                        "name": "Bé Mây",
                        "role": "Nhân vật chính",
                        "silhouette": "Đầu tròn lớn tỷ lệ 1:2, áo choàng hình chuông",
                        "palette": ["#f8fafc", "#e3b757", "#8d181f"],
                        "outfit": "Áo choàng giấy đỏ viền vàng",
                        "props": ["đèn giấy"],
                        "forbiddenDrift": ["đổi màu áo", "đổi tỷ lệ đầu"],
                    }
                ],
                "scenes": [
                    {
                        "characterIds": ["be-may"],
                        "action": "Bé Mây giơ đèn lên giữa sân khấu",
                        "camera": "push-in",
                        "visualDelta": "Ánh sáng ấm lan ra 3 lớp rèm",
                    },
                    {
                        "characterIds": ["be-may"],
                        "action": "Bé Mây bước sang phải qua cầu tre",
                        "camera": "pan-right",
                        "visualDelta": "Đổi bối cảnh cầu tre và bóng nước",
                    },
                ],
            },
        }

    def test_valid_storyboard_exports_md_and_json(self) -> None:
        sb = tv_sb.validate_storyboard(self._base_job(), project_dir=self.tmp)
        assert sb is not None
        out = self.tmp / "out"
        files = tv_sb.export_storyboard(sb, out, tv_sb.load_approval(out))
        self.assertTrue(files["md"].is_file())
        self.assertTrue(files["json"].is_file())
        md = files["md"].read_text(encoding="utf-8")
        self.assertIn("Khóa nhân vật xuyên cảnh", md)
        self.assertIn("be-may", md)
        self.assertIn("#8d181f", md)

    def test_negative_character_lock_violations_and_intentional_override(self) -> None:
        # Undeclared character in scene
        j1 = self._base_job()
        j1["storyboard"]["scenes"][0]["characterIds"].append("nhan-vat-la")
        with self.assertRaises(tv_sb.StoryboardError):
            tv_sb.validate_storyboard(j1)

        # Duplicate character id
        j2 = self._base_job()
        j2["storyboard"]["characters"].append(dict(j2["storyboard"]["characters"][0]))
        with self.assertRaises(tv_sb.StoryboardError):
            tv_sb.validate_storyboard(j2)

        # Invalid hex color
        j3 = self._base_job()
        j3["storyboard"]["characters"][0]["palette"] = ["red", "#000000"]
        with self.assertRaises(tv_sb.StoryboardError):
            tv_sb.validate_storyboard(j3)

        # Unexplained palette drift rejected
        j4 = self._base_job()
        j4["storyboard"]["scenes"][1]["characterOverrides"] = {
            "be-may": {"palette": ["#112233", "#445566", "#778899"]}
        }
        with self.assertRaises(tv_sb.StoryboardError) as ctx:
            tv_sb.validate_storyboard(j4)
        self.assertIn("trôi nhân vật", str(ctx.exception))

        # Intentional change WITH reason passes
        j5 = self._base_job()
        j5["storyboard"]["scenes"][1]["characterOverrides"] = {
            "be-may": {
                "palette": ["#112233", "#445566", "#778899"],
                "intentionalChange": True,
                "changeReason": "Chuyển sang cảnh đêm dưới trăng",
            }
        }
        self.assertIsNotNone(tv_sb.validate_storyboard(j5))

    def test_two_step_approval_order_enforced(self) -> None:
        out = self.tmp / "approval"
        # Cannot approve script without a real storyboard
        with self.assertRaises(tv_sb.ApprovalGateError):
            tv_sb.approve_stage(out, "script")

        sb = tv_sb.validate_storyboard(self._base_job(), project_dir=self.tmp)
        assert sb is not None
        tv_sb.export_storyboard(sb, out, tv_sb.load_approval(out))
        tv_sb.record_review_context(
            out,
            script_fingerprint="fp-script-1",
            source_fingerprint="fp-src-1",
            aspects=["9:16"],
            scene_count=2,
            require_review=True,
        )

        # Cannot approve frames before script
        with self.assertRaises(tv_sb.ApprovalGateError):
            tv_sb.approve_stage(out, "frames")

        s1 = tv_sb.approve_stage(out, "script", note="Đã duyệt kịch bản")
        self.assertEqual(s1["stage"], "script_approved")
        self.assertTrue(s1["scriptApproved"])
        self.assertFalse(s1["framesApproved"])

        # Cannot approve frames right after script approval before review generates scene-N.jpg
        with self.assertRaises(tv_sb.ApprovalGateError):
            tv_sb.approve_stage(out, "frames")

        # Write real scene previews and record review
        (out / "scene-1.jpg").write_bytes(b"\xff\xd8\xff\xe0fake1")
        (out / "scene-2.jpg").write_bytes(b"\xff\xd8\xff\xe0fake2")
        tv_sb.record_reviewed_frames(
            out,
            aspect_outputs=[("9:16", out)],
            scene_count=2,
            source_fingerprint="fp-src-1",
            script_fingerprint="fp-script-1",
        )

        # Tampering with a preview image must block frame approval
        (out / "scene-2.jpg").write_bytes(b"\xff\xd8\xff\xe0modified")
        with self.assertRaises(tv_sb.ApprovalGateError):
            tv_sb.approve_stage(out, "frames")

        # Re-record valid frames -> approve frames succeeds
        tv_sb.record_reviewed_frames(
            out,
            aspect_outputs=[("9:16", out)],
            scene_count=2,
            source_fingerprint="fp-src-1",
            script_fingerprint="fp-script-1",
        )
        s2 = tv_sb.approve_stage(out, "frames", note="Khung đẹp")
        self.assertEqual(s2["stage"], "frames_approved")
        self.assertTrue(s2["framesApproved"])

        # Changing storyboard.json invalidates approval
        sb_json = out / "storyboard.json"
        sb_data = json.loads(sb_json.read_text(encoding="utf-8"))
        sb_data["title"] = "Đã sửa tiêu đề"
        sb_json.write_text(json.dumps(sb_data, ensure_ascii=False), encoding="utf-8")
        ok, reason, _ = tv_sb.validate_approval_for_run(
            out,
            action="render",
            script_fingerprint="fp-script-1",
            source_fingerprint="fp-src-1",
            target_aspects=["9:16"],
            scene_count=2,
        )
        self.assertFalse(ok)
        self.assertIn("Storyboard", reason)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
class TestP1Thumbnail(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _make_tiered_mp4(self, dest: Path) -> None:
        """0..1s black, 1..2s flat gray, 2..3.5s rich colorful testsrc2."""
        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "color=c=black:size=320x180:rate=24:duration=1.0",
                "-f", "lavfi", "-i", "color=c=#808080:size=320x180:rate=24:duration=1.0",
                "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=1.5",
                "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]",
                "-map", "[v]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                str(dest),
            ],
            check=True,
        )

    def test_auto_thumbnail_skips_black_and_flat_segments(self) -> None:
        vid = self.tmp / "tiered.mp4"
        self._make_tiered_mp4(vid)
        thumb = self.tmp / "thumbnail.jpg"
        rep = tv_thumb.extract_thumbnail(vid, thumb)
        self.assertTrue(thumb.is_file())
        self.assertEqual(rep["selection_mode"], "auto")
        self.assertEqual(rep["width"], 320)
        self.assertEqual(rep["height"], 180)
        self.assertGreaterEqual(rep["timestamp"], 2.0, f"Expected detailed segment >= 2.0s, got {rep['timestamp']}")
        self.assertTrue((self.tmp / "thumbnail.json").is_file())

        # No overwrite by default
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.extract_thumbnail(vid, thumb, overwrite=False)

        # Explicit timestamp and scene overrides
        thumb_at = self.tmp / "thumb-at.jpg"
        rep_at = tv_thumb.extract_thumbnail(vid, thumb_at, at=1.2)
        self.assertEqual(rep_at["selection_mode"], "explicit_time")
        self.assertAlmostEqual(rep_at["timestamp"], 1.2, places=2)

        thumb_sc = self.tmp / "thumb-sc.png"
        rep_sc = tv_thumb.extract_thumbnail(
            vid, thumb_sc, scenes=[{"start": 0.0}, {"start": 2.0}], scene=2
        )
        self.assertEqual(rep_sc["selection_mode"], "explicit_scene")
        self.assertGreaterEqual(rep_sc["timestamp"], 2.0)

    def test_negative_thumbnail_errors(self) -> None:
        vid = self.tmp / "tiered.mp4"
        self._make_tiered_mp4(vid)
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.extract_thumbnail(vid, self.tmp / "bad.jpg", at=99.0)
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.extract_thumbnail(self.tmp / "missing.mp4", self.tmp / "bad2.jpg")
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.extract_thumbnail(vid, self.tmp / "bad.bmp")

        # Path confinement & protected output names
        out_dir = self.tmp / "out"
        out_dir.mkdir()
        for bad_name in ("../escape.jpg", "sub/thumb.jpg", str(self.tmp / "abs.jpg"), "scene-1.jpg", "video.mp4", "thumbnail.json", ".hidden.jpg"):
            with self.assertRaises(tv_thumb.ThumbnailError, msg=f"Should reject {bad_name!r}"):
                tv_thumb.resolve_safe_thumbnail_path(out_dir, bad_name)
        outside = self.tmp / "outside.jpg"
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.extract_thumbnail(vid, outside, allowed_dir=out_dir)
        self.assertFalse(outside.exists())
        protected_scene = out_dir / "scene-1.jpg"
        protected_scene.write_bytes(b"KEEP_SCENE")
        with self.assertRaises(tv_thumb.ThumbnailError):
            tv_thumb.extract_thumbnail(vid, protected_scene, allowed_dir=out_dir, overwrite=True)
        self.assertEqual(protected_scene.read_bytes(), b"KEEP_SCENE")


if __name__ == "__main__":
    unittest.main()
