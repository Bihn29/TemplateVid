#!/usr/bin/env python3
"""Tests for P0.6: plugin manifests, MCP config, temp dual install, and installed MCP server."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "skills" / "templatevid" / "install.py"


def _validate_manifest_set(repo_root: Path) -> list[str]:
    errors: list[str] = []
    manifest_paths = (
        ("plugin.json", repo_root / "plugin.json"),
        (".claude-plugin/plugin.json", repo_root / ".claude-plugin" / "plugin.json"),
        (".cursor-plugin/plugin.json", repo_root / ".cursor-plugin" / "plugin.json"),
        ("mcp_config.json", repo_root / "mcp_config.json"),
    )
    for label, path in manifest_paths:
        if not path.is_file():
            errors.append(f"Missing manifest: {label}")
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid JSON in {label}: {exc}")
            continue
        if not isinstance(doc, dict):
            errors.append(f"{label}: root must be object")
            continue

        if label == "mcp_config.json":
            srv = ((doc.get("mcpServers") or {}).get("templatevid")) or {}
            args = srv.get("args") or []
            if srv.get("command") not in ("python", "python3"):
                errors.append(f"{label}: invalid MCP command {srv.get('command')!r}")
            if not any(isinstance(a, str) and a.endswith("/skills/templatevid/scripts/mcp_server.py") for a in args):
                errors.append(f"{label}: missing mcp_server.py path in args")
            if not (repo_root / "skills" / "templatevid" / "scripts" / "mcp_server.py").is_file():
                errors.append(f"{label}: target mcp_server.py does not exist")
        else:
            if doc.get("name") != "templatevid":
                errors.append(f"{label}: expected name='templatevid', got {doc.get('name')!r}")
            if not isinstance(doc.get("version"), str) or not doc["version"].strip():
                errors.append(f"{label}: missing version")
            if label == "plugin.json":
                logo = doc.get("logo")
                if not isinstance(logo, str) or not (repo_root / logo).is_file():
                    errors.append(f"{label}: logo file missing ({logo!r})")
            if label == ".claude-plugin/plugin.json":
                srv = ((doc.get("mcpServers") or {}).get("templatevid")) or {}
                args = srv.get("args") or []
                if not any(isinstance(a, str) and "${CLAUDE_PLUGIN_ROOT}/skills/templatevid/scripts/mcp_server.py" in a for a in args):
                    errors.append(f"{label}: missing CLAUDE_PLUGIN_ROOT mcp_server.py path")
                if not (repo_root / "skills" / "templatevid" / "scripts" / "mcp_server.py").is_file():
                    errors.append(f"{label}: target mcp_server.py does not exist")
    return errors


class TestPluginsAndTempInstallMCP(unittest.TestCase):
    def test_repo_plugin_manifests_and_mcp_config_valid(self) -> None:
        errs = _validate_manifest_set(ROOT)
        self.assertEqual(errs, [], "\n".join(errs))

    def test_negative_broken_manifest_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp)
            (fake / ".claude-plugin").mkdir()
            (fake / ".cursor-plugin").mkdir()
            (fake / "plugin.json").write_text(json.dumps({"name": "wrong", "version": "0.1.0", "logo": "nope.svg"}), encoding="utf-8")
            (fake / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "templatevid", "version": "0.1.0"}), encoding="utf-8")
            (fake / ".cursor-plugin" / "plugin.json").write_text("{bad json", encoding="utf-8")
            (fake / "mcp_config.json").write_text(json.dumps({"mcpServers": {"templatevid": {"command": "badcmd", "args": []}}}), encoding="utf-8")

            errs = _validate_manifest_set(fake)
            self.assertGreaterEqual(len(errs), 5)

    def test_temp_dual_install_find_and_mcp_stdio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "Dự án MCP tạm"
            proj.mkdir()
            res = subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(INSTALLER), "--project", str(proj)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)

            for platform in (".agents", ".claude"):
                sdir = proj / platform / "skills" / "templatevid"
                self.assertTrue((sdir / "scripts" / "qa.py").is_file())
                self.assertEqual(len(list((sdir / "styles").glob("*.json"))), 239)
                self.assertEqual(len(list((sdir / "references").glob("*.md"))), 239)

                # find unaccented & accented
                out = subprocess.check_output(
                    [sys.executable, "-B", "-X", "utf8", str(sdir / "scripts" / "run.py"), "find", "san khau giay"],
                    cwd=proj,
                ).decode("utf-8")
                self.assertIn("san-khau-giay", out)

                # MCP stdio handshake + search + get_template
                proc = subprocess.Popen(
                    [sys.executable, "-B", "-X", "utf8", str(sdir / "scripts" / "mcp_server.py")],
                    cwd=proj,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                assert proc.stdin and proc.stdout and proc.stderr
                try:
                    def rpc(rid: int, method: str, params: dict) -> dict:
                        proc.stdin.write((json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}, ensure_ascii=False) + "\n").encode("utf-8"))
                        proc.stdin.flush()
                        return json.loads(proc.stdout.readline().decode("utf-8"))

                    r_init = rpc(1, "initialize", {"protocolVersion": "2024-11-05", "capabilities": {}})
                    r_tools = rpc(2, "tools/list", {})
                    r_search = rpc(3, "tools/call", {"name": "search_templates", "arguments": {"query": "bds do thi", "limit": 3}})
                    r_get = rpc(4, "tools/call", {"name": "get_template", "arguments": {"id": "san-khau-giay"}})
                finally:
                    proc.stdin.close()
                    err = proc.stderr.read().decode("utf-8", errors="replace")
                    rc = proc.wait(timeout=5)
                    proc.stdout.close()
                    proc.stderr.close()

                self.assertEqual(rc, 0, err)
                self.assertEqual(err, "")
                self.assertEqual(r_init["result"]["serverInfo"]["name"], "templatevid")
                self.assertEqual([t["name"] for t in r_tools["result"]["tools"]], ["search_templates", "get_template"])
                self.assertEqual(json.loads(r_search["result"]["content"][0]["text"])["results"][0]["id"], "bds-do-thi-toi")
                tpl = json.loads(r_get["result"]["content"][0]["text"])
                self.assertEqual(tpl["style"]["duration"], 30)
                self.assertEqual(tpl["style"]["referenceDuration"], 69.37)


if __name__ == "__main__":
    unittest.main()
