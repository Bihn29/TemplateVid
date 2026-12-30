#!/usr/bin/env python3
"""Regression tests for A05 unified CI/Release verification suite (`skills/verify_suite.py`)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
WORK_TEST_ROOT = ROOT / "work" / "A05" / "tests"

if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

import verify_suite as vs  # noqa: E402


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestA05UnifiedVerifySuite(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="a05-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_ci_and_release_share_reusable_verify_workflow_and_block_publish(self) -> None:
        reusable = (ROOT / ".github" / "workflows" / "_verify.yml").read_text(encoding="utf-8")
        ci = (ROOT / ".github" / "workflows" / "check.yml").read_text(encoding="utf-8")
        release = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")

        # Reusable workflow checks
        self.assertIn("workflow_call:", reusable)
        self.assertIn("contents: read", reusable)
        self.assertIn("skills/verify_suite.py", reusable)
        self.assertIn("--max-skips", reusable)
        self.assertIn("--check-git-tracked", reusable)
        self.assertIn("work/ci-report/summary.json", reusable)
        self.assertIn("work/ci-report/verify.log", reusable)
        self.assertIn("work/ci-report/images/verify-summary.png", reusable)
        self.assertNotIn("path: work/ci-report/", reusable)
        self.assertIn("runner.os == 'Linux'", reusable)
        self.assertIn("runner.os == 'Windows'", reusable)
        self.assertIn("runner.os == 'macOS'", reusable)

        # CI calls reusable workflow for Linux (+render), Windows, and macOS (workflow_dispatch)
        self.assertIn("uses: ./.github/workflows/_verify.yml", ci)
        self.assertIn("os: ubuntu-latest", ci)
        self.assertIn("with_render: true", ci)
        self.assertIn("os: windows-latest", ci)
        self.assertIn("os: macos-latest", ci)
        self.assertIn("workflow_dispatch:", ci)

        # Release calls the exact same reusable workflow and blocks package-and-release with needs: verify
        self.assertIn("uses: ./.github/workflows/_verify.yml", release)
        self.assertIn("with_render: true", release)
        self.assertIn("with_site: true", release)
        self.assertRegex(release, r"(?m)^\s+needs:\s+verify\s*$")
        # Release must not hardcode a partial subset of unittest files anymore
        self.assertNotIn("test_validate_styles.py", release)
        # A06/A07 release safeguards: no clobbering existing releases, prerelease separation, build manifest, unpacked ZIP smoke test
        self.assertNotIn("--clobber", release)
        self.assertIn("--prerelease", release)
        self.assertIn("release-manifest.json", release)
        self.assertIn("Smoke-test unpacked Skill ZIP", release)

        # A06 Pages safeguards: core/LICENSE trigger path and post-build dist verification
        pages = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("skills/templatevid/scripts/core/LICENSE", pages)
        self.assertIn("Verify built Pages artifact", pages)
        self.assertIn("orbital-relay.glb", pages)

        # Mandatory test/tracked floors include template_search
        self.assertIn("test_template_search.py", vs.REQUIRED_CORE_PY_TESTS)
        self.assertIn("skills/templatevid/scripts/template_search.py", vs.CORE_TRACKED_FILES)
        self.assertIn(".github/workflows/_verify.yml", vs.CORE_TRACKED_FILES)

    def test_auto_discovery_includes_install_and_all_python_and_node_tests(self) -> None:
        core_py, render_py = vs.discover_python_tests(ROOT)
        core_names = {p.name for p in core_py}
        render_names = {p.name for p in render_py}

        self.assertIn("test_install.py", core_names)
        self.assertIn("test_verify_suite.py", core_names)
        self.assertTrue(vs.REQUIRED_CORE_PY_TESTS.issubset(core_names))
        self.assertEqual(render_names, set(vs.RENDER_PY_TESTS))

        node_tests = {p.relative_to(ROOT).as_posix() for p in vs.discover_node_tests(ROOT)}
        self.assertTrue(vs.REQUIRED_NODE_TESTS.issubset(node_tests))

        js_syntax = {p.relative_to(ROOT).as_posix() for p in vs.discover_js_syntax_targets(ROOT)}
        for req_js in (
            "app/ui/app.js",
            "docs/site.js",
            "skills/templatevid/scripts/render.cjs",
            "skills/templatevid/scripts/layout.cjs",
            "skills/templatevid/scripts/mcp_launcher.cjs",
            "skills/templatevid/scripts/core/runtime/reflow.js",
        ):
            self.assertIn(req_js, js_syntax)

    def test_fake_failing_python_test_skip_empty_and_missing_required_block_suite(self) -> None:
        fake_repo = self.tmp / "py-repo"
        (fake_repo / "skills").mkdir(parents=True)
        (fake_repo / "skills" / "test_good.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertEqual(1, 1)\n",
            encoding="utf-8",
        )

        # 1. Passing single test works when required_names matches
        logs: list[str] = []
        core, _ = vs.discover_python_tests(fake_repo)
        ok_rec = vs._step_python_tests(
            "python_core_tests", core, fake_repo, logs, max_skips=0, required_names=frozenset({"test_good.py"})
        )
        self.assertEqual(ok_rec.status, "passed")
        self.assertEqual(ok_rec.tests_run, 1)
        self.assertEqual(ok_rec.skipped, 0)

        # 2. Missing mandatory test (e.g. test_install.py absent) -> blocked
        miss_rec = vs._step_python_tests(
            "python_core_tests", core, fake_repo, logs, max_skips=0, required_names=frozenset({"test_good.py", "test_install.py"})
        )
        self.assertEqual(miss_rec.status, "failed")
        self.assertTrue(any("test_install.py" in d for d in (miss_rec.failure_details or [])))

        # 3. Auto-discovered fake failing Python test -> blocked
        fail_file = fake_repo / "skills" / "test_zz_fake_fail.py"
        fail_file.write_text(
            "import unittest\nclass FakeFail(unittest.TestCase):\n    def test_boom(self): self.fail('boom')\n",
            encoding="utf-8",
        )
        core2, _ = vs.discover_python_tests(fake_repo)
        fail_rec = vs._step_python_tests("python_core_tests", core2, fake_repo, logs, max_skips=0)
        self.assertEqual(fail_rec.status, "failed")
        self.assertEqual(fail_rec.tests_run, 2)
        self.assertEqual(fail_rec.failed, 1)
        fail_file.unlink()

        # 4. Unexpected skip -> blocked when max_skips=0
        skip_file = fake_repo / "skills" / "test_zz_fake_skip.py"
        skip_file.write_text(
            "import unittest\nclass FakeSkip(unittest.TestCase):\n"
            "    @unittest.skip('unexpected')\n    def test_s(self): pass\n",
            encoding="utf-8",
        )
        core3, _ = vs.discover_python_tests(fake_repo)
        skip_rec = vs._step_python_tests("python_core_tests", core3, fake_repo, logs, max_skips=0)
        self.assertEqual(skip_rec.status, "failed")
        self.assertEqual(skip_rec.skipped, 1)
        self.assertTrue(any("Unexpected Python skips" in d for d in (skip_rec.failure_details or [])))
        skip_file.unlink()

        # 5. Empty test file (0 tests) -> blocked
        empty_file = fake_repo / "skills" / "test_zz_empty.py"
        empty_file.write_text("# no tests here\n", encoding="utf-8")
        core4, _ = vs.discover_python_tests(fake_repo)
        empty_rec = vs._step_python_tests("python_core_tests", core4, fake_repo, logs, max_skips=0)
        self.assertEqual(empty_rec.status, "failed")
        self.assertTrue(any("0 tests" in d for d in (empty_rec.failure_details or [])))

    def test_fake_failing_and_skipped_js_tests_block_suite(self) -> None:
        fake_repo = self.tmp / "js-repo"
        scripts_dir = fake_repo / "skills" / "templatevid" / "scripts"
        scripts_dir.mkdir(parents=True)
        (scripts_dir / "good.test.cjs").write_text(
            "const test = require('node:test');\nconst assert = require('node:assert');\n"
            "test('good', () => assert.strictEqual(2 + 2, 4));\n",
            encoding="utf-8",
        )
        logs: list[str] = []

        ok_rec = vs._step_node_tests(fake_repo, logs, max_skips=0, require_floor=False)
        self.assertEqual(ok_rec.status, "passed")
        self.assertEqual(ok_rec.tests_run, 1)
        self.assertEqual(ok_rec.skipped, 0)

        # Fake failing JS test auto-discovered -> blocked
        fail_js = scripts_dir / "zz_fake_fail.test.cjs"
        fail_js.write_text(
            "const test = require('node:test');\nconst assert = require('node:assert');\n"
            "test('boom', () => assert.strictEqual(1, 2));\n",
            encoding="utf-8",
        )
        fail_rec = vs._step_node_tests(fake_repo, logs, max_skips=0, require_floor=False)
        self.assertEqual(fail_rec.status, "failed")
        self.assertGreaterEqual(fail_rec.failed, 1)
        fail_js.unlink()

        # Unexpected skipped JS test -> blocked
        skip_js = scripts_dir / "zz_fake_skip.test.cjs"
        skip_js.write_text(
            "const test = require('node:test');\n"
            "test('skip me', { skip: true }, () => {});\n",
            encoding="utf-8",
        )
        skip_rec = vs._step_node_tests(fake_repo, logs, max_skips=0, require_floor=False)
        self.assertEqual(skip_rec.status, "failed")
        self.assertEqual(skip_rec.skipped, 1)
        self.assertTrue(any("Unexpected Node test skips" in d for d in (skip_rec.failure_details or [])))

    def test_report_sanitization_and_safe_image_collection_block_private_data(self) -> None:
        fake_token = "sk-" + ("Ab12" * 8)
        fake_ghp = "ghp_" + ("Zz90" * 9)
        fake_bearer = "eyJhbGciOiJIUzI1NiJ9.fakePayload123.sig456"
        fake_key = "-----BEGIN " + "PRIVATE KEY-----\nMIIBVwIBADANBg==\n-----END " + "PRIVATE KEY-----"
        raw = (
            f"Root: {ROOT}\n"
            r"WinPath: C:\Users\alice\Desktop\private.txt" + "\n"
            r'JsonWinPath: "C:\\Users\\alice\\Desktop\\private.txt"' + "\n"
            r"LocalProj: D:\tai_lieu\MyProject\TemplateVid\work\secret.txt" + "\n"
            r'JsonLocalProj: "D:\\tai_lieu\\MyProject\\TemplateVid\\work\\secret.txt"' + "\n"
            "UnixPath: /home/alice/project/file.py\n"
            "EnvSecret: API_KEY=fake_api_secret_987654\n"
            'JsonSecret: {"api_key": "json_secret_value_12345"}\n'
            f"Header: Authorization: Bearer {fake_bearer}\n"
            "Contact: private.owner@example.com\n"
            f"Token1: {fake_token}\n"
            f"Token2: {fake_ghp}\n"
            f"Key: {fake_key}\n"
            "Media: data:audio/mp4;base64,AAAA\n"
        )
        sanitized = vs.sanitize_report_text(raw, repo_root=ROOT)
        for leak in (
            fake_token,
            fake_ghp,
            fake_bearer,
            "fake_api_secret_987654",
            "json_secret_value_12345",
            "private.owner@example.com",
            "MIIBVwIBADANBg==",
            "C:\\Users\\alice",
            "C:\\\\Users\\\\alice",
            "D:\\\\tai_lieu\\\\MyProject",
            "/home/alice",
            "data:audio/",
        ):
            self.assertNotIn(leak, sanitized)

        # Write sanitized log + JSON + numeric PNG card and test safe image filtering
        src_imgs = self.tmp / "fixture-imgs"
        (src_imgs / "video-mau").mkdir(parents=True)
        (src_imgs / "ok").mkdir(parents=True)
        valid_jpg = b"\xff\xd8\xff\xe0" + b"\x00" * 32
        (src_imgs / "ok" / "scene-01.jpg").write_bytes(valid_jpg)
        (src_imgs / "ok" / "thumbnail.jpg").write_bytes(b"NOT_A_REAL_JPEG")
        (src_imgs / "ok" / "arbitrary-private.jpg").write_bytes(valid_jpg)
        (src_imgs / "video-mau" / "scene-02.jpg").write_bytes(valid_jpg)
        (src_imgs / "ok" / ".env").write_text("SECRET=1", encoding="utf-8")

        report_dir = self.tmp / "safe-report"
        report_dir.mkdir()
        (report_dir / "verify.log").write_text(sanitized, encoding="utf-8")
        summary_doc = {
            "ok": True,
            "duration_sec": 1.2,
            "totals": {"steps": 2, "steps_failed": 0, "tests_run": 10, "passed": 10, "failed": 0, "errors": 0, "skipped": 0},
        }
        (report_dir / "summary.json").write_text(json.dumps(summary_doc) + "\n", encoding="utf-8")
        (report_dir / "images").mkdir()
        png_bytes = vs.generate_summary_png(summary_doc)
        self.assertTrue(png_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        (report_dir / "images" / "verify-summary.png").write_bytes(png_bytes)
        collected = vs.collect_safe_preview_images(src_imgs, report_dir)
        self.assertEqual(collected, ["images/01-scene-01.jpg"])
        vs.assert_safe_report_dir(report_dir)

        # Unsanitized secrets, email, JSON-escaped path, or .env inside report_dir must be rejected
        for bad_name, bad_payload in (
            ("leak-token.txt", f"leaked {fake_token}"),
            ("leak-api.txt", "OPENAI_API_KEY=plain_secret_999"),
            ("leak-bearer.txt", f"Authorization: Bearer {fake_bearer}"),
            ("leak-email.txt", "mail private.owner@example.com"),
            ("leak-json-path.json", r'{"p": "C:\\Users\\alice\\file.txt"}'),
            (".env", "SECRET=1"),
        ):
            bad_p = report_dir / bad_name
            bad_p.write_text(bad_payload, encoding="utf-8")
            try:
                with self.assertRaises(ValueError, msg=f"Should reject {bad_name}"):
                    vs.assert_safe_report_dir(report_dir)
            finally:
                bad_p.unlink(missing_ok=True)

    def test_report_dir_never_deletes_existing_sentinel_rejects_dangerous_and_links_and_stages_atomically(self) -> None:
        # 1. Sentinel file inside existing report_dir must be preserved (zero rmtree!)
        existing_dir = self.tmp / "has-sentinel"
        existing_dir.mkdir()
        sentinel = existing_dir / "sentinel.txt"
        sentinel.write_text("KEEP_ME_SAFE", encoding="utf-8")

        with self.assertRaises(ValueError):
            vs.validate_report_dir_target(existing_dir, repo_root=ROOT)
        with self.assertRaises(ValueError):
            vs.run_verification(repo_root=ROOT, only="js", report_dir=existing_dir)
        self.assertTrue(sentinel.is_file())
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "KEEP_ME_SAFE")

        # 2. Dangerous paths refused
        for dangerous in (
            Path("..") / "escape-report",
            Path(ROOT.anchor),
            Path.home(),
            ROOT,
            ROOT.parent,
            ROOT / "skills",
            ROOT / ".git",
        ):
            with self.assertRaises(ValueError, msg=f"Should refuse dangerous report_dir {dangerous}"):
                vs.validate_report_dir_target(dangerous, repo_root=ROOT)

        # 3. Link target refused (real symlink on Unix, NTFS junction on Windows)
        link_target = self.tmp / "real-target"
        link_target.mkdir()
        link_path = self.tmp / "link-report"
        created_link = False
        if sys.platform == "win32":
            mk = subprocess.run(["cmd", "/c", "mklink", "/J", str(link_path), str(link_target)], capture_output=True)
            created_link = mk.returncode == 0
        else:
            link_path.symlink_to(link_target, target_is_directory=True)
            created_link = True
        self.assertTrue(created_link)
        try:
            with self.assertRaises(ValueError):
                vs.validate_report_dir_target(link_path, repo_root=ROOT)
        finally:
            if sys.platform == "win32" and link_path.exists():
                subprocess.run(["cmd", "/c", "rmdir", str(link_path)], check=False)
            elif link_path.is_symlink():
                link_path.unlink(missing_ok=True)

        # 4. If sanitization verification fails, NOTHING is written to target report_dir
        uncreated_dir = self.tmp / "must-stay-empty"
        with mock.patch.object(vs, "assert_safe_report_dir", side_effect=ValueError("simulated leak")):
            with self.assertRaises(ValueError):
                vs.run_verification(repo_root=ROOT, only="js", report_dir=uncreated_dir, temp_dir=self.tmp)
        self.assertFalse(uncreated_dir.exists())

        # 5. Failing test with secret/email in output still publishes sanitized report + PNG and sanitizes console output
        fake_repo = self.tmp / "console-secret-repo"
        (fake_repo / "skills").mkdir(parents=True)
        (fake_repo / "skills" / "test_leak_fail.py").write_text(
            "import unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_fail_with_secret(self):\n"
            "        self.fail('API_KEY=leak_val_777 Authorization: Bearer secretBearerToken999 alice@example.com C:\\\\Users\\\\alice\\\\x.txt')\n",
            encoding="utf-8",
        )
        out_report = self.tmp / "sanitized-fail-report"
        res_cli = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                str(ROOT / "skills" / "verify_suite.py"),
                "--root",
                str(fake_repo),
                "--only",
                "python",
                "--report-dir",
                str(out_report),
                "--temp-dir",
                str(self.tmp),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(res_cli.returncode, 1)
        combined_console = res_cli.stdout + res_cli.stderr
        for leaked in ("leak_val_777", "secretBearerToken999", "alice@example.com", "C:\\Users\\alice"):
            self.assertNotIn(leaked, combined_console)
        self.assertTrue((out_report / "summary.json").is_file())
        self.assertTrue((out_report / "verify.log").is_file())
        self.assertTrue((out_report / "images" / "verify-summary.png").is_file())
        self.assertTrue((out_report / "images" / "verify-summary.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        vs.assert_safe_report_dir(out_report)

    def test_real_test_counts_separated_from_auxiliary_checks_and_failed_check_blocks(self) -> None:
        # 1. On real repo with --only js: tests_run counts ONLY real Node tests (NOT js_syntax file count!)
        js_report = self.tmp / "js-counts-report"
        res_js = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                str(ROOT / "skills" / "verify_suite.py"),
                "--root",
                str(ROOT),
                "--only",
                "js",
                "--report-dir",
                str(js_report),
                "--temp-dir",
                str(self.tmp),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(res_js.returncode, 0, res_js.stderr + res_js.stdout)
        doc = json.loads((js_report / "summary.json").read_text(encoding="utf-8"))
        t = doc["totals"]
        syntax_step = next(s for s in doc["steps"] if s["name"] == "js_syntax")
        node_step = next(s for s in doc["steps"] if s["name"] == "node_tests")
        self.assertEqual(syntax_step["kind"], "check")
        self.assertEqual(syntax_step["tests_run"], 0)
        self.assertGreater(syntax_step["checks_run"], 0)
        self.assertEqual(node_step["kind"], "test")
        self.assertEqual(node_step["checks_run"], 0)
        # totals.tests_run MUST equal ONLY node_tests.tests_run (not node_tests + js_syntax!)
        self.assertEqual(t["tests_run"], node_step["tests_run"])
        self.assertEqual(t["passed"], node_step["passed"])
        self.assertEqual(t["checks_run"], syntax_step["checks_run"])
        self.assertEqual(t["checks_passed"], syntax_step["checks_passed"])
        self.assertEqual(t["checks_failed"], 0)
        self.assertIn(f"tests={t['tests_run']} ", res_js.stdout)
        self.assertIn(f"checks={t['checks_run']} ", res_js.stdout)
        self.assertTrue((js_report / "images" / "verify-summary.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

        # 2. A failing auxiliary check (broken JS syntax) MUST still block even when all Node tests pass
        bad_repo = self.tmp / "bad-syntax-repo"
        scripts_dir = bad_repo / "skills" / "templatevid" / "scripts"
        scripts_dir.mkdir(parents=True)
        (scripts_dir / "broken.js").write_text("function oops( {\n", encoding="utf-8")
        (scripts_dir / "layout.test.cjs").write_text(
            "const test = require('node:test'); const assert = require('node:assert'); test('ok', () => assert.strictEqual(1, 1));\n",
            encoding="utf-8",
        )
        (scripts_dir / "reflow.test.cjs").write_text(
            "const test = require('node:test'); const assert = require('node:assert'); test('ok2', () => assert.strictEqual(2, 2));\n",
            encoding="utf-8",
        )
        bad_report = self.tmp / "bad-syntax-report"
        bad_summary = vs.run_verification(
            repo_root=bad_repo,
            only="js",
            report_dir=bad_report,
            temp_dir=self.tmp,
        )
        self.assertFalse(bad_summary["ok"])
        self.assertEqual(bad_summary["totals"]["tests_run"], 2)
        self.assertEqual(bad_summary["totals"]["passed"], 2)
        self.assertEqual(bad_summary["totals"]["failed"], 0)
        self.assertEqual(bad_summary["totals"]["checks_failed"], 1)
        self.assertTrue((bad_report / "images" / "verify-summary.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
