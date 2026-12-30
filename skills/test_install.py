#!/usr/bin/env python3
"""Integration and regression tests for TemplateVid installer (install.py) and packager (packs.py)."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "skills" / "templatevid"
INSTALLER = SRC / "install.py"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p0-1-r1"

sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(SRC))

import install as tv_install  # noqa: E402
import packs  # noqa: E402
import samples  # noqa: E402


REQUIRED_FILES = (
    "SKILL.md",
    "templates.json",
    "demos.json",
    "index.md",
    "LICENSE-explainer-video.txt",
    "LICENSE-TemplateVid.txt",
    "THIRD_PARTY_NOTICES.md",
    "guides/dao-dien.md",
    "guides/hook-tieng-viet.md",
    "guides/demo-doc-lap-va-kiem-ke.md",
    "scripts/run.py",
    "scripts/render.cjs",
    "scripts/audio.py",
    "scripts/subtitles.py",
    "scripts/storyboard.py",
    "scripts/thumbnail.py",
    "scripts/demos.py",
    "scripts/layout.cjs",
    "scripts/qa.py",
    "scripts/mcp_launcher.cjs",
    "scripts/mcp_server.py",
    "scripts/studio_app.html",
    "scripts/RENDER.md",
    "scripts/package.json",
    "scripts/package-lock.json",
    "scripts/core/LICENSE",
    "scripts/core/runtime/reflow.js",
    "scripts/examples/titan.html",
    "scripts/examples/titan.json",
)


def tree_sha256(base: Path) -> dict[str, str]:
    if not base.exists():
        return {}
    return {
        f.relative_to(base).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(base.rglob("*"))
        if f.is_file()
    }


def run_installer(
    project_dir: Path,
    installer_path: Path = INSTALLER,
    extra_args: list[str] | None = None,
) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-B", "-X", "utf8", str(installer_path), "--project", str(project_dir)]
    if extra_args:
        cmd.extend(extra_args)
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def verify_installed_skill(testcase: unittest.TestCase, skill_dir: Path) -> None:
    testcase.assertTrue(skill_dir.is_dir(), f"Missing skill dir: {skill_dir}")
    for rel in REQUIRED_FILES:
        testcase.assertTrue((skill_dir / rel).is_file(), f"Missing {rel} in {skill_dir}")
    refs = list((skill_dir / "references").glob("*.md"))
    styles = list((skill_dir / "styles").glob("*.json"))
    testcase.assertEqual(len(refs), 239)
    testcase.assertEqual(len(styles), 239)
    meta = json.loads((skill_dir / "templates.json").read_text(encoding="utf-8-sig"))
    testcase.assertEqual(len(meta), 239)
    testcase.assertEqual(len({r["id"] for r in meta}), 239)
    for r in meta:
        style_path = skill_dir / "styles" / f"{r['id']}.json"
        ref_path = skill_dir / "references" / r["file"]
        testcase.assertTrue(style_path.is_file(), f"Missing style {style_path}")
        testcase.assertTrue(ref_path.is_file(), f"Missing reference {ref_path}")
        style_obj = json.loads(style_path.read_text(encoding="utf-8-sig"))
        testcase.assertEqual(style_obj["id"], r["id"])
        testcase.assertEqual(style_obj["file"], r["file"])
    for p in skill_dir.rglob("*"):
        parts = set(p.relative_to(skill_dir).parts)
        testcase.assertFalse(parts & {"node_modules", "__pycache__", ".git", ".venv", "venv"}, f"Junk found: {p}")


def run_mcp_smoke(testcase: unittest.TestCase, skill_dir: Path) -> None:
    server = skill_dir / "scripts" / "mcp_server.py"
    proc = subprocess.Popen(
        [sys.executable, "-B", "-X", "utf8", str(server)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert proc.stdin and proc.stdout and proc.stderr
    try:
        def req(rid: int, method: str, params: dict) -> dict:
            line = json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}, ensure_ascii=False) + "\n"
            proc.stdin.write(line.encode("utf-8"))
            proc.stdin.flush()
            return json.loads(proc.stdout.readline().decode("utf-8"))

        init = req(1, "initialize", {"protocolVersion": "2024-11-05", "capabilities": {}})
        testcase.assertEqual(init["result"]["serverInfo"]["name"], "templatevid")

        tools = req(2, "tools/list", {})
        testcase.assertEqual(
            [t["name"] for t in tools["result"]["tools"]],
            ["search_templates", "get_template", "list_demos", "open_templatevid_studio"],
        )

        search = req(3, "tools/call", {"name": "search_templates", "arguments": {"query": "sân khấu giấy", "limit": 5}})
        search_payload = json.loads(search["result"]["content"][0]["text"])
        testcase.assertTrue(any(r["id"] == "san-khau-giay" for r in search_payload["results"]))

        tpl = req(4, "tools/call", {"name": "get_template", "arguments": {"id": "sach-giay-bat-3d"}})
        tpl_payload = json.loads(tpl["result"]["content"][0]["text"])
        testcase.assertEqual(tpl_payload["id"], "sach-giay-bat-3d")
        testcase.assertEqual(tpl_payload["style"]["id"], "sach-giay-bat-3d")
        testcase.assertIn("palette", tpl_payload["style"])
    finally:
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="replace")
        rc = proc.wait(timeout=5)
        proc.stdout.close()
        proc.stderr.close()
        testcase.assertEqual(rc, 0, f"MCP server stderr: {err}")
        testcase.assertEqual(err, "")


class _WorkDirTestCase(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp_dir, ignore_errors=True)


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestTemplateVidInstaller(_WorkDirTestCase):
    def test_02_fresh_install_and_08_integrity_and_07_find_and_10_mcp(self) -> None:
        proj = self.tmp_dir / "fresh-project"
        proj.mkdir()
        res = run_installer(proj)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

        for platform in (".agents", ".claude"):
            skill_dir = proj / platform / "skills" / "templatevid"
            verify_installed_skill(self, skill_dir)
            for query, expected in [
                ("san-khau-giay", "san-khau-giay"),
                ("macbook-3d-showcase", "macbook-3d-showcase"),
                ("sach-giay-bat-3d", "sach-giay-bat-3d"),
                ("sân khấu giấy", "san-khau-giay"),
                ("san khau giay", "san-khau-giay"),
                ("sách giấy bật 3d", "sach-giay-bat-3d"),
                ("sach giay bat 3d", "sach-giay-bat-3d"),
            ]:
                out = subprocess.check_output(
                    [sys.executable, "-B", "-X", "utf8", str(skill_dir / "scripts" / "run.py"), "find", query],
                    cwd=proj,
                ).decode("utf-8")
                self.assertIn(expected, out)
            run_mcp_smoke(self, skill_dir)

    def test_03_upgrade_from_legacy_v1(self) -> None:
        proj = self.tmp_dir / "upgrade-project"
        proj.mkdir()
        for platform in (".agents", ".claude"):
            dst = proj / platform / "skills" / "templatevid"
            (dst / "scripts").mkdir(parents=True)
            (dst / "references").mkdir(parents=True)
            (dst / "SKILL.md").write_text("old skill", encoding="utf-8")
            (dst / "LICENSE").write_text("old license", encoding="utf-8")
            (dst / "scripts" / "run.py").write_text("# old run.py", encoding="utf-8")
            (dst / ".templatevid-install").write_text("1", encoding="utf-8")

        res = run_installer(proj)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        for platform in (".agents", ".claude"):
            verify_installed_skill(self, proj / platform / "skills" / "templatevid")
        backup_sessions = list((proj / ".templatevid" / "backups").iterdir())
        self.assertEqual(len(backup_sessions), 1)
        self.assertTrue((backup_sessions[0] / ".agents").is_dir())
        self.assertTrue((backup_sessions[0] / ".claude").is_dir())

    def test_04_idempotent_reinstall_no_duplicate_backups(self) -> None:
        proj = self.tmp_dir / "idempotent-project"
        proj.mkdir()
        self.assertEqual(run_installer(proj).returncode, 0)

        before_agents = tree_sha256(proj / ".agents" / "skills" / "templatevid")
        before_claude = tree_sha256(proj / ".claude" / "skills" / "templatevid")

        for _ in range(2):
            res = run_installer(proj)
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            self.assertIn("không thay đổi", res.stdout)

        self.assertEqual(before_agents, tree_sha256(proj / ".agents" / "skills" / "templatevid"))
        self.assertEqual(before_claude, tree_sha256(proj / ".claude" / "skills" / "templatevid"))
        self.assertFalse((proj / ".templatevid" / "backups").exists())

    def test_05_protect_custom_files_and_non_templatevid_skill(self) -> None:
        proj = self.tmp_dir / "custom-project"
        proj.mkdir()
        self.assertEqual(run_installer(proj).returncode, 0)

        agents_skill = proj / ".agents" / "skills" / "templatevid"
        custom_note = agents_skill / "my-custom-notes.md"
        custom_note.write_text("Ghi chú riêng của người dùng", encoding="utf-8")
        skill_md = agents_skill / "SKILL.md"
        edited_text = skill_md.read_text(encoding="utf-8") + "\n<!-- custom user edit -->\n"
        skill_md.write_text(edited_text, encoding="utf-8")

        res = run_installer(proj)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        self.assertTrue(custom_note.is_file())
        self.assertEqual(custom_note.read_text(encoding="utf-8"), "Ghi chú riêng của người dùng")
        self.assertEqual(skill_md.read_text(encoding="utf-8"), edited_text)
        self.assertIn("SKILL.md", res.stdout)
        self.assertFalse((proj / ".templatevid" / "backups").exists())

        (agents_skill / ".templatevid-install").write_text("1", encoding="utf-8")
        res2 = run_installer(proj)
        self.assertEqual(res2.returncode, 0, res2.stderr + res2.stdout)
        self.assertTrue(custom_note.is_file())
        self.assertEqual(custom_note.read_text(encoding="utf-8"), "Ghi chú riêng của người dùng")

        foreign_proj = self.tmp_dir / "foreign-project"
        foreign_skill = foreign_proj / ".agents" / "skills" / "templatevid"
        foreign_skill.mkdir(parents=True)
        (foreign_skill / "SKILL.md").write_text("My private skill", encoding="utf-8")
        res3 = run_installer(foreign_proj)
        self.assertNotEqual(res3.returncode, 0)
        self.assertEqual((foreign_skill / "SKILL.md").read_text(encoding="utf-8"), "My private skill")
        self.assertFalse((foreign_proj / ".claude").exists())

    def test_06_vietnamese_unicode_and_spaces_path(self) -> None:
        proj = self.tmp_dir / "Dự án thử nghiệm"
        proj.mkdir()
        res = run_installer(proj)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
        for platform in (".agents", ".claude"):
            verify_installed_skill(self, proj / platform / "skills" / "templatevid")

    def test_11_standalone_master_zip_install(self) -> None:
        reg = samples.skill_profiles()
        _, data = packs.archive("templatevid", reg, True)
        packs.validate_public_zip(data, expect_master=True)
        extract_dir = self.tmp_dir / "zip-extract"
        target_proj = self.tmp_dir / "zip-target"
        target_proj.mkdir()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            z.extractall(extract_dir)

        zip_installer = extract_dir / "templatevid" / "install.py"
        self.assertTrue(zip_installer.is_file())
        res = run_installer(target_proj, installer_path=zip_installer)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

        for platform in (".agents", ".claude"):
            skill_dir = target_proj / platform / "skills" / "templatevid"
            verify_installed_skill(self, skill_dir)
            run_mcp_smoke(self, skill_dir)
            for p in skill_dir.rglob("*"):
                if p.is_file() and p.suffix in {".py", ".js", ".cjs", ".json", ".md", ".txt"}:
                    txt = p.read_text(encoding="utf-8", errors="ignore").lower()
                    self.assertNotIn("ngoth", txt, f"Leaked machine path in {p}")

    def test_12_rollback_on_update_failure(self) -> None:
        proj = self.tmp_dir / "rollback-project"
        proj.mkdir()
        self.assertEqual(tv_install.install(proj, ".agents", source=SRC), "installed")
        agents_skill = proj / ".agents" / "skills" / "templatevid"
        custom_file = agents_skill / "keep-me.txt"
        custom_file.write_text("do not lose", encoding="utf-8")
        (agents_skill / ".templatevid-install").write_text("1", encoding="utf-8")
        before = tree_sha256(agents_skill)

        with mock.patch.object(tv_install, "_swap_into_place", side_effect=OSError("Simulated swap failure")):
            with self.assertRaises(OSError):
                tv_install.install(proj, ".agents", source=SRC)

        self.assertTrue(agents_skill.is_dir())
        self.assertEqual(custom_file.read_text(encoding="utf-8"), "do not lose")
        self.assertEqual(before, tree_sha256(agents_skill))
        out = subprocess.check_output(
            [sys.executable, "-B", "-X", "utf8", str(agents_skill / "scripts" / "run.py"), "find", "san-khau-giay"],
            cwd=proj,
        ).decode("utf-8")
        self.assertIn("san-khau-giay", out)


class TestBug01BackupAndRollbackSafety(_WorkDirTestCase):
    def _seed_v1_with_custom_data(self, proj: Path, platform: str = ".agents") -> tuple[Path, dict[str, str]]:
        dst = proj / platform / "skills" / "templatevid"
        (dst / "notes").mkdir(parents=True)
        (dst / "SKILL.md").write_text("custom-v1-skill-" + platform, encoding="utf-8")
        (dst / "notes" / "personal.md").write_text("user personal note " + platform, encoding="utf-8")
        (dst / ".templatevid-install").write_text("1", encoding="utf-8")
        return dst, tree_sha256(dst)

    def test_bug01_a_backup_dir_creation_blocked_by_file(self) -> None:
        proj = self.tmp_dir / "bug01-a"
        dst, before = self._seed_v1_with_custom_data(proj)
        (proj / ".templatevid").mkdir(parents=True)
        (proj / ".templatevid" / "backups").write_text("blocking file", encoding="utf-8")

        with self.assertRaises(FileExistsError):
            tv_install.install(proj, ".agents", source=SRC)

        self.assertTrue(dst.is_dir())
        self.assertEqual(before, tree_sha256(dst))

    def test_bug01_b_error_moving_old_skill(self) -> None:
        proj = self.tmp_dir / "bug01-b"
        dst, before = self._seed_v1_with_custom_data(proj)

        with mock.patch.object(tv_install, "_park_existing", side_effect=PermissionError("Cannot move old skill")):
            with self.assertRaises(PermissionError):
                tv_install.install(proj, ".agents", source=SRC)

        self.assertTrue(dst.is_dir())
        self.assertEqual(before, tree_sha256(dst))
        self.assertFalse((proj / ".templatevid").exists())

    def test_bug01_c_error_activating_new_skill(self) -> None:
        proj = self.tmp_dir / "bug01-c"
        dst, before = self._seed_v1_with_custom_data(proj)

        with mock.patch.object(tv_install, "_swap_into_place", side_effect=OSError("Swap failed")):
            with self.assertRaises(OSError):
                tv_install.install(proj, ".agents", source=SRC)

        self.assertTrue(dst.is_dir())
        self.assertEqual(before, tree_sha256(dst))
        self.assertFalse((proj / ".templatevid").exists())

    def test_bug01_d_error_persisting_backup_rolls_back_active_skill(self) -> None:
        proj = self.tmp_dir / "bug01-d"
        dst, before = self._seed_v1_with_custom_data(proj)

        with mock.patch.object(tv_install, "_persist_backup", side_effect=OSError("Disk full during backup save")):
            with self.assertRaises(OSError):
                tv_install.install(proj, ".agents", source=SRC)

        self.assertTrue(dst.is_dir())
        self.assertEqual(before, tree_sha256(dst))
        self.assertFalse((proj / ".templatevid").exists())

    def test_bug01_e_rollback_failure_keeps_durable_copy_and_reports_path(self) -> None:
        proj = self.tmp_dir / "bug01-e"
        dst, before = self._seed_v1_with_custom_data(proj)

        with (
            mock.patch.object(tv_install, "_persist_backup", side_effect=OSError("Backup persist failed")),
            mock.patch.object(tv_install, "_restore_previous", side_effect=OSError("Rollback rename failed")),
        ):
            with self.assertRaises(RuntimeError) as ctx:
                tv_install.install(proj, ".agents", source=SRC)

        msg = str(ctx.exception)
        self.assertIn("giữ an toàn tại:", msg)
        # Extract recovery path reported in message and verify every file's SHA-256 survived on disk
        marker_phrase = "giữ an toàn tại: "
        idx = msg.index(marker_phrase) + len(marker_phrase)
        recovery_str = msg[idx:].split(" (lỗi rollback:")[0].strip()
        recovery_path = Path(recovery_str)
        self.assertTrue(recovery_path.is_dir(), f"Recovery path missing: {recovery_path}")
        self.assertEqual(before, tree_sha256(recovery_path))

    def test_bug01_f_partial_backup_copytree_after_rename_fail_rolls_back_both_v1(self) -> None:
        import errno

        for block_partial_cleanup in (False, True):
            proj = self.tmp_dir / f"bug01-f-{int(block_partial_cleanup)}"
            for platform in (".agents", ".claude"):
                dst = proj / platform / "skills" / "templatevid"
                dst.mkdir(parents=True)
                (dst / "SKILL.md").write_text(f"v1-skill-{platform}", encoding="utf-8")
                (dst / "keep.md").write_text(f"important-keep-{platform}", encoding="utf-8")
                (dst / ".templatevid-install").write_text("1", encoding="utf-8")

            before_agents = tree_sha256(proj / ".agents" / "skills" / "templatevid")
            before_claude = tree_sha256(proj / ".claude" / "skills" / "templatevid")

            real_rename = Path.rename
            real_copytree = shutil.copytree
            real_rmtree = shutil.rmtree

            def faulty_rename(self_path: Path, target: Path) -> Path:
                if self_path.name == "previous" and Path(target).name == ".claude" and "backups" in Path(target).parts:
                    raise OSError(errno.EXDEV, "Simulated cross-device rename failure")
                return real_rename(self_path, target)

            def partial_copytree(s: str | Path, d: str | Path, *args, **kwargs):
                sp, dp = Path(s), Path(d)
                if sp.name == "previous" and dp.name == ".claude" and "backups" in dp.parts:
                    dp.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(sp / "SKILL.md", dp / "SKILL.md")
                    raise OSError(errno.ENOSPC, "Simulated disk full mid-backup")
                return real_copytree(s, d, *args, **kwargs)

            def maybe_blocked_rmtree(p: str | Path, *args, **kwargs):
                pp = Path(p)
                # Even if cleanup inside _persist_backup fails to delete partial backup/.claude,
                # rollback must still reject partial backup/.claude and choose intact stage/previous.
                if block_partial_cleanup and pp.name == ".claude" and "backups" in pp.parts and not (pp / "keep.md").exists():
                    if not kwargs.get("ignore_errors"):
                        raise PermissionError("Simulated locked partial backup")
                    return None
                return real_rmtree(p, *args, **kwargs)

            with (
                mock.patch.object(Path, "rename", autospec=True, side_effect=faulty_rename),
                mock.patch.object(shutil, "copytree", side_effect=partial_copytree),
                mock.patch.object(shutil, "rmtree", side_effect=maybe_blocked_rmtree),
            ):
                with self.assertRaises(OSError):
                    tv_install.install_all(proj, (".agents", ".claude"), source=SRC)

            self.assertEqual(before_agents, tree_sha256(proj / ".agents" / "skills" / "templatevid"))
            self.assertEqual(before_claude, tree_sha256(proj / ".claude" / "skills" / "templatevid"))
            # Ensure no lingering stage directories remain
            for platform in (".agents", ".claude"):
                skills_dir = proj / platform / "skills"
                self.assertEqual([p.name for p in skills_dir.iterdir()], ["templatevid"])

    def test_bug01_g_partial_backup_and_partial_restore_failure_preserves_intact_original(self) -> None:
        import errno

        proj = self.tmp_dir / "bug01-g"
        for platform in (".agents", ".claude"):
            dst = proj / platform / "skills" / "templatevid"
            dst.mkdir(parents=True)
            (dst / "SKILL.md").write_text(f"v1-skill-{platform}", encoding="utf-8")
            (dst / "keep.md").write_text(f"keep-{platform}", encoding="utf-8")
            (dst / ".templatevid-install").write_text("1", encoding="utf-8")

        before_agents = tree_sha256(proj / ".agents" / "skills" / "templatevid")
        before_claude = tree_sha256(proj / ".claude" / "skills" / "templatevid")

        real_rename = Path.rename
        real_copytree = shutil.copytree

        def faulty_rename(self_path: Path, target: Path) -> Path:
            tp = Path(target)
            # Fail both backup rename and restore rename for .claude's previous copy
            if self_path.name == "previous" and (
                (tp.name == ".claude" and "backups" in tp.parts)
                or (tp.name == "templatevid" and ".claude" in tp.parts)
            ):
                raise OSError(errno.EXDEV, "Simulated rename failure on .claude")
            return real_rename(self_path, target)

        def partial_copytree(s: str | Path, d: str | Path, *args, **kwargs):
            sp, dp = Path(s), Path(d)
            if sp.name == "previous" and (
                (dp.name == ".claude" and "backups" in dp.parts)
                or (dp.name == "templatevid" and ".claude" in dp.parts)
            ):
                dp.mkdir(parents=True, exist_ok=True)
                shutil.copy2(sp / "SKILL.md", dp / "SKILL.md")
                raise OSError(errno.ENOSPC, "Simulated disk full on .claude copytree")
            return real_copytree(s, d, *args, **kwargs)

        with (
            mock.patch.object(Path, "rename", autospec=True, side_effect=faulty_rename),
            mock.patch.object(shutil, "copytree", side_effect=partial_copytree),
        ):
            with self.assertRaises(RuntimeError) as ctx:
                tv_install.install_all(proj, (".agents", ".claude"), source=SRC)

        # .agents must still have rolled back cleanly to exact V1 SHA-256
        self.assertEqual(before_agents, tree_sha256(proj / ".agents" / "skills" / "templatevid"))
        # .claude active path must not contain a broken half-copy
        self.assertFalse((proj / ".claude" / "skills" / "templatevid").exists())
        # .claude intact original must be preserved at reported recovery path with exact V1 SHA-256
        msg = str(ctx.exception)
        recovery_str = msg.split("giữ an toàn tại: ")[1].split(" (lỗi rollback:")[0].strip()
        recovery_path = Path(recovery_str)
        self.assertTrue(recovery_path.is_dir())
        self.assertEqual(before_claude, tree_sha256(recovery_path))

    def test_bug01_h_source_cleanup_failure_after_complete_copytree(self) -> None:
        import errno

        # Subcase 1: Backup copytree finishes 100%, then rmtree(previous) fails partway -> update still succeeds
        proj1 = self.tmp_dir / "bug01-h1"
        for platform in (".agents", ".claude"):
            dst = proj1 / platform / "skills" / "templatevid"
            dst.mkdir(parents=True)
            (dst / "SKILL.md").write_text(f"v1-{platform}", encoding="utf-8")
            (dst / "keep.md").write_text(f"keep-{platform}", encoding="utf-8")
            (dst / ".templatevid-install").write_text("1", encoding="utf-8")
        before1_claude = tree_sha256(proj1 / ".claude" / "skills" / "templatevid")

        real_rename = Path.rename
        real_rmtree = shutil.rmtree

        def rename_fail_claude_backup(self_path: Path, target: Path) -> Path:
            tp = Path(target)
            if self_path.name == "previous" and tp.name == ".claude" and "backups" in tp.parts:
                raise OSError(errno.EXDEV, "Cross-device")
            return real_rename(self_path, target)

        def rmtree_fail_source_cleanup(p: str | Path, *args, **kwargs):
            pp = Path(p)
            if pp.name == "previous" and not kwargs.get("ignore_errors"):
                if (pp / "SKILL.md").is_file():
                    (pp / "SKILL.md").unlink()
                raise PermissionError("Locked while cleaning previous source")
            return real_rmtree(p, *args, **kwargs)

        with (
            mock.patch.object(Path, "rename", autospec=True, side_effect=rename_fail_claude_backup),
            mock.patch.object(shutil, "rmtree", side_effect=rmtree_fail_source_cleanup),
        ):
            res1 = tv_install.install_all(proj1, (".agents", ".claude"), source=SRC)

        self.assertEqual(res1, {".agents": "updated", ".claude": "updated"})
        verify_installed_skill(self, proj1 / ".claude" / "skills" / "templatevid")
        self.assertTrue((proj1 / ".claude" / "skills" / "templatevid" / "keep.md").is_file())
        backup_sessions1 = list((proj1 / ".templatevid" / "backups").iterdir())
        self.assertEqual(len(backup_sessions1), 1)
        self.assertEqual(before1_claude, tree_sha256(backup_sessions1[0] / ".claude"))

        # Subcase 2: .agents backup copytree completes, rmtree(agents/previous) partially deletes & fails,
        # then .claude swap fails, and during .agents restore rename also fails + rmtree(backup/.agents) fails.
        # Rollback must pick complete backup/.agents (never half-deleted agents/previous) and restore both!
        proj2 = self.tmp_dir / "bug01-h2"
        for platform in (".agents", ".claude"):
            dst = proj2 / platform / "skills" / "templatevid"
            dst.mkdir(parents=True)
            (dst / "SKILL.md").write_text(f"v1-{platform}", encoding="utf-8")
            (dst / "keep.md").write_text(f"keep-{platform}", encoding="utf-8")
            (dst / ".templatevid-install").write_text("1", encoding="utf-8")
        before2_agents = tree_sha256(proj2 / ".agents" / "skills" / "templatevid")
        before2_claude = tree_sha256(proj2 / ".claude" / "skills" / "templatevid")

        real_swap = tv_install._swap_into_place
        swap_calls = {"n": 0}

        def fail_second_swap(new: Path, dst: Path) -> None:
            swap_calls["n"] += 1
            if swap_calls["n"] == 2:
                raise OSError("Second platform swap failed")
            real_swap(new, dst)

        def rename_fail_agents_cross(self_path: Path, target: Path) -> Path:
            tp = Path(target)
            if (self_path.name == "previous" and tp.name == ".agents" and "backups" in tp.parts) or (
                self_path.name == ".agents" and "backups" in self_path.parts and tp.name == "templatevid"
            ):
                raise OSError(errno.EXDEV, "Cross-device on .agents")
            return real_rename(self_path, target)

        def rmtree_fail_non_ignored_cleanup(p: str | Path, *args, **kwargs):
            pp = Path(p)
            if not kwargs.get("ignore_errors") and (
                pp.name == "previous" or (pp.name == ".agents" and "backups" in pp.parts)
            ):
                if (pp / "SKILL.md").is_file():
                    (pp / "SKILL.md").unlink()
                raise PermissionError("Source cleanup failed mid-delete")
            return real_rmtree(p, *args, **kwargs)

        with (
            mock.patch.object(Path, "rename", autospec=True, side_effect=rename_fail_agents_cross),
            mock.patch.object(shutil, "rmtree", side_effect=rmtree_fail_non_ignored_cleanup),
            mock.patch.object(tv_install, "_swap_into_place", side_effect=fail_second_swap),
        ):
            with self.assertRaises(OSError):
                tv_install.install_all(proj2, (".agents", ".claude"), source=SRC)

        self.assertEqual(before2_agents, tree_sha256(proj2 / ".agents" / "skills" / "templatevid"))
        self.assertEqual(before2_claude, tree_sha256(proj2 / ".claude" / "skills" / "templatevid"))


class TestBug02CrossPlatformAtomicity(_WorkDirTestCase):
    def test_bug02_a_claude_foreign_skill_codex_not_installed(self) -> None:
        proj = self.tmp_dir / "bug02-a"
        claude_dst = proj / ".claude" / "skills" / "templatevid"
        claude_dst.mkdir(parents=True)
        (claude_dst / "SKILL.md").write_text("private-claude-skill", encoding="utf-8")
        before_claude = tree_sha256(claude_dst)

        res = run_installer(proj)
        self.assertNotEqual(res.returncode, 0)
        self.assertFalse((proj / ".agents").exists())
        self.assertEqual(before_claude, tree_sha256(claude_dst))

    def test_bug02_b_codex_foreign_skill_claude_not_installed(self) -> None:
        proj = self.tmp_dir / "bug02-b"
        codex_dst = proj / ".agents" / "skills" / "templatevid"
        codex_dst.mkdir(parents=True)
        (codex_dst / "SKILL.md").write_text("private-codex-skill", encoding="utf-8")
        before_codex = tree_sha256(codex_dst)

        res = run_installer(proj)
        self.assertNotEqual(res.returncode, 0)
        self.assertFalse((proj / ".claude").exists())
        self.assertEqual(before_codex, tree_sha256(codex_dst))

    def test_bug02_c_both_installed_second_platform_swap_fails_rolls_back_both(self) -> None:
        proj = self.tmp_dir / "bug02-c"
        for platform in (".agents", ".claude"):
            dst = proj / platform / "skills" / "templatevid"
            dst.mkdir(parents=True)
            (dst / "SKILL.md").write_text(f"old-{platform}", encoding="utf-8")
            (dst / f"custom-{platform[1:]}.txt").write_text(f"keep-{platform}", encoding="utf-8")
            (dst / ".templatevid-install").write_text("1", encoding="utf-8")

        before_agents = tree_sha256(proj / ".agents" / "skills" / "templatevid")
        before_claude = tree_sha256(proj / ".claude" / "skills" / "templatevid")

        real_swap = tv_install._swap_into_place
        calls = {"n": 0}

        def fail_on_second(new: Path, dst: Path) -> None:
            calls["n"] += 1
            if calls["n"] == 2:
                raise OSError("Second platform swap failed")
            real_swap(new, dst)

        with mock.patch.object(tv_install, "_swap_into_place", side_effect=fail_on_second):
            with self.assertRaises(OSError):
                tv_install.install_all(proj, (".agents", ".claude"), source=SRC)

        self.assertEqual(calls["n"], 2)
        self.assertEqual(before_agents, tree_sha256(proj / ".agents" / "skills" / "templatevid"))
        self.assertEqual(before_claude, tree_sha256(proj / ".claude" / "skills" / "templatevid"))
        self.assertFalse((proj / ".templatevid").exists())

    def test_bug02_d_first_unchanged_second_fails(self) -> None:
        proj = self.tmp_dir / "bug02-d"
        proj.mkdir()
        tv_install.install(proj, ".agents", source=SRC)
        claude_dst = proj / ".claude" / "skills" / "templatevid"
        claude_dst.mkdir(parents=True)
        (claude_dst / "SKILL.md").write_text("claude-v1", encoding="utf-8")
        (claude_dst / ".templatevid-install").write_text("1", encoding="utf-8")

        before_agents = tree_sha256(proj / ".agents" / "skills" / "templatevid")
        before_claude = tree_sha256(claude_dst)

        with mock.patch.object(tv_install, "_swap_into_place", side_effect=OSError("Claude swap failed")):
            with self.assertRaises(OSError):
                tv_install.install_all(proj, (".agents", ".claude"), source=SRC)

        self.assertEqual(before_agents, tree_sha256(proj / ".agents" / "skills" / "templatevid"))
        self.assertEqual(before_claude, tree_sha256(claude_dst))

    def test_bug02_e_fresh_install_second_platform_fails_cleans_first(self) -> None:
        proj = self.tmp_dir / "bug02-e"
        proj.mkdir()
        real_swap = tv_install._swap_into_place
        calls = {"n": 0}

        def fail_on_second(new: Path, dst: Path) -> None:
            calls["n"] += 1
            if calls["n"] == 2:
                raise OSError("Fresh swap failed on claude")
            real_swap(new, dst)

        with mock.patch.object(tv_install, "_swap_into_place", side_effect=fail_on_second):
            with self.assertRaises(OSError):
                tv_install.install_all(proj, (".agents", ".claude"), source=SRC)

        self.assertFalse((proj / ".agents").exists())
        self.assertFalse((proj / ".claude").exists())


class TestBug03ManifestValidationAndConflicts(_WorkDirTestCase):
    def test_bug03_six_classifications(self) -> None:
        base = self.tmp_dir / "classify"
        self.assertEqual(tv_install.inspect_target(base / "none").kind, "missing")

        foreign = base / "foreign"
        foreign.mkdir(parents=True)
        (foreign / "SKILL.md").write_text("x", encoding="utf-8")
        self.assertEqual(tv_install.inspect_target(foreign).kind, "foreign")

        v1 = base / "v1"
        v1.mkdir()
        (v1 / ".templatevid-install").write_text("1\n", encoding="utf-8")
        self.assertEqual(tv_install.inspect_target(v1).kind, "v1")

        v2 = base / "v2"
        v2.mkdir()
        (v2 / ".templatevid-install").write_text(
            json.dumps({"version": 2, "files": {"SKILL.md": "a" * 64}}),
            encoding="utf-8",
        )
        self.assertEqual(tv_install.inspect_target(v2).kind, "v2")

        for idx, bad_text in enumerate([
            "",
            "2",
            '{"version": 2, "files": {',
            '{"version": true, "files": {}}',
            '{"version": 2, "files": {}}',
            '{"version": 2, "files": {"../evil.md": "' + ("a" * 64) + '"}}',
            '{"version": 2, "files": {"SKILL.md": "not-a-sha256"}}',
            '{"version": 2, "files": {"SKILL.md": "' + ("a" * 64) + '"}, "extra": 1}',
        ]):
            corrupt = base / f"corrupt-{idx}"
            corrupt.mkdir()
            (corrupt / ".templatevid-install").write_text(bad_text, encoding="utf-8")
            self.assertEqual(tv_install.inspect_target(corrupt).kind, "corrupt_manifest", f"case {idx}")

        unsupported = base / "unsupported"
        unsupported.mkdir()
        (unsupported / ".templatevid-install").write_text(
            json.dumps({"version": 3, "files": {"SKILL.md": "a" * 64}}),
            encoding="utf-8",
        )
        self.assertEqual(tv_install.inspect_target(unsupported).kind, "unsupported_version")

    def test_bug03_truncated_or_unsupported_manifest_never_overwrites_even_with_force(self) -> None:
        for label, bad_manifest in [
            ("truncated", '{"version": 2, "files": {'),
            ("unsupported", json.dumps({"version": 99, "files": {"SKILL.md": "b" * 64}})),
        ]:
            proj = self.tmp_dir / f"bad-{label}"
            proj.mkdir()
            res0 = run_installer(proj)
            self.assertEqual(res0.returncode, 0)
            dst = proj / ".agents" / "skills" / "templatevid"
            (dst / "SKILL.md").write_text("USER CUSTOM SKILL CONTENT", encoding="utf-8")
            (dst / ".templatevid-install").write_text(bad_manifest, encoding="utf-8")
            before = tree_sha256(dst)

            for extra in ([], ["--force"]):
                res = run_installer(proj, extra_args=extra)
                self.assertNotEqual(res.returncode, 0)
                self.assertEqual(before, tree_sha256(dst))

    def test_bug03_conflicts_stop_by_default_and_backup_with_force(self) -> None:
        # Scenario 1: Managed file edited by user AND changed in new version
        proj1 = self.tmp_dir / "conflict-both-edited"
        proj1.mkdir()
        self.assertEqual(run_installer(proj1).returncode, 0)
        dst1 = proj1 / ".agents" / "skills" / "templatevid"
        manifest1 = json.loads((dst1 / ".templatevid-install").read_text(encoding="utf-8"))
        # Simulate that SKILL.md came from an older V2 hash while user ALSO modified SKILL.md
        manifest1["files"]["SKILL.md"] = "0" * 64
        (dst1 / ".templatevid-install").write_text(json.dumps(manifest1), encoding="utf-8")
        (dst1 / "SKILL.md").write_text("USER LOCAL EDIT ON OLD V2", encoding="utf-8")
        before1 = tree_sha256(dst1)

        res_block1 = run_installer(proj1)
        self.assertNotEqual(res_block1.returncode, 0)
        self.assertIn("Xung đột", res_block1.stderr + res_block1.stdout)
        self.assertEqual(before1, tree_sha256(dst1))

        res_force1 = run_installer(proj1, extra_args=["--force"])
        self.assertEqual(res_force1.returncode, 0, res_force1.stderr + res_force1.stdout)
        self.assertEqual((dst1 / "SKILL.md").read_bytes(), (SRC / "SKILL.md").read_bytes())
        backups1 = list((proj1 / ".templatevid" / "backups").rglob("SKILL.md"))
        self.assertTrue(any(p.read_text(encoding="utf-8") == "USER LOCAL EDIT ON OLD V2" for p in backups1))

        # Scenario 2: Managed file edited by user AND removed in new version
        proj2 = self.tmp_dir / "conflict-removed-managed"
        proj2.mkdir()
        self.assertEqual(run_installer(proj2).returncode, 0)
        dst2 = proj2 / ".agents" / "skills" / "templatevid"
        manifest2 = json.loads((dst2 / ".templatevid-install").read_text(encoding="utf-8"))
        manifest2["files"]["deprecated-doc.md"] = "1" * 64
        (dst2 / ".templatevid-install").write_text(json.dumps(manifest2), encoding="utf-8")
        (dst2 / "deprecated-doc.md").write_text("USER EDITED DEPRECATED FILE", encoding="utf-8")
        before2 = tree_sha256(dst2)

        res_block2 = run_installer(proj2)
        self.assertNotEqual(res_block2.returncode, 0)
        self.assertEqual(before2, tree_sha256(dst2))

        res_force2 = run_installer(proj2, extra_args=["--force"])
        self.assertEqual(res_force2.returncode, 0, res_force2.stderr + res_force2.stdout)
        self.assertFalse((dst2 / "deprecated-doc.md").exists())
        backups2 = list((proj2 / ".templatevid" / "backups").rglob("deprecated-doc.md"))
        self.assertEqual(len(backups2), 1)
        self.assertEqual(backups2[0].read_text(encoding="utf-8"), "USER EDITED DEPRECATED FILE")

        # Scenario 3: Custom unmanaged file collides with a newly added managed file
        proj3 = self.tmp_dir / "conflict-custom-collision"
        proj3.mkdir()
        self.assertEqual(run_installer(proj3).returncode, 0)
        dst3 = proj3 / ".agents" / "skills" / "templatevid"
        manifest3 = json.loads((dst3 / ".templatevid-install").read_text(encoding="utf-8"))
        del manifest3["files"]["index.md"]
        (dst3 / ".templatevid-install").write_text(json.dumps(manifest3), encoding="utf-8")
        (dst3 / "index.md").write_text("MY PRIVATE INDEX FILE", encoding="utf-8")
        before3 = tree_sha256(dst3)

        res_block3 = run_installer(proj3)
        self.assertNotEqual(res_block3.returncode, 0)
        self.assertEqual(before3, tree_sha256(dst3))

        res_force3 = run_installer(proj3, extra_args=["--force"])
        self.assertEqual(res_force3.returncode, 0, res_force3.stderr + res_force3.stdout)
        self.assertEqual((dst3 / "index.md").read_bytes(), (SRC / "index.md").read_bytes())
        backups3 = list((proj3 / ".templatevid" / "backups").rglob("index.md"))
        self.assertTrue(any(p.read_text(encoding="utf-8") == "MY PRIVATE INDEX FILE" for p in backups3))


class TestBug04PublicZipPackaging(_WorkDirTestCase):
    def test_bug04_public_zip_uses_clean_demo_and_preserves_local_demo_preview(self) -> None:
        reg = samples.skill_profiles()
        _, public_zip = packs.archive("templatevid", reg, True)
        stats = packs.validate_public_zip(public_zip, expect_master=True)
        self.assertEqual(stats["styles"], 239)
        self.assertEqual(stats["references"], 239)

        with zipfile.ZipFile(io.BytesIO(public_zip)) as z:
            demo_bytes = z.read("templatevid/examples/quạ-và-bình-nước.html")
            self.assertEqual(demo_bytes.decode("utf-8"), packs.read(packs.PACK / "demo.html"))
            self.assertNotIn(b"data:audio/", demo_bytes)
            self.assertNotIn(b"data:video/", demo_bytes)

        # Single-skill full archive for Y9O-YpKYCRE must also use clean public demo
        _, y9_zip = packs.archive("Y9O-YpKYCRE", reg, True)
        packs.validate_public_zip(y9_zip, expect_master=False)

        # Local preview helper still returns local demo when present on disk
        local_demo = packs.ROOT / "work" / "review" / "demo.html"
        if local_demo.is_file():
            self.assertEqual(packs.demo_path(), local_demo)
            self.assertEqual(packs.demo_path(allow_local=False), packs.PACK / "demo.html")
            # Explicit local opt-in must be flagged if passed to public validator
            _, local_optin_zip = packs.archive("templatevid", reg, True, include_local_demo=True)
            with self.assertRaises(ValueError):
                packs.validate_public_zip(local_optin_zip, expect_master=True)

    def test_bug04_validator_rejects_bad_entries_without_printing_secret_values(self) -> None:
        reg = samples.skill_profiles()
        _, clean_zip = packs.archive("templatevid", reg, True)

        def mutate_zip(extra_entry: tuple[str, str]) -> bytes:
            buf = io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(clean_zip), "r") as zin, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    if item.filename != extra_entry[0]:
                        zout.writestr(item, zin.read(item.filename))
                zout.writestr(extra_entry[0], extra_entry[1])
            return buf.getvalue()

        fake_token = "sk-" + ("Xy9A" * 8)
        fake_key_header = "-----BEGIN " + "PRIVATE KEY-----"

        bad_cases = [
            ("templatevid/SKILL.md", '<audio src="data:audio/mp4;base64,AAAA"></audio>'),
            ("templatevid/SKILL.md", r"Path: C:\Users\alice\Desktop\secret.txt"),
            ("templatevid/SKILL.md", "Path: /Users/alice/project/file.py"),
            ("templatevid/SKILL.md", f"Key: {fake_key_header}\nMIIBVwIBADANBg=="),
            ("templatevid/SKILL.md", f"Token={fake_token}"),
            ("templatevid/.env", "API_KEY=123"),
            ("templatevid/node_modules/pkg/index.js", "module.exports={}"),
            ("templatevid/work/local.txt", "local"),
            ("templatevid/unexpected-extra.txt", "not allowlisted"),
        ]

        for entry_name, payload in bad_cases:
            bad_bytes = mutate_zip((entry_name, payload))
            with self.assertRaises(ValueError) as ctx:
                packs.validate_public_zip(bad_bytes, expect_master=True)
            err_msg = str(ctx.exception)
            self.assertNotIn(fake_token, err_msg)
            self.assertNotIn("MIIBVwIBADANBg==", err_msg)

    def test_bug04_validator_handles_generic_ci_username_and_blocks_personal_username(self) -> None:
        reg = samples.skill_profiles()
        _, clean_zip = packs.archive("templatevid", reg, True)

        # Generic CI home directory name like /home/runner must not trigger false positives on code/docs
        with mock.patch.object(Path, "home", return_value=Path("/home/runner")):
            packs.validate_public_zip(clean_zip, expect_master=True)

        # Personal username must still be rejected whether standalone or inside a path
        def mutate_skill(payload: str) -> bytes:
            buf = io.BytesIO()
            with zipfile.ZipFile(io.BytesIO(clean_zip), "r") as zin, zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    if item.filename != "templatevid/SKILL.md":
                        zout.writestr(item, zin.read(item.filename))
                zout.writestr("templatevid/SKILL.md", payload)
            return buf.getvalue()

        with mock.patch.object(Path, "home", return_value=Path("/home/ngoth")):
            with self.assertRaises(ValueError):
                packs.validate_public_zip(mutate_skill("built by ngoth locally"), expect_master=True)
            with self.assertRaises(ValueError):
                packs.validate_public_zip(mutate_skill("path /opt/ngoth/secret"), expect_master=True)

        # Generic username inside a path segment must still be rejected
        with mock.patch.object(Path, "home", return_value=Path("/home/runner")):
            with self.assertRaises(ValueError):
                packs.validate_public_zip(mutate_skill("leaked /var/runner/data"), expect_master=True)


class TestA01RelativePathZipPackaging(unittest.TestCase):
    """Regression tests for A01: ZIP packaging must filter by pack-relative paths."""

    @staticmethod
    def _zip_inventory(data: bytes) -> tuple[list[str], dict[str, str]]:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names = z.namelist()
            hashes = {
                name: hashlib.sha256(z.read(name)).hexdigest()
                for name in names
                if not name.endswith("/")
            }
            return names, hashes

    @staticmethod
    def _copy_clean_repo(dst_repo: Path) -> None:
        dst_repo.mkdir(parents=True, exist_ok=True)
        for rel_file in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            shutil.copy2(ROOT / rel_file, dst_repo / rel_file)
        ignore_runtime = shutil.ignore_patterns(
            "__pycache__",
            "*.pyc",
            "*.pyo",
            "node_modules",
            ".templatevid",
            "work",
            "cache",
            "outputs",
            ".git",
        )
        shutil.copytree(ROOT / "app", dst_repo / "app", ignore=ignore_runtime)
        (dst_repo / "skills").mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / "skills" / "index.json", dst_repo / "skills" / "index.json")
        shutil.copytree(
            ROOT / "skills" / "templatevid",
            dst_repo / "skills" / "templatevid",
            ignore=ignore_runtime,
        )

    @staticmethod
    def _archive_suite_for_repo(repo: Path) -> dict[str, bytes]:
        repo_resolved = repo.resolve(strict=True)
        pack_resolved = repo_resolved / "skills" / "templatevid"
        with (
            mock.patch.object(packs, "ROOT", repo_resolved),
            mock.patch.object(packs, "PACK", pack_resolved),
            mock.patch.object(samples, "ROOT", repo_resolved),
        ):
            reg = samples.skill_profiles()
            suite: dict[str, bytes] = {}
            for label, key, full, expect_master in (
                ("master-full", "templatevid", True, True),
                ("master-slim", "templatevid", False, True),
                ("profile-full", "Y9O-YpKYCRE", True, False),
                ("profile-slim", "Y9O-YpKYCRE", False, False),
                ("single-vox", "vox-halftone", False, False),
                ("single-glb", "glb-3d-showcase", False, False),
            ):
                res = packs.archive(key, reg, full)
                assert res is not None, f"archive returned None for {label}"
                _, data = res
                packs.validate_public_zip(data, expect_master=expect_master)
                suite[label] = data
            return suite

    def test_a01_identical_zips_across_parent_dirs_including_work_cache_outputs_vietnamese(self) -> None:
        parent_labels = (
            "normal-parent",
            "work",
            "cache",
            "outputs",
            "Dự án tiếng Việt có dấu",
        )
        with tempfile.TemporaryDirectory(prefix="tv-a01-") as tmp_raw:
            tmp_root = Path(tmp_raw).resolve()
            current_repo = tmp_root / parent_labels[0] / "repo"
            self._copy_clean_repo(current_repo)

            baseline = {
                k: self._zip_inventory(v)
                for k, v in self._archive_suite_for_repo(ROOT).items()
            }
            work_master_zip: bytes | None = None

            for idx, parent_name in enumerate(parent_labels):
                target_repo = tmp_root / parent_name / "repo"
                if idx > 0:
                    target_repo.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(current_repo), str(target_repo))
                    current_repo = target_repo

                suite = self._archive_suite_for_repo(current_repo)
                inventories = {k: self._zip_inventory(v) for k, v in suite.items()}

                for k, inv in inventories.items():
                    self.assertEqual(
                        inv[0],
                        baseline[k][0],
                        f"Entry list differed for {k} under parent {parent_name!r}",
                    )
                    self.assertEqual(
                        inv[1],
                        baseline[k][1],
                        f"File hashes differed for {k} under parent {parent_name!r}",
                    )

                # Verify master ZIP retains demos/LICENSE, licenses, and GLB asset in every parent location
                master_names, master_hashes = inventories["master-full"]
                for req in (
                    "templatevid/demos/LICENSE",
                    "templatevid/demos/glb-3d-showcase/assets/orbital-relay.glb",
                    "templatevid/scripts/core/LICENSE",
                    "templatevid/LICENSE-TemplateVid.txt",
                    "templatevid/LICENSE-explainer-video.txt",
                    "templatevid/THIRD_PARTY_NOTICES.md",
                ):
                    self.assertIn(req, master_names, f"Missing {req} under parent {parent_name!r}")

                with zipfile.ZipFile(io.BytesIO(suite["master-full"])) as z:
                    glb_bytes = z.read("templatevid/demos/glb-3d-showcase/assets/orbital-relay.glb")
                    self.assertTrue(glb_bytes.startswith(b"glTF"))
                    self.assertLess(len(glb_bytes), packs._MAX_GLB_BYTES)
                    self.assertEqual(
                        master_hashes["templatevid/demos/LICENSE"],
                        hashlib.sha256((SRC / "demos" / "LICENSE").read_bytes()).hexdigest(),
                    )
                    self.assertEqual(
                        master_hashes["templatevid/demos/glb-3d-showcase/assets/orbital-relay.glb"],
                        hashlib.sha256(
                            (SRC / "demos" / "glb-3d-showcase" / "assets" / "orbital-relay.glb").read_bytes()
                        ).hexdigest(),
                    )

                if parent_name == "work":
                    work_master_zip = suite["master-full"]
                    # Also verify real subprocess execution under a parent directory named 'work'
                    sub = subprocess.run(
                        [
                            sys.executable,
                            "-B",
                            "-X",
                            "utf8",
                            "-c",
                            (
                                "import sys; sys.path.insert(0, 'app'); "
                                "import packs, samples; "
                                "reg = samples.skill_profiles(); "
                                "_, data = packs.archive('templatevid', reg, True); "
                                "stats = packs.validate_public_zip(data, expect_master=True); "
                                "print(stats['entries'], stats['styles'], stats['references'])"
                            ),
                        ],
                        cwd=str(current_repo),
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                    )
                    self.assertEqual(sub.returncode, 0, sub.stderr + sub.stdout)

            # Extract master ZIP built under 'work' parent and run isolated install
            assert work_master_zip is not None
            extracted = tmp_root / "isolated-extract"
            with zipfile.ZipFile(io.BytesIO(work_master_zip)) as z:
                z.extractall(extracted)
            isolated_proj = tmp_root / "isolated-project"
            isolated_proj.mkdir()
            inst = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    str(extracted / "templatevid" / "install.py"),
                    "--project",
                    str(isolated_proj),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(inst.returncode, 0, inst.stderr + inst.stdout)
            for platform in (".agents", ".claude"):
                inst_root = isolated_proj / platform / "skills" / "templatevid"
                self.assertTrue((inst_root / "demos" / "LICENSE").is_file())
                self.assertEqual(
                    (inst_root / "demos" / "glb-3d-showcase" / "assets" / "orbital-relay.glb").read_bytes(),
                    (SRC / "demos" / "glb-3d-showcase" / "assets" / "orbital-relay.glb").read_bytes(),
                )

    def test_a01_internal_forbidden_files_excluded_and_escaping_links_blocked(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tv-a01-sec-") as tmp_raw:
            tmp_root = Path(tmp_raw).resolve()
            repo = tmp_root / "work" / "repo"
            self._copy_clean_repo(repo)
            pack_dir = repo / "skills" / "templatevid"

            clean_suite = self._archive_suite_for_repo(repo)
            clean_master_inv = self._zip_inventory(clean_suite["master-full"])

            # 1. Inject forbidden segments and extensions INSIDE the pack -> must all be excluded
            forbidden_payloads = {
                pack_dir / "demos" / "work" / "leak.html": "<html>leak</html>",
                pack_dir / "demos" / "cache" / "tmp.json": '{"k": 1}',
                pack_dir / "demos" / "outputs" / "out.html": "<html>out</html>",
                pack_dir / "demos" / "node_modules" / "pkg" / "index.json": '{"x": 1}',
                pack_dir / "demos" / ".env": "SECRET=1",
                pack_dir / "demos" / ".env.json": '{"secret": 1}',
                pack_dir / "demos" / "forbidden.mp4": "not-a-video",
                pack_dir / "demos" / "secret.pem": "dummy-key",
                pack_dir / "scripts" / "work" / "scratch.py": "print(1)\n",
                pack_dir / "scripts" / "cache" / "tmp.json": '{"c": 1}',
                pack_dir / "scripts" / "outputs" / "out.html": "<html>o</html>",
                pack_dir / "scripts" / "node_modules" / "pkg" / "index.js": "module.exports={};\n",
                pack_dir / "scripts" / "__pycache__" / "mod.pyc": "pyc",
                pack_dir / "scripts" / ".env.json": '{"s": 1}',
            }
            for fpath, body in forbidden_payloads.items():
                fpath.parent.mkdir(parents=True, exist_ok=True)
                fpath.write_text(body, encoding="utf-8")

            dirty_suite = self._archive_suite_for_repo(repo)
            dirty_master_inv = self._zip_inventory(dirty_suite["master-full"])
            self.assertEqual(dirty_master_inv, clean_master_inv)

            # 2. Root-escaping links must be blocked
            outside_dir = tmp_root / "outside-secret"
            outside_dir.mkdir()
            outside_html = outside_dir / "secret.html"
            outside_html.write_text("<html>TOP_SECRET</html>", encoding="utf-8")
            outside_md = outside_dir / "secret.md"
            outside_md.write_text("# TOP_SECRET\n", encoding="utf-8")
            outside_glb = outside_dir / "secret.glb"
            outside_glb.write_bytes(b"glTF\x02\x00\x00\x00" + b"\x00" * 16)

            with (
                mock.patch.object(packs, "ROOT", repo),
                mock.patch.object(packs, "PACK", pack_dir),
                mock.patch.object(samples, "ROOT", repo),
            ):
                reg = samples.skill_profiles()

                # Direct outside path reads must always raise ValueError
                with self.assertRaises(ValueError):
                    packs._read_public_source(outside_html)
                with self.assertRaises(ValueError):
                    packs._read_public_bytes(outside_glb)

                # Test real OS file & directory symlinks when privilege allows
                file_link = pack_dir / "demos" / "escape-link.html"
                symlink_supported = False
                try:
                    file_link.symlink_to(outside_html)
                    symlink_supported = True
                except OSError:
                    symlink_supported = False

                if symlink_supported:
                    try:
                        with self.assertRaises(ValueError):
                            packs.archive("templatevid", reg, True)
                    finally:
                        file_link.unlink(missing_ok=True)

                    dir_link = pack_dir / "demos" / "escape-dir"
                    dir_link.symlink_to(outside_dir, target_is_directory=True)
                    try:
                        with self.assertRaises(ValueError):
                            packs.archive("templatevid", reg, True)
                    finally:
                        dir_link.unlink(missing_ok=True)

                    # Escaping symlink in references/ must block single-skill archive too
                    ref_target = pack_dir / "references" / "vox-halftone.md"
                    orig_ref_bytes = ref_target.read_bytes()
                    ref_target.unlink()
                    ref_target.symlink_to(outside_md)
                    try:
                        with self.assertRaises(ValueError):
                            packs.archive("vox-halftone", reg, False)
                    finally:
                        ref_target.unlink(missing_ok=True)
                        ref_target.write_bytes(orig_ref_bytes)

                # On Windows, NTFS directory junction works without admin privileges and must be blocked
                if sys.platform == "win32":
                    for parent_sub in ("demos", "scripts"):
                        junc = pack_dir / parent_sub / "escape-junction"
                        mk = subprocess.run(
                            ["cmd", "/c", "mklink", "/J", str(junc), str(outside_dir)],
                            capture_output=True,
                            text=True,
                        )
                        self.assertEqual(mk.returncode, 0, mk.stderr + mk.stdout)
                        try:
                            with self.assertRaises(ValueError):
                                packs.archive("templatevid", reg, True)
                        finally:
                            subprocess.run(["cmd", "/c", "rmdir", str(junc)], check=False)

                # Simulated symlink escape (cross-platform guard even when OS denies file symlinks)
                fake_escape = pack_dir / "demos" / "fake-escape.html"
                fake_escape.write_text("<html>placeholder</html>", encoding="utf-8")
                orig_is_symlink = Path.is_symlink
                orig_resolve = Path.resolve

                def _fake_is_symlink(self_path: Path) -> bool:
                    if self_path == fake_escape:
                        return True
                    return orig_is_symlink(self_path)

                def _fake_resolve(self_path: Path, strict: bool = False) -> Path:
                    if self_path == fake_escape:
                        return outside_html
                    return orig_resolve(self_path, strict=strict)

                try:
                    with (
                        mock.patch.object(Path, "is_symlink", _fake_is_symlink),
                        mock.patch.object(Path, "resolve", _fake_resolve),
                    ):
                        with self.assertRaises(ValueError):
                            packs.archive("templatevid", reg, True)
                        with self.assertRaises(ValueError):
                            packs._read_public_source(fake_escape)
                finally:
                    fake_escape.unlink(missing_ok=True)

                # Simulated symlink escape on a reference file must also block single-skill archive
                vox_ref = pack_dir / "references" / "vox-halftone.md"

                def _fake_ref_symlink(self_path: Path) -> bool:
                    if self_path == vox_ref:
                        return True
                    return orig_is_symlink(self_path)

                def _fake_ref_resolve(self_path: Path, strict: bool = False) -> Path:
                    if self_path == vox_ref:
                        return outside_md
                    return orig_resolve(self_path, strict=strict)

                with (
                    mock.patch.object(Path, "is_symlink", _fake_ref_symlink),
                    mock.patch.object(Path, "resolve", _fake_ref_resolve),
                ):
                    with self.assertRaises(ValueError):
                        packs.archive("vox-halftone", reg, False)


class TestA02SelfContainedSkillAndNotices(unittest.TestCase):
    """Regression tests for A02: self-contained Skill notices, anti-drift, and instruction-only individual ZIPs."""

    @staticmethod
    def _expected_notice_hashes() -> dict[str, str]:
        return {
            "LICENSE-TemplateVid.txt": hashlib.sha256((ROOT / "LICENSE").read_bytes()).hexdigest(),
            "THIRD_PARTY_NOTICES.md": hashlib.sha256((ROOT / "THIRD_PARTY_NOTICES.md").read_bytes()).hexdigest(),
            "LICENSE-explainer-video.txt": hashlib.sha256((SRC / "LICENSE").read_bytes()).hexdigest(),
        }

    def _assert_notice_files(self, folder: Path, expected_hashes: dict[str, str]) -> None:
        for fname, expected_sha in expected_hashes.items():
            target = folder / fname
            self.assertTrue(target.is_file(), f"Missing {fname} in {folder}")
            actual_sha = hashlib.sha256(target.read_bytes()).hexdigest()
            self.assertEqual(actual_sha, expected_sha, f"Hash mismatch for {fname} in {folder}")

    def _assert_demos_init_with_notices(
        self,
        demos_py: Path,
        work_dir: Path,
        prefix: str,
        expected_hashes: dict[str, str],
    ) -> None:
        chk = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(demos_py), "check"],
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(chk.returncode, 0, chk.stderr + chk.stdout)
        self.assertIn("OK 239", chk.stdout)

        for tid, expected_html, expected_json in (
            ("san-khau-giay", "index.html", "project.json"),
            ("macbook-3d-showcase", "titan.html", "titan.json"),
        ):
            out_dir = work_dir / f"{prefix}-{tid}"
            res = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    str(demos_py),
                    "init",
                    tid,
                    "--out",
                    str(out_dir),
                ],
                cwd=str(work_dir),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            self.assertTrue((out_dir / expected_html).is_file(), f"Missing {expected_html} for {tid}")
            self.assertTrue((out_dir / expected_json).is_file(), f"Missing {expected_json} for {tid}")
            self.assertTrue((out_dir / "README.md").is_file(), f"Missing README.md for {tid}")
            self._assert_notice_files(out_dir, expected_hashes)

    def test_a02_synced_notices_and_anti_drift_enforcement(self) -> None:
        root_lic = (ROOT / "LICENSE").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        skill_lic = (SRC / "LICENSE-TemplateVid.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        self.assertEqual(root_lic, skill_lic)

        root_notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        skill_notices = (SRC / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        self.assertEqual(root_notices, skill_notices)

        for marker in ("Bihn29", "Crazy Mei", "Mã nguồn", "Tài sản", "Phông chữ", "Dữ liệu"):
            self.assertIn(marker, root_notices)

        ev_lic = (SRC / "LICENSE").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        self.assertIn("Crazy Mei", ev_lic)
        self.assertEqual((SRC / "demos" / "LICENSE").read_text(encoding="utf-8-sig").replace("\r\n", "\n"), ev_lic)
        self.assertEqual(
            (SRC / "scripts" / "core" / "LICENSE").read_text(encoding="utf-8-sig").replace("\r\n", "\n"),
            ev_lic,
        )

        # Negative drift tests on an isolated repo copy
        with tempfile.TemporaryDirectory(prefix="tv-a02-drift-") as tmp_raw:
            repo = Path(tmp_raw).resolve() / "repo"
            TestA01RelativePathZipPackaging._copy_clean_repo(repo)
            pack_dir = repo / "skills" / "templatevid"

            with (
                mock.patch.object(packs, "ROOT", repo),
                mock.patch.object(packs, "PACK", pack_dir),
                mock.patch.object(samples, "ROOT", repo),
            ):
                reg = samples.skill_profiles()

                # 1. Drift in LICENSE-TemplateVid.txt must fail packager & installer
                orig_lic_bytes = (pack_dir / "LICENSE-TemplateVid.txt").read_bytes()
                (pack_dir / "LICENSE-TemplateVid.txt").write_text(skill_lic + "\nDRIFT\n", encoding="utf-8")
                with self.assertRaises(ValueError) as ctx_lic:
                    packs.archive("templatevid", reg, True)
                self.assertIn("drift", str(ctx_lic.exception).lower())
                with self.assertRaises(SystemExit) as ctx_inst_lic:
                    tv_install.validate_source(pack_dir)
                self.assertIn("lệch", str(ctx_inst_lic.exception).lower())
                (pack_dir / "LICENSE-TemplateVid.txt").write_bytes(orig_lic_bytes)

                # 2. Drift in THIRD_PARTY_NOTICES.md must fail packager & installer
                (pack_dir / "THIRD_PARTY_NOTICES.md").write_text(skill_notices + "\nDRIFT\n", encoding="utf-8")
                with self.assertRaises(ValueError) as ctx_not:
                    packs.archive("vox-halftone", reg, False)
                self.assertIn("drift", str(ctx_not.exception).lower())
                with self.assertRaises(SystemExit) as ctx_inst_not:
                    tv_install.validate_source(pack_dir)
                self.assertIn("lệch", str(ctx_inst_not.exception).lower())

    def test_a02_zip_no_duplication_and_single_zip_instruction_only(self) -> None:
        expected_hashes = self._expected_notice_hashes()
        reg = samples.skill_profiles()

        # Master ZIP: no duplicate root LICENSE, exact synced notices once each
        for full in (True, False):
            _, master_bytes = packs.archive("templatevid", reg, full)
            packs.validate_public_zip(master_bytes, expect_master=True)
            with zipfile.ZipFile(io.BytesIO(master_bytes)) as z:
                names = z.namelist()
                self.assertEqual(len(names), len(set(names)))
                self.assertNotIn("templatevid/LICENSE", names)
                for fname, expected_sha in expected_hashes.items():
                    self.assertIn(f"templatevid/{fname}", names)
                    self.assertEqual(
                        hashlib.sha256(z.read(f"templatevid/{fname}")).hexdigest(),
                        expected_sha,
                    )

        # Individual ZIPs: clearly marked instruction-only, carry notices, no scripts/demos, no duplicate LICENSE
        for key, full, expect_ev_lic in (
            ("Y9O-YpKYCRE", True, True),
            ("Y9O-YpKYCRE", False, False),
            ("vox-halftone", False, True),
            ("macbook-3d-showcase", False, True),
        ):
            name, single_bytes = packs.archive(key, reg, full)
            packs.validate_public_zip(single_bytes, expect_master=False)
            prefix = f"{name}/"
            with zipfile.ZipFile(io.BytesIO(single_bytes)) as z:
                names = z.namelist()
                self.assertEqual(len(names), len(set(names)))
                self.assertIn(prefix + "SKILL.md", names)
                self.assertIn(prefix + "README.md", names)
                self.assertIn(prefix + "LICENSE-TemplateVid.txt", names)
                self.assertIn(prefix + "THIRD_PARTY_NOTICES.md", names)
                self.assertNotIn(prefix + "LICENSE", names)
                self.assertFalse(any(n.startswith((prefix + "scripts/", prefix + "demos/")) for n in names))
                readme_lc = z.read(prefix + "README.md").decode("utf-8-sig").lower()
                self.assertIn("instruction-only", readme_lc)
                self.assertIn("chỉ chứa tài liệu hướng dẫn", readme_lc)
                self.assertEqual(
                    hashlib.sha256(z.read(prefix + "LICENSE-TemplateVid.txt")).hexdigest(),
                    expected_hashes["LICENSE-TemplateVid.txt"],
                )
                self.assertEqual(
                    hashlib.sha256(z.read(prefix + "THIRD_PARTY_NOTICES.md")).hexdigest(),
                    expected_hashes["THIRD_PARTY_NOTICES.md"],
                )
                if expect_ev_lic:
                    self.assertIn(prefix + "LICENSE-explainer-video.txt", names)
                    self.assertEqual(
                        hashlib.sha256(z.read(prefix + "LICENSE-explainer-video.txt")).hexdigest(),
                        expected_hashes["LICENSE-explainer-video.txt"],
                    )

    def test_a02_install_and_init_from_repo_skill_only_and_master_zip(self) -> None:
        expected_hashes = self._expected_notice_hashes()
        with tempfile.TemporaryDirectory(prefix="tv-a02-self-") as tmp_raw:
            tmp_root = Path(tmp_raw).resolve()

            # 1. From full repo
            repo_proj = tmp_root / "proj-from-repo"
            repo_proj.mkdir()
            r1 = run_installer(repo_proj, installer_path=INSTALLER)
            self.assertEqual(r1.returncode, 0, r1.stderr + r1.stdout)
            self._assert_demos_init_with_notices(SRC / "scripts" / "demos.py", repo_proj, "direct-repo", expected_hashes)
            for plat in (".agents", ".claude"):
                sdir = repo_proj / plat / "skills" / "templatevid"
                self._assert_notice_files(sdir, expected_hashes)
                self._assert_demos_init_with_notices(
                    sdir / "scripts" / "demos.py", repo_proj, f"repo-{plat.lstrip('.')}", expected_hashes
                )

            # 2. From skill-only standalone copy (NO outer repo LICENSE / THIRD_PARTY_NOTICES.md)
            skill_only = tmp_root / "skill-only-drop" / "templatevid"
            shutil.copytree(
                SRC,
                skill_only,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "node_modules", ".templatevid"),
            )
            self.assertFalse((skill_only.parent.parent / "LICENSE").exists())
            self.assertFalse((skill_only.parent.parent / "THIRD_PARTY_NOTICES.md").exists())

            so_proj = tmp_root / "proj-from-skill-only"
            so_proj.mkdir()
            self._assert_demos_init_with_notices(
                skill_only / "scripts" / "demos.py", so_proj, "direct-skill-only", expected_hashes
            )
            r2 = run_installer(so_proj, installer_path=skill_only / "install.py")
            self.assertEqual(r2.returncode, 0, r2.stderr + r2.stdout)
            for plat in (".agents", ".claude"):
                sdir = so_proj / plat / "skills" / "templatevid"
                self._assert_notice_files(sdir, expected_hashes)
                self._assert_demos_init_with_notices(
                    sdir / "scripts" / "demos.py", so_proj, f"skill-only-{plat.lstrip('.')}", expected_hashes
                )

            # Negative check: missing notice inside skill-only copy fails installer, demos check, and demos init
            broken_skill = tmp_root / "broken-skill-only" / "templatevid"
            shutil.copytree(skill_only, broken_skill)
            (broken_skill / "THIRD_PARTY_NOTICES.md").unlink()
            broken_proj = tmp_root / "proj-broken"
            broken_proj.mkdir()
            r_bad_inst = run_installer(broken_proj, installer_path=broken_skill / "install.py")
            self.assertNotEqual(r_bad_inst.returncode, 0)
            r_bad_chk = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(broken_skill / "scripts" / "demos.py"), "check"],
                cwd=str(broken_proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_bad_chk.returncode, 0)
            r_bad_init = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    str(broken_skill / "scripts" / "demos.py"),
                    "init",
                    "san-khau-giay",
                    "--out",
                    str(broken_proj / "bad-out"),
                ],
                cwd=str(broken_proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_bad_init.returncode, 0)
            self.assertFalse((broken_proj / "bad-out").exists())

            # 3. From master ZIP extracted
            reg = samples.skill_profiles()
            _, master_bytes = packs.archive("templatevid", reg, True)
            packs.validate_public_zip(master_bytes, expect_master=True)
            zip_extract = tmp_root / "master-zip-extracted"
            with zipfile.ZipFile(io.BytesIO(master_bytes)) as z:
                z.extractall(zip_extract)
            zip_skill = zip_extract / "templatevid"
            zip_proj = tmp_root / "proj-from-master-zip"
            zip_proj.mkdir()
            self._assert_demos_init_with_notices(
                zip_skill / "scripts" / "demos.py", zip_proj, "direct-zip", expected_hashes
            )
            r3 = run_installer(zip_proj, installer_path=zip_skill / "install.py")
            self.assertEqual(r3.returncode, 0, r3.stderr + r3.stdout)
            for plat in (".agents", ".claude"):
                sdir = zip_proj / plat / "skills" / "templatevid"
                self._assert_notice_files(sdir, expected_hashes)
                self._assert_demos_init_with_notices(
                    sdir / "scripts" / "demos.py", zip_proj, f"zip-{plat.lstrip('.')}", expected_hashes
                )

    def test_first_time_ux_errors_and_cp1252_stdio(self) -> None:
        """First-time CLI/installer failures print clean Vietnamese guidance without raw tracebacks."""
        with tempfile.TemporaryDirectory(prefix="tv-ux-") as td:
            tmp_root = Path(td)

            # 1. Missing --project directory -> clean message, no Traceback
            missing_dir = tmp_root / "khong-ton-tai"
            r_missing = run_installer(missing_dir)
            self.assertNotEqual(r_missing.returncode, 0)
            self.assertIn("không tồn tại", r_missing.stderr + r_missing.stdout)
            self.assertNotIn("Traceback", r_missing.stderr + r_missing.stdout)

            # 2. --project points to a file -> clean message, no Traceback
            not_a_dir = tmp_root / "la-tep.txt"
            not_a_dir.write_text("x", encoding="utf-8")
            r_file = run_installer(not_a_dir)
            self.assertNotEqual(r_file.returncode, 0)
            self.assertIn("phải là thư mục", r_file.stderr + r_file.stdout)
            self.assertNotIn("Traceback", r_file.stderr + r_file.stdout)

            # 3. run.py find works without -X utf8 even when PYTHONIOENCODING=cp1252
            run_py = SRC / "scripts" / "run.py"
            env_cp = dict(os.environ)
            env_cp["PYTHONIOENCODING"] = "cp1252"
            r_cp = subprocess.run(
                [sys.executable, "-B", str(run_py), "find", "sân khấu giấy", "--limit", "2"],
                cwd=str(tmp_root),
                env=env_cp,
                capture_output=True,
            )
            self.assertEqual(r_cp.returncode, 0, r_cp.stderr.decode("utf-8", "replace"))
            self.assertIn("san-khau-giay", r_cp.stdout.decode("utf-8", "replace"))

            # 4. run.py check on fresh project fails cleanly with setup guidance and does not pollute .templatevid/
            fresh_proj = tmp_root / "Dự án mới tinh"
            fresh_proj.mkdir()
            r_chk = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(run_py), "check"],
                cwd=str(fresh_proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_chk.returncode, 0)
            self.assertIn("Chưa có thư viện dựng", r_chk.stderr + r_chk.stdout)
            self.assertIn("setup", r_chk.stderr + r_chk.stdout)
            self.assertFalse((fresh_proj / ".templatevid").exists())

            # 5. run.py check with missing PATH tools reports clearly and does not create .templatevid/
            env_no_tools = dict(os.environ)
            env_no_tools["PATH"] = str(Path(sys.executable).parent)
            r_deps = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(run_py), "check"],
                cwd=str(fresh_proj),
                env=env_no_tools,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_deps.returncode, 0)
            self.assertIn("Cần bổ sung", r_deps.stderr + r_deps.stdout)
            self.assertFalse((fresh_proj / ".templatevid").exists())

            # 6. run.py setup offline with empty cache fails cleanly without Python Traceback
            env_off = dict(os.environ)
            env_off["npm_config_offline"] = "true"
            r_off = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(run_py), "setup"],
                cwd=str(fresh_proj),
                env=env_off,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_off.returncode, 0)
            combined_off = r_off.stderr + r_off.stdout
            self.assertIn("npm ci", combined_off)
            self.assertNotIn("Traceback", combined_off)


class TestA08InstallDoctorUpdateUninstall(unittest.TestCase):
    """A08 acceptance tests: doctor, offline setup, update diff, safe uninstall, permissions, and recovery."""

    def test_a08_doctor_read_only_and_diagnostics(self) -> None:
        run_py = SRC / "scripts" / "run.py"
        with tempfile.TemporaryDirectory(prefix="tv-a08-doc-") as td:
            proj = Path(td) / "Dự án sạch A08"
            proj.mkdir()

            # 1. Clean project doctor via run.py and install.py --doctor: strictly read-only
            r_doc = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(run_py), "doctor", "--project", str(proj), "--json"],
                cwd=str(proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_doc.returncode, 0, r_doc.stderr + r_doc.stdout)
            doc = json.loads(r_doc.stdout)
            self.assertTrue(doc["ok"])
            self.assertTrue(doc["prerequisitesOk"])
            self.assertFalse(doc["readyToRender"])
            for key in (
                "python",
                "node",
                "npm",
                "ffmpeg",
                "ffprobe",
                "browser",
                "renderDeps",
                "fonts",
                "writePermission",
                "diskSpace",
                "installs",
            ):
                self.assertIn(key, doc["checks"], f"Missing doctor check: {key}")
            self.assertEqual(doc["checks"]["renderDeps"]["status"], "warn")
            self.assertEqual(doc["checks"]["writePermission"]["status"], "ok")
            self.assertEqual(doc["checks"]["diskSpace"]["status"], "ok")
            self.assertEqual(list(proj.iterdir()), [], "doctor must not create any files or .templatevid/")

            # Via install.py --doctor (human-readable & JSON)
            r_inst_doc = run_installer(proj, extra_args=["--doctor"])
            self.assertEqual(r_inst_doc.returncode, 0, r_inst_doc.stderr + r_inst_doc.stdout)
            self.assertIn("TemplateVid Doctor", r_inst_doc.stdout)
            self.assertEqual(list(proj.iterdir()), [])

            # 2. Missing PATH tools -> exit 1, reports missing tools, still read-only
            env_no_tools = dict(os.environ)
            env_no_tools["PATH"] = str(Path(sys.executable).parent)
            r_miss = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(run_py), "doctor", "--project", str(proj), "--json"],
                cwd=str(proj),
                env=env_no_tools,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_miss.returncode, 1)
            miss_doc = json.loads(r_miss.stdout)
            self.assertFalse(miss_doc["ok"])
            self.assertFalse(miss_doc["prerequisitesOk"])
            self.assertEqual(miss_doc["checks"]["node"]["status"], "fail")
            self.assertEqual(miss_doc["checks"]["ffmpeg"]["status"], "fail")
            self.assertEqual(list(proj.iterdir()), [])

            # 3. Missing directory / low disk / write permission denied via unit-level doctor checks
            sys.path.insert(0, str(SRC / "scripts"))
            import run as tv_run  # noqa: E402

            missing_rep = tv_run.run_doctor(proj / "khong-ton-tai", base=SRC)
            self.assertFalse(missing_rep["ok"])
            self.assertEqual(missing_rep["checks"]["writePermission"]["status"], "fail")

            DiskUsage = shutil._ntuple_diskusage
            with mock.patch("shutil.disk_usage", return_value=DiskUsage(10**9, 950 * 1024 * 1024, 50 * 1024 * 1024)):
                low_disk = tv_run.run_doctor(proj, base=SRC)
            self.assertFalse(low_disk["ok"])
            self.assertEqual(low_disk["checks"]["diskSpace"]["status"], "fail")

            with mock.patch.object(Path, "write_text", side_effect=PermissionError(13, "Permission denied")):
                no_perm = tv_run.run_doctor(proj, base=SRC)
            self.assertFalse(no_perm["ok"])
            self.assertEqual(no_perm["checks"]["writePermission"]["status"], "fail")

    def test_a08_offline_setup_and_browser_guard(self) -> None:
        run_py = SRC / "scripts" / "run.py"
        render_cjs = SRC / "scripts" / "render.cjs"
        node_exe = shutil.which("node")
        self.assertIsNotNone(node_exe)
        with tempfile.TemporaryDirectory(prefix="tv-a08-off-") as td:
            tmp_root = Path(td)
            proj = tmp_root / "offline-proj"
            proj.mkdir()
            empty_cache = tmp_root / "empty-cache"
            empty_cache.mkdir()

            # 1. Non-existent --cache-dir fails cleanly without creating node_modules
            r_bad_cache = subprocess.run(
                [
                    sys.executable, "-B", "-X", "utf8", str(run_py),
                    "setup", "--offline", "--cache-dir", str(tmp_root / "missing-cache"),
                ],
                cwd=str(proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_bad_cache.returncode, 0)
            self.assertIn("không tồn tại", r_bad_cache.stderr + r_bad_cache.stdout)
            self.assertNotIn("Traceback", r_bad_cache.stderr + r_bad_cache.stdout)

            # 2. Empty offline npm cache fails cleanly without Traceback or partial node_modules
            r_empty = subprocess.run(
                [
                    sys.executable, "-B", "-X", "utf8", str(run_py),
                    "setup", "--offline", "--cache-dir", str(empty_cache),
                ],
                cwd=str(proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_empty.returncode, 0)
            comb = r_empty.stderr + r_empty.stdout
            self.assertIn("--offline", comb)
            self.assertNotIn("Traceback", comb)
            self.assertFalse((proj / ".templatevid" / "node_modules").exists())

            # 3. render.cjs setup-offline NEVER invokes playwright download when browser is missing
            stub_root = tmp_root / "stub-tv"
            pw_dir = stub_root / "node_modules" / "playwright-core"
            pw_dir.mkdir(parents=True)
            marker_dl = stub_root / "downloaded.txt"
            (pw_dir / "cli.js").write_text(
                f"require('fs').writeFileSync({json.dumps(str(marker_dl))}, 'downloaded');\n",
                encoding="utf-8",
            )
            (pw_dir / "index.js").write_text(
                "exports.chromium = { launch: async () => { throw new Error('no browser'); } };\n",
                encoding="utf-8",
            )
            r_off_nobrowser = subprocess.run(
                [node_exe, str(render_cjs), str(stub_root), "setup-offline"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(r_off_nobrowser.returncode, 0)
            self.assertIn("ngoại tuyến", r_off_nobrowser.stderr + r_off_nobrowser.stdout)
            self.assertFalse(marker_dl.exists(), "setup-offline must never download Chromium")

            # 4. render.cjs setup-offline succeeds offline when browser launches
            (pw_dir / "index.js").write_text(
                "exports.chromium = { launch: async () => ({ version: () => '159.0-stub', close: async () => {} }) };\n",
                encoding="utf-8",
            )
            r_off_ok = subprocess.run(
                [node_exe, str(render_cjs), str(stub_root), "setup-offline"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_off_ok.returncode, 0, r_off_ok.stderr + r_off_ok.stdout)
            self.assertIn("OK · Chromium 159.0-stub", r_off_ok.stdout)

            # 5. run.py setup --offline succeeds completely offline when pinned node_modules + browser are ready
            expected_deps = json.loads((SRC / "scripts" / "package.json").read_text(encoding="utf-8"))["dependencies"]
            ready_proj = tmp_root / "offline-ready-proj"
            ready_tv = ready_proj / ".templatevid"
            for pkg_name, pkg_ver in expected_deps.items():
                pdir = ready_tv / "node_modules" / pkg_name
                pdir.mkdir(parents=True, exist_ok=True)
                (pdir / "package.json").write_text(json.dumps({"name": pkg_name, "version": pkg_ver}), encoding="utf-8")
            (ready_tv / "node_modules" / "playwright-core" / "index.js").write_text(
                "exports.chromium = { launch: async () => ({ version: () => '159.0-offline', close: async () => {} }) };\n",
                encoding="utf-8",
            )
            r_ready_off = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(run_py), "setup", "--offline"],
                cwd=str(ready_proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_ready_off.returncode, 0, r_ready_off.stderr + r_ready_off.stdout)
            self.assertIn("OK · Chromium 159.0-offline", r_ready_off.stdout)

    def test_a08_update_diff_interrupted_recovery_and_permission_error(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tv-a08-upd-") as td:
            tmp_root = Path(td)
            proj = tmp_root / "proj-update"
            proj.mkdir()

            # 1. --diff on fresh project is read-only and reports install plan
            r_diff0 = run_installer(proj, extra_args=["--diff", "--json"])
            self.assertEqual(r_diff0.returncode, 0, r_diff0.stderr + r_diff0.stdout)
            d0 = json.loads(r_diff0.stdout)
            self.assertTrue(d0["ok"])
            self.assertTrue(d0["hasChanges"])
            self.assertEqual(d0["platforms"][".agents"]["action"], "install")
            self.assertGreater(d0["platforms"][".agents"]["counts"]["added"], 700)
            self.assertEqual(list(proj.iterdir()), [], "--diff must be strictly read-only")

            # 2. --update on empty project refuses cleanly without mutating disk
            r_upd0 = run_installer(proj, extra_args=["--update"])
            self.assertNotEqual(r_upd0.returncode, 0)
            self.assertIn("Chưa có bản cài", r_upd0.stderr + r_upd0.stdout)
            self.assertEqual(list(proj.iterdir()), [])

            # 3. Prepare source v1 and install
            src_v1 = tmp_root / "src-v1"
            shutil.copytree(SRC, src_v1, ignore=shutil.ignore_patterns(*tv_install.IGNORE_PATTERNS))
            r_i1 = run_installer(proj, installer_path=src_v1 / "install.py")
            self.assertEqual(r_i1.returncode, 0, r_i1.stderr + r_i1.stdout)

            # Add custom file + modify index.md (unchanged in v2) + create leftover interrupted stage & sibling skill
            agents_skill = proj / ".agents" / "skills" / "templatevid"
            (agents_skill / "ghi-chu-rieng.txt").write_text("rieng-tu", encoding="utf-8")
            (agents_skill / "index.md").write_text("# modified locally\n", encoding="utf-8")
            stale_stage = proj / ".agents" / "skills" / ".templatevid-stage-aborted123"
            stale_stage.mkdir()
            (stale_stage / "partial.tmp").write_text("half", encoding="utf-8")
            sibling = proj / ".agents" / "skills" / "other-skill"
            sibling.mkdir()
            (sibling / "SKILL.md").write_text("keep sibling", encoding="utf-8")

            # Doctor detects leftover stage
            r_doc_stale = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(SRC / "scripts" / "run.py"), "doctor", "--project", str(proj), "--json"],
                cwd=str(proj),
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_doc_stale.returncode, 0)
            stale_doc = json.loads(r_doc_stale.stdout)
            self.assertIn(".agents/skills/.templatevid-stage-aborted123", stale_doc["checks"]["installs"]["leftoverStages"])

            # Prepare source v2 (edits SKILL.md, adds a guide file)
            src_v2 = tmp_root / "src-v2"
            shutil.copytree(src_v1, src_v2)
            (src_v2 / "SKILL.md").write_text(
                (src_v2 / "SKILL.md").read_text(encoding="utf-8") + "\n<!-- v2-update -->\n",
                encoding="utf-8",
            )
            (src_v2 / "guides" / "a08-extra.md").write_text("# extra\n", encoding="utf-8")

            # 4. --diff against v2 shows exact +1 added, ~1 updated, preserves custom/modified, read-only
            r_diff2 = run_installer(proj, installer_path=src_v2 / "install.py", extra_args=["--diff", "--json"])
            self.assertEqual(r_diff2.returncode, 0, r_diff2.stderr + r_diff2.stdout)
            d2 = json.loads(r_diff2.stdout)
            ag = d2["platforms"][".agents"]
            self.assertEqual(ag["action"], "update")
            self.assertIn("guides/a08-extra.md", ag["added"])
            self.assertIn("SKILL.md", ag["updated"])
            self.assertIn("ghi-chu-rieng.txt", ag["preserveCustom"])
            self.assertIn("index.md", ag["preserveModified"])
            self.assertEqual(ag["conflicts"], [])
            self.assertTrue(stale_stage.exists(), "--diff must not clean or mutate disk")

            # 5. --update applies v2, cleans stale stage, preserves user files & sibling skill
            r_upd2 = run_installer(proj, installer_path=src_v2 / "install.py", extra_args=["--update", "--json"])
            self.assertEqual(r_upd2.returncode, 0, r_upd2.stderr + r_upd2.stdout)
            u2 = json.loads(r_upd2.stdout)
            self.assertTrue(u2["ok"])
            self.assertEqual(u2["results"][".agents"], "updated")
            self.assertFalse(stale_stage.exists(), "stale interrupted-install stage must be cleaned")
            self.assertEqual((sibling / "SKILL.md").read_text(encoding="utf-8"), "keep sibling")
            self.assertEqual((agents_skill / "ghi-chu-rieng.txt").read_text(encoding="utf-8"), "rieng-tu")
            self.assertEqual((agents_skill / "index.md").read_text(encoding="utf-8"), "# modified locally\n")
            self.assertIn("<!-- v2-update -->", (agents_skill / "SKILL.md").read_text(encoding="utf-8"))

            # 6. Conflict check in --diff reports conflict clearly (exit 1) without mutating disk
            (agents_skill / "SKILL.md").write_text("# user edit conflict\n", encoding="utf-8")
            src_v3 = tmp_root / "src-v3"
            shutil.copytree(src_v2, src_v3)
            (src_v3 / "SKILL.md").write_text(
                (src_v3 / "SKILL.md").read_text(encoding="utf-8") + "\n<!-- v3-conflict -->\n",
                encoding="utf-8",
            )
            r_diff_c = run_installer(proj, installer_path=src_v3 / "install.py", extra_args=["--diff", "--json"])
            self.assertEqual(r_diff_c.returncode, 1)
            dc = json.loads(r_diff_c.stdout)
            self.assertTrue(dc["hasConflicts"])
            self.assertEqual(dc["platforms"][".agents"]["action"], "conflict")
            self.assertIn("SKILL.md", dc["platforms"][".agents"]["conflicts"])

            # 7. Permission error in install.main prints clean Vietnamese message without raw traceback
            with mock.patch.object(tv_install, "install_all", side_effect=PermissionError(13, "Access denied")):
                with self.assertRaises(SystemExit) as cm:
                    tv_install.main(["--project", str(proj)])
            self.assertIn("Không có quyền ghi", str(cm.exception))

    def test_a08_uninstall_managed_only_preserves_user_and_siblings(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tv-a08-uninst-") as td:
            tmp_root = Path(td)
            proj = tmp_root / "proj-uninstall"
            proj.mkdir()

            # Install cleanly
            r_inst = run_installer(proj)
            self.assertEqual(r_inst.returncode, 0, r_inst.stderr + r_inst.stdout)

            # Seed sibling skills, sibling configs, local shortcut, backups, outputs, custom & edited files
            sibling_skill = proj / ".agents" / "skills" / "other-skill"
            sibling_skill.mkdir(parents=True)
            (sibling_skill / "SKILL.md").write_text("other skill data", encoding="utf-8")
            (proj / ".claude" / "CLAUDE.md").write_text("# user claude rules\n", encoding="utf-8")
            (proj / "Mo-TemplateVid.lnk").write_bytes(b"local-shortcut")
            (proj / "outputs" / "demo").mkdir(parents=True)
            (proj / "outputs" / "demo" / "video.mp4").write_bytes(b"mp4-bytes")
            (proj / ".templatevid" / "backups" / "keep-me").mkdir(parents=True)
            (proj / ".templatevid" / "backups" / "keep-me" / "note.txt").write_text("backup", encoding="utf-8")

            agents_tv = proj / ".agents" / "skills" / "templatevid"
            claude_tv = proj / ".claude" / "skills" / "templatevid"
            (agents_tv / "my-custom.md").write_text("do not delete", encoding="utf-8")
            (agents_tv / "SKILL.md").write_text("user edited SKILL.md", encoding="utf-8")

            # 1. Dry-run uninstall reports counts & preserved files without deleting anything
            before_agents = tree_sha256(agents_tv)
            r_dry = run_installer(proj, extra_args=["--uninstall", "--dry-run", "--json"])
            self.assertEqual(r_dry.returncode, 0, r_dry.stderr + r_dry.stdout)
            dry_doc = json.loads(r_dry.stdout)
            self.assertTrue(dry_doc["ok"])
            self.assertIn("my-custom.md", dry_doc["platforms"][".agents"]["preserveCustom"])
            self.assertIn("SKILL.md", dry_doc["platforms"][".agents"]["preserveModified"])
            self.assertEqual(tree_sha256(agents_tv), before_agents)

            # 2. Real uninstall removes ONLY unmodified managed files, preserves custom/modified & all siblings
            r_un = run_installer(proj, extra_args=["--uninstall", "--json"])
            self.assertEqual(r_un.returncode, 0, r_un.stderr + r_un.stdout)
            un_doc = json.loads(r_un.stdout)
            self.assertTrue(un_doc["ok"])
            self.assertFalse(claude_tv.exists(), "Unmodified .claude/skills/templatevid should be removed completely")
            self.assertFalse((proj / ".claude" / "skills").exists(), "Empty .claude/skills should be pruned")
            self.assertEqual((proj / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"), "# user claude rules\n")

            # Inside .agents/skills/templatevid: only user's custom + edited files remain (no marker, no managed files)
            self.assertFalse((agents_tv / tv_install.MARKER).exists())
            self.assertFalse((agents_tv / "templates.json").exists())
            self.assertEqual((agents_tv / "my-custom.md").read_text(encoding="utf-8"), "do not delete")
            self.assertEqual((agents_tv / "SKILL.md").read_text(encoding="utf-8"), "user edited SKILL.md")
            self.assertEqual((sibling_skill / "SKILL.md").read_text(encoding="utf-8"), "other skill data")
            self.assertEqual((proj / "Mo-TemplateVid.lnk").read_bytes(), b"local-shortcut")
            self.assertEqual((proj / "outputs" / "demo" / "video.mp4").read_bytes(), b"mp4-bytes")
            self.assertEqual((proj / ".templatevid" / "backups" / "keep-me" / "note.txt").read_text(encoding="utf-8"), "backup")

            # 3. Reinstall now refuses to clobber remaining user files in .agents/skills/templatevid (treated as foreign)
            r_re = run_installer(proj)
            self.assertNotEqual(r_re.returncode, 0)
            self.assertEqual((agents_tv / "my-custom.md").read_text(encoding="utf-8"), "do not delete")

            # 4. Uninstall on foreign / corrupt_manifest / v1 refuses (exit 1) and deletes nothing
            foreign_proj = tmp_root / "proj-foreign"
            (foreign_proj / ".agents" / "skills" / "templatevid").mkdir(parents=True)
            (foreign_proj / ".agents" / "skills" / "templatevid" / "SKILL.md").write_text("custom foreign", encoding="utf-8")
            r_for = run_installer(foreign_proj, extra_args=["--uninstall"])
            self.assertNotEqual(r_for.returncode, 0)
            self.assertEqual(
                (foreign_proj / ".agents" / "skills" / "templatevid" / "SKILL.md").read_text(encoding="utf-8"),
                "custom foreign",
            )

            # 5. Clean install -> clean uninstall removes .agents & .claude completely -> clean reinstall works
            clean_proj = tmp_root / "proj-roundtrip"
            clean_proj.mkdir()
            self.assertEqual(run_installer(clean_proj).returncode, 0)
            r_un2 = run_installer(clean_proj, extra_args=["--uninstall", "--json"])
            self.assertEqual(r_un2.returncode, 0, r_un2.stderr + r_un2.stdout)
            self.assertFalse((clean_proj / ".agents").exists())
            self.assertFalse((clean_proj / ".claude").exists())
            self.assertEqual(run_installer(clean_proj).returncode, 0)

            # 6. Uninstall with --force backs up edited managed file before removal, still preserves custom file
            force_proj = tmp_root / "proj-force-uninst"
            force_proj.mkdir()
            self.assertEqual(run_installer(force_proj).returncode, 0)
            f_ag = force_proj / ".agents" / "skills" / "templatevid"
            (f_ag / "SKILL.md").write_text("edited managed", encoding="utf-8")
            (f_ag / "keep-custom.txt").write_text("always keep", encoding="utf-8")
            r_uf = run_installer(force_proj, extra_args=["--uninstall", "--force", "--json"])
            self.assertEqual(r_uf.returncode, 0, r_uf.stderr + r_uf.stdout)
            uf_doc = json.loads(r_uf.stdout)
            self.assertTrue(uf_doc["ok"])
            self.assertIsNotNone(uf_doc["platforms"][".agents"]["backup"])
            self.assertTrue(Path(uf_doc["platforms"][".agents"]["backup"]).is_dir())
            self.assertFalse((f_ag / "SKILL.md").exists())
            self.assertEqual((f_ag / "keep-custom.txt").read_text(encoding="utf-8"), "always keep")


if __name__ == "__main__":
    unittest.main()
