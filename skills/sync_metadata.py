#!/usr/bin/env python3
"""Synchronize and verify repository metadata from single sources of truth.

Sources of truth:
- Version: `package.json` (`"version"`)
- Template & demo statistics: `skills/templatevid/demos.json` (cross-checked with `templates.json`)
- MCP tools: `TOOLS_SPEC` in `skills/templatevid/scripts/mcp_server.py`

Modes:
- Default (`python -B -X utf8 skills/sync_metadata.py`): updates managed files in place (idempotent).
- Read-only check (`python -B -X utf8 skills/sync_metadata.py --check`): never writes; exits 1 and
  prints exact relative paths of any drifted files.
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[1]

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
STANDALONE_READY_STATUSES = frozenset({"standalone_verified", "standalone_unreviewed"})

MANAGED_FILES: tuple[str, ...] = (
    "package.json",
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    "skills/templatevid/scripts/mcp_server.py",
    "skills/templatevid/SKILL.md",
    "skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md",
    "README.md",
    "docs/README.en.md",
    "docs/ARCHITECTURE.md",
    "docs/llms.txt",
    "docs/CHANGELOG.md",
)


class MetadataSyncError(ValueError):
    """Raised when a source-of-truth file or target anchor is invalid."""


@dataclass(frozen=True)
class RepoFacts:
    version: str
    total_styles: int
    ready_total: int
    standalone_verified: int
    standalone_unreviewed: int
    standalone_approved: int
    standalone_pending_review: int
    shared_total: int
    missing_total: int
    inherited_total: int
    inherited_ready: int
    inherited_demos_dir_count: int
    vidai_total: int
    vidai_ready: int
    vidai_ready_ids: tuple[str, ...]
    vidai_shared: int
    vidai_missing: int
    mcp_tools: tuple[str, ...]

    @property
    def inherited_pilot_count(self) -> int:
        return max(0, self.inherited_ready - self.inherited_demos_dir_count)

    @property
    def tool_count(self) -> int:
        return len(self.mcp_tools)

    @property
    def tools_md_list(self) -> str:
        return ", ".join(f"`{name}`" for name in self.mcp_tools)

    @property
    def version_shields(self) -> str:
        return self.version.replace("-", "--").replace("_", "__")

    @property
    def manifest_description(self) -> str:
        return (
            f"Vietnamese & bilingual AI video creation skill with {self.total_styles} style guides "
            f"({self.ready_total} ready-to-run standalone demos: {self.inherited_ready} inherited MIT + "
            f"{self.vidai_ready} native Vietnamese), two-step storyboard review, and local 1080p MP4 "
            "rendering at $0 video API cost."
        )

    def format_vidai_ids_vi(self) -> str:
        if not self.vidai_ready_ids:
            return ""
        shown = list(self.vidai_ready_ids[:4])
        suffix = ", …" if len(self.vidai_ready_ids) > 4 else ""
        return " " + ", ".join(f"`{x}`" for x in shown) + suffix

    def format_vidai_ids_amp(self) -> str:
        if not self.vidai_ready_ids:
            return ""
        shown = [f"`{x}`" for x in self.vidai_ready_ids[:4]]
        if len(self.vidai_ready_ids) > 4:
            return " " + ", ".join(shown) + ", …"
        if len(shown) == 1:
            return " " + shown[0]
        if len(shown) == 2:
            return f" {shown[0]} & {shown[1]}"
        return " " + ", ".join(shown[:-1]) + f" & {shown[-1]}"

    def format_vidai_ids_and(self) -> str:
        if not self.vidai_ready_ids:
            return ""
        shown = [f"`{x}`" for x in self.vidai_ready_ids[:4]]
        if len(self.vidai_ready_ids) > 4:
            return " " + ", ".join(shown) + ", …"
        if len(shown) == 1:
            return " " + shown[0]
        if len(shown) == 2:
            return f" {shown[0]} and {shown[1]}"
        return " " + ", ".join(shown[:-1]) + f", and {shown[-1]}"


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _read_lf(path: Path) -> str:
    if not path.is_file():
        raise MetadataSyncError(f"Missing required file: {path}")
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def _extract_mcp_tools(mcp_server_path: Path) -> tuple[str, ...]:
    source = _read_lf(mcp_server_path)
    try:
        tree = ast.parse(source, filename=str(mcp_server_path))
    except SyntaxError as exc:
        raise MetadataSyncError(f"Syntax error in {mcp_server_path}: {exc}") from exc

    tools_node: ast.AST | None = None
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "TOOLS_SPEC":
            tools_node = node.value
            break
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "TOOLS_SPEC":
                    tools_node = node.value
                    break
            if tools_node is not None:
                break

    if not isinstance(tools_node, (ast.List, ast.Tuple)):
        raise MetadataSyncError("Could not locate TOOLS_SPEC list in mcp_server.py")

    names: list[str] = []
    for elem in tools_node.elts:
        if not isinstance(elem, ast.Dict):
            raise MetadataSyncError("Each entry in TOOLS_SPEC must be a dict literal")
        tool_name: str | None = None
        for k_node, v_node in zip(elem.keys, elem.values):
            if (
                isinstance(k_node, ast.Constant)
                and k_node.value == "name"
                and isinstance(v_node, ast.Constant)
                and isinstance(v_node.value, str)
                and v_node.value.strip()
            ):
                tool_name = v_node.value.strip()
                break
        if tool_name is None:
            raise MetadataSyncError("TOOLS_SPEC entry missing string literal 'name'")
        names.append(tool_name)

    if not names or len(set(names)) != len(names):
        raise MetadataSyncError(f"Invalid or duplicate tool names in TOOLS_SPEC: {names!r}")
    return tuple(names)


def collect_repo_facts(repo_root: Path = ROOT) -> RepoFacts:
    pkg_path = repo_root / "package.json"
    try:
        pkg_doc = json.loads(_read_lf(pkg_path))
    except json.JSONDecodeError as exc:
        raise MetadataSyncError(f"Invalid JSON in package.json: {exc}") from exc
    version = pkg_doc.get("version")
    if not isinstance(version, str) or not SEMVER_RE.fullmatch(version.strip()):
        raise MetadataSyncError(f"Invalid or missing SemVer version in package.json: {version!r}")
    version = version.strip()

    pack_dir = repo_root / "skills" / "templatevid"
    try:
        templates_doc = json.loads(_read_lf(pack_dir / "templates.json"))
        demos_doc = json.loads(_read_lf(pack_dir / "demos.json"))
    except json.JSONDecodeError as exc:
        raise MetadataSyncError(f"Invalid JSON in templates.json or demos.json: {exc}") from exc

    if not isinstance(templates_doc, list) or not templates_doc:
        raise MetadataSyncError("templates.json must be a non-empty list")
    entries = demos_doc.get("entries") if isinstance(demos_doc, dict) else None
    if not isinstance(entries, list) or len(entries) != len(templates_doc):
        raise MetadataSyncError(
            "demos.json entries must be a list matching templates.json length"
        )

    total_styles = len(entries)
    inherited_entries = [e for e in entries if isinstance(e, dict) and e.get("source") == "explainer-video"]
    vidai_entries = [e for e in entries if isinstance(e, dict) and e.get("source") == "vidai"]
    if len(inherited_entries) + len(vidai_entries) != total_styles:
        raise MetadataSyncError("demos.json entries contain unknown source values")

    inherited_total = len(inherited_entries)
    inherited_ready = sum(1 for e in inherited_entries if e.get("status") in STANDALONE_READY_STATUSES)
    inherited_demos_dir_count = sum(
        1
        for e in inherited_entries
        if e.get("status") in STANDALONE_READY_STATUSES and str(e.get("html") or "").startswith("demos/")
    )

    vidai_total = len(vidai_entries)
    raw_vidai_ready = [
        str(e["id"])
        for e in vidai_entries
        if e.get("status") in STANDALONE_READY_STATUSES and isinstance(e.get("id"), str)
    ]
    preferred_first = ["san-khau-giay", "sach-giay-bat-3d"]
    ordered_vidai_ready = [x for x in preferred_first if x in raw_vidai_ready] + [
        x for x in raw_vidai_ready if x not in preferred_first
    ]
    vidai_ready = len(ordered_vidai_ready)
    vidai_shared = sum(1 for e in vidai_entries if e.get("status") == "shared_preview")
    vidai_missing = sum(1 for e in vidai_entries if e.get("status") == "missing")

    standalone_entries = [
        e for e in entries if isinstance(e, dict) and e.get("status") in STANDALONE_READY_STATUSES
    ]
    ready_total = len(standalone_entries)
    standalone_verified = sum(1 for e in standalone_entries if e.get("status") == "standalone_verified")
    standalone_unreviewed = sum(1 for e in standalone_entries if e.get("status") == "standalone_unreviewed")
    standalone_approved = 0
    standalone_pending_review = 0
    for e in standalone_entries:
        appr = e.get("approvalStatus")
        if appr == "approved":
            if e.get("status") != "standalone_verified":
                raise MetadataSyncError(
                    f"Entry {e.get('id')!r}: standalone_unreviewed cannot have approvalStatus='approved'"
                )
            standalone_approved += 1
        elif appr == "pending_review":
            standalone_pending_review += 1
        else:
            raise MetadataSyncError(
                f"Entry {e.get('id')!r}: standalone demo has invalid approvalStatus={appr!r}"
            )
    shared_total = sum(1 for e in entries if isinstance(e, dict) and e.get("status") == "shared_preview")
    missing_total = sum(1 for e in entries if isinstance(e, dict) and e.get("status") == "missing")

    mcp_tools = _extract_mcp_tools(pack_dir / "scripts" / "mcp_server.py")

    return RepoFacts(
        version=version,
        total_styles=total_styles,
        ready_total=ready_total,
        standalone_verified=standalone_verified,
        standalone_unreviewed=standalone_unreviewed,
        standalone_approved=standalone_approved,
        standalone_pending_review=standalone_pending_review,
        shared_total=shared_total,
        missing_total=missing_total,
        inherited_total=inherited_total,
        inherited_ready=inherited_ready,
        inherited_demos_dir_count=inherited_demos_dir_count,
        vidai_total=vidai_total,
        vidai_ready=vidai_ready,
        vidai_ready_ids=tuple(ordered_vidai_ready),
        vidai_shared=vidai_shared,
        vidai_missing=vidai_missing,
        mcp_tools=mcp_tools,
    )


def _sub_once(pattern: str, repl: str | Callable[[re.Match[str]], str], text: str, label: str, flags: int = 0) -> str:
    new_text, count = re.subn(pattern, repl, text, count=1, flags=flags)
    if count != 1:
        raise MetadataSyncError(f"Expected single match for {label}")
    return new_text


def _format_json(doc: Any) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def _render_standard_manifest(raw: str, facts: RepoFacts, rel: str, *, update_version: bool) -> str:
    doc = json.loads(raw)
    if not isinstance(doc, dict):
        raise MetadataSyncError(f"{rel}: JSON root must be an object")
    if update_version:
        doc["version"] = facts.version
    doc["description"] = facts.manifest_description
    return _format_json(doc)


def _render_marketplace_manifest(raw: str, facts: RepoFacts) -> str:
    doc = json.loads(raw)
    if not isinstance(doc, dict) or not isinstance(doc.get("plugins"), list):
        raise MetadataSyncError(".claude-plugin/marketplace.json: missing plugins list")
    matched = False
    for plugin in doc["plugins"]:
        if isinstance(plugin, dict) and plugin.get("name") == "templatevid":
            ordered: dict[str, Any] = {}
            for k, v in plugin.items():
                ordered[k] = v
                if k == "name" and "version" not in plugin:
                    ordered["version"] = facts.version
            ordered["version"] = facts.version
            ordered["description"] = facts.manifest_description
            plugin.clear()
            plugin.update(ordered)
            matched = True
    if not matched:
        raise MetadataSyncError(".claude-plugin/marketplace.json: missing templatevid plugin entry")
    return _format_json(doc)


def _render_mcp_server(raw: str, facts: RepoFacts) -> str:
    text = _sub_once(
        r'^SERVER_VERSION\s*=\s*"[^"]+"',
        f'SERVER_VERSION = "{facts.version}"',
        raw,
        "mcp_server.py SERVER_VERSION",
        flags=re.M,
    )
    text = _sub_once(
        r'"all \d+ styles \(\d+ runnable standalone demos\), filter by category or demo status, "',
        f'"all {facts.total_styles} styles ({facts.ready_total} runnable standalone demos), filter by category or demo status, "',
        text,
        "mcp_server.py open_templatevid_studio description",
    )
    text = _sub_once(
        r'"Interactive picker for \d+ TemplateVid styles \(\d+ runnable standalone demos\) "',
        f'"Interactive picker for {facts.total_styles} TemplateVid styles ({facts.ready_total} runnable standalone demos) "',
        text,
        "mcp_server.py studio resource description",
    )
    return text


def _render_skill_md(raw: str, facts: RepoFacts) -> str:
    text = _sub_once(
        r'(^description: "Tạo video MP4 cục bộ từ một câu, chủ đề hoặc kịch bản với )\d+ hồ sơ phong cách \(\d+ demo độc lập chạy ngay\)',
        rf"\g<1>{facts.total_styles} hồ sơ phong cách ({facts.ready_total} demo độc lập chạy ngay)",
        raw,
        "SKILL.md frontmatter description",
        flags=re.M,
    )
    vi_ids = facts.format_vidai_ids_vi()
    text = _sub_once(
        r"^- Trạng thái demo của đủ \d+ mẫu nằm trong `demos\.json`[^\n]+$",
        (
            f"- Trạng thái demo của đủ {facts.total_styles} mẫu nằm trong `demos.json`, tách rõ kiểm tra kỹ thuật "
            "(`standalone_verified`, `standalone_unreviewed`, `shared_preview`, `missing`) với duyệt thủ công "
            f"(`approvalStatus`: `approved` / `pending_review`). Hiện có **{facts.ready_total} demo độc lập chạy ngay** "
            f"({facts.inherited_ready} mẫu kế thừa MIT từ `explainer-video` + {facts.vidai_ready} mẫu `vidai` gốc "
            f"TemplateVid{vi_ids}; kiểm tra kỹ thuật: `{facts.standalone_verified}` `standalone_verified`, "
            f"`{facts.standalone_unreviewed}` `standalone_unreviewed`; duyệt thủ công: `{facts.standalone_approved}` "
            f"`approved`, `{facts.standalone_pending_review}` `pending_review`) và **{facts.vidai_missing} mẫu `vidai` "
            f"chưa có demo** (`missing`). Không giả {facts.total_styles} demo và không sao chép nguồn pilot "
            "(`macbook-3d-showcase`) sang mẫu khác."
        ),
        text,
        "SKILL.md Vietnamese demo status bullet",
        flags=re.M,
    )
    en_ids = facts.format_vidai_ids_and()
    text = _sub_once(
        r"^- \*\*Catalog:\*\* \d+ style profiles \(`\d+` runnable standalone demos:[^\n]+$",
        (
            f"- **Catalog:** {facts.total_styles} style profiles (`{facts.ready_total}` runnable standalone demos: "
            f"`{facts.inherited_ready}` inherited `explainer-video` MIT styles + `{facts.vidai_ready}` native TemplateVid "
            f"`vidai` demos{en_ids}; technical check: `{facts.standalone_verified}` `standalone_verified`, "
            f"`{facts.standalone_unreviewed}` `standalone_unreviewed`; manual approval: `{facts.standalone_approved}` "
            f"`approved`, `{facts.standalone_pending_review}` `pending_review`; `{facts.vidai_missing}` Vietnamese topic "
            "profiles pending demos). Tracked honestly in `demos.json` without conflating technical checks with manual video approval."
        ),
        text,
        "SKILL.md English catalog bullet",
        flags=re.M,
    )
    return text


def _render_demo_guide_md(raw: str, facts: RepoFacts) -> str:
    vi_ids = facts.format_vidai_ids_vi()
    block = (
        "Hiện trạng đồng bộ từ `demos.json` (tách riêng kiểm tra kỹ thuật và duyệt thủ công):\n"
        f"- **{facts.ready_total} demo độc lập** ({facts.inherited_demos_dir_count} demo gốc `explainer-video` trong "
        "`demos/<id>/` kèm `demos/LICENSE` và `demos/glb-3d-showcase/assets/orbital-relay.glb`, "
        f"{facts.inherited_pilot_count} pilot `macbook-3d-showcase` tại `scripts/examples/titan.html` + "
        f"`scripts/examples/titan.json`, và **{facts.vidai_ready} demo `vidai` gốc TemplateVid**{vi_ids}):\n"
        f"  - Kiểm tra kỹ thuật: **{facts.standalone_verified} `standalone_verified`**, **{facts.standalone_unreviewed} `standalone_unreviewed`**.\n"
        f"  - Duyệt thủ công (`approvalStatus` trên demo độc lập): **{facts.standalone_approved} `approved`**, **{facts.standalone_pending_review} `pending_review`**.\n"
        f"- **{facts.shared_total} `shared_preview`.**\n"
        f"- **{facts.missing_total} `missing`:** các mẫu `vidai` chưa có demo độc lập."
    )
    return _sub_once(
        r"^Hiện trạng [^\n]+\n(?:- [^\n]+\n|  - [^\n]+\n)*- \*\*\d+ `missing`:\*\*[^\n]+$",
        lambda _: block,
        raw,
        "guides/demo-doc-lap-va-kiem-ke.md current status block",
        flags=re.M,
    )


def _render_readme_vi(raw: str, facts: RepoFacts) -> str:
    text = _sub_once(
        r'(<img src="\./docs/readme/hero\.svg" width="100%" alt="TemplateVid — Tạo video MP4 từ một câu nhắc trong AI Agent với )\d+ hồ sơ phong cách(">)',
        rf"\g<1>{facts.total_styles} hồ sơ phong cách\2",
        raw,
        "README.md hero alt",
    )
    badge_block = (
        "<p align=\"center\">\n"
        "  <a href=\"https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml\"><img src=\"https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml/badge.svg\" alt=\"CI Status\"></a>\n"
        f"  <a href=\"https://github.com/Bihn29/TemplateVid/releases\"><img src=\"https://img.shields.io/badge/Version-v{facts.version_shields}-0f766e?style=flat-square\" alt=\"Version v{facts.version}\"></a>\n"
        f"  <a href=\"https://bihn29.github.io/TemplateVid/\"><img src=\"https://img.shields.io/badge/Live_Gallery-{facts.total_styles}_Styles_%C2%B7_{facts.ready_total}_Demos-1f4fd6?style=flat-square\" alt=\"Live Gallery {facts.total_styles} Styles · {facts.ready_total} Demos\"></a>\n"
        "  <a href=\"https://github.com/Bihn29/TemplateVid/releases\"><img src=\"https://img.shields.io/badge/Render-Canvas_%2B_Three.js-d9381e?style=flat-square\" alt=\"Canvas and Three.js\"></a>\n"
        "  <a href=\"LICENSE\"><img src=\"https://img.shields.io/badge/License-MIT-16a34a?style=flat-square\" alt=\"MIT License\"></a>\n"
        "</p>"
    )
    text = _sub_once(
        r'<p align="center">\s*<a href="https://github\.com/Bihn29/TemplateVid/actions/workflows/check\.yml">.*?</p>',
        badge_block,
        text,
        "README.md badge block",
        flags=re.S,
    )
    vi_amp_ids = facts.format_vidai_ids_amp()
    text = _sub_once(
        r"^\*\*TemplateVid\*\* biến một câu nhắc thành video MP4[^\n]+$",
        (
            "**TemplateVid** biến một câu nhắc thành video MP4 ngay trong các AI Agent có khả năng đọc Skill và chạy mã "
            f"(**Codex**, **Claude Code**, **Antigravity**, **Cursor**). Thư viện gồm **{facts.total_styles} hồ sơ phong cách** — "
            f"trong đó **{facts.ready_total} mẫu đã có demo độc lập chạy ngay** ({facts.inherited_ready} mẫu kế thừa MIT từ "
            f"`explainer-video` kèm đủ 12 module runtime + `.glb`, cộng {facts.vidai_ready} demo gốc TemplateVid{vi_amp_ids}; "
            f"kiểm tra kỹ thuật: `{facts.standalone_verified}` `standalone_verified`, `{facts.standalone_unreviewed}` `standalone_unreviewed`; "
            f"duyệt thủ công: `{facts.standalone_approved}` `approved`, `{facts.standalone_pending_review}` `pending_review`) "
            f"và **{facts.vidai_missing} mẫu theo chủ đề tiếng Việt** đang phát triển demo — chạy cục bộ "
            "bằng Canvas/Three.js + FFmpeg với **$0 chi phí API tạo video**."
        ),
        text,
        "README.md intro summary",
        flags=re.M,
    )
    text = _sub_once(
        r"▶ Duyệt trực tuyến \d+ phong cách &amp; sao chép lệnh ↗",
        f"▶ Duyệt trực tuyến {facts.total_styles} phong cách &amp; sao chép lệnh ↗",
        text,
        "README.md gallery CTA",
    )
    text = _sub_once(
        r"\*\*\d+ hồ sơ sẵn có, chế độ `--review` duyệt trước, lưu cục bộ 100%\*\*",
        f"**{facts.total_styles} hồ sơ sẵn có, chế độ `--review` duyệt trước, lưu cục bộ 100%**",
        text,
        "README.md comparison table count",
    )
    text = _sub_once(
        r"(để lọc )\d+( phong cách không dấu theo nhóm hoặc trạng thái demo, \*\*chạy thử trực tiếp )\d+( demo thật)",
        rf"\g<1>{facts.total_styles}\g<2>{facts.ready_total}\g<3>",
        text,
        "README.md online browser counts",
    )
    text = _sub_once(
        r"(\(chat chỉ xử lý văn bản không tự xuất phim\)\. )\d+( hồ sơ hướng dẫn AI viết cảnh)",
        rf"\g<1>{facts.total_styles}\g<2>",
        text,
        "README.md requirements profile count",
    )
    text = _sub_once(
        r"(Cung cấp \*\*)\d+ công cụ chỉ đọc(\*\* \()[^)]+(\) kèm giao diện \*\*TemplateVid Studio\*\*)",
        lambda m: f"{m.group(1)}{facts.tool_count} công cụ chỉ đọc{m.group(2)}{facts.tools_md_list}{m.group(3)}",
        text,
        "README.md MCP tools row",
    )
    return text


def _render_readme_en(raw: str, facts: RepoFacts) -> str:
    text = _sub_once(
        r'(<img src="\./readme/hero\.svg" width="100%" alt="TemplateVid — Turn one prompt into local MP4 videos with )\d+ style profiles(">)',
        rf"\g<1>{facts.total_styles} style profiles\2",
        raw,
        "docs/README.en.md hero alt",
    )
    badge_block = (
        "<p align=\"center\">\n"
        "  <a href=\"https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml\"><img src=\"https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml/badge.svg\" alt=\"CI Status\"></a>\n"
        f"  <a href=\"https://github.com/Bihn29/TemplateVid/releases\"><img src=\"https://img.shields.io/badge/Version-v{facts.version_shields}-0f766e?style=flat-square\" alt=\"Version v{facts.version}\"></a>\n"
        f"  <a href=\"https://bihn29.github.io/TemplateVid/\"><img src=\"https://img.shields.io/badge/Live_Gallery-{facts.total_styles}_Styles_%C2%B7_{facts.ready_total}_Demos-1f4fd6?style=flat-square\" alt=\"Live Gallery {facts.total_styles} Styles · {facts.ready_total} Demos\"></a>\n"
        "  <a href=\"https://github.com/Bihn29/TemplateVid/releases\"><img src=\"https://img.shields.io/badge/Render-Canvas_%2B_Three.js-d9381e?style=flat-square\" alt=\"Canvas and Three.js\"></a>\n"
        "  <a href=\"../LICENSE\"><img src=\"https://img.shields.io/badge/License-MIT-16a34a?style=flat-square\" alt=\"MIT License\"></a>\n"
        "</p>"
    )
    text = _sub_once(
        r'<p align="center">\s*<a href="https://github\.com/Bihn29/TemplateVid/actions/workflows/check\.yml">.*?</p>',
        badge_block,
        text,
        "docs/README.en.md badge block",
        flags=re.S,
    )
    en_amp_ids = facts.format_vidai_ids_amp()
    text = _sub_once(
        r"^\*\*TemplateVid\*\* turns a single prompt into a local MP4 video[^\n]+$",
        (
            "**TemplateVid** turns a single prompt into a local MP4 video inside code-executing AI agents that support Skills "
            f"(**Codex**, **Claude Code**, **Antigravity**, **Cursor**). It ships **{facts.total_styles} style guidance profiles** — "
            f"**{facts.ready_total} styles with ready-to-run standalone demos** ({facts.inherited_ready} inherited MIT styles from "
            f"`explainer-video` with all 12 runtime modules + a `.glb` 3D model, plus {facts.vidai_ready} native TemplateVid Vietnamese "
            f"demos{en_amp_ids}; technical check: `{facts.standalone_verified}` `standalone_verified`, "
            f"`{facts.standalone_unreviewed}` `standalone_unreviewed`; manual approval: `{facts.standalone_approved}` `approved`, "
            f"`{facts.standalone_pending_review}` `pending_review`) and **{facts.vidai_missing} Vietnamese topic profiles** pending demos — "
            "rendered locally with Canvas/Three.js and FFmpeg at **$0 video-generation API cost**."
        ),
        text,
        "docs/README.en.md intro summary",
        flags=re.M,
    )
    text = _sub_once(
        r"▶ Browse \d+ styles live &amp; copy prompts ↗",
        f"▶ Browse {facts.total_styles} styles live &amp; copy prompts ↗",
        text,
        "docs/README.en.md gallery CTA",
    )
    text = _sub_once(
        r"\*\*\d+ style guides, `--review` gate, 100% local rendering\*\*",
        f"**{facts.total_styles} style guides, `--review` gate, 100% local rendering**",
        text,
        "docs/README.en.md comparison table count",
    )
    text = _sub_once(
        r"(to search )\d+( styles \(accent-insensitive\), filter by category or demo status, \*\*run all )\d+( live standalone demos)",
        rf"\g<1>{facts.total_styles}\g<2>{facts.ready_total}\g<3>",
        text,
        "docs/README.en.md online browser counts",
    )
    text = _sub_once(
        r"(Exposes \*\*)\d+ read-only tools(\*\* \()[^)]+(\) plus the \*\*TemplateVid Studio\*\*)",
        lambda m: f"{m.group(1)}{facts.tool_count} read-only tools{m.group(2)}{facts.tools_md_list}{m.group(3)}",
        text,
        "docs/README.en.md MCP tools row",
    )
    return text


def _render_architecture_md(raw: str, facts: RepoFacts) -> str:
    summary_block = (
        f"- **Phiên bản & MCP hiện tại:** `v{facts.version}` — máy chủ MCP chỉ đọc (`mcp_launcher.cjs` / `mcp_server.py`) "
        f"cung cấp **{facts.tool_count} công cụ** ({facts.tools_md_list}).\n"
        f"- **{facts.total_styles} mục** là tổng số hồ sơ hướng dẫn phong cách.\n"
        f"- Trong đó có **{facts.ready_total} demo độc lập sẵn sàng chạy ngay** (gồm **{facts.inherited_ready} mẫu kế thừa MIT "
        f"từ `explainer-video`** tại `skills/templatevid/demos/` + pilot Titan và **{facts.vidai_ready} demo gốc `vidai`** của "
        f"TemplateVid; kiểm tra kỹ thuật: `{facts.standalone_verified}` `standalone_verified`, `{facts.standalone_unreviewed}` "
        f"`standalone_unreviewed`; duyệt thủ công: `{facts.standalone_approved}` `approved`, `{facts.standalone_pending_review}` "
        f"`pending_review`) cùng **{facts.vidai_missing} hồ sơ `vidai` đang phát triển demo** (trên tổng "
        f"**{facts.vidai_total}** mẫu `vidai`). Trạng thái được theo dõi trung thực trong `skills/templatevid/demos.json` qua `demos.py`."
    )
    text = _sub_once(
        r"(?:^- \*\*Phiên bản & MCP hiện tại:\*\*[^\n]+\n)?^- \*\*\d+ mục\*\* là tổng số hồ sơ hướng dẫn phong cách\.\n^- Trong đó[^\n]+$",
        lambda _: summary_block,
        raw,
        "docs/ARCHITECTURE.md catalog/demo summary bullets",
        flags=re.M,
    )
    text = _sub_once(
        r"(\| `skills/templatevid/styles/` \| )\d+( tệp JSON cấu hình mặc định)",
        rf"\g<1>{facts.total_styles}\g<2>",
        text,
        "docs/ARCHITECTURE.md styles table row",
    )
    text = _sub_once(
        r"(\| `skills/templatevid/references/` \| )\d+( tài liệu Markdown hướng dẫn phong cách)",
        rf"\g<1>{facts.total_styles}\g<2>",
        text,
        "docs/ARCHITECTURE.md references table row",
    )
    text = _sub_once(
        r"(\| `skills/templatevid/demos/` \| )\d+( demo HTML gốc MIT)",
        rf"\g<1>{facts.inherited_demos_dir_count}\g<2>",
        text,
        "docs/ARCHITECTURE.md demos table row",
    )
    text = _sub_once(
        r"(\[samples\.py\]\(\.\./app/samples\.py\) ghép )\d+( mẫu trong `app/catalog/danh-sach\.json`)",
        rf"\g<1>{facts.vidai_total}\g<2>",
        text,
        "docs/ARCHITECTURE.md samples.py count",
    )
    text = _sub_once(
        r"(\[packs\.py\]\(\.\./app/packs\.py\) đọc )\d+( mục (?:bổ sung|kế thừa) từ `skills/templatevid/catalog\.json`)",
        rf"\g<1>{facts.inherited_total} mục kế thừa từ `skills/templatevid/catalog.json`",
        text,
        "docs/ARCHITECTURE.md packs.py count",
    )
    return text


def _render_llms_txt(raw: str, facts: RepoFacts) -> str:
    text = _sub_once(
        r"^> Thư viện mã nguồn mở(?: \(`v[^`]+`\))? gồm \d+ hồ sơ phong cách video[^\n]+$",
        (
            f"> Thư viện mã nguồn mở (`v{facts.version}`) gồm {facts.total_styles} hồ sơ phong cách video "
            f"({facts.ready_total} demo độc lập sẵn sàng) dành cho tác nhân AI (Codex, Claude Code, Google Antigravity, Cursor), "
            "dựng MP4 cục bộ bằng Canvas/Three.js + FFmpeg mà không cần API tạo video trả phí."
        ),
        raw,
        "docs/llms.txt Vietnamese blockquote",
        flags=re.M,
    )
    text = _sub_once(
        r"^> Open-source library(?: \(`v[^`]+`\))? of \d+ video style profiles[^\n]+$",
        (
            f"> Open-source library (`v{facts.version}`) of {facts.total_styles} video style profiles "
            f"({facts.ready_total} ready-to-run standalone demos) for AI coding agents (Codex, Claude Code, Google Antigravity, Cursor). "
            "Renders MP4 locally with Canvas/Three.js and FFmpeg with zero paid video generation APIs."
        ),
        text,
        "docs/llms.txt English blockquote",
        flags=re.M,
    )
    text = _sub_once(
        r"^- \*\*\d+ style guidance profiles[^*]*\*\*:[^\n]+$",
        (
            f"- **{facts.total_styles} style guidance profiles ({facts.ready_total} ready-to-run standalone demos)**: "
            f"{facts.inherited_total} inherited MIT styles from `explainer-video` ({facts.inherited_ready} standalone demos) + "
            f"{facts.vidai_total} Vietnamese topic templates ({facts.vidai_ready} native standalone demos, "
            f"{facts.vidai_missing} pending demos); technical check (`{facts.standalone_verified}` `standalone_verified`, "
            f"`{facts.standalone_unreviewed}` `standalone_unreviewed`) is tracked separately from manual approval "
            f"(`{facts.standalone_approved}` `approved`, `{facts.standalone_pending_review}` `pending_review`) in `demos.json`."
        ),
        text,
        "docs/llms.txt profiles capability bullet",
        flags=re.M,
    )
    text = _sub_once(
        r"^- \*\*Read-only stdio MCP server \([^)]+\)\*\*:[^\n]+$",
        (
            f"- **Read-only stdio MCP server (`scripts/mcp_launcher.cjs` / `scripts/mcp_server.py`, v{facts.version})**: "
            f"Exposes {facts.tool_count} read-only tools ({facts.tools_md_list}) plus the TemplateVid Studio MCP App "
            "(`ui://templatevid/studio.html`)."
        ),
        text,
        "docs/llms.txt MCP capability bullet",
        flags=re.M,
    )
    return text


def _render_changelog_md(raw: str, facts: RepoFacts) -> str:
    snapshot_line = (
        "> Trạng thái đồng bộ hiện tại (tự động từ `package.json`, `demos.json`, `mcp_server.py`): "
        f"phiên bản `{facts.version}` · **{facts.total_styles}** hồ sơ phong cách "
        f"(**{facts.ready_total}** demo độc lập sẵn sàng: **{facts.inherited_ready}** mẫu kế thừa MIT từ `explainer-video` + "
        f"**{facts.vidai_ready}** demo gốc `vidai`; kiểm tra kỹ thuật: `{facts.standalone_verified}` `standalone_verified`, "
        f"`{facts.standalone_unreviewed}` `standalone_unreviewed`; duyệt thủ công: `{facts.standalone_approved}` `approved`, "
        f"`{facts.standalone_pending_review}` `pending_review`; **{facts.vidai_missing}** mẫu đang phát triển) · "
        f"MCP **{facts.tool_count}** công cụ chỉ đọc ({facts.tools_md_list})."
    )
    return _sub_once(
        r"(^## \[Unreleased\]\n\n)(?:> Trạng thái đồng bộ hiện tại[^\n]*\n\n)?",
        lambda m: f"{m.group(1)}{snapshot_line}\n\n",
        raw,
        "docs/CHANGELOG.md Unreleased current snapshot",
        flags=re.M,
    )


def compute_expected_files(repo_root: Path = ROOT) -> tuple[RepoFacts, dict[str, str]]:
    facts = collect_repo_facts(repo_root)
    expected: dict[str, str] = {}

    for rel, upd_ver in (
        ("package.json", False),
        ("plugin.json", True),
        (".claude-plugin/plugin.json", True),
        (".cursor-plugin/plugin.json", True),
    ):
        expected[rel] = _render_standard_manifest(
            _read_lf(repo_root / rel), facts, rel, update_version=upd_ver
        )

    expected[".claude-plugin/marketplace.json"] = _render_marketplace_manifest(
        _read_lf(repo_root / ".claude-plugin/marketplace.json"), facts
    )
    expected["skills/templatevid/scripts/mcp_server.py"] = _render_mcp_server(
        _read_lf(repo_root / "skills/templatevid/scripts/mcp_server.py"), facts
    )
    expected["skills/templatevid/SKILL.md"] = _render_skill_md(
        _read_lf(repo_root / "skills/templatevid/SKILL.md"), facts
    )
    expected["skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md"] = _render_demo_guide_md(
        _read_lf(repo_root / "skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md"), facts
    )
    expected["README.md"] = _render_readme_vi(_read_lf(repo_root / "README.md"), facts)
    expected["docs/README.en.md"] = _render_readme_en(
        _read_lf(repo_root / "docs/README.en.md"), facts
    )
    expected["docs/ARCHITECTURE.md"] = _render_architecture_md(
        _read_lf(repo_root / "docs/ARCHITECTURE.md"), facts
    )
    expected["docs/llms.txt"] = _render_llms_txt(
        _read_lf(repo_root / "docs/llms.txt"), facts
    )
    expected["docs/CHANGELOG.md"] = _render_changelog_md(
        _read_lf(repo_root / "docs/CHANGELOG.md"), facts
    )

    return facts, expected


def check_metadata(repo_root: Path = ROOT) -> tuple[RepoFacts | None, list[str], str | None]:
    """Read-only drift check. Never mutates files.

    Returns (facts, drifted_relative_paths, error_message_if_structural_error).
    """
    facts = collect_repo_facts(repo_root)
    drifted: list[str] = []
    renderers: tuple[tuple[str, Callable[[str, RepoFacts], str]], ...] = (
        ("package.json", lambda raw, f: _render_standard_manifest(raw, f, "package.json", update_version=False)),
        ("plugin.json", lambda raw, f: _render_standard_manifest(raw, f, "plugin.json", update_version=True)),
        (".claude-plugin/plugin.json", lambda raw, f: _render_standard_manifest(raw, f, ".claude-plugin/plugin.json", update_version=True)),
        (".claude-plugin/marketplace.json", _render_marketplace_manifest),
        (".cursor-plugin/plugin.json", lambda raw, f: _render_standard_manifest(raw, f, ".cursor-plugin/plugin.json", update_version=True)),
        ("skills/templatevid/scripts/mcp_server.py", _render_mcp_server),
        ("skills/templatevid/SKILL.md", _render_skill_md),
        ("skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md", _render_demo_guide_md),
        ("README.md", _render_readme_vi),
        ("docs/README.en.md", _render_readme_en),
        ("docs/ARCHITECTURE.md", _render_architecture_md),
        ("docs/llms.txt", _render_llms_txt),
        ("docs/CHANGELOG.md", _render_changelog_md),
    )

    for rel, fn in renderers:
        target = repo_root / rel
        if not target.is_file():
            drifted.append(rel)
            continue
        current_lf = _read_lf(target)
        try:
            expected_lf = fn(current_lf, facts)
        except (MetadataSyncError, json.JSONDecodeError):
            drifted.append(rel)
            continue
        if current_lf != expected_lf:
            drifted.append(rel)

    return facts, drifted, None


def assert_metadata_synced(repo_root: Path = ROOT) -> RepoFacts:
    facts, drifted, _ = check_metadata(repo_root)
    assert facts is not None
    if drifted:
        raise AssertionError(
            "Metadata out of sync (run `python -B -X utf8 skills/sync_metadata.py`): "
            + ", ".join(drifted)
        )
    return facts


def sync_metadata(repo_root: Path = ROOT) -> tuple[RepoFacts, list[str]]:
    """Write updated metadata to disk only for files that changed. Returns (facts, updated_rel_paths)."""
    facts, expected = compute_expected_files(repo_root)
    updated: list[str] = []
    for rel in MANAGED_FILES:
        target = repo_root / rel
        current_lf = _read_lf(target)
        new_lf = expected[rel]
        if current_lf != new_lf:
            target.write_text(new_lf, encoding="utf-8", newline="\n")
            updated.append(rel)
    return facts, updated


def verify_release_tag(tag: str, expected_version: str) -> bool:
    """Validate a release tag (`vX.Y.Z` or `vX.Y.Z-rc.N`) against package.json version.

    Returns True if the tag is a prerelease (contains `-`), False for stable release.
    """
    m = re.fullmatch(r"v(\d+\.\d+\.\d+)(?:-([0-9A-Za-z.-]+))?", tag.strip())
    if not m:
        raise MetadataSyncError(f"Invalid release tag format: {tag!r} (expected vX.Y.Z or vX.Y.Z-rc.N)")
    if m.group(1) != expected_version:
        raise MetadataSyncError(
            f"Release tag {tag!r} (version {m.group(1)!r}) does not match package.json version {expected_version!r}"
        )
    return bool(m.group(2))


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(
        description="Sync or check TemplateVid version, demo counts, and MCP tool metadata."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only verification mode (for CI); fails and prints drifted file names.",
    )
    parser.add_argument(
        "--verify-tag",
        default=None,
        help="Verify that a release tag (e.g. v1.0.0 or v1.0.0-rc.1) matches package.json version.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Repository root directory (defaults to TemplateVid root).",
    )
    args = parser.parse_args(argv)
    repo_root = args.root.resolve(strict=True)

    try:
        if args.check or args.verify_tag is not None:
            facts, drifted, _ = check_metadata(repo_root)
            assert facts is not None
            if drifted:
                sys.stderr.write("METADATA_DRIFT: " + ", ".join(drifted) + "\n")
                for rel in drifted:
                    sys.stderr.write(f"  - {rel}\n")
                return 1
            tag_note = ""
            if args.verify_tag is not None:
                is_pre = verify_release_tag(args.verify_tag, facts.version)
                tag_note = f", tag={args.verify_tag} ({'prerelease' if is_pre else 'stable'})"
            print(
                f"OK metadata synced: version={facts.version}, styles={facts.total_styles}, "
                f"standalone={facts.ready_total} (verified={facts.standalone_verified}, unreviewed={facts.standalone_unreviewed}; "
                f"{facts.inherited_ready} inherited + {facts.vidai_ready} vidai), "
                f"approval=(approved={facts.standalone_approved}, pending_review={facts.standalone_pending_review}), "
                f"mcp_tools={facts.tool_count}{tag_note}"
            )
            return 0

        facts, updated = sync_metadata(repo_root)
    except MetadataSyncError as exc:
        sys.stderr.write(f"METADATA_ERROR: {exc}\n")
        return 1

    if updated:
        print(f"SYNCED {len(updated)} file(s): " + ", ".join(updated))
    else:
        print(
            f"UNCHANGED (all {len(MANAGED_FILES)} managed files already synced at v{facts.version})"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
