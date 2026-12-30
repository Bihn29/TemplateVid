#!/usr/bin/env python3
"""Tests for P0.6: plugin manifests, MCP config, temp dual install, and installed MCP server."""
from __future__ import annotations

import json
import shutil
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
        (".claude-plugin/marketplace.json", repo_root / ".claude-plugin" / "marketplace.json"),
        (".cursor-plugin/plugin.json", repo_root / ".cursor-plugin" / "plugin.json"),
        ("package.json", repo_root / "package.json"),
        ("mcp_config.json", repo_root / "mcp_config.json"),
    )
    versions: dict[str, str] = {}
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
            if srv.get("command") != "node":
                errors.append(f"{label}: expected cross-platform command='node', got {srv.get('command')!r}")
            if not any(isinstance(a, str) and a.endswith("/skills/templatevid/scripts/mcp_launcher.cjs") for a in args):
                errors.append(f"{label}: missing mcp_launcher.cjs path in args")
            if not (repo_root / "skills" / "templatevid" / "scripts" / "mcp_launcher.cjs").is_file():
                errors.append(f"{label}: target mcp_launcher.cjs does not exist")
            if not (repo_root / "skills" / "templatevid" / "scripts" / "mcp_server.py").is_file():
                errors.append(f"{label}: target mcp_server.py does not exist")
        elif label == ".claude-plugin/marketplace.json":
            plugins = doc.get("plugins")
            tv_entry = next(
                (
                    p
                    for p in (plugins or [])
                    if isinstance(p, dict) and p.get("name") == "templatevid" and p.get("source") == "./"
                ),
                None,
            ) if isinstance(plugins, list) else None
            if tv_entry is None:
                errors.append(f"{label}: missing templatevid plugin entry with source './'")
            else:
                ver = tv_entry.get("version")
                if not isinstance(ver, str) or not ver.strip():
                    errors.append(f"{label}: missing version on templatevid plugin entry")
                else:
                    versions[label] = ver.strip()
        else:
            if doc.get("name") != "templatevid":
                errors.append(f"{label}: expected name='templatevid', got {doc.get('name')!r}")
            ver = doc.get("version")
            if not isinstance(ver, str) or not ver.strip():
                errors.append(f"{label}: missing version")
            else:
                versions[label] = ver.strip()
            if label == "plugin.json":
                logo = doc.get("logo")
                if not isinstance(logo, str) or not (repo_root / logo).is_file():
                    errors.append(f"{label}: logo file missing ({logo!r})")
            if label == ".claude-plugin/plugin.json":
                if doc.get("skills") != "./skills/":
                    errors.append(f"{label}: expected skills='./skills/', got {doc.get('skills')!r}")
                srv = ((doc.get("mcpServers") or {}).get("templatevid")) or {}
                args = srv.get("args") or []
                if srv.get("command") != "node":
                    errors.append(f"{label}: expected cross-platform command='node', got {srv.get('command')!r}")
                if not any(isinstance(a, str) and "${CLAUDE_PLUGIN_ROOT}/skills/templatevid/scripts/mcp_launcher.cjs" in a for a in args):
                    errors.append(f"{label}: missing CLAUDE_PLUGIN_ROOT mcp_launcher.cjs path")
                if not (repo_root / "skills" / "templatevid" / "scripts" / "mcp_launcher.cjs").is_file():
                    errors.append(f"{label}: target mcp_launcher.cjs does not exist")
                if not (repo_root / "skills" / "templatevid" / "scripts" / "mcp_server.py").is_file():
                    errors.append(f"{label}: target mcp_server.py does not exist")
            if label == ".cursor-plugin/plugin.json":
                if doc.get("skills") != ["./skills/templatevid"]:
                    errors.append(f"{label}: expected skills=['./skills/templatevid'], got {doc.get('skills')!r}")

    if len(set(versions.values())) > 1:
        errors.append(f"Version mismatch across manifests: {versions}")
    mcp_srv_path = repo_root / "skills" / "templatevid" / "scripts" / "mcp_server.py"
    if mcp_srv_path.is_file() and versions:
        import re as _re
        m = _re.search(r'^SERVER_VERSION\s*=\s*"([^"]+)"', mcp_srv_path.read_text(encoding="utf-8-sig"), _re.M)
        if m and any(v != m.group(1) for v in versions.values()):
            errors.append(f"Manifest versions {versions} do not match mcp_server.SERVER_VERSION ({m.group(1)!r})")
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
            (fake / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "templatevid", "version": "0.2.0"}), encoding="utf-8")
            (fake / ".cursor-plugin" / "plugin.json").write_text("{bad json", encoding="utf-8")
            (fake / "mcp_config.json").write_text(json.dumps({"mcpServers": {"templatevid": {"command": "badcmd", "args": []}}}), encoding="utf-8")

            errs = _validate_manifest_set(fake)
            joined = "\n".join(errs)
            self.assertIn("Missing manifest: .claude-plugin/marketplace.json", joined)
            self.assertIn("Missing manifest: package.json", joined)
            self.assertIn("Version mismatch across manifests", joined)
            self.assertGreaterEqual(len(errs), 8)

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
                self.assertTrue((sdir / "scripts" / "mcp_launcher.cjs").is_file())
                self.assertEqual(len(list((sdir / "styles").glob("*.json"))), 239)
                self.assertEqual(len(list((sdir / "references").glob("*.md"))), 239)

                # find unaccented & accented
                out = subprocess.check_output(
                    [sys.executable, "-B", "-X", "utf8", str(sdir / "scripts" / "run.py"), "find", "san khau giay"],
                    cwd=proj,
                ).decode("utf-8")
                self.assertIn("san-khau-giay", out)

                # MCP stdio handshake + search + get_template via both direct Python and cross-platform Node launcher
                launch_cmds = [
                    [sys.executable, "-B", "-X", "utf8", str(sdir / "scripts" / "mcp_server.py")],
                ]
                node_bin = shutil.which("node")
                if node_bin:
                    launch_cmds.append([node_bin, str(sdir / "scripts" / "mcp_launcher.cjs")])

                for cmd in launch_cmds:
                    proc = subprocess.Popen(
                        cmd,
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

                    self.assertEqual(rc, 0, f"cmd={cmd} stderr={err}")
                    self.assertEqual(err, "", f"cmd={cmd} unexpected stderr={err}")
                    self.assertEqual(r_init["result"]["serverInfo"]["name"], "templatevid")
                    self.assertEqual(
                        [t["name"] for t in r_tools["result"]["tools"]],
                        ["search_templates", "get_template", "list_demos", "open_templatevid_studio"],
                    )
                    self.assertEqual(json.loads(r_search["result"]["content"][0]["text"])["results"][0]["id"], "bds-do-thi-toi")
                    tpl = json.loads(r_get["result"]["content"][0]["text"])
                    self.assertEqual(tpl["style"]["duration"], 30)
                    self.assertEqual(tpl["style"]["referenceDuration"], 69.37)


if __name__ == "__main__":
    unittest.main()
