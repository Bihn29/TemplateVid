#!/usr/bin/env python3
"""Integration tests for P0.2 (style merge), P0.3 (Canvas/DOM motion audit), and P0.5 (real offline MP4 render)."""
from __future__ import annotations

import array
import json
import math
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "skills" / "templatevid" / "scripts"
RUN_PY = SCRIPTS_DIR / "run.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audio as tv_audio  # noqa: E402
import qa as tv_qa  # noqa: E402
import run as tv_run  # noqa: E402


def _has_render_env() -> bool:
    if not all(shutil.which(n) for n in ("node", "npm", "ffmpeg", "ffprobe")):
        return False
    return (ROOT / ".templatevid" / "node_modules" / "playwright-core" / "package.json").is_file()


def _make_voice_wav(dest: Path, duration_s: float = 1.4, freq: float = 360.0) -> None:
    sr = tv_audio.SAMPLE_RATE
    n = int(sr * duration_s)
    samples = array.array("f", (0.45 * math.sin(2.0 * math.pi * freq * i / sr) for i in range(n)))
    tv_audio.encode_m4a(samples, dest)


class TestP02StyleLoadingAndMerge(unittest.TestCase):
    def test_load_style_valid_and_negative_cases(self) -> None:
        skg = tv_run.load_style("san-khau-giay")
        self.assertEqual(skg["id"], "san-khau-giay")
        self.assertEqual(skg["duration"], 30)
        self.assertEqual(skg["referenceDuration"], 69.37)

        for bad_id in ("../templates", "san-khau-giay/../x", "KHONG-TON-TAI", "khong-ton-tai-xyz", "", None, 123):
            with self.assertRaises(SystemExit, msg=f"Should reject {bad_id!r}"):
                tv_run.load_style(bad_id)

    def test_merge_precedence_user_over_style_over_defaults(self) -> None:
        style = tv_run.load_style("san-khau-giay")

        # Without user overrides: uses style JSON (NOT referenceDuration=69.37)
        merged_default = tv_run.merge_job_with_style({"template": "san-khau-giay", "html": "a.html"}, style)
        self.assertEqual(merged_default["aspect"], "9:16")
        self.assertEqual(merged_default["fps"], 30)
        self.assertEqual(merged_default["seconds"], 30)
        self.assertNotEqual(merged_default["seconds"], style["referenceDuration"])
        self.assertEqual(merged_default["palette"]["background"], style["palette"]["background"])
        self.assertEqual(merged_default["typography"]["titleWeight"], style["typography"]["titleWeight"])
        self.assertEqual(merged_default["pacing"]["sceneCount"], style["pacing"]["sceneCount"])
        self.assertEqual(merged_default["audioConfig"]["sfx"], style["audio"]["sfx"])
        self.assertTrue(merged_default["syncVoice"])
        self.assertGreaterEqual(len(merged_default["scenes"]), 2)
        self.assertEqual(merged_default["scenes"][0]["start"], 0.0)

        # With user overrides: user wins
        merged_user = tv_run.merge_job_with_style(
            {
                "template": "san-khau-giay",
                "html": "a.html",
                "aspect": "16:9",
                "fps": 24,
                "seconds": 12,
                "palette": {"accent": "#ff5500"},
                "typography": {"maxLines": 3},
                "audioConfig": {"defaultMusic": True},
                "syncVoice": False,
                "scenes": [{"start": 0, "title": "A"}],
            },
            style,
        )
        self.assertEqual(merged_user["aspect"], "16:9")
        self.assertEqual(merged_user["fps"], 24)
        self.assertEqual(merged_user["seconds"], 12)
        self.assertEqual(merged_user["palette"]["accent"], "#ff5500")
        self.assertEqual(merged_user["palette"]["background"], style["palette"]["background"])
        self.assertEqual(merged_user["typography"]["maxLines"], 3)
        self.assertTrue(merged_user["audioConfig"]["defaultMusic"])
        self.assertFalse(merged_user["syncVoice"])
        self.assertEqual(merged_user["scenes"], [{"start": 0, "title": "A"}])

    def test_merge_scales_default_beats_when_user_overrides_seconds_only(self) -> None:
        style = tv_run.load_style("san-khau-giay")
        orig_beats = style["pacing"]["beats"]
        self.assertEqual(style["duration"], 30)
        self.assertEqual(len(orig_beats), 6)

        # Shrink 30s -> 12s (scale 0.4)
        shrunk = tv_run.merge_job_with_style({"template": "san-khau-giay", "html": "a.html", "seconds": 12}, style)
        expected_shrunk = [0.0, 3.29, 5.36, 7.44, 8.74, 11.76]
        self.assertEqual(shrunk["pacing"]["beats"], expected_shrunk)
        self.assertEqual(shrunk["pacing"]["sceneCount"], 6)
        self.assertEqual([s["start"] for s in shrunk["scenes"]], expected_shrunk)
        self.assertTrue(shrunk["_user_locked_seconds"])

        # Stretch 30s -> 60s (scale 2.0)
        stretched = tv_run.merge_job_with_style({"template": "san-khau-giay", "html": "a.html", "seconds": 60}, style)
        expected_stretched = [0.0, 16.44, 26.82, 37.2, 43.68, 58.82]
        self.assertEqual(stretched["pacing"]["beats"], expected_stretched)
        self.assertEqual(stretched["pacing"]["sceneCount"], 6)
        self.assertEqual([s["start"] for s in stretched["scenes"]], expected_stretched)
        self.assertTrue(stretched["_user_locked_seconds"])

        # Explicit user pacing.beats must NOT be scaled
        explicit_beats = tv_run.merge_job_with_style(
            {"template": "san-khau-giay", "html": "a.html", "seconds": 12, "pacing": {"beats": [0.0, 5.0, 10.0, 20.0]}},
            style,
        )
        self.assertEqual(explicit_beats["pacing"]["beats"], [0.0, 5.0, 10.0, 20.0])
        self.assertEqual([s["start"] for s in explicit_beats["scenes"]], [0.0, 5.0, 10.0])

        # Explicit user scenes must NOT trigger default beats scaling
        explicit_scenes = tv_run.merge_job_with_style(
            {"template": "san-khau-giay", "html": "a.html", "seconds": 12, "scenes": [{"start": 0.0}, {"start": 6.0}]},
            style,
        )
        self.assertEqual(explicit_scenes["pacing"]["beats"], orig_beats)
        self.assertEqual(explicit_scenes["scenes"], [{"start": 0.0}, {"start": 6.0}])

    def test_unlocked_default_seconds_auto_extends_with_voice_gap(self) -> None:
        style = tv_run.load_style("san-khau-giay")
        job = tv_run.merge_job_with_style(
            {
                "template": "san-khau-giay",
                "html": "a.html",
                "voiceGap": 16.0,
                "scenes": [
                    {"start": 0.0, "voice": "v1.m4a"},
                    {"start": 1.0, "voice": "v2.m4a"},
                ],
            },
            style,
        )
        self.assertFalse(job["_user_locked_seconds"])
        self.assertEqual(job["seconds"], 30)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / "out"
            out.mkdir()
            _make_voice_wav(p / "v1.m4a", duration_s=0.5)
            _make_voice_wav(p / "v2.m4a", duration_s=0.5)
            mixed = tv_audio.prepare_audio(job, p, out, lock_seconds=bool(job["_user_locked_seconds"]))
            self.assertTrue(mixed)
            self.assertGreater(job["seconds"], 30)
            self.assertTrue((out / "audio-mix.m4a").is_file())


@unittest.skipUnless(_has_render_env(), "Local .templatevid Playwright + FFmpeg environment required")
class TestP03AndP05RenderPipeline(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_cli(self, *args: str) -> sp.CompletedProcess[str]:
        return sp.run(
            [sys.executable, "-B", "-X", "utf8", str(RUN_PY), *args],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )

    def _write_project(self, name: str, html_body: str, job_overrides: dict | None = None) -> tuple[Path, Path]:
        proj_dir = self.tmp / name
        proj_dir.mkdir(parents=True, exist_ok=True)
        html_path = proj_dir / "film.html"
        html_path.write_text(html_body, encoding="utf-8")
        job = {
            "template": "san-khau-giay",
            "html": "film.html",
            "aspect": "9:16",
            "fps": 24,
            "seconds": 2.0,
            "width": 360,
            "height": 640,
            "scenes": [
                {"start": 0, "title": "Cảnh Một", "caption": "Kiểm tra kết xuất ngoại tuyến."},
            ],
        }
        if job_overrides:
            job.update(job_overrides)
        proj_json = proj_dir / "project.json"
        proj_json.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        return proj_json, proj_dir / "out"

    def test_p03_and_p05_real_offline_review_render_qa_and_no_overwrite(self) -> None:
        clean_html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const pal = window.TV.palette;
const typo = window.TV.typography;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
// Offscreen canvas text (e.g. texture) must NOT trigger layout false positives
const off = document.createElement('canvas'); off.width = 64; off.height = 32;
const og = off.getContext('2d'); og.fillText('OFFSCREEN OVERLAP', 0, 10); og.fillText('OFFSCREEN OVERLAP', 0, 10);
window.render = t => {
  ctx.fillStyle = pal.background || '#1d2b3a';
  ctx.fillRect(0, 0, cv.width, cv.height);
  // Continuous motion so FFmpeg freeze detection passes
  const x = 60 + Math.sin(t * 4) * 40;
  const y = 260 + Math.cos(t * 3) * 35;
  ctx.fillStyle = pal.accent || '#f5c242';
  ctx.beginPath(); ctx.arc(x + 120, y, 48, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(40 + t * 80, 380, 90, 28);
  // Outlined text (strokeText + fillText at same spot) must NOT false-positive
  ctx.font = (typo.titleWeight || 700) + ' 20px "Segoe UI", Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.strokeStyle = '#000'; ctx.lineWidth = 3;
  ctx.strokeText(pal.background ? 'TV OK' : 'NO PAL', cv.width / 2, 200);
  ctx.fillStyle = '#fff';
  ctx.fillText(pal.background ? 'TV OK' : 'NO PAL', cv.width / 2, 200);
};
</script></html>"""
        proj_json, out_dir = self._write_project(
            "clean-av",
            clean_html,
            {"autoSfx": True, "scenes": [{"start": 0, "title": "Cảnh Một", "caption": "Kiểm tra tiếng và hình.", "voice": "v1.m4a"}]},
        )
        _make_voice_wav(proj_json.parent / "v1.m4a", duration_s=1.0)

        r_rev = self._run_cli("review", str(proj_json), "--out", str(out_dir))
        self.assertEqual(r_rev.returncode, 0, r_rev.stderr + r_rev.stdout)
        self.assertTrue((out_dir / "scene-1.jpg").is_file())

        r_ren = self._run_cli("render", str(proj_json), "--out", str(out_dir))
        self.assertEqual(r_ren.returncode, 0, r_ren.stderr + r_ren.stdout)
        mp4 = out_dir / "video.mp4"
        self.assertTrue(mp4.is_file())
        self.assertIn("QA=OK", r_ren.stdout)

        # Verify actual MP4 independently with qa.verify_mp4
        job_after = json.loads(proj_json.read_text(encoding="utf-8"))
        rep = tv_qa.verify_mp4(
            mp4,
            expected_seconds=2.0,
            expected_width=360,
            expected_height=640,
            expect_audio=True,
            expect_speech=True,
            duration_tolerance=0.6,
        )
        self.assertIn("audio", rep["streams"])
        self.assertEqual(job_after["width"], 360)

        # Re-render to same --out must be refused (no overwrite)
        r_dup = self._run_cli("render", str(proj_json), "--out", str(out_dir))
        self.assertNotEqual(r_dup.returncode, 0)
        self.assertIn("video.mp4", r_dup.stderr + r_dup.stdout)

    def test_p03_detects_canvas_text_overlap_at_scene_end(self) -> None:
        html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
window.render = t => {
  ctx.fillStyle = '#203040'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.font = 'bold 28px "Segoe UI", Arial, sans-serif';
  ctx.fillStyle = '#ffffff';
  // Clean at start & mid, collides only near scene end (t > 1.5s)
  const y2 = t > 1.5 ? 204 : 360;
  ctx.fillText('Nhãn A', 80, 200);
  ctx.fillText('Nhãn B', 80, y2);
};
</script></html>"""
        proj_json, out_dir = self._write_project("canvas-overlap", html, {"scenes": [{"start": 0}]})
        res = self._run_cli("review", str(proj_json), "--out", str(out_dir))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Canvas", res.stderr + res.stdout)
        self.assertIn("overlap", res.stderr + res.stdout)

    def test_p03_detects_canvas_text_offscreen_at_scene_start(self) -> None:
        html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
window.render = t => {
  ctx.fillStyle = '#203040'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.font = 'bold 28px "Segoe UI", Arial, sans-serif';
  ctx.fillStyle = '#ffffff';
  // Offscreen right at scene start, safe later
  const x = t < 0.5 ? 320 : 80;
  ctx.fillText('Tràn biên', x, 240);
};
</script></html>"""
        proj_json, out_dir = self._write_project("canvas-offscreen", html, {"scenes": [{"start": 0}]})
        res = self._run_cli("review", str(proj_json), "--out", str(out_dir))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Canvas", res.stderr + res.stdout)
        self.assertIn("offscreen", res.stderr + res.stdout)

    def test_p03_detects_dom_text_overlap(self) -> None:
        html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<style>body{margin:0}.a,.b{position:fixed;left:40px;font:700 28px Arial}.a{top:100px}.b{top:108px}</style>
<div class="a">DOM A</div><div class="b">DOM B</div>
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
window.render = t => { ctx.fillStyle = '#223344'; ctx.fillRect(0, 0, cv.width, cv.height); };
</script></html>"""
        proj_json, out_dir = self._write_project("dom-overlap", html, {"scenes": [{"start": 0}]})
        res = self._run_cli("review", str(proj_json), "--out", str(out_dir))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("DOM", res.stderr + res.stdout)

    def test_utf8_html_and_js_without_meta_charset(self) -> None:
        html_ok = """<!doctype html><html lang="vi">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
const label = 'Xin chào';
window.ready = fetch('/core/runtime/stage.js').then(r => {
  const ct = (r.headers.get('content-type') || '').toLowerCase();
  if (!ct.includes('charset=utf-8')) throw Error('JS content-type missing utf-8: ' + ct);
});
window.render = t => {
  if (document.characterSet.toUpperCase() !== 'UTF-8') {
    throw Error('Bad document.characterSet: ' + document.characterSet);
  }
  if (label !== 'Xin ch\\u00e0o') {
    throw Error('Mojibake detected: ' + label);
  }
  ctx.fillStyle = '#203040'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.font = 'bold 28px "Segoe UI", Arial, sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText(label, 80, 200);
};
</script></html>"""
        proj_ok, out_ok = self._write_project("utf8-ok", html_ok, {"scenes": [{"start": 0}]})
        r_ok = self._run_cli("review", str(proj_ok), "--out", str(out_ok))
        self.assertEqual(r_ok.returncode, 0, r_ok.stderr + r_ok.stdout)
        self.assertTrue((out_ok / "scene-1.jpg").is_file())

        html_overlap = """<!doctype html><html lang="vi">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
window.render = t => {
  ctx.fillStyle = '#203040'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.font = 'bold 28px "Segoe UI", Arial, sans-serif';
  ctx.fillStyle = '#ffffff';
  ctx.fillText('Xin chào', 80, 200);
  ctx.fillText('Xin chào', 80, 204);
};
</script></html>"""
        proj_ov, out_ov = self._write_project("utf8-overlap", html_overlap, {"scenes": [{"start": 0}]})
        r_ov = self._run_cli("review", str(proj_ov), "--out", str(out_ov))
        self.assertNotEqual(r_ov.returncode, 0)
        combined = r_ov.stderr + r_ov.stdout
        self.assertIn("Xin chào", combined)
        self.assertNotIn("Xin chÃ", combined)

    def test_cli_locked_seconds_conflict_refuses_overwrite(self) -> None:
        html = """<!doctype html><html lang="vi"><meta charset="utf-8">
<canvas id="film"></canvas>
<script>
const p = window.TV.project;
const cv = document.getElementById('film');
cv.width = p.width; cv.height = p.height;
const ctx = cv.getContext('2d');
window.render = t => { ctx.fillStyle = '#223344'; ctx.fillRect(0, 0, cv.width, cv.height); };
</script></html>"""
        proj_json, out_dir = self._write_project(
            "locked-conflict",
            html,
            {"seconds": 1.5, "scenes": [{"start": 0, "title": "Cảnh Một", "voice": "v1.m4a"}]},
        )
        _make_voice_wav(proj_json.parent / "v1.m4a", duration_s=1.8)
        before_text = proj_json.read_text(encoding="utf-8")

        res = self._run_cli("review", str(proj_json), "--out", str(out_dir))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Xung đột thời lượng", res.stderr + res.stdout)
        self.assertFalse((out_dir / "audio-mix.m4a").exists())
        self.assertEqual(proj_json.read_text(encoding="utf-8"), before_text)


if __name__ == "__main__":
    unittest.main()
