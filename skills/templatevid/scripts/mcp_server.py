#!/usr/bin/env python3
"""Read-only stdio MCP server for TemplateVid template discovery and reference lookup."""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO

SERVER_NAME = "templatevid"
SERVER_VERSION = "1.0.0"
DEFAULT_PROTOCOL_VERSION = "2024-11-05"
SUPPORTED_PROTOCOL_VERSIONS = frozenset(
    {"2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"}
)

DEFAULT_SEARCH_LIMIT = 10
MIN_SEARCH_LIMIT = 1
MAX_SEARCH_LIMIT = 50
MAX_QUERY_LENGTH = 200
MAX_ID_LENGTH = 128
MAX_LINE_BYTES = 1024 * 1024
MAX_CATALOG_BYTES = 4 * 1024 * 1024
MAX_TEMPLATE_BYTES = 512 * 1024

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SAFE_MD_FILE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,199}\.md$")
TOKEN_RE = re.compile(r"[a-z0-9]+")
_VI_CHAR_MAP = str.maketrans({"đ": "d", "Đ": "D"})

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
APP_URI = "ui://templatevid/studio.html"
APP_HTML_PATH = SCRIPT_DIR / "studio_app.html"
VALID_DEMO_STATUSES = (
    "standalone_verified",
    "standalone_unreviewed",
    "shared_preview",
    "missing",
)
VALID_DEMO_SOURCES = ("explainer-video", "vidai")
VALID_ASPECTS = ("9:16", "16:9")

TOOLS_SPEC: list[dict[str, Any]] = [
    {
        "name": "search_templates",
        "description": (
            "Search TemplateVid templates by keyword across id, name, and group "
            "(accent-insensitive Vietnamese including đ/Đ)."
        ),
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search keyword (supports accented and unaccented Vietnamese).",
                    "minLength": 1,
                    "maxLength": MAX_QUERY_LENGTH,
                },
                "limit": {
                    "type": "integer",
                    "description": (
                        f"Maximum results to return "
                        f"({MIN_SEARCH_LIMIT}..{MAX_SEARCH_LIMIT}, default {DEFAULT_SEARCH_LIMIT})."
                    ),
                    "minimum": MIN_SEARCH_LIMIT,
                    "maximum": MAX_SEARCH_LIMIT,
                    "default": DEFAULT_SEARCH_LIMIT,
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_template",
        "description": "Get metadata, style JSON, demo status, and Markdown specification for an exact template id.",
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "Exact lowercase template slug id from templates.json.",
                    "minLength": 1,
                    "maxLength": MAX_ID_LENGTH,
                    "pattern": SLUG_RE.pattern,
                }
            },
            "required": ["id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "list_demos",
        "description": (
            "List standalone demo availability and review status from demos.json "
            "across all 239 TemplateVid styles."
        ),
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": list(VALID_DEMO_STATUSES),
                    "description": "Filter by demo status.",
                },
                "source": {
                    "type": "string",
                    "enum": list(VALID_DEMO_SOURCES),
                    "description": "Filter by source collection.",
                },
                "group": {
                    "type": "string",
                    "description": "Filter by exact group name (case-insensitive).",
                    "minLength": 1,
                    "maxLength": MAX_QUERY_LENGTH,
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum entries to return (1..239, default 50).",
                    "minimum": 1,
                    "maximum": 239,
                    "default": 50,
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "open_templatevid_studio",
        "description": (
            "Open the interactive TemplateVid Studio picker (Antigravity MCP App) to browse "
            "all 239 styles (133 runnable standalone demos), filter by category or demo status, "
            "pick 9:16 or 16:9, and launch a --review prompt."
        ),
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Optional search keyword (Vietnamese accented or unaccented).",
                    "maxLength": MAX_QUERY_LENGTH,
                },
                "group": {
                    "type": "string",
                    "description": "Optional group name or 'all'.",
                    "maxLength": MAX_QUERY_LENGTH,
                },
                "status": {
                    "type": "string",
                    "enum": ["all", *VALID_DEMO_STATUSES],
                    "description": "Optional demo status filter.",
                },
                "aspect": {
                    "type": "string",
                    "enum": list(VALID_ASPECTS),
                    "description": "Preferred default aspect ratio.",
                },
            },
            "additionalProperties": False,
        },
        "_meta": {
            "ui": {
                "resourceUri": APP_URI,
                "visibility": ["model", "app"],
            },
            "com.google.antigravity/ui": {
                "entrypoints": [
                    {"type": "aux_pane", "title": "TemplateVid Studio"},
                    {"type": "global", "title": "TemplateVid Studio"},
                ]
            },
        },
    },
]


class InvalidParamsError(ValueError):
    """Raised when JSON-RPC method parameters or tool arguments fail validation."""


class TemplateNotFoundError(LookupError):
    """Raised when a valid template slug does not exist or its reference is missing."""


class CatalogError(RuntimeError):
    """Raised when catalog or reference storage violates integrity/path constraints."""


def normalize_vi(text: str) -> str:
    """Fold case and strip Vietnamese diacritics including đ/Đ."""
    mapped = text.translate(_VI_CHAR_MAP)
    decomposed = unicodedata.normalize("NFD", mapped)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", stripped).casefold()


def _is_safe_md_filename(file_name: str) -> bool:
    return (
        isinstance(file_name, str)
        and bool(SAFE_MD_FILE_RE.fullmatch(file_name))
        and ".." not in file_name
        and "/" not in file_name
        and "\\" not in file_name
        and Path(file_name).name == file_name
    )


@dataclass(frozen=True, slots=True)
class IndexedTemplate:
    id: str
    name: str
    group: str
    file: str
    order: int
    norm_id: str
    id_spaced: str
    name_spaced: str
    group_spaced: str
    id_tokens: frozenset[str]
    name_tokens: frozenset[str]
    group_tokens: frozenset[str]
    all_tokens: frozenset[str]
    combined_norm: str
    name_fold: str
    combined_fold: str


class TemplateCatalog:
    """Read-only catalog backed strictly by templates.json and references/*.md."""

    def __init__(self, skill_dir: Path = SKILL_DIR) -> None:
        self._skill_dir = skill_dir.resolve()
        self._templates_path_raw = self._skill_dir / "templates.json"
        self._references_dir_raw = self._skill_dir / "references"
        self._items: list[IndexedTemplate] | None = None
        self._by_id: dict[str, IndexedTemplate] | None = None
        self._demos_summary: dict[str, Any] | None = None
        self._demos_by_id: dict[str, dict[str, Any]] | None = None
        self._demos_list: list[dict[str, Any]] | None = None

    def _ensure_demos_loaded(self) -> None:
        if self._demos_by_id is not None:
            return
        self._demos_by_id = {}
        self._demos_list = []
        self._demos_summary = {}
        demos_raw = self._skill_dir / "demos.json"
        if not demos_raw.exists() or demos_raw.is_symlink():
            return
        try:
            demos_path = demos_raw.resolve(strict=True)
        except OSError:
            return
        if (
            demos_path.parent != self._skill_dir
            or not demos_path.is_file()
            or demos_path.stat().st_size > MAX_CATALOG_BYTES
        ):
            return
        try:
            doc = json.loads(demos_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return
        if not isinstance(doc, dict):
            return
        summary = doc.get("summary")
        if isinstance(summary, dict):
            self._demos_summary = summary
        entries = doc.get("entries")
        if isinstance(entries, list):
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                tid = entry.get("id")
                if not isinstance(tid, str) or not SLUG_RE.fullmatch(tid):
                    continue
                slim = {
                    "id": tid,
                    "name": entry.get("name"),
                    "group": entry.get("group"),
                    "source": entry.get("source"),
                    "renderer": entry.get("renderer"),
                    "status": entry.get("status"),
                    "technicalCheck": entry.get("technicalCheck"),
                    "approvalStatus": entry.get("approvalStatus"),
                    "editableSource": bool(entry.get("editableSource")),
                    "html": entry.get("html"),
                    "project": entry.get("project"),
                    "assets": entry.get("assets") or [],
                }
                self._demos_by_id[tid] = slim
                self._demos_list.append(slim)

    def _read_style_json(self, template_id: str) -> dict[str, Any] | None:
        styles_dir_raw = self._skill_dir / "styles"
        if not styles_dir_raw.exists() or styles_dir_raw.is_symlink():
            return None
        try:
            styles_dir = styles_dir_raw.resolve(strict=True)
        except OSError:
            return None
        if styles_dir.parent != self._skill_dir or not styles_dir.is_dir():
            return None
        style_raw = styles_dir_raw / f"{template_id}.json"
        if not style_raw.exists() or style_raw.is_symlink():
            return None
        try:
            style_path = style_raw.resolve(strict=True)
        except OSError:
            return None
        if (
            style_path.parent != styles_dir
            or not style_path.is_file()
            or style_path.stat().st_size > MAX_TEMPLATE_BYTES
        ):
            return None
        try:
            doc = json.loads(style_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return None
        return doc if isinstance(doc, dict) else None

    def _ensure_loaded(self) -> None:
        if self._items is not None and self._by_id is not None:
            return

        if self._templates_path_raw.is_symlink():
            raise CatalogError("Catalog file must not be a symlink")
        try:
            templates_path = self._templates_path_raw.resolve(strict=True)
        except OSError as exc:
            raise CatalogError("Catalog file is unavailable") from exc

        if (
            templates_path.parent != self._skill_dir
            or not templates_path.is_relative_to(self._skill_dir)
            or not templates_path.is_file()
        ):
            raise CatalogError("Catalog path is invalid")

        if templates_path.stat().st_size > MAX_CATALOG_BYTES:
            raise CatalogError("Catalog file exceeds maximum allowed size")

        try:
            raw_data = json.loads(templates_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise CatalogError("Catalog JSON is unreadable") from exc

        if not isinstance(raw_data, list):
            raise CatalogError("Catalog root must be an array")

        items: list[IndexedTemplate] = []
        by_id: dict[str, IndexedTemplate] = {}
        for idx, entry in enumerate(raw_data):
            if not isinstance(entry, dict):
                raise CatalogError("Catalog entry must be an object")
            tid = entry.get("id")
            name = entry.get("name")
            group = entry.get("group")
            file_name = entry.get("file")
            if (
                not isinstance(tid, str)
                or not (1 <= len(tid) <= MAX_ID_LENGTH)
                or not SLUG_RE.fullmatch(tid)
                or not isinstance(name, str)
                or not name.strip()
                or not isinstance(group, str)
                or not group.strip()
                or not isinstance(file_name, str)
                or not _is_safe_md_filename(file_name)
            ):
                raise CatalogError("Catalog entry failed schema validation")
            if tid in by_id:
                raise CatalogError("Duplicate template id in catalog")

            norm_id = normalize_vi(tid)
            norm_name = normalize_vi(name)
            norm_group = normalize_vi(group)
            id_tok_list = TOKEN_RE.findall(norm_id)
            name_tok_list = TOKEN_RE.findall(norm_name)
            group_tok_list = TOKEN_RE.findall(norm_group)
            id_spaced = " ".join(id_tok_list)
            name_spaced = " ".join(name_tok_list)
            group_spaced = " ".join(group_tok_list)
            id_tokens = frozenset(id_tok_list)
            name_tokens = frozenset(name_tok_list)
            group_tokens = frozenset(group_tok_list)

            indexed = IndexedTemplate(
                id=tid,
                name=name,
                group=group,
                file=file_name,
                order=idx,
                norm_id=norm_id,
                id_spaced=id_spaced,
                name_spaced=name_spaced,
                group_spaced=group_spaced,
                id_tokens=id_tokens,
                name_tokens=name_tokens,
                group_tokens=group_tokens,
                all_tokens=id_tokens | name_tokens | group_tokens,
                combined_norm=f"{id_spaced} {name_spaced} {group_spaced}",
                name_fold=unicodedata.normalize("NFC", name).casefold(),
                combined_fold=unicodedata.normalize(
                    "NFC", f"{tid} {name} {group}"
                ).casefold(),
            )
            items.append(indexed)
            by_id[tid] = indexed

        self._items = items
        self._by_id = by_id

    def search(self, query: str, limit: int = DEFAULT_SEARCH_LIMIT) -> dict[str, Any]:
        self._ensure_loaded()
        assert self._items is not None

        q_clean = " ".join(query.strip().split())
        q_fold = unicodedata.normalize("NFC", q_clean).casefold()
        q_norm = normalize_vi(q_clean)
        q_tokens = TOKEN_RE.findall(q_norm)
        q_phrase = " ".join(q_tokens)

        scored: list[tuple[int, IndexedTemplate]] = []
        for item in self._items:
            if q_tokens:
                if not all(
                    tok in item.all_tokens or tok in item.combined_norm
                    for tok in q_tokens
                ):
                    continue
                score = 0
                if item.norm_id == q_norm or item.id_spaced == q_phrase:
                    score += 1000
                if item.name_spaced == q_phrase:
                    score += 900
                if item.norm_id.startswith(q_norm) or (
                    q_phrase and item.name_spaced.startswith(q_phrase)
                ):
                    score += 300
                if q_phrase and q_phrase in item.name_spaced:
                    score += 200
                if q_phrase and q_phrase in item.id_spaced:
                    score += 160
                if q_phrase and q_phrase in item.group_spaced:
                    score += 120
                for tok in q_tokens:
                    if tok in item.name_tokens:
                        score += 50
                    elif tok in item.name_spaced:
                        score += 15
                    if tok in item.id_tokens:
                        score += 40
                    elif tok in item.id_spaced:
                        score += 12
                    if tok in item.group_tokens:
                        score += 25
                    elif tok in item.group_spaced:
                        score += 8
                if q_fold in item.name_fold:
                    score += 30
                elif q_fold in item.combined_fold:
                    score += 15
                scored.append((score, item))
            elif q_fold and q_fold in item.combined_fold:
                scored.append((50, item))

        scored.sort(key=lambda pair: (-pair[0], pair[1].order))
        bounded = scored[:limit]
        return {
            "query": query,
            "limit": limit,
            "total": len(scored),
            "results": [
                {
                    "id": item.id,
                    "name": item.name,
                    "group": item.group,
                    "file": item.file,
                }
                for _, item in bounded
            ],
        }

    def get_template(self, template_id: str) -> dict[str, Any]:
        self._ensure_loaded()
        assert self._by_id is not None

        item = self._by_id.get(template_id)
        if item is None:
            raise TemplateNotFoundError(f"Template not found: {template_id}")

        if not _is_safe_md_filename(item.file):
            raise CatalogError("Invalid reference filename")

        if self._references_dir_raw.is_symlink():
            raise CatalogError("References directory must not be a symlink")
        try:
            references_dir = self._references_dir_raw.resolve(strict=True)
        except OSError as exc:
            raise CatalogError("References directory is unavailable") from exc

        if (
            references_dir.parent != self._skill_dir
            or not references_dir.is_relative_to(self._skill_dir)
            or not references_dir.is_dir()
        ):
            raise CatalogError("References directory path is invalid")

        candidate_raw = self._references_dir_raw / item.file
        if candidate_raw.is_symlink():
            raise CatalogError("Reference file must not be a symlink")
        try:
            candidate = candidate_raw.resolve(strict=True)
        except FileNotFoundError as exc:
            raise TemplateNotFoundError(
                f"Template reference missing: {template_id}"
            ) from exc
        except OSError as exc:
            raise CatalogError("Unable to resolve template reference") from exc

        if (
            candidate.parent != references_dir
            or not candidate.is_relative_to(references_dir)
            or not candidate.is_file()
            or candidate.suffix.lower() != ".md"
        ):
            raise CatalogError("Reference file escapes references directory")

        size = candidate.stat().st_size
        if size > MAX_TEMPLATE_BYTES:
            raise CatalogError("Reference file exceeds maximum allowed size")

        try:
            markdown = candidate.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise CatalogError("Reference file is unreadable") from exc

        style_data = self._read_style_json(item.id)
        self._ensure_demos_loaded()
        assert self._demos_by_id is not None
        demo_info = self._demos_by_id.get(item.id)

        payload: dict[str, Any] = {
            "id": item.id,
            "name": item.name,
            "group": item.group,
            "file": item.file,
            "content": markdown,
        }
        if style_data is not None:
            payload["style"] = style_data
        if demo_info is not None:
            payload["demo"] = {
                "status": demo_info["status"],
                "approvalStatus": demo_info["approvalStatus"],
                "editableSource": demo_info["editableSource"],
                "html": demo_info["html"],
                "project": demo_info["project"],
                "assets": demo_info["assets"],
            }
        return payload

    def list_demos(
        self,
        *,
        status: str | None = None,
        source: str | None = None,
        group: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        self._ensure_demos_loaded()
        assert self._demos_list is not None
        items = self._demos_list
        if status is not None:
            items = [e for e in items if e.get("status") == status]
        if source is not None:
            items = [e for e in items if e.get("source") == source]
        if group is not None:
            g_fold = unicodedata.normalize("NFC", group.strip()).casefold()
            items = [
                e for e in items
                if unicodedata.normalize("NFC", str(e.get("group") or "")).casefold() == g_fold
            ]
        return {
            "summary": self._demos_summary or {},
            "total": len(items),
            "limit": limit,
            "results": items[:limit],
        }

    def studio_payload(
        self,
        *,
        query: str = "",
        group: str = "all",
        status: str = "all",
        aspect: str = "9:16",
    ) -> dict[str, Any]:
        self._ensure_loaded()
        self._ensure_demos_loaded()
        assert self._items is not None and self._demos_by_id is not None

        group_counts: dict[str, int] = {}
        all_styles: list[dict[str, Any]] = []
        for item in self._items:
            group_counts[item.group] = group_counts.get(item.group, 0) + 1
            demo = self._demos_by_id.get(item.id)
            style = self._read_style_json(item.id) or {}
            pal = style.get("palette") if isinstance(style.get("palette"), dict) else {}
            swatches = pal.get("swatches") if isinstance(pal.get("swatches"), list) else []
            if not swatches:
                swatches = [
                    c for c in (pal.get("background"), pal.get("surface"), pal.get("accent"), pal.get("text"))
                    if isinstance(c, str) and c
                ]
            all_styles.append(
                {
                    "id": item.id,
                    "name": item.name,
                    "group": item.group,
                    "renderer": (demo.get("renderer") if demo else None) or style.get("renderer") or "canvas2d",
                    "aspect": style.get("aspect") or "9:16",
                    "duration": style.get("duration") or 30,
                    "swatches": swatches[:5],
                    "demoStatus": demo.get("status") if demo else "missing",
                    "editableSource": bool(demo.get("editableSource")) if demo else False,
                    "source": demo.get("source") if demo else None,
                }
            )

        q_norm = normalize_vi(query.strip()) if query.strip() else ""
        q_tokens = TOKEN_RE.findall(q_norm)
        g_fold = unicodedata.normalize("NFC", group.strip()).casefold() if group and group != "all" else ""
        matched = []
        for s in all_styles:
            if status != "all" and s["demoStatus"] != status:
                continue
            if g_fold and unicodedata.normalize("NFC", s["group"]).casefold() != g_fold:
                continue
            if q_tokens:
                hay = normalize_vi(f"{s['id']} {s['name']} {s['group']} {s['renderer']}").replace("-", " ")
                if not all(tk in hay for tk in q_tokens):
                    continue
            matched.append(s)

        groups = [
            {"name": name, "count": count}
            for name, count in sorted(group_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ]
        return {
            "summary": self._demos_summary or {},
            "groups": groups,
            "selectedAspect": aspect,
            "initialQuery": query,
            "initialGroup": group or "all",
            "initialStatus": status or "all",
            "styles": matched,
            "allStyles": all_styles,
        }


def validate_search_arguments(arguments: Any) -> tuple[str, int]:
    if not isinstance(arguments, dict):
        raise InvalidParamsError("arguments must be an object")
    unknown = set(arguments.keys()) - {"query", "limit"}
    if unknown:
        raise InvalidParamsError(
            f"Unexpected arguments: {', '.join(sorted(str(k) for k in unknown))}"
        )
    if "query" not in arguments:
        raise InvalidParamsError("Missing required argument: query")
    query = arguments["query"]
    if not isinstance(query, str):
        raise InvalidParamsError("query must be a string")
    if len(query) > MAX_QUERY_LENGTH:
        raise InvalidParamsError(f"query exceeds maximum length of {MAX_QUERY_LENGTH}")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in query):
        raise InvalidParamsError("query must not contain control characters")
    if not query.strip():
        raise InvalidParamsError("query must not be empty")

    limit = DEFAULT_SEARCH_LIMIT
    if "limit" in arguments:
        raw_limit = arguments["limit"]
        if isinstance(raw_limit, bool) or not isinstance(raw_limit, int):
            raise InvalidParamsError("limit must be an integer")
        if not (MIN_SEARCH_LIMIT <= raw_limit <= MAX_SEARCH_LIMIT):
            raise InvalidParamsError(
                f"limit must be between {MIN_SEARCH_LIMIT} and {MAX_SEARCH_LIMIT}"
            )
        limit = raw_limit

    return query, limit


def validate_get_arguments(arguments: Any) -> str:
    if not isinstance(arguments, dict):
        raise InvalidParamsError("arguments must be an object")
    unknown = set(arguments.keys()) - {"id"}
    if unknown:
        raise InvalidParamsError(
            f"Unexpected arguments: {', '.join(sorted(str(k) for k in unknown))}"
        )
    if "id" not in arguments:
        raise InvalidParamsError("Missing required argument: id")
    template_id = arguments["id"]
    if not isinstance(template_id, str):
        raise InvalidParamsError("id must be a string")
    if not (1 <= len(template_id) <= MAX_ID_LENGTH) or not SLUG_RE.fullmatch(
        template_id
    ):
        raise InvalidParamsError("id must be a valid lowercase template slug")
    return template_id


def validate_list_demos_arguments(arguments: Any) -> dict[str, Any]:
    if not isinstance(arguments, dict):
        raise InvalidParamsError("arguments must be an object")
    unknown = set(arguments.keys()) - {"status", "source", "group", "limit"}
    if unknown:
        raise InvalidParamsError(
            f"Unexpected arguments: {', '.join(sorted(str(k) for k in unknown))}"
        )
    status = arguments.get("status")
    if status is not None:
        if not isinstance(status, str) or status not in VALID_DEMO_STATUSES:
            raise InvalidParamsError(f"status must be one of {list(VALID_DEMO_STATUSES)}")
    source = arguments.get("source")
    if source is not None:
        if not isinstance(source, str) or source not in VALID_DEMO_SOURCES:
            raise InvalidParamsError(f"source must be one of {list(VALID_DEMO_SOURCES)}")
    group = arguments.get("group")
    if group is not None:
        if not isinstance(group, str) or not group.strip() or len(group) > MAX_QUERY_LENGTH:
            raise InvalidParamsError("group must be a non-empty string")
        if any(ord(ch) < 32 or ord(ch) == 127 for ch in group):
            raise InvalidParamsError("group must not contain control characters")
    limit = 50
    if "limit" in arguments:
        raw_limit = arguments["limit"]
        if isinstance(raw_limit, bool) or not isinstance(raw_limit, int):
            raise InvalidParamsError("limit must be an integer")
        if not (1 <= raw_limit <= 239):
            raise InvalidParamsError("limit must be between 1 and 239")
        limit = raw_limit
    return {"status": status, "source": source, "group": group, "limit": limit}


def validate_studio_arguments(arguments: Any) -> dict[str, str]:
    if not isinstance(arguments, dict):
        raise InvalidParamsError("arguments must be an object")
    unknown = set(arguments.keys()) - {"query", "group", "status", "aspect"}
    if unknown:
        raise InvalidParamsError(
            f"Unexpected arguments: {', '.join(sorted(str(k) for k in unknown))}"
        )
    query = arguments.get("query", "")
    if not isinstance(query, str) or len(query) > MAX_QUERY_LENGTH:
        raise InvalidParamsError("query must be a string within length limits")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in query):
        raise InvalidParamsError("query must not contain control characters")
    group = arguments.get("group", "all")
    if not isinstance(group, str) or len(group) > MAX_QUERY_LENGTH:
        raise InvalidParamsError("group must be a string within length limits")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in group):
        raise InvalidParamsError("group must not contain control characters")
    status = arguments.get("status", "all")
    if not isinstance(status, str) or status not in ("all", *VALID_DEMO_STATUSES):
        raise InvalidParamsError(f"status must be 'all' or one of {list(VALID_DEMO_STATUSES)}")
    aspect = arguments.get("aspect", "9:16")
    if not isinstance(aspect, str) or aspect not in VALID_ASPECTS:
        raise InvalidParamsError(f"aspect must be one of {list(VALID_ASPECTS)}")
    return {"query": query, "group": group or "all", "status": status, "aspect": aspect}


def _load_studio_html() -> str:
    if APP_HTML_PATH.is_symlink() or not APP_HTML_PATH.is_file():
        raise CatalogError("Studio UI resource is unavailable")
    resolved = APP_HTML_PATH.resolve(strict=True)
    if resolved.parent != SCRIPT_DIR or resolved.stat().st_size > MAX_CATALOG_BYTES:
        raise CatalogError("Studio UI resource path or size is invalid")
    try:
        return resolved.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise CatalogError("Studio UI resource is unreadable") from exc


def _is_valid_request_id(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, (str, int, type(None)))


def _result_response(req_id: str | int | None, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _error_response(
    req_id: str | int | None, code: int, message: str
) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": code, "message": message},
    }


def _tool_result(payload: dict[str, Any], *, is_error: bool = False) -> dict[str, Any]:
    res: dict[str, Any] = {
        "content": [
            {
                "type": "text",
                "text": json.dumps(payload, ensure_ascii=False),
            }
        ]
    }
    if is_error:
        res["isError"] = True
    return res


class MCPServer:
    """Newline-delimited JSON-RPC 2.0 MCP server."""

    def __init__(self, catalog: TemplateCatalog | None = None) -> None:
        self._catalog = catalog if catalog is not None else TemplateCatalog()
        self._initialized = False

    def handle_message(self, msg: Any) -> dict[str, Any] | None:
        if not isinstance(msg, dict):
            return _error_response(None, INVALID_REQUEST, "Invalid Request")

        has_id = "id" in msg
        req_id: str | int | None = None
        if has_id:
            raw_id = msg["id"]
            if not _is_valid_request_id(raw_id):
                return _error_response(None, INVALID_REQUEST, "Invalid request id")
            req_id = raw_id

        if msg.get("jsonrpc") != "2.0":
            return _error_response(req_id, INVALID_REQUEST, "Invalid JSON-RPC version")

        method = msg.get("method")
        if not isinstance(method, str) or not method:
            return _error_response(req_id, INVALID_REQUEST, "Missing or invalid method")

        has_params = "params" in msg
        raw_params = msg.get("params")

        if not has_id:
            if method in ("notifications/initialized", "initialized"):
                self._initialized = True
            return None

        if has_params and raw_params is not None and not isinstance(raw_params, dict):
            return _error_response(req_id, INVALID_PARAMS, "params must be an object")
        params: dict[str, Any] = raw_params if isinstance(raw_params, dict) else {}

        try:
            if method == "initialize":
                return _result_response(req_id, self._handle_initialize(params))
            if method == "ping":
                return _result_response(req_id, {})
            if method == "resources/list":
                return _result_response(req_id, self._handle_resources_list(params))
            if method == "resources/read":
                return _result_response(req_id, self._handle_resources_read(params))
            if method == "tools/list":
                return _result_response(req_id, self._handle_tools_list(params))
            if method == "tools/call":
                if not has_params or not isinstance(raw_params, dict):
                    raise InvalidParamsError("tools/call requires a params object")
                return _result_response(req_id, self._handle_tools_call(params))
            return _error_response(
                req_id, METHOD_NOT_FOUND, f"Method not found: {method}"
            )
        except InvalidParamsError as exc:
            return _error_response(req_id, INVALID_PARAMS, str(exc))
        except CatalogError as exc:
            return _error_response(req_id, INTERNAL_ERROR, str(exc))
        except Exception:
            return _error_response(req_id, INTERNAL_ERROR, "Internal server error")

    def _handle_initialize(self, params: dict[str, Any]) -> dict[str, Any]:
        requested = params.get("protocolVersion")
        if requested is not None and not isinstance(requested, str):
            raise InvalidParamsError("protocolVersion must be a string")
        negotiated = (
            requested
            if requested in SUPPORTED_PROTOCOL_VERSIONS
            else DEFAULT_PROTOCOL_VERSION
        )
        self._initialized = True
        return {
            "protocolVersion": negotiated,
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {
                "name": SERVER_NAME,
                "version": SERVER_VERSION,
            },
        }

    def _handle_resources_list(self, params: dict[str, Any]) -> dict[str, Any]:
        if "cursor" in params and params["cursor"] is not None:
            raise InvalidParamsError("Invalid pagination cursor")
        return {
            "resources": [
                {
                    "uri": APP_URI,
                    "name": "TemplateVid Studio",
                    "description": (
                        "Interactive picker for 239 TemplateVid styles (133 runnable standalone demos) "
                        "with accent-insensitive Vietnamese search, status filtering, and --review prompt builder."
                    ),
                    "mimeType": "text/html;profile=mcp-app",
                    "_meta": {"ui": {"prefersBorder": False}},
                }
            ]
        }

    def _handle_resources_read(self, params: dict[str, Any]) -> dict[str, Any]:
        uri = params.get("uri")
        if not isinstance(uri, str) or uri != APP_URI:
            raise InvalidParamsError(f"Unknown resource URI: {uri!r}")
        html = _load_studio_html()
        return {
            "contents": [
                {
                    "uri": APP_URI,
                    "mimeType": "text/html;profile=mcp-app",
                    "text": html,
                    "_meta": {"ui": {"prefersBorder": False}},
                }
            ]
        }

    def _handle_tools_list(self, params: dict[str, Any]) -> dict[str, Any]:
        if "cursor" in params and params["cursor"] is not None:
            raise InvalidParamsError("Invalid pagination cursor")
        return {"tools": TOOLS_SPEC}

    def _handle_tools_call(self, params: dict[str, Any]) -> dict[str, Any]:
        tool_name = params.get("name")
        if not isinstance(tool_name, str) or not tool_name:
            raise InvalidParamsError("Tool name must be a non-empty string")

        if "arguments" in params:
            arguments = params["arguments"]
            if not isinstance(arguments, dict):
                raise InvalidParamsError("Tool arguments must be an object")
        else:
            arguments = {}

        if tool_name == "search_templates":
            query, limit = validate_search_arguments(arguments)
            payload = self._catalog.search(query=query, limit=limit)
            return _tool_result(payload)

        if tool_name == "get_template":
            template_id = validate_get_arguments(arguments)
            try:
                payload = self._catalog.get_template(template_id)
            except TemplateNotFoundError as exc:
                return _tool_result({"error": str(exc)}, is_error=True)
            return _tool_result(payload)

        if tool_name == "list_demos":
            opts = validate_list_demos_arguments(arguments)
            payload = self._catalog.list_demos(**opts)
            return _tool_result(payload)

        if tool_name == "open_templatevid_studio":
            opts = validate_studio_arguments(arguments)
            sc = self._catalog.studio_payload(**opts)
            preview_lines = [
                f"- `{s['id']}` ({s['name']}) [{s['demoStatus']}]"
                for s in sc["styles"][:25]
            ]
            summary_text = (
                f"TemplateVid Studio loaded {len(sc['styles'])} of {len(sc['allStyles'])} styles "
                f"(aspect={sc['selectedAspect']}).\n"
                + "\n".join(preview_lines)
            )
            return {
                "content": [{"type": "text", "text": summary_text}],
                "structuredContent": sc,
            }

        raise InvalidParamsError(f"Unknown tool: {tool_name}")


def _write_message(stdout: BinaryIO, response: dict[str, Any]) -> None:
    encoded = (
        json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n"
    ).encode("utf-8")
    stdout.write(encoded)
    stdout.flush()


def serve_stdio(
    stdin: BinaryIO | None = None,
    stdout: BinaryIO | None = None,
    server: MCPServer | None = None,
) -> int:
    in_stream = stdin if stdin is not None else sys.stdin.buffer
    out_stream = stdout if stdout is not None else sys.stdout.buffer
    mcp = server if server is not None else MCPServer()

    while True:
        raw_line = in_stream.readline(MAX_LINE_BYTES + 1)
        if not raw_line:
            break

        if len(raw_line) > MAX_LINE_BYTES:
            if not raw_line.endswith(b"\n"):
                while True:
                    chunk = in_stream.readline(65536)
                    if not chunk or chunk.endswith(b"\n"):
                        break
            _write_message(
                out_stream,
                _error_response(
                    None, INVALID_REQUEST, "Request line exceeds maximum size"
                ),
            )
            continue

        stripped = raw_line.strip()
        if not stripped:
            continue

        try:
            line_text = stripped.decode("utf-8")
        except UnicodeDecodeError:
            _write_message(
                out_stream,
                _error_response(None, PARSE_ERROR, "Parse error: invalid UTF-8"),
            )
            continue

        try:
            message = json.loads(line_text)
        except json.JSONDecodeError:
            _write_message(
                out_stream,
                _error_response(None, PARSE_ERROR, "Parse error"),
            )
            continue

        response = mcp.handle_message(message)
        if response is not None:
            _write_message(out_stream, response)

    return 0


def main() -> int:
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
