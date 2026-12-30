#!/usr/bin/env python3
"""Subprocess integration tests for the TemplateVid stdio MCP server."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SKILLS_DIR = Path(__file__).resolve().parent
SERVER_SCRIPT = SKILLS_DIR / "templatevid" / "scripts" / "mcp_server.py"
LAUNCHER_SCRIPT = SKILLS_DIR / "templatevid" / "scripts" / "mcp_launcher.cjs"
TEMPLATES_JSON = SKILLS_DIR / "templatevid" / "templates.json"
EXPECTED_TOOLS = [
    "search_templates",
    "get_template",
    "list_demos",
    "open_templatevid_studio",
]


class StdioMCPClient:
    """Helper driving a real MCP stdio process (direct Python or Node launcher)."""

    def __init__(
        self,
        cmd: list[str] | None = None,
        *,
        env: dict[str, str] | None = None,
    ) -> None:
        self.proc = subprocess.Popen(
            cmd if cmd is not None else [sys.executable, "-B", "-X", "utf8", str(SERVER_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
        )

    def send_raw(self, raw_bytes: bytes) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(raw_bytes)
        self.proc.stdin.flush()

    def send_json(self, payload: Any) -> None:
        line = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
        self.send_raw(line.encode("utf-8"))

    def read_json(self) -> dict[str, Any]:
        assert self.proc.stdout is not None
        raw = self.proc.stdout.readline()
        if not raw:
            stderr_text = ""
            if self.proc.stderr is not None:
                stderr_text = self.proc.stderr.read().decode("utf-8", errors="replace")
            raise AssertionError(
                f"Unexpected EOF from MCP server (rc={self.proc.poll()}): {stderr_text}"
            )
        if not raw.endswith(b"\n"):
            raise AssertionError("MCP response was not newline-terminated")
        return json.loads(raw.decode("utf-8"))

    def request(
        self,
        req_id: str | int | None,
        method: str,
        params: Any = ...,
    ) -> dict[str, Any]:
        msg: dict[str, Any] = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not ...:
            msg["params"] = params
        self.send_json(msg)
        return self.read_json()

    def notify(self, method: str, params: Any = ...) -> None:
        msg: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not ...:
            msg["params"] = params
        self.send_json(msg)

    def close(self) -> tuple[int, bytes, bytes]:
        assert self.proc.stdin is not None
        assert self.proc.stdout is not None
        assert self.proc.stderr is not None
        if not self.proc.stdin.closed:
            self.proc.stdin.close()
        try:
            remaining_out = self.proc.stdout.read()
            remaining_err = self.proc.stderr.read()
            rc = self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait(timeout=5)
            raise AssertionError("MCP server did not terminate cleanly on stdin EOF")
        finally:
            self.proc.stdout.close()
            self.proc.stderr.close()
        return rc, remaining_out, remaining_err


class TestTemplateVidMCPServer(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(SERVER_SCRIPT.is_file(), f"Missing server: {SERVER_SCRIPT}")
        self.assertTrue(TEMPLATES_JSON.is_file(), f"Missing catalog: {TEMPLATES_JSON}")
        self.client = StdioMCPClient()

    def tearDown(self) -> None:
        rc, extra_out, extra_err = self.client.close()
        self.assertEqual(rc, 0, f"Server exited with {rc}: {extra_err!r}")
        self.assertEqual(extra_out, b"", f"Unexpected trailing stdout: {extra_out!r}")
        self.assertEqual(extra_err, b"", f"Unexpected stderr output: {extra_err!r}")

    def test_lifecycle_initialize_notifications_and_ping(self) -> None:
        init_resp = self.client.request(
            1,
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test-mcp", "version": "1.0.0"},
            },
        )
        self.assertEqual(init_resp["jsonrpc"], "2.0")
        self.assertEqual(init_resp["id"], 1)
        result = init_resp["result"]
        self.assertEqual(result["protocolVersion"], "2024-11-05")
        self.assertIn("tools", result["capabilities"])
        self.assertEqual(result["serverInfo"]["name"], "templatevid")

        # Fallback negotiation for unsupported protocol versions.
        fallback_resp = self.client.request(
            "init-2",
            "initialize",
            {"protocolVersion": "1999-01-01", "capabilities": {}},
        )
        self.assertEqual(fallback_resp["id"], "init-2")
        self.assertEqual(fallback_resp["result"]["protocolVersion"], "2024-11-05")

        # Notifications must never produce responses on stdout.
        self.client.notify("notifications/initialized")
        self.client.notify("notifications/cancelled", {"requestId": 999})
        self.client.notify("notifications/unknown_event", {"ok": True})

        ping_resp = self.client.request(2, "ping")
        self.assertEqual(ping_resp, {"jsonrpc": "2.0", "id": 2, "result": {}})

    def test_tools_list_exposes_four_readonly_tools(self) -> None:
        resp = self.client.request(10, "tools/list", {})
        self.assertEqual(resp["id"], 10)
        tools = resp["result"]["tools"]
        self.assertEqual(
            [t["name"] for t in tools],
            ["search_templates", "get_template", "list_demos", "open_templatevid_studio"],
        )
        for tool in tools:
            self.assertTrue(tool["annotations"]["readOnlyHint"])
            self.assertFalse(tool["annotations"]["destructiveHint"])
            self.assertIs(tool["inputSchema"]["additionalProperties"], False)

        studio_tool = tools[3]
        self.assertEqual(studio_tool["_meta"]["ui"]["resourceUri"], "ui://templatevid/studio.html")

        bad_cursor = self.client.request(11, "tools/list", {"cursor": "invalid"})
        self.assertEqual(bad_cursor["error"]["code"], -32602)

    def test_resources_and_studio_tools(self) -> None:
        res_list = self.client.request(50, "resources/list", {})
        resources = res_list["result"]["resources"]
        self.assertEqual(len(resources), 1)
        self.assertEqual(resources[0]["uri"], "ui://templatevid/studio.html")
        self.assertEqual(resources[0]["mimeType"], "text/html;profile=mcp-app")

        res_read = self.client.request(51, "resources/read", {"uri": "ui://templatevid/studio.html"})
        contents = res_read["result"]["contents"]
        self.assertEqual(len(contents), 1)
        self.assertIn("TemplateVid Studio", contents[0]["text"])
        self.assertIn("ui/initialize", contents[0]["text"])

        bad_uri = self.client.request(52, "resources/read", {"uri": "ui://templatevid/unknown.html"})
        self.assertEqual(bad_uri["error"]["code"], -32602)

        demos = self._call_tool_ok(53, "list_demos", {"status": "standalone_verified", "limit": 200})
        self.assertEqual(demos["total"], 135)
        self.assertEqual(len(demos["results"]), 135)
        self.assertEqual(demos["summary"]["total"], 239)

        tpl = self._call_tool_ok(54, "get_template", {"id": "vox-halftone"})
        self.assertIn("demo", tpl)
        self.assertEqual(tpl["demo"]["status"], "standalone_verified")
        self.assertTrue(tpl["demo"]["editableSource"])

        studio_resp = self.client.request(
            55,
            "tools/call",
            {
                "name": "open_templatevid_studio",
                "arguments": {"query": "vox", "status": "standalone_verified", "aspect": "16:9"},
            },
        )
        sc = studio_resp["result"]["structuredContent"]
        self.assertEqual(len(sc["allStyles"]), 239)
        self.assertEqual(sc["selectedAspect"], "16:9")
        self.assertTrue(any(s["id"] == "vox-halftone" for s in sc["styles"]))

        for bad_call in (
            ("list_demos", {"status": "bogus"}),
            ("list_demos", {"limit": 0}),
            ("list_demos", {"extra": 1}),
            ("open_templatevid_studio", {"aspect": "4:3"}),
            ("open_templatevid_studio", {"status": "bogus"}),
        ):
            r = self.client.request(56, "tools/call", {"name": bad_call[0], "arguments": bad_call[1]})
            self.assertEqual(r["error"]["code"], -32602, f"Expected -32602 for {bad_call}")

    def _call_tool_ok(self, req_id: int, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        resp = self.client.request(
            req_id,
            "tools/call",
            {"name": name, "arguments": arguments},
        )
        self.assertIn("result", resp, f"Expected result, got: {resp}")
        result = resp["result"]
        self.assertFalse(result.get("isError", False), f"Unexpected tool error: {result}")
        content = result["content"]
        self.assertEqual(len(content), 1)
        self.assertEqual(content[0]["type"], "text")
        return json.loads(content[0]["text"])

    def test_search_templates_vietnamese_accents_and_d_stroke(self) -> None:
        # Lowercase đ <-> d matching.
        unaccented = self._call_tool_ok(
            20, "search_templates", {"query": "nguoi hat dau", "limit": 5}
        )
        self.assertGreaterEqual(unaccented["total"], 1)
        self.assertEqual(unaccented["results"][0]["id"], "nguoi-hat-dau")
        self.assertIn("Đậu", unaccented["results"][0]["name"])

        accented_d = self._call_tool_ok(
            21, "search_templates", {"query": "hạt đậu", "limit": 5}
        )
        self.assertEqual(accented_d["results"][0]["id"], "nguoi-hat-dau")

        single_d = self._call_tool_ok(
            22, "search_templates", {"query": "đậu", "limit": 5}
        )
        self.assertEqual(single_d["results"][0]["id"], "nguoi-hat-dau")
        ids_for_dau = {item["id"] for item in single_d["results"]}
        self.assertIn("nguoi-hat-dau", ids_for_dau)

        # Uppercase Đ <-> D matching in name ("BĐS đô thị tối") and group ("Bất động sản").
        upper_d_query = self._call_tool_ok(
            23, "search_templates", {"query": "bds do thi", "limit": 5}
        )
        self.assertEqual(upper_d_query["results"][0]["id"], "bds-do-thi-toi")

        accented_upper_d = self._call_tool_ok(
            24, "search_templates", {"query": "BĐS đô thị", "limit": 5}
        )
        self.assertEqual(accented_upper_d["results"][0]["id"], "bds-do-thi-toi")

        group_query = self._call_tool_ok(
            25, "search_templates", {"query": "bat dong san", "limit": 5}
        )
        self.assertEqual(len(group_query["results"]), 5)
        for entry in group_query["results"]:
            self.assertEqual(entry["group"], "Bất động sản")

    def test_search_templates_bounds_and_no_match(self) -> None:
        default_bounded = self._call_tool_ok(30, "search_templates", {"query": "3d"})
        self.assertEqual(default_bounded["limit"], 10)
        self.assertEqual(len(default_bounded["results"]), 10)
        self.assertGreater(default_bounded["total"], 10)

        tight_limit = self._call_tool_ok(
            31, "search_templates", {"query": "3d", "limit": 2}
        )
        self.assertEqual(len(tight_limit["results"]), 2)

        max_limit = self._call_tool_ok(
            32, "search_templates", {"query": "3d", "limit": 50}
        )
        self.assertLessEqual(len(max_limit["results"]), 50)

        empty_res = self._call_tool_ok(
            33, "search_templates", {"query": "khongtontaixyz987654"}
        )
        self.assertEqual(empty_res["total"], 0)
        self.assertEqual(empty_res["results"], [])

    def test_get_template_reads_reference_markdown_and_handles_missing_id(self) -> None:
        tpl = self._call_tool_ok(
            40, "get_template", {"id": "sach-giay-bat-3d"}
        )
        self.assertEqual(tpl["id"], "sach-giay-bat-3d")
        self.assertEqual(tpl["name"], "Sách Giấy Bật 3D")
        self.assertEqual(tpl["file"], "vidai-sach-giay-bat-3d.md")
        self.assertIsInstance(tpl["content"], str)
        self.assertGreater(len(tpl["content"].strip()), 20)
        self.assertIn("style", tpl)
        self.assertEqual(tpl["style"]["id"], "sach-giay-bat-3d")
        self.assertIn("palette", tpl["style"])
        self.assertIn("demo", tpl)
        self.assertEqual(tpl["demo"]["status"], "standalone_verified")

        # Digit-leading slug id from templates.json.
        tpl_digit = self._call_tool_ok(
            41, "get_template", {"id": "3d-globe-network"}
        )
        self.assertEqual(tpl_digit["id"], "3d-globe-network")
        self.assertGreater(len(tpl_digit["content"].strip()), 20)

        # Syntactically valid slug that is not in templates.json -> tool isError.
        missing_resp = self.client.request(
            42,
            "tools/call",
            {"name": "get_template", "arguments": {"id": "khong-ton-tai-999"}},
        )
        self.assertTrue(missing_resp["result"]["isError"])
        err_payload = json.loads(missing_resp["result"]["content"][0]["text"])
        self.assertIn("not found", err_payload["error"].lower())

    def test_strict_validation_and_path_traversal_rejection(self) -> None:
        invalid_search_cases: list[Any] = [
            {},
            {"query": ""},
            {"query": "   "},
            {"query": 123},
            {"query": None},
            {"query": "a" * 201},
            {"query": "abc\x00def"},
            {"query": "abc\ndef"},
            {"query": "3d", "limit": 0},
            {"query": "3d", "limit": -1},
            {"query": "3d", "limit": 51},
            {"query": "3d", "limit": True},
            {"query": "3d", "limit": False},
            {"query": "3d", "limit": "5"},
            {"query": "3d", "limit": 2.5},
            {"query": "3d", "limit": None},
            {"query": "3d", "extra": 1},
        ]
        for idx, bad_args in enumerate(invalid_search_cases, start=100):
            resp = self.client.request(
                idx,
                "tools/call",
                {"name": "search_templates", "arguments": bad_args},
            )
            self.assertIn("error", resp, f"Expected error for search args {bad_args!r}")
            self.assertEqual(resp["error"]["code"], -32602)

        traversal_and_invalid_ids: list[Any] = [
            {},
            {"id": ""},
            {"id": "   "},
            {"id": 42},
            {"id": None},
            {"id": "../templates.json"},
            {"id": "../../AGENTS.md"},
            {"id": "../scripts/mcp_server.py"},
            {"id": "..\\templates.json"},
            {"id": "/etc/passwd"},
            {"id": "C:\\Windows\\win.ini"},
            {"id": "vidai-nguoi-que.md"},
            {"id": "UPPERCASE-ID"},
            {"id": "-leading-hyphen"},
            {"id": "trailing-hyphen-"},
            {"id": "double--hyphen"},
            {"id": "sach-giay-bat-3d\x00"},
            {"id": "a" * 129},
            {"id": "sach-giay-bat-3d", "path": "../templates.json"},
        ]
        for idx, bad_args in enumerate(traversal_and_invalid_ids, start=200):
            resp = self.client.request(
                idx,
                "tools/call",
                {"name": "get_template", "arguments": bad_args},
            )
            self.assertIn("error", resp, f"Expected error for get args {bad_args!r}")
            self.assertEqual(resp["error"]["code"], -32602)

    def test_jsonrpc_protocol_errors_and_recovery(self) -> None:
        # Malformed JSON -> -32700 Parse error.
        self.client.send_raw(b"{not-valid-json\n")
        parse_err = self.client.read_json()
        self.assertIsNone(parse_err["id"])
        self.assertEqual(parse_err["error"]["code"], -32700)

        # Invalid UTF-8 -> -32700 Parse error.
        self.client.send_raw(b"\xff\xfe\n")
        utf8_err = self.client.read_json()
        self.assertIsNone(utf8_err["id"])
        self.assertEqual(utf8_err["error"]["code"], -32700)

        # Non-object JSON -> -32600 Invalid Request.
        self.client.send_json([1, 2, 3])
        arr_err = self.client.read_json()
        self.assertIsNone(arr_err["id"])
        self.assertEqual(arr_err["error"]["code"], -32600)

        # Boolean id -> -32600 Invalid Request.
        self.client.send_json({"jsonrpc": "2.0", "id": True, "method": "ping"})
        bool_id_err = self.client.read_json()
        self.assertIsNone(bool_id_err["id"])
        self.assertEqual(bool_id_err["error"]["code"], -32600)

        # Wrong jsonrpc version -> -32600 Invalid Request.
        self.client.send_json({"jsonrpc": "1.0", "id": 301, "method": "ping"})
        ver_err = self.client.read_json()
        self.assertEqual(ver_err["id"], 301)
        self.assertEqual(ver_err["error"]["code"], -32600)

        # Unknown method -> -32601 Method not found.
        unknown_method = self.client.request(302, "prompts/nonexistent", {})
        self.assertEqual(unknown_method["error"]["code"], -32601)

        # Unknown tool -> -32602 Invalid params.
        unknown_tool = self.client.request(
            303, "tools/call", {"name": "write_file", "arguments": {}}
        )
        self.assertEqual(unknown_tool["error"]["code"], -32602)

        # Non-object tool arguments -> -32602 Invalid params.
        bad_tool_args = self.client.request(
            304, "tools/call", {"name": "get_template", "arguments": ["bad"]}
        )
        self.assertEqual(bad_tool_args["error"]["code"], -32602)

        # Blank line ignored; server continues serving valid requests.
        self.client.send_raw(b"\n   \r\n")
        recovered = self.client.request(305, "ping")
        self.assertEqual(recovered, {"jsonrpc": "2.0", "id": 305, "result": {}})


@unittest.skipUnless(shutil.which("node"), "Node.js required for mcp_launcher.cjs tests")
class TestMCPLauncherReal(unittest.TestCase):
    """REAL execution tests of skills/templatevid/scripts/mcp_launcher.cjs on the current host."""

    def setUp(self) -> None:
        self.node = shutil.which("node")
        assert self.node is not None
        self.assertTrue(LAUNCHER_SCRIPT.is_file(), f"Missing launcher: {LAUNCHER_SCRIPT}")

    def _run_real_handshake_and_assert_pure_stdio(
        self,
        cmd: list[str],
        *,
        env: dict[str, str] | None = None,
    ) -> None:
        client = StdioMCPClient(cmd, env=env)
        try:
            init_resp = client.request(
                1,
                "initialize",
                {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "a03-real-test", "version": "1.0.0"},
                },
            )
            self.assertEqual(init_resp["jsonrpc"], "2.0")
            self.assertEqual(init_resp["id"], 1)
            self.assertEqual(init_resp["result"]["serverInfo"]["name"], "templatevid")

            client.notify("notifications/initialized")
            ping_resp = client.request(2, "ping")
            self.assertEqual(ping_resp, {"jsonrpc": "2.0", "id": 2, "result": {}})

            tools_resp = client.request(3, "tools/list", {})
            self.assertEqual(
                [t["name"] for t in tools_resp["result"]["tools"]],
                EXPECTED_TOOLS,
            )

            search_resp = client.request(
                4,
                "tools/call",
                {"name": "search_templates", "arguments": {"query": "sân khấu giấy", "limit": 3}},
            )
            payload = json.loads(search_resp["result"]["content"][0]["text"])
            self.assertEqual(payload["results"][0]["id"], "san-khau-giay")
        finally:
            rc, extra_out, extra_err = client.close()

        self.assertEqual(rc, 0, f"Launcher exited with {rc}: {extra_err!r}")
        self.assertEqual(extra_out, b"", f"Non-JSON-RPC or trailing stdout: {extra_out!r}")
        self.assertEqual(extra_err, b"", f"Unexpected stderr on healthy launch: {extra_err!r}")

    def test_real_launcher_stdio_handshake_four_tools_and_clean_eof(self) -> None:
        env = dict(os.environ)
        env.pop("TEMPLATEVID_PYTHON", None)
        self._run_real_handshake_and_assert_pure_stdio([self.node, str(LAUNCHER_SCRIPT)], env=env)

    def test_real_launcher_explicit_python_and_skill_paths_with_spaces_and_unicode(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tv-a03-real-") as tmp_raw:
            tmp_root = Path(tmp_raw).resolve()
            # 1. Create a lightweight venv (--without-pip) at a Unicode+space path (no mklink / cmd needed)
            unicode_venv = tmp_root / "Thư mục Python có dấu cách"
            venv_res = subprocess.run(
                [sys.executable, "-m", "venv", "--without-pip", str(unicode_venv)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(venv_res.returncode, 0, venv_res.stderr + venv_res.stdout)
            unicode_py_exe = (
                unicode_venv / "Scripts" / "python.exe"
                if sys.platform == "win32"
                else unicode_venv / "bin" / "python3"
            )
            self.assertTrue(unicode_py_exe.is_file(), f"Missing venv python: {unicode_py_exe}")

            # Copy skill scripts + catalog into a Unicode+space skill directory too
            unicode_skill = tmp_root / "Dự án Skill có dấu cách" / "templatevid"
            shutil.copytree(
                SKILLS_DIR / "templatevid",
                unicode_skill,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "node_modules", ".templatevid"),
            )
            unicode_launcher = unicode_skill / "scripts" / "mcp_launcher.cjs"
            abs_node = str(Path(self.node).resolve(strict=True))

            # Override via --python flag with spaces & Unicode (even with empty PATH)
            env_empty_path = dict(os.environ)
            env_empty_path.pop("TEMPLATEVID_PYTHON", None)
            env_empty_path["PATH"] = ""
            self._run_real_handshake_and_assert_pure_stdio(
                [abs_node, str(unicode_launcher), "--python", str(unicode_py_exe)],
                env=env_empty_path,
            )

            # Override via TEMPLATEVID_PYTHON env var with spaces & Unicode (even with empty PATH)
            env_override = dict(env_empty_path)
            env_override["TEMPLATEVID_PYTHON"] = str(unicode_py_exe)
            self._run_real_handshake_and_assert_pure_stdio(
                [abs_node, str(unicode_launcher)],
                env=env_override,
            )

    def test_real_launcher_isolated_path_python3_only_and_python_only(self) -> None:
        abs_node = str(Path(self.node).resolve(strict=True))
        with tempfile.TemporaryDirectory(prefix="tv-a03-path-") as tmp_raw:
            tmp_root = Path(tmp_raw).resolve()
            base_env = dict(os.environ)
            base_env.pop("TEMPLATEVID_PYTHON", None)

            if sys.platform != "win32":
                py_target = Path(sys.executable).resolve(strict=True)

                # Unix REAL test 1: PATH containing ONLY `python3` (no `python` alias)
                only_py3 = tmp_root / "path-only-python3"
                only_py3.mkdir()
                (only_py3 / "python3").symlink_to(py_target)
                env_py3 = dict(base_env)
                env_py3["PATH"] = str(only_py3)
                self._run_real_handshake_and_assert_pure_stdio(
                    [abs_node, str(LAUNCHER_SCRIPT)],
                    env=env_py3,
                )

                # Unix REAL test 2: PATH containing ONLY `python` (no `python3`)
                only_py = tmp_root / "path-only-python"
                only_py.mkdir()
                (only_py / "python").symlink_to(py_target)
                env_py = dict(base_env)
                env_py["PATH"] = str(only_py)
                self._run_real_handshake_and_assert_pure_stdio(
                    [abs_node, str(LAUNCHER_SCRIPT)],
                    env=env_py,
                )
            else:
                # Windows REAL test: isolated PATH containing ONLY `python.exe` from venv --without-pip
                iso_venv = tmp_root / "path-only-python-venv"
                venv_res = subprocess.run(
                    [sys.executable, "-m", "venv", "--without-pip", str(iso_venv)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                self.assertEqual(venv_res.returncode, 0, venv_res.stderr + venv_res.stdout)
                scripts_dir = iso_venv / "Scripts"
                for extra in scripts_dir.glob("python3*.exe"):
                    extra.unlink(missing_ok=True)
                self.assertTrue((scripts_dir / "python.exe").is_file())
                self.assertFalse((scripts_dir / "python3.exe").exists())
                self.assertFalse((scripts_dir / "py.exe").exists())

                env_py = dict(base_env)
                env_py["PATH"] = str(scripts_dir)
                self._run_real_handshake_and_assert_pure_stdio(
                    [abs_node, str(LAUNCHER_SCRIPT)],
                    env=env_py,
                )

    def test_real_launcher_missing_runtime_and_bad_override_stderr_guidance_only(self) -> None:
        # 1. Empty PATH and no TEMPLATEVID_PYTHON -> fails with empty stdout and clear stderr guidance
        env_no_py = dict(os.environ)
        env_no_py.pop("TEMPLATEVID_PYTHON", None)
        env_no_py["PATH"] = ""
        res = subprocess.run(
            [self.node, str(LAUNCHER_SCRIPT)],
            env=env_no_py,
            capture_output=True,
            timeout=15,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(res.stdout, b"", f"Missing-runtime error leaked to stdout: {res.stdout!r}")
        stderr_text = res.stderr.decode("utf-8", errors="replace")
        for token in ("3.10", "TEMPLATEVID_PYTHON", "--python", "mcp_server.py"):
            self.assertIn(token, stderr_text)

        # 2. Invalid explicit --python path with spaces/Unicode -> fails cleanly on stderr only
        res_bad = subprocess.run(
            [self.node, str(LAUNCHER_SCRIPT), "--python", "/khong ton tai/Dự án tiếng Việt/python3"],
            env=env_no_py,
            capture_output=True,
            timeout=15,
        )
        self.assertNotEqual(res_bad.returncode, 0)
        self.assertEqual(res_bad.stdout, b"")
        bad_err = res_bad.stderr.decode("utf-8", errors="replace")
        self.assertIn("--python", bad_err)
        self.assertIn("mcp_server.py", bad_err)


@unittest.skipUnless(shutil.which("node"), "Node.js required for mcp_launcher.cjs matrix simulation")
class TestMCPLauncherCrossPlatformMatrixSimulated(unittest.TestCase):
    """SIMULATED cross-platform probe tests (Windows, Ubuntu/Linux, macOS) using mocked spawnSync."""

    def _run_simulated_case(self, payload: dict[str, Any]) -> dict[str, Any]:
        node = shutil.which("node")
        assert node is not None
        js = r"""
const launcher = require(process.argv[1]);
const cfg = JSON.parse(process.argv[2]);
const probes = [];
const spawnSyncFn = (cmd, args) => {
  const key = args[0] === '-3' ? `${cmd} -3` : cmd;
  probes.push({ cmd, args });
  const mock = cfg.mocks[key];
  if (!mock) {
    const err = new Error(`spawnSync ${cmd} ENOENT`);
    err.code = 'ENOENT';
    return { error: err, status: null, stdout: '', stderr: '' };
  }
  return {
    error: null,
    status: mock.status ?? 0,
    stdout: mock.stdout ?? '',
    stderr: mock.stderr ?? '',
  };
};
const res = launcher.resolvePythonCandidate({
  platform: cfg.platform,
  argv: cfg.argv || [],
  env: cfg.env || {},
  serverPath: cfg.serverPath || '/repo/skills/templatevid/scripts/mcp_server.py',
  spawnSyncFn,
});
process.stdout.write(JSON.stringify({ res, probes }));
"""
        proc = subprocess.run(
            [node, "-e", js, str(LAUNCHER_SCRIPT), json.dumps(payload, ensure_ascii=False)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        return json.loads(proc.stdout)

    def test_simulated_windows_with_and_without_python_alias_and_old_versions(self) -> None:
        # Windows with python >= 3.10
        out1 = self._run_simulated_case({
            "platform": "win32",
            "mocks": {"python": {"stdout": "TVPY:3.11.8\n"}},
        })
        self.assertTrue(out1["res"]["ok"])
        self.assertEqual(out1["res"]["selected"]["label"], "python")
        self.assertEqual(out1["res"]["version"], "3.11.8")

        # Windows WITHOUT `python` alias, WITH `py -3` (3.11.8)
        out2 = self._run_simulated_case({
            "platform": "win32",
            "mocks": {"py -3": {"stdout": "TVPY:3.11.8\n"}},
        })
        self.assertTrue(out2["res"]["ok"])
        self.assertEqual(out2["res"]["selected"]["label"], "py -3")
        self.assertEqual([p["cmd"] for p in out2["probes"]], ["python", "py"])

        # Windows with OLD `python` (3.9.18) -> skipped, picks `py -3` (3.12.2)
        out3 = self._run_simulated_case({
            "platform": "win32",
            "mocks": {
                "python": {"stdout": "TVPY:3.9.18\n"},
                "py -3": {"stdout": "TVPY:3.12.2\n"},
            },
        })
        self.assertTrue(out3["res"]["ok"])
        self.assertEqual(out3["res"]["selected"]["label"], "py -3")
        self.assertEqual(out3["res"]["attempts"][0]["reason"], "too_old")

        # Windows with OLD `python` (2.7.18), missing `py -3`, valid `python3` (3.10.0)
        out4 = self._run_simulated_case({
            "platform": "win32",
            "mocks": {
                "python": {"stdout": "TVPY:2.7.18\n"},
                "python3": {"stdout": "TVPY:3.10.0\n"},
            },
        })
        self.assertTrue(out4["res"]["ok"])
        self.assertEqual(out4["res"]["selected"]["label"], "python3")

        # Windows with ONLY old Python 3.9 -> fails with clear guidance
        out5 = self._run_simulated_case({
            "platform": "win32",
            "mocks": {"python": {"stdout": "TVPY:3.9.18\n"}},
        })
        self.assertFalse(out5["res"]["ok"])
        err5 = out5["res"]["errorMessage"]
        self.assertIn("3.9.18", err5)
        self.assertIn("py -3", err5)
        self.assertIn("TEMPLATEVID_PYTHON", err5)
        self.assertIn("mcp_server.py", err5)

    def test_simulated_ubuntu_linux_with_and_without_python_alias_and_old_versions(self) -> None:
        # Ubuntu WITHOUT `python` alias, WITH `python3` (3.11.6) -> never probes `py`
        out1 = self._run_simulated_case({
            "platform": "linux",
            "mocks": {"python3": {"stdout": "TVPY:3.11.6\n"}},
        })
        self.assertTrue(out1["res"]["ok"])
        self.assertEqual(out1["res"]["selected"]["label"], "python3")
        self.assertEqual([p["cmd"] for p in out1["probes"]], ["python3"])

        # Ubuntu with OLD `python3` (3.8.10) and valid `python` (3.11.6) -> skips 3.8, selects `python`
        out2 = self._run_simulated_case({
            "platform": "linux",
            "mocks": {
                "python3": {"stdout": "TVPY:3.8.10\n"},
                "python": {"stdout": "TVPY:3.11.6\n"},
            },
        })
        self.assertTrue(out2["res"]["ok"])
        self.assertEqual(out2["res"]["selected"]["label"], "python")
        self.assertEqual(out2["res"]["attempts"][0]["reason"], "too_old")

        # Ubuntu with neither -> fails cleanly without probing `py`, includes apt guidance
        out3 = self._run_simulated_case({"platform": "linux", "mocks": {}})
        self.assertFalse(out3["res"]["ok"])
        self.assertEqual([p["cmd"] for p in out3["probes"]], ["python3", "python"])
        self.assertIn("apt install", out3["res"]["errorMessage"])
        self.assertIn("python3 -B -X utf8", out3["res"]["errorMessage"])

    def test_simulated_macos_with_and_without_python_alias_and_old_versions(self) -> None:
        # macOS WITHOUT `python` alias, WITH `python3` (3.12.1) -> never probes `py`
        out1 = self._run_simulated_case({
            "platform": "darwin",
            "mocks": {"python3": {"stdout": "TVPY:3.12.1\n"}},
        })
        self.assertTrue(out1["res"]["ok"])
        self.assertEqual(out1["res"]["selected"]["label"], "python3")
        self.assertEqual([p["cmd"] for p in out1["probes"]], ["python3"])

        # macOS with OLD system `python3` (3.9.6) and valid `python` (3.11.9) -> skips 3.9, selects `python`
        out2 = self._run_simulated_case({
            "platform": "darwin",
            "mocks": {
                "python3": {"stdout": "TVPY:3.9.6\n"},
                "python": {"stdout": "TVPY:3.11.9\n"},
            },
        })
        self.assertTrue(out2["res"]["ok"])
        self.assertEqual(out2["res"]["selected"]["label"], "python")
        self.assertEqual(out2["res"]["attempts"][0]["reason"], "too_old")

        # macOS with neither -> fails with Homebrew guidance
        out3 = self._run_simulated_case({"platform": "darwin", "mocks": {}})
        self.assertFalse(out3["res"]["ok"])
        self.assertEqual([p["cmd"] for p in out3["probes"]], ["python3", "python"])
        self.assertIn("brew install", out3["res"]["errorMessage"])
        self.assertIn("python3 -B -X utf8", out3["res"]["errorMessage"])

    def test_simulated_explicit_overrides_with_spaces_unicode_and_no_silent_fallback(self) -> None:
        for plat, custom_path in (
            ("win32", r"C:\Dự án tiếng Việt\Python 3.11\python.exe"),
            ("linux", "/home/người dùng/dự án/python 3.11"),
            ("darwin", "/Users/Người dùng/Dự án/python 3.12"),
        ):
            # --python overrides TEMPLATEVID_PYTHON and works with spaces & Unicode
            out_cli = self._run_simulated_case({
                "platform": plat,
                "argv": ["--python", custom_path],
                "env": {"TEMPLATEVID_PYTHON": "/should/not/be/used"},
                "mocks": {custom_path: {"stdout": "TVPY:3.11.9\n"}},
            })
            self.assertTrue(out_cli["res"]["ok"], f"Failed CLI override on {plat}")
            self.assertEqual(out_cli["res"]["selected"]["command"], custom_path)
            self.assertEqual([p["cmd"] for p in out_cli["probes"]], [custom_path])

            # TEMPLATEVID_PYTHON works when --python not given
            out_env = self._run_simulated_case({
                "platform": plat,
                "env": {"TEMPLATEVID_PYTHON": custom_path},
                "mocks": {custom_path: {"stdout": "TVPY:3.12.0\n"}},
            })
            self.assertTrue(out_env["res"]["ok"], f"Failed env override on {plat}")
            self.assertEqual(out_env["res"]["selected"]["command"], custom_path)

            # Explicit override pointing to old Python 3.9 must fail WITHOUT falling back to valid system Python
            out_old = self._run_simulated_case({
                "platform": plat,
                "argv": ["--python", custom_path],
                "mocks": {
                    custom_path: {"stdout": "TVPY:3.9.18\n"},
                    "python": {"stdout": "TVPY:3.12.0\n"},
                    "python3": {"stdout": "TVPY:3.12.0\n"},
                },
            })
            self.assertFalse(out_old["res"]["ok"])
            self.assertEqual([p["cmd"] for p in out_old["probes"]], [custom_path])
            self.assertIn("3.9.18", out_old["res"]["errorMessage"])


if __name__ == "__main__":
    unittest.main()
