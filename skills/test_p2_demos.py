#!/usr/bin/env python3
"""Positive and negative tests for P2 standalone demo registry, CLI, ZIP, and temp install."""
from __future__ import annotations

import copy
import hashlib
import io
import json
import shutil
import subprocess as sp
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "skills" / "templatevid"
SCRIPTS = PACK / "scripts"
DEMOS_PY = SCRIPTS / "demos.py"
INSTALLER = PACK / "install.py"
WORK_TEST_ROOT = ROOT / "work" / "tests" / "p2"

sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(SCRIPTS))

import demos as tv_demos  # noqa: E402
import packs  # noqa: E402
import samples  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run_demos(script_path: Path, *args: str, cwd: Path) -> sp.CompletedProcess[str]:
    return sp.run(
        [sys.executable, "-B", "-X", "utf8", str(script_path), *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def tearDownModule() -> None:
    for d in (WORK_TEST_ROOT, WORK_TEST_ROOT.parent, WORK_TEST_ROOT.parent.parent):
        if d.is_dir() and not any(d.iterdir()):
            try:
                d.rmdir()
            except OSError:
                pass


class TestP2DemoRegistryAndCLI(unittest.TestCase):
    def setUp(self) -> None:
        WORK_TEST_ROOT.mkdir(parents=True, exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="run-", dir=WORK_TEST_ROOT))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _clone_skill_for_mutation(self, dest: Path) -> Path:
        shutil.copytree(PACK, dest)
        return dest

    def test_positive_live_registry_counts_and_pilot_identity(self) -> None:
        errors = tv_demos.validate_demo_registry(PACK)
        self.assertEqual(errors, [], "\n".join(errors[:20]))

        reg = tv_demos.assert_valid_demo_registry(PACK)
        self.assertEqual(
            reg["summary"],
            {
                "total": 239,
                "standalone_verified": 133,
                "standalone_unreviewed": 0,
                "shared_preview": 1,
                "missing": 105,
                "approved": 0,
                "pending_review": 134,
                "bySource": {"explainer-video": 133, "vidai": 106},
            },
        )
        ev_entries = [e for e in reg["entries"] if e["source"] == "explainer-video"]
        self.assertEqual(len(ev_entries), 133)
        self.assertEqual(len({e["html"] for e in ev_entries}), 133)
        self.assertEqual(len({e["project"] for e in ev_entries}), 133)
        for e in ev_entries:
            self.assertTrue(e["editableSource"], e["id"])
            self.assertEqual(e["status"], "standalone_verified", e["id"])
            self.assertEqual(e["approvalStatus"], "pending_review", e["id"])
            self.assertTrue((PACK / e["html"]).is_file(), f"Missing html for {e['id']}")
            self.assertTrue((PACK / e["project"]).is_file(), f"Missing project for {e['id']}")
            for a_rel in e.get("assets") or []:
                self.assertTrue((PACK / a_rel).is_file(), f"Missing asset {a_rel} for {e['id']}")

        pilot = tv_demos.get_demo_status("macbook-3d-showcase", PACK)
        self.assertEqual(pilot["status"], "standalone_verified")
        self.assertEqual(pilot["technicalCheck"], "passed")
        self.assertEqual(pilot["approvalStatus"], "pending_review")
        self.assertTrue(pilot["editableSource"])
        self.assertEqual(pilot["html"], "scripts/examples/titan.html")
        self.assertEqual(pilot["project"], "scripts/examples/titan.json")

        glb = tv_demos.get_demo_status("glb-3d-showcase", PACK)
        self.assertEqual(glb["assets"], ["demos/glb-3d-showcase/assets/orbital-relay.glb"])

        shared = tv_demos.get_demo_status("san-khau-giay", PACK)
        self.assertEqual(shared["status"], "shared_preview")
        self.assertFalse(shared["editableSource"])
        self.assertEqual(shared["approvalStatus"], "pending_review")

        missing = tv_demos.get_demo_status("sach-giay-bat-3d", PACK)
        self.assertEqual(missing["status"], "missing")
        self.assertFalse(missing["editableSource"])
        self.assertEqual(missing["approvalStatus"], "not_applicable")

    def test_positive_cli_check_list_status_inventory(self) -> None:
        r_chk = _run_demos(DEMOS_PY, "check", cwd=self.tmp)
        self.assertEqual(r_chk.returncode, 0, r_chk.stderr)
        self.assertIn("OK 239 demos", r_chk.stdout)

        r_ver = _run_demos(DEMOS_PY, "list", "--status", "standalone_verified", "--json", cwd=self.tmp)
        self.assertEqual(r_ver.returncode, 0, r_ver.stderr)
        d_ver = json.loads(r_ver.stdout)
        self.assertEqual(d_ver["totalMatched"], 133)
        self.assertIn("macbook-3d-showcase", {e["id"] for e in d_ver["entries"]})
        self.assertIn("vox-halftone", {e["id"] for e in d_ver["entries"]})
        self.assertIn("glb-3d-showcase", {e["id"] for e in d_ver["entries"]})

        r_sh = _run_demos(DEMOS_PY, "list", "--status", "shared_preview", "--json", cwd=self.tmp)
        self.assertEqual(r_sh.returncode, 0, r_sh.stderr)
        d_sh = json.loads(r_sh.stdout)
        self.assertEqual(d_sh["totalMatched"], 1)
        self.assertEqual(d_sh["entries"][0]["id"], "san-khau-giay")

        r_miss = _run_demos(
            DEMOS_PY, "list", "--status", "missing", "--source", "vidai", "--group", "So Sánh", "--json", cwd=self.tmp
        )
        self.assertEqual(r_miss.returncode, 0, r_miss.stderr)
        self.assertEqual(json.loads(r_miss.stdout)["totalMatched"], 6)

        r_appr = _run_demos(DEMOS_PY, "list", "--approval", "approved", "--json", cwd=self.tmp)
        self.assertEqual(r_appr.returncode, 0, r_appr.stderr)
        self.assertEqual(json.loads(r_appr.stdout)["totalMatched"], 0)

        r_st = _run_demos(DEMOS_PY, "status", "macbook-3d-showcase", "--json", cwd=self.tmp)
        self.assertEqual(r_st.returncode, 0, r_st.stderr)
        self.assertEqual(json.loads(r_st.stdout)["approvalStatus"], "pending_review")

        r_inv = _run_demos(DEMOS_PY, "inventory", "--json", cwd=self.tmp)
        self.assertEqual(r_inv.returncode, 0, r_inv.stderr)
        inv = json.loads(r_inv.stdout)
        self.assertEqual(inv["sources"]["explainer-video"]["total"], 133)
        self.assertEqual(inv["sources"]["explainer-video"]["groupCount"], 8)
        self.assertEqual(inv["sources"]["vidai"]["total"], 106)
        self.assertEqual(inv["sources"]["vidai"]["groupCount"], 19)

    def test_positive_cli_init_copies_titan_without_mutating_origin(self) -> None:
        orig_html = SCRIPTS / "examples" / "titan.html"
        orig_json = SCRIPTS / "examples" / "titan.json"
        h_html = _sha256(orig_html)
        h_json = _sha256(orig_json)

        out_dir = self.tmp / "pilot-edit"
        res = _run_demos(DEMOS_PY, "init", "macbook-3d-showcase", "--out", str(out_dir), cwd=self.tmp)
        self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

        for req in (
            "titan.html",
            "titan.json",
            "README.md",
            "LICENSE-explainer-video.txt",
            "THIRD_PARTY_NOTICES.md",
            "LICENSE-TemplateVid.txt",
        ):
            self.assertTrue((out_dir / req).is_file(), f"Missing {req}")

        self.assertEqual(_sha256(out_dir / "titan.html"), h_html)
        self.assertEqual(_sha256(out_dir / "titan.json"), h_json)
        self.assertEqual(_sha256(orig_html), h_html)
        self.assertEqual(_sha256(orig_json), h_json)
        readme = (out_dir / "README.md").read_text(encoding="utf-8")
        self.assertIn("pending_review", readme)
        self.assertIn("macbook-3d-showcase", readme)

        # Also test init for glb-3d-showcase (copies assets/orbital-relay.glb) and vox-halftone
        glb_out = self.tmp / "glb-edit"
        r_glb = _run_demos(DEMOS_PY, "init", "glb-3d-showcase", "--out", str(glb_out), cwd=self.tmp)
        self.assertEqual(r_glb.returncode, 0, r_glb.stderr + r_glb.stdout)
        for req in (
            "index.html",
            "project.json",
            "assets/orbital-relay.glb",
            "README.md",
            "LICENSE-explainer-video.txt",
            "THIRD_PARTY_NOTICES.md",
            "LICENSE-TemplateVid.txt",
        ):
            self.assertTrue((glb_out / req).is_file(), f"Missing {req} in glb-edit")
        self.assertEqual(
            _sha256(glb_out / "assets/orbital-relay.glb"),
            _sha256(PACK / "demos/glb-3d-showcase/assets/orbital-relay.glb"),
        )

        vox_out = self.tmp / "vox-edit"
        r_vox = _run_demos(DEMOS_PY, "init", "vox-halftone", "--out", str(vox_out), cwd=self.tmp)
        self.assertEqual(r_vox.returncode, 0, r_vox.stderr + r_vox.stdout)
        self.assertTrue((vox_out / "index.html").is_file())
        self.assertTrue((vox_out / "project.json").is_file())
        self.assertTrue((vox_out / "LICENSE-explainer-video.txt").is_file())

    def test_positive_zip_and_temp_dual_install_compatibility(self) -> None:
        reg = samples.skill_profiles()
        _, zip_bytes = packs.archive("templatevid", reg, True)
        stats = packs.validate_public_zip(zip_bytes, expect_master=True)
        self.assertEqual(stats["styles"], 239)
        self.assertEqual(stats["references"], 239)

        extract_dir = self.tmp / "zip-extracted"
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
            z.extractall(extract_dir)

        zip_skill = extract_dir / "templatevid"
        zip_demos_py = zip_skill / "scripts" / "demos.py"
        zip_work = self.tmp / "zip-work"
        zip_work.mkdir()

        # Verify directly from extracted ZIP
        self.assertEqual(_run_demos(zip_demos_py, "check", cwd=zip_work).returncode, 0)
        inv_res = _run_demos(zip_demos_py, "inventory", "--json", cwd=zip_work)
        self.assertEqual(inv_res.returncode, 0, inv_res.stderr)
        inv_data = json.loads(inv_res.stdout)
        self.assertEqual(inv_data["sources"]["explainer-video"]["total"], 133)
        self.assertEqual(inv_data["sources"]["vidai"]["total"], 106)

        init_zip = _run_demos(zip_demos_py, "init", "macbook-3d-showcase", "--out", "from-zip", cwd=zip_work)
        self.assertEqual(init_zip.returncode, 0, init_zip.stderr + init_zip.stdout)
        self.assertTrue((zip_work / "from-zip" / "titan.html").is_file())
        self.assertTrue((zip_work / "from-zip" / "LICENSE-explainer-video.txt").is_file())
        self.assertTrue((zip_work / "from-zip" / "THIRD_PARTY_NOTICES.md").is_file())
        self.assertTrue((zip_work / "from-zip" / "LICENSE-TemplateVid.txt").is_file())

        # Install from extracted ZIP into temp project and verify both .agents and .claude
        temp_proj = self.tmp / "Dự án cài tạm"
        temp_proj.mkdir()
        inst = sp.run(
            [sys.executable, "-B", "-X", "utf8", str(zip_skill / "install.py"), "--project", str(temp_proj)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(inst.returncode, 0, inst.stderr + inst.stdout)

        for platform in (".agents", ".claude"):
            inst_demos_py = temp_proj / platform / "skills" / "templatevid" / "scripts" / "demos.py"
            self.assertTrue(inst_demos_py.is_file())
            self.assertEqual(_run_demos(inst_demos_py, "check", cwd=temp_proj).returncode, 0)
            st = _run_demos(inst_demos_py, "status", "macbook-3d-showcase", "--json", cwd=temp_proj)
            self.assertEqual(st.returncode, 0, st.stderr)
            self.assertEqual(json.loads(st.stdout)["status"], "standalone_verified")
            out_rel = f"edit-{platform.lstrip('.')}"
            in_res = _run_demos(inst_demos_py, "init", "macbook-3d-showcase", "--out", out_rel, cwd=temp_proj)
            self.assertEqual(in_res.returncode, 0, in_res.stderr + in_res.stdout)
            self.assertTrue((temp_proj / out_rel / "titan.json").is_file())
            self.assertTrue((temp_proj / out_rel / "LICENSE-explainer-video.txt").is_file())
            vox_rel = f"vox-{platform.lstrip('.')}"
            vox_res = _run_demos(inst_demos_py, "init", "vox-halftone", "--out", vox_rel, cwd=temp_proj)
            self.assertEqual(vox_res.returncode, 0, vox_res.stderr + vox_res.stdout)
            self.assertTrue((temp_proj / vox_rel / "index.html").is_file())
            self.assertTrue((temp_proj / vox_rel / "project.json").is_file())

    def test_negative_registry_tampering_caught(self) -> None:
        base_doc = json.loads((PACK / "demos.json").read_text(encoding="utf-8-sig"))

        # 1. Missing ID
        clone1 = self._clone_skill_for_mutation(self.tmp / "m-missing")
        d1 = copy.deepcopy(base_doc)
        d1["entries"] = d1["entries"][:-1]
        (clone1 / "demos.json").write_text(json.dumps(d1), encoding="utf-8")
        self.assertTrue(tv_demos.validate_demo_registry(clone1))

        # 2. Duplicate ID
        clone2 = self._clone_skill_for_mutation(self.tmp / "m-dup")
        d2 = copy.deepcopy(base_doc)
        d2["entries"][-1] = copy.deepcopy(d2["entries"][0])
        (clone2 / "demos.json").write_text(json.dumps(d2), encoding="utf-8")
        errs2 = "\n".join(tv_demos.validate_demo_registry(clone2))
        self.assertIn("duplicate id", errs2)

        # 3. Summary mismatch
        clone3 = self._clone_skill_for_mutation(self.tmp / "m-sum")
        d3 = copy.deepcopy(base_doc)
        d3["summary"]["standalone_verified"] = 239
        (clone3 / "demos.json").write_text(json.dumps(d3), encoding="utf-8")
        errs3 = "\n".join(tv_demos.validate_demo_registry(clone3))
        self.assertIn("summary.standalone_verified", errs3)

        # 4. Duplicate Titan source claimed by second ID (anti-fake-239 check)
        clone4 = self._clone_skill_for_mutation(self.tmp / "m-fake-dup")
        d4 = copy.deepcopy(base_doc)
        for e in d4["entries"]:
            if e["id"] == "sach-giay-bat-3d":
                e.update(
                    status="standalone_verified",
                    technicalCheck="passed",
                    approvalStatus="pending_review",
                    editableSource=True,
                    html="scripts/examples/titan.html",
                    project="scripts/examples/titan.json",
                )
        d4["summary"]["standalone_verified"] = 2
        d4["summary"]["missing"] = 236
        (clone4 / "demos.json").write_text(json.dumps(d4), encoding="utf-8")
        errs4 = "\n".join(tv_demos.validate_demo_registry(clone4))
        self.assertIn("duplicate standalone html source", errs4)
        self.assertIn("project.template mismatch", errs4)

        # 5. Missing/shared_preview claimed as standalone without files + path traversal
        clone5 = self._clone_skill_for_mutation(self.tmp / "m-trav")
        d5 = copy.deepcopy(base_doc)
        for e in d5["entries"]:
            if e["id"] == "san-khau-giay":
                e.update(
                    status="standalone_verified",
                    technicalCheck="passed",
                    approvalStatus="pending_review",
                    editableSource=True,
                    html="../demo.html",
                    project="scripts/examples/missing.json",
                )
        (clone5 / "demos.json").write_text(json.dumps(d5), encoding="utf-8")
        errs5 = "\n".join(tv_demos.validate_demo_registry(clone5))
        self.assertIn("safe .html relative path", errs5)
        self.assertIn("invalid standalone project", errs5)

    def test_negative_init_rejects_missing_shared_and_bad_ids(self) -> None:
        for bad_id in ("sach-giay-bat-3d", "san-khau-giay", "../titan", "macbook/3d", "MACBOOK", "khong-ton-tai"):
            target = self.tmp / f"neg-{hashlib.md5(bad_id.encode()).hexdigest()[:6]}"
            res = _run_demos(DEMOS_PY, "init", bad_id, "--out", str(target), cwd=self.tmp)
            self.assertNotEqual(res.returncode, 0, f"Should fail for {bad_id}")
            self.assertFalse(target.exists(), f"Should not create dir for {bad_id}")

    def test_negative_init_blocks_path_traversal_and_protected_dirs(self) -> None:
        ws = self.tmp / "ws"
        ws.mkdir()
        outside = self.tmp / "outside-target"

        bad_outs = [
            "../escape",
            "sub/../../escape",
            str(outside),
            ".",
            str(ws),
            ".git/demo-out",
            ".agents/demo-out",
            ".claude/demo-out",
            ".templatevid/demo-out",
        ]
        for bad_out in bad_outs:
            res = _run_demos(DEMOS_PY, "init", "macbook-3d-showcase", "--out", bad_out, "--root", str(ws), cwd=ws)
            self.assertNotEqual(res.returncode, 0, f"Should block --out={bad_out!r}")
        self.assertFalse(outside.exists())
        self.assertFalse((ws.parent / "escape").exists())

        # Also block writing inside the skill directory itself
        inside_skill = PACK / "should-never-be-created"
        with self.assertRaises(tv_demos.DemoRegistryError):
            tv_demos.init_demo_source("macbook-3d-showcase", inside_skill, base=PACK, workspace_root=ROOT)
        self.assertFalse(inside_skill.exists())

    def test_negative_init_refuses_overwrite_existing(self) -> None:
        # Existing dir with user file
        existing_dir = self.tmp / "already-here"
        existing_dir.mkdir()
        marker = existing_dir / "keep.txt"
        marker.write_text("user content", encoding="utf-8")
        res1 = _run_demos(DEMOS_PY, "init", "macbook-3d-showcase", "--out", str(existing_dir), cwd=self.tmp)
        self.assertNotEqual(res1.returncode, 0)
        self.assertEqual(marker.read_text(encoding="utf-8"), "user content")
        self.assertFalse((existing_dir / "titan.html").exists())

        # Existing empty dir
        empty_dir = self.tmp / "empty-dir"
        empty_dir.mkdir()
        res2 = _run_demos(DEMOS_PY, "init", "macbook-3d-showcase", "--out", str(empty_dir), cwd=self.tmp)
        self.assertNotEqual(res2.returncode, 0)
        self.assertEqual(list(empty_dir.iterdir()), [])

        # Existing regular file
        existing_file = self.tmp / "file-target"
        existing_file.write_text("file data", encoding="utf-8")
        res3 = _run_demos(DEMOS_PY, "init", "macbook-3d-showcase", "--out", str(existing_file), cwd=self.tmp)
        self.assertNotEqual(res3.returncode, 0)
        self.assertEqual(existing_file.read_text(encoding="utf-8"), "file data")

    def test_negative_init_blocks_symlink_ancestor(self) -> None:
        ws = self.tmp / "sym-ws"
        sym_parent = ws / "link-dir"
        sym_parent.mkdir(parents=True)
        real_is_symlink = Path.is_symlink

        def fake_is_symlink(self_path: Path) -> bool:
            if self_path == sym_parent:
                return True
            return real_is_symlink(self_path)

        with mock.patch.object(Path, "is_symlink", autospec=True, side_effect=fake_is_symlink):
            with self.assertRaises(tv_demos.DemoRegistryError):
                tv_demos.init_demo_source(
                    "macbook-3d-showcase",
                    "link-dir/new-demo",
                    base=PACK,
                    workspace_root=ws,
                )
        self.assertFalse((sym_parent / "new-demo").exists())


if __name__ == "__main__":
    unittest.main()
