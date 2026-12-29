#!/usr/bin/env python3
"""Subprocess integration tests for the TemplateVid stdio MCP server."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any

SKILLS_DIR = Path(__file__).resolve().parent
SERVER_SCRIPT = SKILLS_DIR / "templatevid" / "scripts" / "mcp_server.py"
TEMPLATES_JSON = SKILLS_DIR / "templatevid" / "templates.json"


class StdioMCPClient:
    """Helper driving the real mcp_server.py process over newline JSON-RPC stdio."""

    def __init__(self) -> None:
        self.proc = subprocess.Popen(
            [sys.executable, "-B", str(SERVER_SCRIPT)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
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


if __name__ == "__main__":
    unittest.main()
