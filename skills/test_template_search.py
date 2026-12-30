#!/usr/bin/env python3
"""Regression tests for Đợt 2 offline template search, CLI `run.py find`, MCP `search_templates`, and packaging."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"
SKILL_DIR = SKILLS_DIR / "templatevid"
SCRIPTS_DIR = SKILL_DIR / "scripts"
RUN_PY = SCRIPTS_DIR / "run.py"
MCP_PY = SCRIPTS_DIR / "mcp_server.py"
INSTALL_PY = SKILL_DIR / "install.py"

sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(ROOT / "app"))

import template_search as ts  # noqa: E402
import packs  # noqa: E402
import samples  # noqa: E402


class TestTemplateSearchEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = ts.TemplateSearchIndex(SKILL_DIR)
        cls.templates = json.loads((SKILL_DIR / "templates.json").read_text(encoding="utf-8-sig"))
        cls.demos = json.loads((SKILL_DIR / "demos.json").read_text(encoding="utf-8-sig"))

    def test_all_239_exact_ids_and_exact_names_rank_first(self) -> None:
        self.assertEqual(len(self.index.items), 239)
        self.assertEqual(len(self.templates), 239)

        demo_ready = 0
        demo_missing = 0
        for row in self.templates:
            tid = row["id"]
            name = row["name"]
            # Exact ID must rank #1
            by_id = self.index.search(tid, limit=3)
            self.assertGreaterEqual(len(by_id["results"]), 1, f"Missing exact ID result: {tid}")
            self.assertEqual(by_id["results"][0]["id"], tid, f"Exact ID did not rank #1: {tid}")
            self.assertTrue(by_id["results"][0]["exactMatch"])
            self.assertEqual(by_id["exactId"], tid)

            # Exact uppercase ID also ranks #1
            by_upper = self.index.search(tid.upper(), limit=1)
            self.assertEqual(by_upper["results"][0]["id"], tid)

            # Exact Vietnamese name must rank #1 (including names containing 'Không')
            by_name = self.index.search(name, limit=3)
            self.assertGreaterEqual(len(by_name["results"]), 1, f"Missing exact name result: {tid} ({name})")
            self.assertEqual(
                by_name["results"][0]["id"],
                tid,
                f"Exact name did not rank #1: {tid} ({name}) -> {[r['id'] for r in by_name['results']]}",
            )
            self.assertTrue(by_name["results"][0]["exactMatch"])

            # Style JSON and reference Markdown must exist offline even for missing-demo profiles
            self.assertTrue((SKILL_DIR / "styles" / f"{tid}.json").is_file())
            self.assertTrue((SKILL_DIR / "references" / row["file"]).is_file())

            if by_id["results"][0]["hasDemo"]:
                demo_ready += 1
            else:
                demo_missing += 1

        # Truthful demo counts: 135 runnable standalone demos + 104 missing demos (never claim 239 demos)
        self.assertEqual(demo_ready, 135)
        self.assertEqual(demo_missing, 104)

    def test_real_world_vietnamese_and_bilingual_queries(self) -> None:
        cases = [
            ("kể chuyện dân gian Việt Nam bằng sân khấu giấy", "san-khau-giay"),
            ("ke chuyen dan gian viet nam bang san khau giay", "san-khau-giay"),
            ("giải thích định lý Pythagore bằng phấn trắng trên bảng đen", "math-chalkboard"),
            ("Tôi muốn làm video về thí nghiệm hóa học cho học sinh", "chemistry-lab"),
            ("quảng cáo iPhone 3D", "iphone-spatial-reel"),
            ("làm video 30 giây quảng cáo iPhone 3D", "iphone-spatial-reel"),
            ("video 30 giây giải thích thí nghiệm hóa học", "chemistry-lab"),
            ("3d laptop product showcase", "macbook-3d-showcase"),
            ("nguoi hat dau", "nguoi-hat-dau"),
            ("hạt đậu", "nguoi-hat-dau"),
            ("bds do thi", "bds-do-thi-toi"),
            ("BĐS đô thị", "bds-do-thi-toi"),
        ]
        for query, expected_top in cases:
            res = self.index.search(query, limit=3)
            self.assertGreaterEqual(len(res["results"]), 1, f"No results for: {query}")
            self.assertLessEqual(len(res["results"]), 3)
            self.assertEqual(
                res["results"][0]["id"],
                expected_top,
                f"Expected #1={expected_top} for {query!r}, got {[r['id'] for r in res['results']]}",
            )

        # English folk paper theater query returns folk/paper storytelling styles including san-khau-giay
        en_folk = self.index.search("paper theater folk story", limit=3)
        self.assertIn("san-khau-giay", [r["id"] for r in en_folk["results"]])

        # Duration "30 giây" must never trigger paper styles on non-paper topics
        dur_res = self.index.search("làm video 30 giây quảng cáo iPhone 3D", limit=3)
        for item in dur_res["results"]:
            self.assertNotIn("giay", item["id"], f"'30 giây' leaked paper style {item['id']}")

    def test_dot21_ai_llm_dark_news_podcast_and_clarification(self) -> None:
        ai_groups = {"AI và công nghệ", "AI tự sáng tạo", "Công nghệ"}
        for q in (
            "trí tuệ nhân tạo",
            "làm video giải thích AI",
            "tri tue nhan tao trong 30 giay",
        ):
            res = self.index.search(q, limit=3)
            self.assertFalse(res["needsClarification"])
            self.assertGreaterEqual(len(res["results"]), 1, f"Missing AI results for {q!r}")
            for item in res["results"]:
                self.assertIn(item["group"], ai_groups, f"Non-AI group leaked for {q!r}: {item['id']} ({item['group']})")
                self.assertNotEqual(item["group"], "Giải trí")
                self.assertIn(q, item["command"])

        # Vietnamese LLM query must rank llm-transformer-3d #1, not physics
        llm_res = self.index.search("video giải thích mô hình ngôn ngữ lớn", limit=3)
        self.assertGreaterEqual(len(llm_res["results"]), 1)
        self.assertEqual(llm_res["results"][0]["id"], "llm-transformer-3d")
        self.assertNotIn("intuitive-3d-physics", [r["id"] for r in llm_res["results"]])

        # Dark vs light news tone must rank dark news #1 for 'nền tối' and light news for 'nền sáng'
        dark_news = self.index.search("bản tin thời sự nền tối", limit=3)
        self.assertEqual(dark_news["results"][0]["id"], "thoi-su-tone-toi")
        light_news = self.index.search("bản tin thời sự nền sáng", limit=3)
        self.assertIn(light_news["results"][0]["id"], {"thoi-su-tone-sang", "modern-news-canvas"})

        # Podcast / interview returns ONLY relevant podcast template (does not pad to 3 with maps/organs)
        pod_res = self.index.search("video phỏng vấn podcast", limit=3)
        self.assertEqual([r["id"] for r in pod_res["results"]], ["podcast-ke-chuyen"])
        self.assertEqual(pod_res["total"], 1)
        self.assertIn("video phỏng vấn podcast", pod_res["results"][0]["command"])

        # Exact-match style + negation drops unrelated weak tail like premiere-giai-tri
        stage_no3d = self.index.search("Sân khấu giấy không dùng 3D", limit=3)
        self.assertEqual([r["id"] for r in stage_no3d["results"]], ["san-khau-giay"])
        self.assertNotIn("premiere-giai-tri", [r["id"] for r in stage_no3d["results"]])

        # Empty, generic-only, or technical-only queries return 0 + single-intent clarifying question
        for vague in (
            "",
            "   ",
            "làm video",
            "một video 30 giây có phụ đề",
            "video dọc 9:16 30 giây có phụ đề tiếng Việt không nhạc",
            "xuất mp4 full hd 30fps có giọng đọc",
            "không 3d",
        ):
            res = self.index.search(vague, limit=3)
            self.assertEqual(res["total"], 0, f"Expected 0 for vague/tech query {vague!r}, got {res['results']}")
            self.assertEqual(res["results"], [])
            self.assertTrue(res["needsClarification"], f"Expected needsClarification=True for {vague!r}")
            self.assertIsInstance(res["clarification"], str)
            self.assertEqual(res["clarification"].count("?"), 1, f"Clarification must ask 1 single question: {res['clarification']}")

    def test_exclude_loose_topic_and_tone_matches(self) -> None:
        for query, allowed in [
            ("bản tin thời sự nền tối", {"thoi-su-tone-toi"}),
            ("thời sự nền sáng", {"thoi-su-tone-sang", "modern-news-canvas"}),
            ("video giải thích mô hình ngôn ngữ lớn", {"llm-transformer-3d"}),
        ]:
            hits = self.index.search(query, limit=3)["results"]
            self.assertTrue(hits)
            self.assertLessEqual({hit["id"] for hit in hits}, allowed)

    def test_basic_negation_and_protected_vietnamese_compounds(self) -> None:
        # Negating 3D excludes all threejs / 3d styles
        no_3d = self.index.search("kể chuyện dân gian không 3d", limit=10)
        self.assertIn("3d", no_3d["negated"])
        self.assertGreaterEqual(len(no_3d["results"]), 2)
        for item in no_3d["results"]:
            self.assertNotEqual(item["renderer"], "threejs", f"3D renderer leaked: {item['id']}")
            self.assertNotIn("3d", item["id"].split("-"), f"3D id leaked: {item['id']}")

        # Map without 3D keeps 2D maps only
        map_no_3d = self.index.search("bản đồ không phải 3d", limit=5)
        self.assertGreaterEqual(len(map_no_3d["results"]), 3)
        for item in map_no_3d["results"]:
            self.assertNotEqual(item["renderer"], "threejs")

        # Negating Roblox excludes roblox & blocky styles
        no_roblox = self.index.search("kể chuyện không dùng roblox", limit=15)
        ids_no_roblox = {item["id"] for item in no_roblox["results"]}
        self.assertNotIn("phim-roblox-3d", ids_no_roblox)
        self.assertNotIn("nguoi-khoi-vuong", ids_no_roblox)

        # English & dash negation
        en_no_3d = self.index.search("story without 3d", limit=10)
        self.assertTrue(en_no_3d["results"])
        self.assertTrue(all(it["renderer"] != "threejs" for it in en_no_3d["results"]))

        dash_no_3d = self.index.search("story -3d", limit=10)
        self.assertTrue(dash_no_3d["results"])
        self.assertTrue(all(it["renderer"] != "threejs" for it in dash_no_3d["results"]))

        # Protected Vietnamese compounds containing 'không' must NOT be treated as negations
        self.assertEqual(self.index.search("không gian spatial flow", limit=1)["results"][0]["id"], "khong-gian-spatial-flow")
        self.assertEqual(self.index.search("Radar Hàng Không & Hộp Đen 3D", limit=1)["results"][0]["id"], "aviation-blackbox-radar")
        # Non-visual audio preference ("không nhạc") must not exclude visual styles
        no_music = self.index.search("sân khấu giấy không nhạc", limit=3)
        self.assertEqual(no_music["results"][0]["id"], "san-khau-giay")

    def test_no_match_never_fabricates_results(self) -> None:
        for gibberish in (
            "khongtontaixyz987654",
            "món phở bò sao hỏa zzz999",
            "video làm xyz98765",
        ):
            res = self.index.search(gibberish, limit=3)
            self.assertEqual(res["total"], 0, f"Should not fabricate results for {gibberish!r}: {res['results']}")
            self.assertEqual(res["results"], [])
            self.assertFalse(res["needsClarification"])
            self.assertIsNone(res["clarification"])

    def test_exact_id_validation_rejects_invalid_without_guessing(self) -> None:
        ok = self.index.lookup_exact_id("mat-cat-ke-chuyen")
        self.assertTrue(ok["found"])
        self.assertEqual(ok["template"]["id"], "mat-cat-ke-chuyen")
        self.assertFalse(ok["template"]["hasDemo"])
        self.assertEqual(ok["template"]["demoStatus"], "missing")

        bad_typo = self.index.lookup_exact_id("san-khau-khong-ton-tai", suggest_limit=3)
        self.assertFalse(bad_typo["found"])
        self.assertIn("Không tìm thấy mẫu", bad_typo["error"])
        self.assertLessEqual(len(bad_typo["suggestions"]), 3)
        self.assertIn("san-khau-giay", [s["id"] for s in bad_typo["suggestions"]])

        bad_gibberish = self.index.lookup_exact_id("khong-ton-tai-999")
        self.assertFalse(bad_gibberish["found"])
        self.assertEqual(bad_gibberish["suggestions"], [])

    def test_copyable_command_preserves_description_or_explicit_topic_and_flags(self) -> None:
        # Without --topic, descriptive query is preserved inside copyable command
        res_desc = self.index.search("quảng cáo iPhone 3D", limit=3, review=True, aspect="9:16")
        cmd_desc = res_desc["results"][0]["command"]
        self.assertEqual(cmd_desc, "$templatevid --template iphone-spatial-reel --aspect 9:16 --review quảng cáo iPhone 3D")

        # With explicit --topic, explicit topic overrides description
        res_topic = self.index.search("sân khấu giấy", limit=3, topic="Cây cầu đom đóm", review=True)
        cmd_topic = res_topic["results"][0]["command"]
        self.assertEqual(cmd_topic, "$templatevid --template san-khau-giay --review Cây cầu đom đóm")

        # With bare exact ID and no --topic, placeholder is used
        res_bare = self.index.search("san-khau-giay", limit=1)
        self.assertEqual(res_bare["results"][0]["command"], "$templatevid --template san-khau-giay <chủ đề hoặc nội dung của bạn>")


class TestCLIFindAndMCPParity(unittest.TestCase):
    def _run_find(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(RUN_PY), "find", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_cli_find_json_and_text_modes(self) -> None:
        proc = self._run_find(
            "kể chuyện dân gian Việt Nam bằng sân khấu giấy",
            "--limit",
            "3",
            "--review",
            "--aspect",
            "9:16",
            "--json",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertLessEqual(len(data["results"]), 3)
        self.assertEqual(data["results"][0]["id"], "san-khau-giay")
        self.assertTrue(data["results"][0]["reason"])
        self.assertIn("--review", data["results"][0]["command"])
        self.assertIn("--aspect 9:16", data["results"][0]["command"])
        self.assertIn("kể chuyện dân gian Việt Nam bằng sân khấu giấy", data["results"][0]["command"])

        # Plain text mode retains `id | name | group` compatibility + prints Lý do and Lệnh
        txt = self._run_find("giải thích định lý Pythagore bằng phấn trắng trên bảng đen", "--limit", "3")
        self.assertEqual(txt.returncode, 0, txt.stderr)
        self.assertIn("math-chalkboard | Math Chalkboard | Giáo dục", txt.stdout)
        self.assertIn("Lý do:", txt.stdout)
        self.assertIn("Lệnh: $templatevid --template math-chalkboard", txt.stdout)

        # No-match JSON exits 0 with empty results; plain text exits 1
        empty_json = self._run_find("khongtontaixyz987654", "--json")
        self.assertEqual(empty_json.returncode, 0)
        self.assertEqual(json.loads(empty_json.stdout)["results"], [])
        empty_txt = self._run_find("khongtontaixyz987654")
        self.assertNotEqual(empty_txt.returncode, 0)

        # Clarification mode in CLI JSON and text (empty find, 'làm video', technical-only)
        for vague_args in (
            (),
            ("",),
            ("làm video",),
            ("một video 30 giây có phụ đề",),
            ("video dọc 9:16 30 giây có phụ đề tiếng Việt không nhạc",),
        ):
            jproc = self._run_find(*vague_args, "--json")
            self.assertEqual(jproc.returncode, 0, jproc.stderr)
            jdata = json.loads(jproc.stdout)
            self.assertEqual(jdata["total"], 0)
            self.assertEqual(jdata["results"], [])
            self.assertTrue(jdata["needsClarification"])
            self.assertEqual(jdata["clarification"].count("?"), 1)

            tproc = self._run_find(*vague_args)
            self.assertEqual(tproc.returncode, 0, tproc.stderr)
            self.assertIn("?", tproc.stdout)
            self.assertNotIn(" | ", tproc.stdout)

        # --exact accepts valid ID (including missing-demo profile) and rejects invalid ID
        exact_ok = self._run_find("mat-cat-ke-chuyen", "--exact", "--json")
        self.assertEqual(exact_ok.returncode, 0)
        self.assertTrue(json.loads(exact_ok.stdout)["found"])

        exact_bad = self._run_find("san-khau-sai-id", "--exact", "--json")
        self.assertNotEqual(exact_bad.returncode, 0)
        bad_payload = json.loads(exact_bad.stdout)
        self.assertFalse(bad_payload["found"])
        self.assertIn("Không tìm thấy mẫu", bad_payload["error"])

    def test_mcp_search_templates_uses_shared_offline_engine(self) -> None:
        proc = subprocess.Popen(
            [sys.executable, "-B", "-X", "utf8", str(MCP_PY)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None

        def rpc(req_id: int, method: str, params: dict) -> dict:
            msg = json.dumps({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params}, ensure_ascii=False)
            proc.stdin.write((msg + "\n").encode("utf-8"))
            proc.stdin.flush()
            line = proc.stdout.readline()
            return json.loads(line.decode("utf-8"))

        try:
            for idx, (q, expected) in enumerate(
                [
                    ("kể chuyện dân gian Việt Nam bằng sân khấu giấy", "san-khau-giay"),
                    ("giải thích định lý Pythagore bằng phấn trắng trên bảng đen", "math-chalkboard"),
                    ("Tôi muốn làm video về thí nghiệm hóa học cho học sinh", "chemistry-lab"),
                    ("quảng cáo iPhone 3D", "iphone-spatial-reel"),
                ],
                start=1,
            ):
                resp = rpc(idx, "tools/call", {"name": "search_templates", "arguments": {"query": q, "limit": 3}})
                payload = json.loads(resp["result"]["content"][0]["text"])
                self.assertEqual(payload["results"][0]["id"], expected, f"MCP search mismatch for {q!r}")
                self.assertIn("reason", payload["results"][0])
                self.assertIn("command", payload["results"][0])
                self.assertIn("demoStatus", payload["results"][0])

            neg_resp = rpc(10, "tools/call", {"name": "search_templates", "arguments": {"query": "kể chuyện dân gian không 3d", "limit": 5}})
            neg_payload = json.loads(neg_resp["result"]["content"][0]["text"])
            self.assertTrue(neg_payload["results"])
            self.assertTrue(all(r["renderer"] != "threejs" for r in neg_payload["results"]))

            # Đợt 2.1 MCP checks: AI, LLM, dark news, podcast (no padding), and technical-only clarification
            ai_mcp = json.loads(rpc(11, "tools/call", {"name": "search_templates", "arguments": {"query": "trí tuệ nhân tạo", "limit": 3}})["result"]["content"][0]["text"])
            self.assertTrue(ai_mcp["results"])
            self.assertTrue(all(r["group"] in {"AI và công nghệ", "AI tự sáng tạo", "Công nghệ"} for r in ai_mcp["results"]))

            pod_mcp = json.loads(rpc(12, "tools/call", {"name": "search_templates", "arguments": {"query": "video phỏng vấn podcast", "limit": 3}})["result"]["content"][0]["text"])
            self.assertEqual([r["id"] for r in pod_mcp["results"]], ["podcast-ke-chuyen"])

            clarify_mcp = json.loads(rpc(13, "tools/call", {"name": "search_templates", "arguments": {"query": "một video 30 giây có phụ đề", "limit": 3}})["result"]["content"][0]["text"])
            self.assertEqual(clarify_mcp["total"], 0)
            self.assertEqual(clarify_mcp["results"], [])
            self.assertTrue(clarify_mcp["needsClarification"])
            self.assertEqual(clarify_mcp["clarification"].count("?"), 1)
        finally:
            proc.stdin.close()
            stderr_out = proc.stderr.read()
            rc = proc.wait(timeout=5)
            proc.stdout.close()
            proc.stderr.close()
        self.assertEqual(rc, 0, stderr_out)
        self.assertEqual(stderr_out, b"")


class TestPackagingAndDocsDot2(unittest.TestCase):
    def test_template_search_packaged_in_master_zip_and_isolated_install(self) -> None:
        reg = samples.skill_profiles()
        _, zip_bytes = packs.archive("templatevid", reg, True)
        packs.validate_public_zip(zip_bytes, expect_master=True)

        work_tmp_base = ROOT / "work" / "dot2-test"
        work_tmp_base.mkdir(parents=True, exist_ok=True)
        tmp_dir = Path(tempfile.mkdtemp(prefix="install-", dir=str(work_tmp_base)))
        try:
            # Verify master ZIP entry directly
            zpath = tmp_dir / "master.zip"
            zpath.write_bytes(zip_bytes)
            with zipfile.ZipFile(zpath) as zf:
                self.assertIn("templatevid/scripts/template_search.py", set(zf.namelist()))

            # Isolated project install verifies template_search.py is copied and works standalone
            proj = tmp_dir / "proj"
            proj.mkdir()
            inst = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(INSTALL_PY), "--project", str(proj)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(inst.returncode, 0, inst.stderr)
            for plat in (".agents", ".claude"):
                ts_path = proj / plat / "skills" / "templatevid" / "scripts" / "template_search.py"
                self.assertTrue(ts_path.is_file(), f"Missing installed {ts_path}")

            # Run `run.py find` from the isolated installed copy
            installed_run = proj / ".agents" / "skills" / "templatevid" / "scripts" / "run.py"
            fproc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    str(installed_run),
                    "find",
                    "kể chuyện dân gian Việt Nam bằng sân khấu giấy",
                    "--limit",
                    "3",
                    "--json",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(fproc.returncode, 0, fproc.stderr)
            self.assertEqual(json.loads(fproc.stdout)["results"][0]["id"], "san-khau-giay")
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_skill_and_readmes_document_dot2_quick_call_flows(self) -> None:
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        readme_vi = (ROOT / "README.md").read_text(encoding="utf-8")
        readme_en = (ROOT / "docs" / "README.en.md").read_text(encoding="utf-8")

        for marker in (
            "$templatevid` trống",
            "$templatevid find",
            "chọn mẫu 2",
            "số thứ tự không hợp lệ",
            "chưa có danh sách gợi ý",
            "không cố lấp đủ 3",
            "Bạn muốn làm video về chủ đề hoặc phong cách nào?",
            "--exact",
            "--json",
            "template_search.py",
            "từ chối",
        ):
            self.assertIn(marker, skill_md, f"SKILL.md missing Đợt 2/2.1 marker: {marker}")

        for marker in ("$templatevid find", "chọn mẫu 2", "--exact", "--json", "Chat vs CLI"):
            self.assertIn(marker, readme_vi, f"README.md missing Đợt 2 marker: {marker}")
            self.assertIn(marker, readme_en, f"docs/README.en.md missing Đợt 2 marker: {marker}")


if __name__ == "__main__":
    unittest.main()
