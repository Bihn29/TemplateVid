#!/usr/bin/env python3
"""Fixture regression tests for A04 single-source metadata sync (`skills/sync_metadata.py`)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
SYNC_SCRIPT = SKILLS_DIR / "sync_metadata.py"
WORK_TEST_ROOT = ROOT / "work" / "A04" / "tests"

if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

import sync_metadata as sm  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _snapshot_files(base: Path, rel_paths: tuple[str, ...]) -> dict[str, str]:
    return {rel: _sha256(base / rel) for rel in rel_paths}


def _copy_fixture_repo(dst: Path) -> None:
    """Create a lightweight isolated fixture containing only files read/managed by sync_metadata."""
    studio_rel = (
        "skills/templatevid/studio_app.html"
        if (ROOT / "skills/templatevid/studio_app.html").is_file()
        else "skills/templatevid/scripts/studio_app.html"
    )
    needed = (
        *sm.MANAGED_FILES,
        "skills/templatevid/templates.json",
        "skills/templatevid/demos.json",
        studio_rel,
    )
    for rel in dict.fromkeys(needed):
        src = ROOT / rel
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)


def _run_sync_cli(fixture_root: Path, *, check: bool = False) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-B", "-X", "utf8", str(SYNC_SCRIPT), "--root", str(fixture_root)]
    if check:
        cmd.append("--check")
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestA04MetadataSync(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="fixture-", dir=WORK_TEST_ROOT))
        self.fixture = self.tmp / "repo"
        _copy_fixture_repo(self.fixture)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_live_repo_synced_from_single_sources_and_fixture_baseline_clean(self) -> None:
        pkg_doc = json.loads((ROOT / "package.json").read_text(encoding="utf-8-sig"))
        demos_doc = json.loads((ROOT / "skills/templatevid/demos.json").read_text(encoding="utf-8-sig"))
        entries = demos_doc["entries"]
        exp_total = len(entries)
        exp_inherited_total = sum(1 for e in entries if e["source"] == "explainer-video")
        exp_inherited_ready = sum(
            1 for e in entries if e["source"] == "explainer-video" and e["status"] in sm.STANDALONE_READY_STATUSES
        )
        exp_vidai_total = sum(1 for e in entries if e["source"] == "vidai")
        exp_vidai_ready = sum(
            1 for e in entries if e["source"] == "vidai" and e["status"] in sm.STANDALONE_READY_STATUSES
        )
        exp_vidai_missing = sum(1 for e in entries if e["source"] == "vidai" and e["status"] == "missing")
        exp_ready_total = sum(1 for e in entries if e["status"] in sm.STANDALONE_READY_STATUSES)
        exp_verified = sum(1 for e in entries if e["status"] == "standalone_verified")
        exp_unreviewed = sum(1 for e in entries if e["status"] == "standalone_unreviewed")
        exp_approved = sum(
            1 for e in entries if e["status"] in sm.STANDALONE_READY_STATUSES and e["approvalStatus"] == "approved"
        )
        exp_pending = sum(
            1
            for e in entries
            if e["status"] in sm.STANDALONE_READY_STATUSES and e["approvalStatus"] == "pending_review"
        )

        facts, drifted, _ = sm.check_metadata(ROOT)
        assert facts is not None
        self.assertEqual(drifted, [], f"Live repo has drifted files: {drifted}")
        self.assertEqual(facts.version, pkg_doc["version"].strip())
        self.assertEqual(facts.total_styles, exp_total)
        self.assertEqual(facts.inherited_total, exp_inherited_total)
        self.assertEqual(facts.inherited_ready, exp_inherited_ready)
        self.assertEqual(facts.vidai_total, exp_vidai_total)
        self.assertEqual(facts.vidai_ready, exp_vidai_ready)
        self.assertEqual(facts.ready_total, exp_ready_total)
        self.assertEqual(facts.standalone_verified, exp_verified)
        self.assertEqual(facts.standalone_unreviewed, exp_unreviewed)
        self.assertEqual(facts.standalone_approved, exp_approved)
        self.assertEqual(facts.standalone_pending_review, exp_pending)
        self.assertEqual(facts.vidai_missing, exp_vidai_missing)
        self.assertGreaterEqual(facts.tool_count, 4)

        res = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

    def test_fixture_version_change_propagates_to_5_manifests_mcp_badges_docs_preserving_history(self) -> None:
        base_facts = sm.collect_repo_facts(self.fixture)
        new_ver = "1.4.2-beta.1" if base_facts.version != "1.4.2-beta.1" else "2.0.0-rc.1"
        new_ver_shields = new_ver.replace("-", "--")

        pkg_path = self.fixture / "package.json"
        pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
        pkg["version"] = new_ver
        pkg_path.write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        # Read-only --check must detect drift without modifying disk
        before_snap = _snapshot_files(self.fixture, sm.MANAGED_FILES)
        chk_before = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_before.returncode, 1)
        self.assertEqual(_snapshot_files(self.fixture, sm.MANAGED_FILES), before_snap)
        for expected_drifted in (
            "plugin.json",
            ".claude-plugin/plugin.json",
            ".claude-plugin/marketplace.json",
            ".cursor-plugin/plugin.json",
            "skills/templatevid/scripts/mcp_server.py",
            "README.md",
            "docs/README.en.md",
            "docs/ARCHITECTURE.md",
            "docs/llms.txt",
            "docs/CHANGELOG.md",
        ):
            self.assertIn(expected_drifted, chk_before.stderr)

        # Sync and verify
        sync_res = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync_res.returncode, 0, sync_res.stderr + sync_res.stdout)
        chk_after = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_after.returncode, 0, chk_after.stderr + chk_after.stdout)

        # All 5 manifests carry new_ver
        for rel in ("package.json", "plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"):
            doc = json.loads((self.fixture / rel).read_text(encoding="utf-8"))
            self.assertEqual(doc["version"], new_ver, rel)
        mkt = json.loads((self.fixture / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(mkt["plugins"][0]["version"], new_ver)

        # Badges use shields-escaped version & exact alt text
        for readme_rel in ("README.md", "docs/README.en.md"):
            txt = (self.fixture / readme_rel).read_text(encoding="utf-8")
            self.assertIn(f"Version-v{new_ver_shields}-0f766e", txt)
            self.assertIn(f'alt="Version v{new_ver}"', txt)

        # Historical changelog milestones remain untouched
        changelog = (self.fixture / "docs/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"phiên bản `{new_ver}`", changelog)
        self.assertIn("## [1.0.0] - 2026-12-29", changelog)
        self.assertIn("Đồng bộ phiên bản `1.0.0`", changelog)
        self.assertIn("Chuyển đủ 132 demo gốc MIT", changelog)

        # Real MCP initialize handler in fixture returns updated serverInfo.version
        mcp_py = self.fixture / "skills/templatevid/scripts/mcp_server.py"
        probe = subprocess.run(
            [
                sys.executable,
                "-B",
                "-X",
                "utf8",
                "-c",
                (
                    "import sys; sys.path.insert(0, sys.argv[1]); "
                    "import mcp_server as mod; "
                    "srv = object.__new__(mod.MCPServer); "
                    "resp = srv.handle_message({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{}}}); "
                    "print(resp['result']['serverInfo']['version'])"
                ),
                str(mcp_py.parent),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(probe.returncode, 0, probe.stderr)
        self.assertEqual(probe.stdout.strip(), new_ver)

    def test_fixture_demo_count_change_distinguishes_inherited_from_ready_total_and_preserves_history(self) -> None:
        base_facts = sm.collect_repo_facts(self.fixture)
        delta = 3

        demos_path = self.fixture / "skills/templatevid/demos.json"
        demos_doc = json.loads(demos_path.read_text(encoding="utf-8"))
        promoted = 0
        for entry in demos_doc["entries"]:
            if entry.get("source") == "vidai" and entry.get("status") == "missing":
                entry["status"] = "standalone_verified"
                entry["technicalCheck"] = "passed"
                entry["approvalStatus"] = "pending_review"
                entry["editableSource"] = True
                entry["html"] = f"demos/{entry['id']}/index.html"
                entry["project"] = f"demos/{entry['id']}/project.json"
                promoted += 1
                if promoted == delta:
                    break
        self.assertEqual(promoted, delta)
        demos_doc["summary"]["standalone_verified"] += delta
        demos_doc["summary"]["missing"] -= delta
        demos_doc["summary"]["pending_review"] += delta
        demos_path.write_text(json.dumps(demos_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        chk_before = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_before.returncode, 1)

        sync_res = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync_res.returncode, 0, sync_res.stderr + sync_res.stdout)
        chk_after = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_after.returncode, 0, chk_after.stderr + chk_after.stdout)

        exp_total = base_facts.total_styles
        exp_inh_total = base_facts.inherited_total
        exp_inh_ready = base_facts.inherited_ready
        exp_vidai_ready = base_facts.vidai_ready + delta
        exp_vidai_missing = base_facts.vidai_missing - delta
        exp_ready = base_facts.ready_total + delta

        pkg_desc = json.loads((self.fixture / "package.json").read_text(encoding="utf-8"))["description"]
        self.assertIn(
            f"{exp_ready} ready-to-run standalone demos: {exp_inh_ready} inherited MIT + {exp_vidai_ready} native Vietnamese",
            pkg_desc,
        )

        readme_vi = (self.fixture / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"Live_Gallery-{exp_total}_Styles_%C2%B7_{exp_ready}_Demos", readme_vi)
        self.assertIn(
            f"**{exp_ready} mẫu đã có demo độc lập chạy ngay** ({exp_inh_ready} mẫu kế thừa MIT từ `explainer-video`",
            readme_vi,
        )
        self.assertIn(f"cộng {exp_vidai_ready} demo gốc TemplateVid", readme_vi)
        self.assertIn(f"**{exp_vidai_missing} mẫu theo chủ đề tiếng Việt**", readme_vi)

        readme_en = (self.fixture / "docs/README.en.md").read_text(encoding="utf-8")
        self.assertIn(
            f"**{exp_ready} styles with ready-to-run standalone demos** ({exp_inh_ready} inherited MIT styles",
            readme_en,
        )
        self.assertIn(f"plus {exp_vidai_ready} native TemplateVid Vietnamese demos", readme_en)
        self.assertIn(f"**{exp_vidai_missing} Vietnamese topic profiles**", readme_en)

        arch = (self.fixture / "docs/ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn(f"**{exp_ready} demo độc lập sẵn sàng chạy ngay**", arch)
        self.assertIn(f"**{exp_inh_ready} mẫu kế thừa MIT từ `explainer-video`**", arch)
        self.assertIn(f"**{exp_vidai_ready} demo gốc `vidai`**", arch)
        self.assertIn(f"**{exp_vidai_missing} hồ sơ `vidai` đang phát triển demo**", arch)
        self.assertIn(f"{exp_inh_total} mục kế thừa từ `skills/templatevid/catalog.json`", arch)

        llms = (self.fixture / "docs/llms.txt").read_text(encoding="utf-8")
        self.assertIn(f"{exp_ready} ready-to-run standalone demos", llms)
        self.assertIn(
            f"{exp_inh_total} inherited MIT styles from `explainer-video` ({exp_inh_ready} standalone demos)",
            llms,
        )
        self.assertIn(f"{exp_vidai_ready} native standalone demos, {exp_vidai_missing} pending demos", llms)

        # Historical numbers in CHANGELOG remain completely intact!
        changelog = (self.fixture / "docs/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"**{exp_ready}** demo độc lập sẵn sàng: **{exp_inh_ready}** mẫu kế thừa MIT", changelog)
        self.assertIn("Chuyển đủ 132 demo gốc MIT", changelog)
        self.assertIn("xuất bản 135 demo chạy thật", changelog)
        self.assertIn("133 phong cách bổ sung bao gồm ba biến thể", changelog)
        self.assertIn("## [1.0.0] - 2026-12-29", changelog)

    def test_fixture_mcp_tools_change_and_double_sync_idempotency(self) -> None:
        base_facts = sm.collect_repo_facts(self.fixture)
        exp_tool_count = base_facts.tool_count + 1
        first_existing = base_facts.mcp_tools[0]

        mcp_path = self.fixture / "skills/templatevid/scripts/mcp_server.py"
        raw_mcp = mcp_path.read_text(encoding="utf-8")
        injected_tool = (
            '    {\n'
            '        "name": "inspect_palette",\n'
            '        "description": "Inspect palette tokens for a template.",\n'
            '        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},\n'
            '    },\n'
        )
        updated_mcp = raw_mcp.replace(
            "TOOLS_SPEC: list[dict[str, Any]] = [\n",
            "TOOLS_SPEC: list[dict[str, Any]] = [\n" + injected_tool,
            1,
        )
        self.assertNotEqual(raw_mcp, updated_mcp)
        mcp_path.write_text(updated_mcp, encoding="utf-8", newline="\n")

        chk_before = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_before.returncode, 1)
        for rel in ("README.md", "docs/README.en.md", "docs/ARCHITECTURE.md", "docs/llms.txt", "docs/CHANGELOG.md"):
            self.assertIn(rel, chk_before.stderr)

        # Sync #1
        sync1 = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync1.returncode, 0, sync1.stderr + sync1.stdout)
        snap_after_1 = _snapshot_files(self.fixture, sm.MANAGED_FILES)

        # Sync #2 -> strictly idempotent (zero byte changes, reports UNCHANGED)
        sync2 = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync2.returncode, 0, sync2.stderr + sync2.stdout)
        self.assertIn("UNCHANGED", sync2.stdout)
        snap_after_2 = _snapshot_files(self.fixture, sm.MANAGED_FILES)
        self.assertEqual(snap_after_1, snap_after_2)

        self.assertIn(
            f"{exp_tool_count} công cụ chỉ đọc** (`inspect_palette`, `{first_existing}`",
            (self.fixture / "README.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            f"{exp_tool_count} read-only tools** (`inspect_palette`, `{first_existing}`",
            (self.fixture / "docs/README.en.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            f"Exposes {exp_tool_count} read-only tools (`inspect_palette`",
            (self.fixture / "docs/llms.txt").read_text(encoding="utf-8"),
        )
        # Historical 4-tool bullet in CHANGELOG remains untouched
        changelog = (self.fixture / "docs/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"MCP **{exp_tool_count}** công cụ chỉ đọc (`inspect_palette`", changelog)
        self.assertIn("lên **4 công cụ** (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`)", changelog)

    def test_drifting_each_managed_file_individually_is_reported_by_readonly_check(self) -> None:
        base_facts = sm.collect_repo_facts(self.fixture)
        cur_v = base_facts.version
        cur_vs = base_facts.version_shields
        cur_rt = base_facts.ready_total
        bad_v = "0.0.9" if cur_v != "0.0.9" else "0.0.8"

        mutations: dict[str, tuple[str, str]] = {
            "package.json": (
                f"{cur_rt} ready-to-run standalone demos",
                f"{cur_rt + 800} ready-to-run standalone demos",
            ),
            "plugin.json": (f'"version": "{cur_v}"', f'"version": "{bad_v}"'),
            ".claude-plugin/plugin.json": (f'"version": "{cur_v}"', f'"version": "{bad_v}"'),
            ".claude-plugin/marketplace.json": (f'"version": "{cur_v}"', f'"version": "{bad_v}"'),
            ".cursor-plugin/plugin.json": (f'"version": "{cur_v}"', f'"version": "{bad_v}"'),
            "skills/templatevid/scripts/mcp_server.py": (
                f'SERVER_VERSION = "{cur_v}"',
                f'SERVER_VERSION = "{bad_v}"',
            ),
            "skills/templatevid/SKILL.md": (
                f"({cur_rt} demo độc lập chạy ngay)",
                f"({cur_rt + 800} demo độc lập chạy ngay)",
            ),
            "skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md": (
                f"**{cur_rt} demo độc lập**",
                f"**{cur_rt + 800} demo độc lập**",
            ),
            "README.md": (f"Version-v{cur_vs}-0f766e", f"Version-v{bad_v}-0f766e"),
            "docs/README.en.md": (f"Version-v{cur_vs}-0f766e", f"Version-v{bad_v}-0f766e"),
            "docs/ARCHITECTURE.md": (f"`v{cur_v}`", f"`v{bad_v}`"),
            "docs/llms.txt": (f"(`v{cur_v}`)", f"(`v{bad_v}`)"),
            "docs/CHANGELOG.md": (f"phiên bản `{cur_v}`", f"phiên bản `{bad_v}`"),
        }
        self.assertEqual(set(mutations.keys()), set(sm.MANAGED_FILES))

        for rel, (old_s, new_s) in mutations.items():
            target = self.fixture / rel
            orig_bytes = target.read_bytes()
            orig_text = orig_bytes.decode("utf-8")
            self.assertIn(old_s, orig_text, f"Anchor {old_s!r} missing in {rel}")
            mutated = orig_text.replace(old_s, new_s, 1)
            target.write_text(mutated, encoding="utf-8", newline="\n")

            try:
                snap_mutated = _snapshot_files(self.fixture, sm.MANAGED_FILES)
                res = _run_sync_cli(self.fixture, check=True)
                self.assertEqual(res.returncode, 1, f"--check did not fail when {rel} drifted")
                self.assertEqual(
                    _snapshot_files(self.fixture, sm.MANAGED_FILES),
                    snap_mutated,
                    f"--check mutated files when checking {rel}",
                )
                _, drifted_list, _ = sm.check_metadata(self.fixture)
                self.assertEqual(drifted_list, [rel], f"Expected only [{rel!r}], got {drifted_list}")
                self.assertIn(rel, res.stderr)
            finally:
                target.write_bytes(orig_bytes)

        clean_res = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(clean_res.returncode, 0, clean_res.stderr + clean_res.stdout)

    def test_fixture_san_khau_giay_approved_syncs_approval_counts_without_unchanged_bug(self) -> None:
        base_facts = sm.collect_repo_facts(self.fixture)
        demos_path = self.fixture / "skills/templatevid/demos.json"
        demos_doc = json.loads(demos_path.read_text(encoding="utf-8"))

        target_entry = next(e for e in demos_doc["entries"] if e.get("id") == "san-khau-giay")
        was_approved = target_entry["approvalStatus"] == "approved"
        new_status = "pending_review" if was_approved else "approved"
        delta = -1 if was_approved else 1
        target_entry["approvalStatus"] = new_status
        demos_doc["summary"]["approved"] += delta
        demos_doc["summary"]["pending_review"] -= delta
        demos_path.write_text(json.dumps(demos_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        expected_doc_files = (
            "skills/templatevid/SKILL.md",
            "skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md",
            "README.md",
            "docs/README.en.md",
            "docs/ARCHITECTURE.md",
            "docs/llms.txt",
            "docs/CHANGELOG.md",
        )

        # Read-only --check must detect drift on all 7 docs without mutating disk
        before_snap = _snapshot_files(self.fixture, sm.MANAGED_FILES)
        chk_before = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_before.returncode, 1)
        self.assertEqual(_snapshot_files(self.fixture, sm.MANAGED_FILES), before_snap)
        for rel in expected_doc_files:
            self.assertIn(rel, chk_before.stderr)

        # Sync #1 MUST sync all 7 docs (never UNCHANGED!)
        sync1 = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync1.returncode, 0, sync1.stderr + sync1.stdout)
        self.assertIn("SYNCED 7 file(s)", sync1.stdout)
        self.assertNotIn("UNCHANGED", sync1.stdout)

        # Sync #2 is idempotent
        sync2 = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync2.returncode, 0, sync2.stderr + sync2.stdout)
        self.assertIn("UNCHANGED", sync2.stdout)

        chk_after = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_after.returncode, 0, chk_after.stderr + chk_after.stdout)

        exp_appr = base_facts.standalone_approved + delta
        exp_pend = base_facts.standalone_pending_review - delta
        exp_ver = base_facts.standalone_verified
        exp_unrev = base_facts.standalone_unreviewed

        for rel in (
            "skills/templatevid/SKILL.md",
            "README.md",
            "docs/README.en.md",
            "docs/ARCHITECTURE.md",
            "docs/llms.txt",
            "docs/CHANGELOG.md",
        ):
            txt = (self.fixture / rel).read_text(encoding="utf-8")
            self.assertIn(f"`{exp_appr}` `approved`, `{exp_pend}` `pending_review`", txt, rel)
            self.assertIn(f"`{exp_ver}` `standalone_verified`, `{exp_unrev}` `standalone_unreviewed`", txt, rel)
            self.assertNotIn("all demos stay `pending_review`", txt, rel)
            self.assertNotIn("đều giữ `pending_review`", txt, rel)

        guide_txt = (self.fixture / "skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md").read_text(encoding="utf-8")
        self.assertIn(f"**{exp_appr} `approved`**, **{exp_pend} `pending_review`**", guide_txt)
        self.assertIn(f"**{exp_ver} `standalone_verified`**, **{exp_unrev} `standalone_unreviewed`**", guide_txt)
        self.assertNotIn('tất cả giữ **`approvalStatus: "pending_review"`**', guide_txt)

        # Historical Wave 4 bullet and [1.0.0] section in CHANGELOG stay untouched
        changelog = (self.fixture / "docs/CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## [1.0.0] - 2026-12-29", changelog)
        self.assertIn('giữ `approvalStatus: "pending_review"`', changelog)

    def test_fixture_standalone_unreviewed_tracked_separately_from_verified_and_approval(self) -> None:
        base_facts = sm.collect_repo_facts(self.fixture)
        demos_path = self.fixture / "skills/templatevid/demos.json"
        demos_doc = json.loads(demos_path.read_text(encoding="utf-8"))

        # Case A: downgrade 1 standalone_verified (pending_review) -> standalone_unreviewed (ready_total unchanged!)
        downgraded = next(
            e
            for e in demos_doc["entries"]
            if e.get("status") == "standalone_verified" and e.get("approvalStatus") == "pending_review"
        )
        downgraded["status"] = "standalone_unreviewed"
        downgraded["technicalCheck"] = "pending"
        demos_doc["summary"]["standalone_verified"] -= 1
        demos_doc["summary"]["standalone_unreviewed"] += 1
        demos_path.write_text(json.dumps(demos_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        chk_a_before = _run_sync_cli(self.fixture, check=True)
        self.assertEqual(chk_a_before.returncode, 1)
        sync_a = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync_a.returncode, 0, sync_a.stderr + sync_a.stdout)
        self.assertIn("SYNCED 7 file(s)", sync_a.stdout)
        self.assertEqual(_run_sync_cli(self.fixture, check=True).returncode, 0)

        facts_a = sm.collect_repo_facts(self.fixture)
        self.assertEqual(facts_a.ready_total, base_facts.ready_total)
        self.assertEqual(facts_a.standalone_verified, base_facts.standalone_verified - 1)
        self.assertEqual(facts_a.standalone_unreviewed, base_facts.standalone_unreviewed + 1)
        self.assertEqual(facts_a.standalone_approved, base_facts.standalone_approved)
        self.assertEqual(facts_a.standalone_pending_review, base_facts.standalone_pending_review)

        readme_vi = (self.fixture / "README.md").read_text(encoding="utf-8")
        self.assertIn(
            f"`{facts_a.standalone_verified}` `standalone_verified`, `{facts_a.standalone_unreviewed}` `standalone_unreviewed`",
            readme_vi,
        )
        self.assertIn(
            f"`{facts_a.standalone_approved}` `approved`, `{facts_a.standalone_pending_review}` `pending_review`",
            readme_vi,
        )

        # Case B: promote 1 missing vidai entry -> standalone_unreviewed (ready_total +1, unreviewed +1, pending +1)
        promoted = next(
            e for e in demos_doc["entries"] if e.get("source") == "vidai" and e.get("status") == "missing"
        )
        promoted["status"] = "standalone_unreviewed"
        promoted["technicalCheck"] = "pending"
        promoted["approvalStatus"] = "pending_review"
        promoted["editableSource"] = True
        promoted["html"] = f"demos/{promoted['id']}/index.html"
        promoted["project"] = f"demos/{promoted['id']}/project.json"
        demos_doc["summary"]["standalone_unreviewed"] += 1
        demos_doc["summary"]["missing"] -= 1
        demos_doc["summary"]["pending_review"] += 1
        demos_path.write_text(json.dumps(demos_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        sync_b1 = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync_b1.returncode, 0, sync_b1.stderr + sync_b1.stdout)
        sync_b2 = _run_sync_cli(self.fixture, check=False)
        self.assertEqual(sync_b2.returncode, 0, sync_b2.stderr + sync_b2.stdout)
        self.assertIn("UNCHANGED", sync_b2.stdout)
        self.assertEqual(_run_sync_cli(self.fixture, check=True).returncode, 0)

        facts_b = sm.collect_repo_facts(self.fixture)
        self.assertEqual(facts_b.ready_total, base_facts.ready_total + 1)
        self.assertEqual(facts_b.standalone_verified, base_facts.standalone_verified - 1)
        self.assertEqual(facts_b.standalone_unreviewed, base_facts.standalone_unreviewed + 2)
        self.assertEqual(facts_b.standalone_approved, base_facts.standalone_approved)
        self.assertEqual(facts_b.standalone_pending_review, base_facts.standalone_pending_review + 1)
        self.assertEqual(facts_b.missing_total, base_facts.missing_total - 1)

        # Case C: invariant check — standalone_unreviewed cannot be marked approved
        promoted["approvalStatus"] = "approved"
        demos_path.write_text(json.dumps(demos_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        with self.assertRaises(sm.MetadataSyncError):
            sm.collect_repo_facts(self.fixture)

    def test_verify_release_tag_cli_and_helper(self) -> None:
        base_ver = sm.collect_repo_facts(self.fixture).version
        self.assertFalse(sm.verify_release_tag(f"v{base_ver}", base_ver))
        self.assertTrue(sm.verify_release_tag(f"v{base_ver}-rc.1", base_ver))
        with self.assertRaises(sm.MetadataSyncError):
            sm.verify_release_tag("v9.9.9", base_ver)
        with self.assertRaises(sm.MetadataSyncError):
            sm.verify_release_tag(base_ver, base_ver)

        ok_tag = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(ROOT / "skills" / "sync_metadata.py"), "--root", str(self.fixture), "--check", "--verify-tag", f"v{base_ver}-rc.1"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(ok_tag.returncode, 0, ok_tag.stderr + ok_tag.stdout)
        self.assertIn("prerelease", ok_tag.stdout)

        bad_tag = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(ROOT / "skills" / "sync_metadata.py"), "--root", str(self.fixture), "--check", "--verify-tag", "v9.9.9"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertNotEqual(bad_tag.returncode, 0)
        self.assertIn("does not match", bad_tag.stderr)


if __name__ == "__main__":
    unittest.main()
