#!/usr/bin/env python3
"""Real offline end-to-end render tests covering all P1 capabilities on technical fixtures."""
from __future__ import annotations

import array
import hashlib
import json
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
RUN_PY = SCRIPTS_DIR / "run.py"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p1-e2e"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audio as tv_audio  # noqa: E402
import qa as tv_qa  # noqa: E402
import subtitles as tv_sub  # noqa: E402


def _has_render_env() -> bool:
    if not all(shutil.which(n) for n in ("node", "npm", "ffmpeg", "ffprobe")):
        return False
    return (ROOT / ".templatevid" / "node_modules" / "playwright-core" / "package.json").is_file()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_speech_wav(dest: Path, duration_s: float = 1.6, freq: float = 340.0, amp: float = 0.08) -> None:
    sr = tv_audio.SAMPLE_RATE
    n = int(sr * duration_s)
    samples = array.array(
        "h",
        (
            max(
                -32767,
                min(
                    32767,
                    int(
                        round(
                            32767.0
                            * amp
                            * (0.3 + 0.7 * abs(math.sin(2.0 * math.pi * 2.2 * i / sr)))
                            * math.sin(2.0 * math.pi * freq * i / sr)
                        )
                    ),
                ),
            )
            for i in range(n)
        ),
    )
    if sys.byteorder != "little":
        samples.byteswap()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dest), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(samples.tobytes())


def _sample_frame_rgb(mp4_path: Path, timestamp_s: float, crop: str | None = None) -> tuple[int, int, bytes]:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{timestamp_s:.3f}", "-i", str(mp4_path), "-frames:v", "1"]
    if crop:
        cmd += ["-vf", f"crop={crop}"]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = sp.check_output(cmd)
    probe = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "json", str(mp4_path)]
        )
    )
    w = int(probe["streams"][0]["width"])
    h = int(probe["streams"][0]["height"])
    return w, h, raw


def _region_diff_score(rgb_a: bytes, rgb_b: bytes) -> float:
    n = min(len(rgb_a), len(rgb_b))
    if n == 0:
        return 0.0
    return sum(abs(rgb_a[i] - rgb_b[i]) for i in range(n)) / n


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


@unittest.skipUnless(_has_render_env(), "Local .templatevid Playwright + FFmpeg environment required")
class TestP1EndToEndRender(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_cli(self, *args: str) -> sp.CompletedProcess[str]:
        return sp.run(
            [sys.executable, "-B", "-X", "utf8", str(RUN_PY), *args],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=180,
        )

    def _reflow_html(self) -> str:
        return """<!doctype html><html lang="vi"><meta charset="utf-8">
<style>html,body{margin:0;overflow:hidden;background:#0f172a}</style>
<canvas id="film"></canvas>
<script type="module">
import { fitContain } from '/core/runtime/reflow.js';
const p = window.TV.project;
const layout = window.TV.layout;
const chars = window.TV.characters.map;
const cv = document.getElementById('film');
cv.width = p.width;
cv.height = p.height;
const ctx = cv.getContext('2d');
const hero = chars['den-giay'] || { palette: ['#e3b757', '#8d181f'] };

window.render = t => {
  ctx.fillStyle = '#1b263b';
  ctx.fillRect(0, 0, cv.width, cv.height);

  // Reflow-aware panels: stacked in 9:16, split left/right in 16:9
  const hb = layout.heroBox;
  const db = layout.detailBox;
  ctx.fillStyle = '#24344d';
  ctx.beginPath(); ctx.roundRect(hb.x, hb.y, hb.w, hb.h, 14); ctx.fill();
  ctx.fillStyle = '#33415c';
  ctx.beginPath(); ctx.roundRect(db.x, db.y, db.w, db.h, 14); ctx.fill();

  // Locked character fitted uniformly (zero stretching)
  const fit = fitContain(120, 120, hb);
  const bob = Math.sin(t * 4.0) * (fit.h * 0.12);
  ctx.fillStyle = hero.palette[0];
  ctx.beginPath();
  ctx.arc(fit.x + fit.w * 0.5 + Math.cos(t * 3.0) * 14, fit.y + fit.h * 0.5 + bob, fit.w * 0.34, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = hero.palette[1];
  ctx.fillRect(db.x + 12 + (t * 24) % Math.max(20, db.w - 60), db.y + db.h * 0.35, 36, 24);

  // Orientation marker inside safe area
  ctx.font = '700 ' + Math.round(24 * layout.unit) + 'px "Segoe UI", Arial, sans-serif';
  ctx.fillStyle = '#f8fafc';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(layout.arrangement.toUpperCase(), db.x + db.w * 0.5, db.y + db.h * 0.72);
};
</script></html>"""

    def test_p1_full_dual_aspect_both_subtitles_loudnorm_storyboard_thumbnail(self) -> None:
        proj_dir = self.tmp / "dual"
        proj_dir.mkdir()
        (proj_dir / "film.html").write_text(self._reflow_html(), encoding="utf-8")
        v1 = proj_dir / "s1.wav"
        v2 = proj_dir / "s2.m4a"
        _write_speech_wav(v1, duration_s=1.4, freq=320.0, amp=0.06)
        tv_audio.encode_m4a(
            array.array("f", (0.09 * math.sin(2.0 * math.pi * 430.0 * i / tv_audio.SAMPLE_RATE) for i in range(int(tv_audio.SAMPLE_RATE * 1.1)))),
            v2,
        )
        h1, h2 = _sha256(v1), _sha256(v2)

        job = {
            "template": "san-khau-giay",
            "html": "film.html",
            "fps": 24,
            "width": 360,
            "height": 640,
            "aspect": "9:16",
            "seconds": 4.2,
            "autoSfx": True,
            "storyboard": {
                "title": "Kiểm thử toàn luồng P1",
                "hook": "Vì sao khung dọc và ngang tự đổi bố cục?",
                "characters": [
                    {
                        "id": "den-giay",
                        "name": "Đèn Giấy",
                        "silhouette": "Hình tròn tỷ lệ 1:1",
                        "palette": ["#e3b757", "#8d181f"],
                        "forbiddenDrift": ["đổi màu"],
                    }
                ],
                "scenes": [
                    {
                        "characterIds": ["den-giay"],
                        "action": "Đèn giấy chuyển động trong khung chính",
                        "visualDelta": "Bật khung chính và phụ",
                    },
                    {
                        "characterIds": ["den-giay"],
                        "action": "Đổi nhịp sang cảnh hai",
                        "visualDelta": "Chuyển tông chuyển động ngang",
                    },
                ],
            },
            "scenes": [
                {
                    "start": 0.0,
                    "title": "Khung Dọc",
                    "caption": "Đèn giấy sáng rõ.",
                    "voice": {"path": "s1.wav", "source": "user"},
                    "words": [
                        {"word": "Đèn", "start": 0.0, "end": 0.35},
                        {"word": "giấy", "start": 0.35, "end": 0.70},
                        {"word": "sáng", "start": 0.70, "end": 1.05},
                        {"word": "rõ.", "start": 1.05, "end": 1.38},
                    ],
                },
                {
                    "start": 2.0,
                    "title": "Khung Ngang",
                    "caption": "Tự chuyển bố cục thật.",
                    "voice": {"path": "s2.m4a", "source": "ai"},
                },
            ],
        }
        proj_json = proj_dir / "project.json"
        proj_json.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")

        out_dir = proj_dir / "out"
        r = self._run_cli("render", str(proj_json), "--out", str(out_dir), "--aspect", "both")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

        # Source voice files untouched
        self.assertEqual(_sha256(v1), h1)
        self.assertEqual(_sha256(v2), h2)
        # Storyboard exported
        self.assertTrue((out_dir / "storyboard.md").is_file())
        self.assertTrue((out_dir / "storyboard.json").is_file())

        for sub_name, exp_w, exp_h, max_c in (("9x16", 360, 640, 36), ("16x9", 640, 360, 52)):
            adir = out_dir / sub_name
            mp4 = adir / "video.mp4"
            self.assertTrue(mp4.is_file())
            rep_qa = tv_qa.verify_mp4(
                mp4, expected_seconds=4.2, expected_width=exp_w, expected_height=exp_h, expect_audio=True, expect_speech=True
            )
            self.assertEqual(rep_qa["width"], exp_w)
            self.assertEqual(rep_qa["height"], exp_h)

            # Subtitles valid UTF-8 and timingMode=mixed
            tv_sub.validate_subtitle_files(
                adir / "subtitles.srt", adir / "subtitles.vtt", video_seconds=4.2, max_lines=2, max_chars_per_line=max_c
            )
            sub_json = json.loads((adir / "subtitles.json").read_text(encoding="utf-8"))
            self.assertEqual(sub_json["timingMode"], "mixed")

            # Thumbnail verified
            thumb_rep = json.loads((adir / "thumbnail.json").read_text(encoding="utf-8"))
            self.assertTrue((adir / "thumbnail.jpg").is_file())
            self.assertEqual(thumb_rep["width"], exp_w)
            self.assertEqual(thumb_rep["height"], exp_h)

            # Render report has loudnorm verified
            rr = json.loads((adir / "render-report.json").read_text(encoding="utf-8"))
            self.assertTrue(rr["loudnorm"]["verified"])

        # Verify pixel change in caption band between word 1 (~0.35s) and word 3 (~1.05s) on 9x16
        _, _, c1 = _sample_frame_rgb(out_dir / "9x16" / "video.mp4", 0.35, crop="320:80:20:515")
        _, _, c2 = _sample_frame_rgb(out_dir / "9x16" / "video.mp4", 1.05, crop="320:80:20:515")
        self.assertGreater(_region_diff_score(c1, c2), 1.5, "Word highlight pill must visually change between words")

        # Verify portrait & landscape outputs are genuinely reflowed (different dimensions & distinct scene previews)
        self.assertTrue((out_dir / "9x16" / "scene-1.jpg").is_file())
        self.assertTrue((out_dir / "16x9" / "scene-1.jpg").is_file())
        self.assertNotEqual(
            (out_dir / "9x16" / "scene-1.jpg").read_bytes(),
            (out_dir / "16x9" / "scene-1.jpg").read_bytes(),
        )

        # Re-render into same --out refused (no overwrite)
        r_dup = self._run_cli("render", str(proj_json), "--out", str(out_dir), "--aspect", "both")
        self.assertNotEqual(r_dup.returncode, 0)
        self.assertIn("video.mp4", r_dup.stderr + r_dup.stdout)

    def test_p1_negative_distorted_canvas_rejected(self) -> None:
        proj_dir = self.tmp / "distort"
        proj_dir.mkdir()
        # Hardcoded portrait canvas rendered as 16:9 MUST be rejected
        html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<canvas id="film" width="360" height="640"></canvas>
<script>
const ctx = document.getElementById('film').getContext('2d');
window.render = t => { ctx.fillStyle = '#223344'; ctx.fillRect(0, 0, 360, 640); };
</script></html>"""
        (proj_dir / "film.html").write_text(html, encoding="utf-8")
        proj_json = proj_dir / "project.json"
        proj_json.write_text(
            json.dumps({"template": "san-khau-giay", "html": "film.html", "aspect": "16:9", "width": 640, "height": 360, "seconds": 1.5, "fps": 24, "scenes": [{"start": 0}]}),
            encoding="utf-8",
        )
        res = self._run_cli("review", str(proj_json), "--out", str(proj_dir / "out"))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("kéo méo", res.stderr + res.stdout)

    def test_p1_two_step_review_gate_end_to_end(self) -> None:
        proj_dir = self.tmp / "review-gate"
        proj_dir.mkdir()
        html_path = proj_dir / "film.html"
        html_path.write_text(self._reflow_html(), encoding="utf-8")
        base_job = {
            "template": "san-khau-giay",
            "html": "film.html",
            "aspect": "9:16",
            "width": 360,
            "height": 640,
            "seconds": 2.0,
            "fps": 24,
            "scenes": [{"start": 0.0, "title": "Duyệt", "caption": "Kiểm tra quy trình hai bước."}],
        }
        proj_json = proj_dir / "project.json"
        proj_json.write_text(json.dumps(base_job, ensure_ascii=False), encoding="utf-8")
        out = proj_dir / "out"

        # Cannot approve script before a real storyboard exists
        r_no_sb = self._run_cli("approve", str(out), "--stage", "script")
        self.assertNotEqual(r_no_sb.returncode, 0)

        # Step 1: review --review stops before rendering scene preview images
        r1 = self._run_cli("review", str(proj_json), "--out", str(out), "--review")
        self.assertEqual(r1.returncode, 0, r1.stderr + r1.stdout)
        self.assertTrue((out / "storyboard.md").is_file())
        self.assertFalse((out / "scene-1.jpg").exists())

        # Render blocked even if caller DROPS --review flag once reviewRequired is recorded
        r_blk_drop = self._run_cli("render", str(proj_json), "--out", str(out))
        self.assertNotEqual(r_blk_drop.returncode, 0)

        # Approve script -> cannot approve frames yet until review generates scene-1.jpg
        self.assertEqual(self._run_cli("approve", str(out), "--stage", "script").returncode, 0)
        r_no_frames = self._run_cli("approve", str(out), "--stage", "frames")
        self.assertNotEqual(r_no_frames.returncode, 0)

        # Run review --review -> exports scene-1.jpg and pauses at step 2
        r2 = self._run_cli("review", str(proj_json), "--out", str(out), "--review")
        self.assertEqual(r2.returncode, 0, r2.stderr + r2.stdout)
        self.assertTrue((out / "scene-1.jpg").is_file())

        # Render still blocked before frame approval
        r_blk2 = self._run_cli("render", str(proj_json), "--out", str(out), "--review")
        self.assertNotEqual(r_blk2.returncode, 0)

        # Approve frames -> then mutate film.html -> render (even without --review) MUST be rejected!
        self.assertEqual(self._run_cli("approve", str(out), "--stage", "frames").returncode, 0)
        html_path.write_text(self._reflow_html() + "\n<!-- modified -->\n", encoding="utf-8")
        r_stale_src = self._run_cli("render", str(proj_json), "--out", str(out))
        self.assertNotEqual(r_stale_src.returncode, 0)

        # Re-review and re-approve frames -> then mutate project.json caption -> render MUST be rejected!
        r2b = self._run_cli("review", str(proj_json), "--out", str(out), "--review")
        self.assertEqual(r2b.returncode, 0, r2b.stderr + r2b.stdout)
        self.assertEqual(self._run_cli("approve", str(out), "--stage", "frames").returncode, 0)
        changed_job = dict(base_job, scenes=[{"start": 0.0, "title": "Duyệt", "caption": "Đã đổi nội dung kịch bản."}])
        proj_json.write_text(json.dumps(changed_job, ensure_ascii=False), encoding="utf-8")
        r_stale_script = self._run_cli("render", str(proj_json), "--out", str(out))
        self.assertNotEqual(r_stale_script.returncode, 0)

        # Full fresh cycle for the updated script succeeds
        self.assertEqual(self._run_cli("review", str(proj_json), "--out", str(out), "--review").returncode, 0)
        self.assertEqual(self._run_cli("approve", str(out), "--stage", "script").returncode, 0)
        self.assertEqual(self._run_cli("review", str(proj_json), "--out", str(out), "--review").returncode, 0)
        self.assertEqual(self._run_cli("approve", str(out), "--stage", "frames").returncode, 0)
        r3 = self._run_cli("render", str(proj_json), "--out", str(out), "--review")
        self.assertEqual(r3.returncode, 0, r3.stderr + r3.stdout)
        self.assertTrue((out / "video.mp4").is_file())
        self.assertTrue((out / "thumbnail.jpg").is_file())
        self.assertTrue((out / "subtitles.srt").is_file())
        self.assertTrue((out / "subtitles.vtt").is_file())

    def test_p1_negative_thumbnail_path_confinement_and_no_overwrite(self) -> None:
        proj_dir = self.tmp / "thumb-lock"
        proj_dir.mkdir()
        (proj_dir / "film.html").write_text(self._reflow_html(), encoding="utf-8")
        out = proj_dir / "out"
        out.mkdir()
        scene_file = out / "scene-1.jpg"
        scene_file.write_bytes(b"KEEP_ORIGINAL_SCENE")
        scene_hash = _sha256(scene_file)

        for bad_thumb in ("../escape.jpg", "scene-1.jpg", "video.mp4", "sub/a.jpg"):
            pj = proj_dir / "project.json"
            pj.write_text(
                json.dumps(
                    {
                        "template": "san-khau-giay",
                        "html": "film.html",
                        "aspect": "9:16",
                        "width": 360,
                        "height": 640,
                        "seconds": 1.6,
                        "fps": 24,
                        "thumbnail": {"file": bad_thumb},
                        "scenes": [{"start": 0}],
                    }
                ),
                encoding="utf-8",
            )
            res = self._run_cli("render", str(pj), "--out", str(out))
            self.assertNotEqual(res.returncode, 0, f"Should reject thumbnail.file={bad_thumb!r}")
            self.assertEqual(_sha256(scene_file), scene_hash)
            self.assertFalse((proj_dir / "escape.jpg").exists())
            self.assertFalse((out / "video.mp4").exists())

    def test_p1_legacy_project_backward_compatibility(self) -> None:
        proj_dir = self.tmp / "legacy"
        proj_dir.mkdir()
        html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
window.render = t => {
  ctx.fillStyle = '#1e293b'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.fillStyle = '#38bdf8'; ctx.fillRect(40 + t * 90, 260, 80, 60);
};
</script></html>"""
        (proj_dir / "film.html").write_text(html, encoding="utf-8")
        proj_json = proj_dir / "project.json"
        proj_json.write_text(
            json.dumps(
                {
                    "template": "san-khau-giay",
                    "html": "film.html",
                    "aspect": "9:16",
                    "width": 360,
                    "height": 640,
                    "seconds": 1.6,
                    "fps": 24,
                    "scenes": [{"start": 0, "title": "Cũ", "caption": "Dự án cũ chạy bình thường."}],
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        out = proj_dir / "out"
        r = self._run_cli("render", str(proj_json), "--out", str(out))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue((out / "video.mp4").is_file())
        self.assertTrue((out / "subtitles.srt").is_file())
        self.assertTrue((out / "thumbnail.jpg").is_file())


if __name__ == "__main__":
    unittest.main()
