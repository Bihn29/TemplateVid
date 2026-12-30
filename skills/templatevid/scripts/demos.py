#!/usr/bin/env python3
"""Registry validator, inventory reporter, and editable-source initializer for TemplateVid demos.

Uses only the Python 3.10+ standard library and resolves assets relative to this
skill directory so it works identically from the source repository, an extracted
master ZIP, or an installed `.agents` / `.claude` skill folder.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import shutil
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
BASE = HERE.parent

EXPECTED_COUNT = 239
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VALID_STATUSES = (
    "standalone_verified",
    "standalone_unreviewed",
    "shared_preview",
    "missing",
)
VALID_TECH_CHECKS = ("passed", "pending", "not_applicable", "none")
VALID_APPROVALS = ("approved", "pending_review", "not_applicable")
VALID_SOURCES = ("explainer-video", "vidai")
STANDALONE_STATUSES = frozenset({"standalone_verified", "standalone_unreviewed"})
PROTECTED_DIR_NAMES = frozenset({".git", ".agents", ".claude", ".templatevid"})


class DemoRegistryError(ValueError):
    """Raised when demos.json fails validation or an operation violates safety rules."""


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _is_safe_rel_posix(rel: Any) -> bool:
    if not isinstance(rel, str) or not rel:
        return False
    if "\\" in rel or ":" in rel or "\x00" in rel:
        return False
    if rel.startswith("/") or rel.endswith("/"):
        return False
    parts = rel.split("/")
    return all(part and part not in (".", "..") for part in parts)


def _check_no_symlink_chain(root: Path, rel_parts: list[str]) -> Path:
    cur = root
    for part in rel_parts:
        cur = cur / part
        if cur.is_symlink():
            raise DemoRegistryError(f"Đường dẫn không được là symlink: {cur.name}")
    return cur


def _resolve_inside_base(base: Path, rel: str, *, require_file: bool = True) -> Path:
    if not _is_safe_rel_posix(rel):
        raise DemoRegistryError(f"Đường dẫn tương đối không hợp lệ: {rel!r}")
    if base.is_symlink() or not base.is_dir():
        raise DemoRegistryError("Thư mục Skill không hợp lệ.")
    base_resolved = base.resolve(strict=True)
    candidate = _check_no_symlink_chain(base_resolved, rel.split("/"))
    if not candidate.exists():
        raise DemoRegistryError(f"Thiếu tệp: {rel}")
    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(base_resolved):
        raise DemoRegistryError(f"Đường dẫn thoát khỏi thư mục Skill: {rel}")
    if require_file and not resolved.is_file():
        raise DemoRegistryError(f"Đường dẫn không phải tệp thường: {rel}")
    return resolved


def _is_valid_slug(value: Any) -> bool:
    return isinstance(value, str) and bool(SLUG_RE.fullmatch(value))


def _check_non_symlink_file(path: Path) -> bool:
    try:
        return not path.is_symlink() and path.is_file()
    except OSError:
        return False


def _validate_summary_block(
    summary: Any,
    actual_counts: dict[str, Any],
    errors: list[str],
) -> None:
    if not isinstance(summary, dict):
        errors.append("demos.json: 'summary' must be an object")
        return
    for key in (
        "total",
        "standalone_verified",
        "standalone_unreviewed",
        "shared_preview",
        "missing",
        "approved",
        "pending_review",
    ):
        val = summary.get(key)
        expected = actual_counts[key]
        if type(val) is not int or val != expected:
            errors.append(
                f"demos.json: summary.{key}={val!r} does not match actual {expected}"
            )
    by_source = summary.get("bySource")
    if not isinstance(by_source, dict):
        errors.append("demos.json: summary.bySource must be an object")
        return
    for src_name in VALID_SOURCES:
        val = by_source.get(src_name)
        expected = actual_counts["bySource"].get(src_name, 0)
        if type(val) is not int or val != expected:
            errors.append(
                f"demos.json: summary.bySource.{src_name}={val!r} does not match actual {expected}"
            )
    extra_sources = set(by_source.keys()) - set(VALID_SOURCES)
    if extra_sources:
        errors.append(f"demos.json: unexpected summary.bySource keys: {sorted(extra_sources)}")


def validate_demo_registry(base: Path = BASE) -> list[str]:
    """Validate demos.json against templates.json, styles/, references/, and optional catalog.json."""
    errors: list[str] = []
    if base.is_symlink() or not base.is_dir():
        return [f"Skill root is missing or a symlink: {base}"]
    base_resolved = base.resolve(strict=True)

    for rel_file in ("templates.json", "demos.json", "LICENSE-TemplateVid.txt", "THIRD_PARTY_NOTICES.md"):
        p = base_resolved / rel_file
        if p.is_symlink() or not p.is_file() or p.stat().st_size == 0:
            errors.append(f"Missing or unsafe {rel_file}")
    if _find_first_license_file(
        [
            base_resolved / "LICENSE-explainer-video.txt",
            base_resolved / "LICENSE",
            base_resolved / "scripts" / "core" / "LICENSE",
        ]
    ) is None:
        errors.append("Missing or unsafe explainer-video LICENSE notice")
    for rel_dir in ("styles", "references"):
        d = base_resolved / rel_dir
        if d.is_symlink() or not d.is_dir():
            errors.append(f"Missing or unsafe directory {rel_dir}/")
    if errors:
        return errors

    try:
        templates = _read_json(base_resolved / "templates.json")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"Unreadable templates.json: {exc}"]
    try:
        registry = _read_json(base_resolved / "demos.json")
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"Unreadable demos.json: {exc}"]

    if not isinstance(templates, list):
        return ["templates.json root must be a list"]
    if len(templates) != EXPECTED_COUNT:
        errors.append(f"Expected {EXPECTED_COUNT} templates in templates.json, found {len(templates)}")

    tpl_by_id: dict[str, dict[str, Any]] = {}
    for idx, row in enumerate(templates):
        if not isinstance(row, dict):
            errors.append(f"templates[{idx}]: entry must be an object")
            continue
        tid = row.get("id")
        if not _is_valid_slug(tid):
            errors.append(f"templates[{idx}]: invalid id {tid!r}")
            continue
        if tid in tpl_by_id:
            errors.append(f"templates.json: duplicate id {tid}")
            continue
        tpl_by_id[tid] = row

    if not isinstance(registry, dict):
        return ["demos.json root must be an object"]
    if type(registry.get("schemaVersion")) is not int or registry.get("schemaVersion") != 1:
        errors.append(f"demos.json: unsupported schemaVersion {registry.get('schemaVersion')!r}")
    if not isinstance(registry.get("policy"), dict) or not registry.get("policy"):
        errors.append("demos.json: 'policy' must be a non-empty object")
    if not isinstance(registry.get("statuses"), dict):
        errors.append("demos.json: 'statuses' must be an object")
    else:
        if set(registry["statuses"].keys()) != set(VALID_STATUSES):
            errors.append(
                f"demos.json: 'statuses' keys must match {list(VALID_STATUSES)}, got {sorted(registry['statuses'].keys())}"
            )

    entries = registry.get("entries")
    if not isinstance(entries, list):
        errors.append("demos.json: 'entries' must be a list")
        return errors
    if len(entries) != EXPECTED_COUNT:
        errors.append(f"demos.json: expected {EXPECTED_COUNT} entries, found {len(entries)}")

    seen_ids: set[str] = set()
    used_html_paths: dict[str, str] = {}
    used_project_paths: dict[str, str] = {}
    status_counts: Counter[str] = Counter()
    approval_counts: Counter[str] = Counter()
    source_counts: Counter[str] = Counter()
    ev_ids_from_registry: set[str] = set()
    vidai_ids_from_registry: set[str] = set()

    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"demos[{idx}]: entry must be an object")
            continue
        tid = entry.get("id")
        if not _is_valid_slug(tid):
            errors.append(f"demos[{idx}]: invalid slug id {tid!r}")
            continue
        if tid in seen_ids:
            errors.append(f"{tid}: duplicate id in demos.json")
            continue
        seen_ids.add(tid)

        tpl = tpl_by_id.get(tid)
        if tpl is None:
            errors.append(f"{tid}: present in demos.json but missing from templates.json")
            continue

        for key in ("name", "group"):
            if entry.get(key) != tpl.get(key):
                errors.append(
                    f"{tid}: field '{key}' mismatch (demos={entry.get(key)!r}, templates={tpl.get(key)!r})"
                )

        source = entry.get("source")
        if source not in VALID_SOURCES:
            errors.append(f"{tid}: invalid source {source!r}")
        else:
            source_counts[source] += 1
            if source == "explainer-video":
                ev_ids_from_registry.add(tid)
            else:
                vidai_ids_from_registry.add(tid)

        expected_style_rel = f"styles/{tid}.json"
        if entry.get("styleFile") != expected_style_rel:
            errors.append(f"{tid}: styleFile must be {expected_style_rel!r}, got {entry.get('styleFile')!r}")
        else:
            try:
                style_path = _resolve_inside_base(base_resolved, expected_style_rel)
                style_doc = _read_json(style_path)
            except (DemoRegistryError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(f"{tid}: invalid style file {expected_style_rel}: {exc}")
            else:
                if not isinstance(style_doc, dict):
                    errors.append(f"{tid}: style JSON must be an object")
                else:
                    if style_doc.get("id") != tid:
                        errors.append(f"{tid}: style JSON id mismatch ({style_doc.get('id')!r})")
                    if source in VALID_SOURCES and style_doc.get("source") != source:
                        errors.append(
                            f"{tid}: source mismatch (demos={source!r}, style={style_doc.get('source')!r})"
                        )
                    if style_doc.get("renderer") != entry.get("renderer"):
                        errors.append(
                            f"{tid}: renderer mismatch (demos={entry.get('renderer')!r}, style={style_doc.get('renderer')!r})"
                        )

        expected_ref_rel = f"references/{tpl.get('file')}"
        if entry.get("referenceFile") != expected_ref_rel:
            errors.append(
                f"{tid}: referenceFile must be {expected_ref_rel!r}, got {entry.get('referenceFile')!r}"
            )
        else:
            try:
                ref_path = _resolve_inside_base(base_resolved, expected_ref_rel)
                if not ref_path.read_text(encoding="utf-8-sig").strip():
                    errors.append(f"{tid}: reference file is empty ({expected_ref_rel})")
            except (DemoRegistryError, OSError, UnicodeDecodeError) as exc:
                errors.append(f"{tid}: invalid reference file {expected_ref_rel}: {exc}")

        status = entry.get("status")
        tech = entry.get("technicalCheck")
        appr = entry.get("approvalStatus")
        editable = entry.get("editableSource")
        html_rel = entry.get("html")
        proj_rel = entry.get("project")
        preview_rel = entry.get("previewRef")

        if status not in VALID_STATUSES:
            errors.append(f"{tid}: invalid status {status!r}")
        else:
            status_counts[status] += 1
        if tech not in VALID_TECH_CHECKS:
            errors.append(f"{tid}: invalid technicalCheck {tech!r}")
        if appr not in VALID_APPROVALS:
            errors.append(f"{tid}: invalid approvalStatus {appr!r}")
        else:
            approval_counts[appr] += 1
        if type(editable) is not bool:
            errors.append(f"{tid}: editableSource must be a boolean")

        lic = entry.get("license")
        if not isinstance(lic, str) or not lic.strip():
            errors.append(f"{tid}: license must be a non-empty string")
        lic_files = entry.get("licenseFiles")
        if not isinstance(lic_files, list) or not lic_files:
            errors.append(f"{tid}: licenseFiles must be a non-empty list")
        else:
            for lf in lic_files:
                try:
                    _resolve_inside_base(base_resolved, lf)
                except DemoRegistryError as exc:
                    errors.append(f"{tid}: invalid licenseFiles entry {lf!r}: {exc}")

        if status in STANDALONE_STATUSES:
            if editable is not True:
                errors.append(f"{tid}: {status} must have editableSource=true")
            if not _is_safe_rel_posix(html_rel) or not html_rel.lower().endswith(".html"):
                errors.append(f"{tid}: {status} requires safe .html relative path (got {html_rel!r})")
            if not _is_safe_rel_posix(proj_rel) or not proj_rel.lower().endswith(".json"):
                errors.append(f"{tid}: {status} requires safe .json relative path (got {proj_rel!r})")

            if _is_safe_rel_posix(html_rel):
                owner = used_html_paths.get(html_rel)
                if owner is not None and owner != tid:
                    errors.append(
                        f"{tid}: duplicate standalone html source {html_rel!r} already claimed by {owner}"
                    )
                else:
                    used_html_paths[html_rel] = tid
                try:
                    _resolve_inside_base(base_resolved, html_rel)
                except DemoRegistryError as exc:
                    errors.append(f"{tid}: invalid standalone html {html_rel!r}: {exc}")

            if _is_safe_rel_posix(proj_rel):
                owner = used_project_paths.get(proj_rel)
                if owner is not None and owner != tid:
                    errors.append(
                        f"{tid}: duplicate standalone project source {proj_rel!r} already claimed by {owner}"
                    )
                else:
                    used_project_paths[proj_rel] = tid
                try:
                    proj_path = _resolve_inside_base(base_resolved, proj_rel)
                    proj_doc = _read_json(proj_path)
                except (DemoRegistryError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                    errors.append(f"{tid}: invalid standalone project {proj_rel!r}: {exc}")
                else:
                    if not isinstance(proj_doc, dict):
                        errors.append(f"{tid}: standalone project JSON must be an object")
                    else:
                        if proj_doc.get("template") != tid:
                            errors.append(
                                f"{tid}: project.template mismatch ({proj_doc.get('template')!r} != {tid!r})"
                            )
                        if _is_safe_rel_posix(html_rel) and proj_doc.get("html") != Path(html_rel).name:
                            errors.append(
                                f"{tid}: project.html mismatch ({proj_doc.get('html')!r} != {Path(html_rel).name!r})"
                            )

            assets_rel = entry.get("assets")
            if assets_rel is not None:
                if not isinstance(assets_rel, list):
                    errors.append(f"{tid}: assets must be a list of relative POSIX paths")
                elif _is_safe_rel_posix(html_rel):
                    html_parent = Path(html_rel).parent
                    seen_assets: set[str] = set()
                    for asset_rel in assets_rel:
                        if not _is_safe_rel_posix(asset_rel):
                            errors.append(f"{tid}: invalid asset relative path {asset_rel!r}")
                            continue
                        if asset_rel in seen_assets:
                            errors.append(f"{tid}: duplicate asset entry {asset_rel!r}")
                            continue
                        seen_assets.add(asset_rel)
                        try:
                            Path(asset_rel).relative_to(html_parent)
                        except ValueError:
                            errors.append(
                                f"{tid}: asset {asset_rel!r} must reside under demo folder {html_parent.as_posix()!r}"
                            )
                            continue
                        try:
                            _resolve_inside_base(base_resolved, asset_rel)
                        except DemoRegistryError as exc:
                            errors.append(f"{tid}: invalid asset file {asset_rel!r}: {exc}")

            if status == "standalone_verified":
                if tech != "passed":
                    errors.append(f"{tid}: standalone_verified requires technicalCheck='passed' (got {tech!r})")
                if appr not in ("pending_review", "approved"):
                    errors.append(
                        f"{tid}: standalone_verified requires approvalStatus in pending_review|approved (got {appr!r})"
                    )
            else:
                if tech != "pending":
                    errors.append(f"{tid}: standalone_unreviewed requires technicalCheck='pending' (got {tech!r})")
                if appr != "pending_review":
                    errors.append(
                        f"{tid}: standalone_unreviewed requires approvalStatus='pending_review' (got {appr!r})"
                    )
        elif status == "shared_preview":
            if editable is not False:
                errors.append(f"{tid}: shared_preview must have editableSource=false")
            if html_rel is not None or proj_rel is not None:
                errors.append(f"{tid}: shared_preview must have html=null and project=null")
            if tech != "not_applicable":
                errors.append(f"{tid}: shared_preview requires technicalCheck='not_applicable' (got {tech!r})")
            if appr not in ("pending_review", "not_applicable"):
                errors.append(
                    f"{tid}: shared_preview requires approvalStatus in pending_review|not_applicable (got {appr!r})"
                )
            if not _is_safe_rel_posix(preview_rel):
                errors.append(f"{tid}: shared_preview requires safe previewRef (got {preview_rel!r})")
        elif status == "missing":
            if editable is not False:
                errors.append(f"{tid}: missing must have editableSource=false")
            if html_rel is not None or proj_rel is not None:
                errors.append(f"{tid}: missing must have html=null and project=null")
            if tech != "none":
                errors.append(f"{tid}: missing requires technicalCheck='none' (got {tech!r})")
            if appr != "not_applicable":
                errors.append(f"{tid}: missing requires approvalStatus='not_applicable' (got {appr!r})")

    missing_from_demos = sorted(set(tpl_by_id.keys()) - seen_ids)
    if missing_from_demos:
        errors.append(
            f"demos.json: missing {len(missing_from_demos)} template id(s): {missing_from_demos[:10]}"
        )

    catalog_path = base_resolved / "catalog.json"
    if catalog_path.exists():
        if catalog_path.is_symlink() or not catalog_path.is_file():
            errors.append("catalog.json is not a regular file")
        else:
            try:
                catalog_rows = _read_json(catalog_path)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                errors.append(f"Unreadable catalog.json: {exc}")
            else:
                if not isinstance(catalog_rows, list):
                    errors.append("catalog.json root must be a list")
                else:
                    cat_slugs = {
                        r["slug"]
                        for r in catalog_rows
                        if isinstance(r, dict) and isinstance(r.get("slug"), str)
                    }
                    if len(cat_slugs) != 133:
                        errors.append(f"catalog.json: expected 133 unique slugs, found {len(cat_slugs)}")
                    if ev_ids_from_registry != cat_slugs:
                        only_ev = sorted(ev_ids_from_registry - cat_slugs)[:5]
                        only_cat = sorted(cat_slugs - ev_ids_from_registry)[:5]
                        errors.append(
                            f"demos.json: explainer-video IDs do not match catalog.json "
                            f"(only_in_demos={only_ev}, only_in_catalog={only_cat})"
                        )
                    if len(vidai_ids_from_registry) != 106:
                        errors.append(
                            f"demos.json: expected 106 vidai entries, found {len(vidai_ids_from_registry)}"
                        )

    actual_counts = {
        "total": len(seen_ids),
        "standalone_verified": status_counts["standalone_verified"],
        "standalone_unreviewed": status_counts["standalone_unreviewed"],
        "shared_preview": status_counts["shared_preview"],
        "missing": status_counts["missing"],
        "approved": approval_counts["approved"],
        "pending_review": approval_counts["pending_review"],
        "bySource": {
            "explainer-video": source_counts["explainer-video"],
            "vidai": source_counts["vidai"],
        },
    }
    _validate_summary_block(registry.get("summary"), actual_counts, errors)

    return errors


def assert_valid_demo_registry(base: Path = BASE) -> dict[str, Any]:
    errors = validate_demo_registry(base)
    if errors:
        preview = "\n".join(f"  - {err}" for err in errors[:25])
        more = f"\n  ... (+{len(errors) - 25} lỗi khác)" if len(errors) > 25 else ""
        raise DemoRegistryError(
            f"Kiểm tra demos.json thất bại ({len(errors)} lỗi):\n{preview}{more}"
        )
    return _read_json(base.resolve(strict=True) / "demos.json")


def list_demos(
    base: Path = BASE,
    *,
    status: str | None = None,
    approval: str | None = None,
    source: str | None = None,
    group: str | None = None,
) -> dict[str, Any]:
    reg = assert_valid_demo_registry(base)
    items = reg["entries"]
    if status:
        if status not in VALID_STATUSES:
            raise DemoRegistryError(f"Trạng thái không hợp lệ: {status!r}")
        items = [e for e in items if e["status"] == status]
    if approval:
        if approval not in VALID_APPROVALS:
            raise DemoRegistryError(f"Trạng thái duyệt không hợp lệ: {approval!r}")
        items = [e for e in items if e["approvalStatus"] == approval]
    if source:
        if source not in VALID_SOURCES:
            raise DemoRegistryError(f"Nguồn không hợp lệ: {source!r}")
        items = [e for e in items if e["source"] == source]
    if group:
        g_norm = group.strip().casefold()
        items = [e for e in items if e["group"].casefold() == g_norm]
    return {
        "summary": reg["summary"],
        "totalMatched": len(items),
        "entries": items,
    }


def get_demo_status(template_id: str, base: Path = BASE) -> dict[str, Any]:
    if not _is_valid_slug(template_id):
        raise DemoRegistryError(f"Mã mẫu không hợp lệ: {template_id!r}")
    reg = assert_valid_demo_registry(base)
    for entry in reg["entries"]:
        if entry["id"] == template_id:
            return entry
    raise DemoRegistryError(f"Không tìm thấy mẫu {template_id!r} trong demos.json.")


def build_inventory(base: Path = BASE) -> dict[str, Any]:
    reg = assert_valid_demo_registry(base)
    base_resolved = base.resolve(strict=True)
    catalog_by_slug: dict[str, dict[str, Any]] = {}
    catalog_path = base_resolved / "catalog.json"
    if _check_non_symlink_file(catalog_path):
        for row in _read_json(catalog_path):
            if isinstance(row, dict) and isinstance(row.get("slug"), str):
                catalog_by_slug[row["slug"]] = row

    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {
        "explainer-video": defaultdict(list),
        "vidai": defaultdict(list),
    }

    for entry in reg["entries"]:
        style_doc = _read_json(_resolve_inside_base(base_resolved, entry["styleFile"]))
        grouped[entry["source"]][entry["group"]].append(
            {
                "id": entry["id"],
                "renderer": entry["renderer"],
                "aspect": style_doc.get("aspect"),
                "status": entry["status"],
                "approvalStatus": entry["approvalStatus"],
                "catalog": catalog_by_slug.get(entry["id"]),
            }
        )

    out_sources: dict[str, dict[str, Any]] = {}
    for src_name in VALID_SOURCES:
        groups_list: list[dict[str, Any]] = []
        src_renderers: Counter[str] = Counter()
        src_aspects: Counter[str] = Counter()
        src_statuses: Counter[str] = Counter()
        src_total = 0
        for gname, rows in sorted(grouped[src_name].items(), key=lambda kv: (-len(kv[1]), kv[0])):
            r_cnt: Counter[str] = Counter()
            a_cnt: Counter[str] = Counter()
            s_cnt: Counter[str] = Counter()
            approved = 0
            matched_variants: list[dict[str, str]] = []
            for r in rows:
                r_cnt[str(r["renderer"])] += 1
                a_cnt[str(r["aspect"])] += 1
                s_cnt[str(r["status"])] += 1
                src_renderers[str(r["renderer"])] += 1
                src_aspects[str(r["aspect"])] += 1
                src_statuses[str(r["status"])] += 1
                if r["approvalStatus"] == "approved":
                    approved += 1
                cat = r["catalog"]
                if isinstance(cat, dict) and cat.get("match"):
                    matched_variants.append(
                        {
                            "id": r["id"],
                            "match": str(cat["match"]),
                            "base": str(cat.get("base") or ""),
                        }
                    )
            src_total += len(rows)
            group_info: dict[str, Any] = {
                "group": gname,
                "count": len(rows),
                "renderers": dict(r_cnt),
                "aspects": dict(a_cnt),
                "statuses": {st: s_cnt.get(st, 0) for st in VALID_STATUSES},
                "approvedCount": approved,
                "ids": [r["id"] for r in rows],
            }
            if src_name == "explainer-video":
                group_info["matchedVariants"] = matched_variants
            groups_list.append(group_info)
        out_sources[src_name] = {
            "total": src_total,
            "groupCount": len(groups_list),
            "renderers": dict(src_renderers),
            "aspects": dict(src_aspects),
            "statuses": {st: src_statuses.get(st, 0) for st in VALID_STATUSES},
            "groups": groups_list,
        }

    return {
        "schemaVersion": reg["schemaVersion"],
        "summary": reg["summary"],
        "sources": out_sources,
    }


def _reject_unsafe_out_string(out_raw: str | Path) -> str:
    raw_str = str(out_raw).strip()
    if not raw_str:
        raise DemoRegistryError("Đường dẫn --out không được rỗng.")
    if "\x00" in raw_str:
        raise DemoRegistryError("Đường dẫn --out chứa ký tự không hợp lệ.")
    segments = [seg for seg in re.split(r"[\\/]+", raw_str) if seg]
    if ".." in segments or ".." in Path(raw_str).parts:
        raise DemoRegistryError("Từ chối path traversal ('..') trong đường dẫn --out.")
    return raw_str


def _validate_target_dir(
    out_raw: str | Path,
    *,
    base_resolved: Path,
    workspace_root: Path,
) -> Path:
    raw_str = _reject_unsafe_out_string(out_raw)
    root_resolved = workspace_root.resolve(strict=True)
    raw_path = Path(raw_str)
    candidate = raw_path if raw_path.is_absolute() else (root_resolved / raw_path)

    # Check symlink on target itself or any existing ancestor inside root
    if candidate.is_symlink():
        raise DemoRegistryError(f"Thư mục đích không được là symlink: {candidate}")
    if candidate.exists():
        raise DemoRegistryError(
            f"Thư mục hoặc tệp đích đã tồn tại, từ chối ghi đè: {candidate}"
        )

    probe = candidate.parent
    while True:
        if probe.is_symlink():
            raise DemoRegistryError(f"Phát hiện symlink không an toàn trên đường dẫn: {probe}")
        if probe == probe.parent:
            break
        try:
            probe_resolved = probe.resolve(strict=False)
        except OSError:
            probe_resolved = probe
        if probe_resolved == root_resolved:
            break
        probe = probe.parent

    resolved_target = candidate.resolve(strict=False)
    if not resolved_target.is_relative_to(root_resolved):
        raise DemoRegistryError(
            f"Đường dẫn --out nằm ngoài thư mục làm việc ({root_resolved}): {resolved_target}"
        )
    if resolved_target == root_resolved:
        raise DemoRegistryError("Đường dẫn --out phải là một thư mục con mới, không phải thư mục gốc.")
    if resolved_target == base_resolved or resolved_target.is_relative_to(base_resolved):
        raise DemoRegistryError("Không được tạo bản nguồn chỉnh sửa bên trong thư mục Skill.")

    rel_parts = resolved_target.relative_to(root_resolved).parts
    if rel_parts and rel_parts[0] in PROTECTED_DIR_NAMES:
        raise DemoRegistryError(
            f"Không được tạo bản nguồn chỉnh sửa bên trong thư mục được bảo vệ '{rel_parts[0]}'."
        )

    if resolved_target.is_symlink() or resolved_target.exists():
        raise DemoRegistryError(
            f"Thư mục hoặc tệp đích đã tồn tại, từ chối ghi đè: {resolved_target}"
        )
    return resolved_target


def _find_first_license_file(candidates: list[Path]) -> Path | None:
    for cand in candidates:
        if _check_non_symlink_file(cand):
            return cand.resolve(strict=True)
    return None


def _build_source_readme(entry: dict[str, Any], html_name: str, proj_name: str, copied_files: list[str]) -> str:
    file_list = "\n".join(f"- `{name}`" for name in copied_files)
    scope = entry.get("technicalCheckScope") or "Chưa ghi nhận"
    return (
        f"# Nguồn demo chỉnh sửa — `{entry['id']}`\n\n"
        f"- **Tên mẫu:** {entry['name']}\n"
        f"- **Nhóm:** {entry['group']}\n"
        f"- **Trạng thái demo:** `{entry['status']}`\n"
        f"- **Kiểm tra kỹ thuật:** `{entry['technicalCheck']}` ({scope})\n"
        f"- **Trạng thái duyệt video:** `{entry['approvalStatus']}` (không tự duyệt; chờ nghiệm thu)\n"
        f"- **Giấy phép:** {entry['license']}\n\n"
        "## Tệp trong thư mục này\n\n"
        f"{file_list}\n\n"
        "## Chạy xem trước ngoại tuyến (không tạo MP4)\n\n"
        "Thay `S` bằng đường dẫn thư mục Skill `templatevid`, và chọn thư mục `--out` mới:\n\n"
        "```text\n"
        f"python -B -X utf8 \"S/scripts/run.py\" review \"{proj_name}\" --out \"<thu-muc-review-moi>\"\n"
        "```\n\n"
        f"Chỉnh sửa kịch bản/bố cục trong `{proj_name}` và `{html_name}`. "
        "Giữ nguyên các tệp giấy phép và thông báo ghi công đi kèm khi chia sẻ hoặc phân phối lại.\n"
    )


def init_demo_source(
    template_id: str,
    out_raw: str | Path,
    *,
    base: Path = BASE,
    workspace_root: Path | None = None,
) -> dict[str, Any]:
    """Create a fresh, editable source directory for a standalone demo ID without overwriting."""
    if not _is_valid_slug(template_id):
        raise DemoRegistryError(
            f"Mã mẫu không hợp lệ (chỉ dùng slug chữ thường, số, dấu '-'): {template_id!r}"
        )

    entry = get_demo_status(template_id, base=base)
    if entry["status"] not in STANDALONE_STATUSES or not entry["editableSource"]:
        raise DemoRegistryError(
            f"Mẫu '{template_id}' chưa có demo độc lập để khởi tạo "
            f"(status={entry['status']}, approvalStatus={entry['approvalStatus']}). "
            "Không sao chép nguồn của mẫu khác sang ID này."
        )

    base_resolved = base.resolve(strict=True)
    root = workspace_root if workspace_root is not None else Path.cwd()
    if root.is_symlink() or not root.is_dir():
        raise DemoRegistryError(f"Thư mục làm việc không hợp lệ: {root}")

    target_dir = _validate_target_dir(out_raw, base_resolved=base_resolved, workspace_root=root)

    src_html = _resolve_inside_base(base_resolved, entry["html"])
    src_proj = _resolve_inside_base(base_resolved, entry["project"])
    demo_base_dir = src_html.parent

    resolved_assets: list[tuple[str, Path]] = []
    raw_assets = entry.get("assets")
    if isinstance(raw_assets, list):
        html_parent_rel = Path(entry["html"]).parent
        for asset_rel in raw_assets:
            asset_src = _resolve_inside_base(base_resolved, asset_rel)
            rel_in_demo = Path(asset_rel).relative_to(html_parent_rel)
            if not _is_safe_rel_posix(rel_in_demo.as_posix()):
                raise DemoRegistryError(f"Đường dẫn tài nguyên demo không hợp lệ: {asset_rel!r}")
            resolved_assets.append((rel_in_demo.as_posix(), asset_src))

    lic_map: list[tuple[str, Path | None]] = [
        (
            "LICENSE-explainer-video.txt",
            _find_first_license_file(
                [
                    base_resolved / "LICENSE-explainer-video.txt",
                    base_resolved / "LICENSE",
                    base_resolved / "scripts" / "core" / "LICENSE",
                ]
            ),
        ),
        (
            "THIRD_PARTY_NOTICES.md",
            _find_first_license_file(
                [
                    base_resolved / "THIRD_PARTY_NOTICES.md",
                    base_resolved.parent.parent / "THIRD_PARTY_NOTICES.md",
                ]
            ),
        ),
        (
            "LICENSE-TemplateVid.txt",
            _find_first_license_file(
                [
                    base_resolved / "LICENSE-TemplateVid.txt",
                    base_resolved.parent.parent / "LICENSE",
                ]
            ),
        ),
    ]

    missing_notices = [dest_name for dest_name, src_path in lic_map if src_path is None]
    if missing_notices:
        raise DemoRegistryError(
            "Thiếu tệp giấy phép/thông báo bắt buộc trong Skill tự chứa: " + ", ".join(missing_notices)
        )

    created_new = False
    copied_files: list[str] = []
    try:
        target_dir.mkdir(parents=True, exist_ok=False)
        created_new = True

        shutil.copyfile(src_html, target_dir / src_html.name)
        copied_files.append(src_html.name)
        shutil.copyfile(src_proj, target_dir / src_proj.name)
        copied_files.append(src_proj.name)

        for rel_posix, asset_src in resolved_assets:
            dest_asset = target_dir / Path(*rel_posix.split("/"))
            dest_asset.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset_src, dest_asset)
            copied_files.append(rel_posix)

        for dest_name, src_path in lic_map:
            assert src_path is not None
            shutil.copyfile(src_path, target_dir / dest_name)
            copied_files.append(dest_name)

        readme_files = list(copied_files) + ["README.md"]
        (target_dir / "README.md").write_text(
            _build_source_readme(entry, src_html.name, src_proj.name, readme_files),
            encoding="utf-8",
            newline="\n",
        )
        copied_files.append("README.md")
    except Exception:
        if created_new and target_dir.is_dir():
            shutil.rmtree(target_dir, ignore_errors=True)
        raise

    return {
        "id": entry["id"],
        "name": entry["name"],
        "status": entry["status"],
        "technicalCheck": entry["technicalCheck"],
        "approvalStatus": entry["approvalStatus"],
        "outDir": str(target_dir),
        "files": copied_files,
    }


def _print_inventory_text(inv: dict[str, Any], source_filter: str) -> None:
    s = inv["summary"]
    print(
        f"Tổng: {s['total']} | standalone_verified={s['standalone_verified']} | "
        f"standalone_unreviewed={s['standalone_unreviewed']} | "
        f"shared_preview={s['shared_preview']} | missing={s['missing']} | "
        f"approved={s['approved']} | pending_review={s['pending_review']}"
    )
    selected = VALID_SOURCES if source_filter == "all" else (source_filter,)
    for src_name in selected:
        blk = inv["sources"][src_name]
        print(
            f"\n[{src_name}] total={blk['total']} | groups={blk['groupCount']} | "
            f"renderers={blk['renderers']} | aspects={blk['aspects']}"
        )
        for g in blk["groups"]:
            extra = ""
            if src_name == "explainer-video" and g.get("matchedVariants"):
                mids = ", ".join(m["id"] for m in g["matchedVariants"])
                extra = f" | matched={mids}"
            st = g["statuses"]
            print(
                f"  - {g['group']}: {g['count']} "
                f"(3D={g['renderers'].get('threejs', 0)}, 2D={g['renderers'].get('canvas2d', 0)}, "
                f"9:16={g['aspects'].get('9:16', 0)}, 16:9={g['aspects'].get('16:9', 0)}) | "
                f"verified={st['standalone_verified']}, unreviewed={st['standalone_unreviewed']}, "
                f"shared={st['shared_preview']}, missing={st['missing']}{extra}"
            )


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(
        description="TemplateVid standalone demo registry CLI (list / status / init / check / inventory)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Validate demos.json against 239 templates/styles/references.")
    p_check.add_argument("--json", action="store_true")

    p_list = sub.add_parser("list", help="List demo statuses from demos.json.")
    p_list.add_argument("--status", choices=VALID_STATUSES)
    p_list.add_argument("--approval", choices=VALID_APPROVALS)
    p_list.add_argument("--source", choices=VALID_SOURCES)
    p_list.add_argument("--group")
    p_list.add_argument("--limit", type=int, default=0)
    p_list.add_argument("--json", action="store_true")

    p_status = sub.add_parser("status", help="Show status details for a single template ID.")
    p_status.add_argument("id")
    p_status.add_argument("--json", action="store_true")

    p_init = sub.add_parser("init", help="Create an editable source copy for a standalone demo ID.")
    p_init.add_argument("id")
    p_init.add_argument("--out", required=True, help="New target directory (must not exist).")
    p_init.add_argument("--root", type=Path, default=None, help="Allowed workspace root (defaults to cwd).")
    p_init.add_argument("--json", action="store_true")

    p_inv = sub.add_parser("inventory", help="Summarize 133 explainer-video + 106 vidai inventory by group.")
    p_inv.add_argument("--source", choices=("all", *VALID_SOURCES), default="all")
    p_inv.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            reg = assert_valid_demo_registry(BASE)
            s = reg["summary"]
            if args.json:
                print(json.dumps({"ok": True, "summary": s}, ensure_ascii=False, indent=2))
            else:
                print(
                    f"OK {s['total']} demos "
                    f"(standalone_verified={s['standalone_verified']}, "
                    f"standalone_unreviewed={s['standalone_unreviewed']}, "
                    f"shared_preview={s['shared_preview']}, "
                    f"missing={s['missing']}, approved={s['approved']})"
                )
            return 0

        if args.command == "list":
            result = list_demos(
                BASE,
                status=args.status,
                approval=args.approval,
                source=args.source,
                group=args.group,
            )
            entries = result["entries"]
            if args.limit and args.limit > 0:
                entries = entries[: args.limit]
            if args.json:
                payload = {
                    "summary": result["summary"],
                    "totalMatched": result["totalMatched"],
                    "entries": entries,
                }
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                s = result["summary"]
                print(
                    f"Tổng={s['total']} | khớp lọc={result['totalMatched']} | "
                    f"verified={s['standalone_verified']} | unreviewed={s['standalone_unreviewed']} | "
                    f"shared={s['shared_preview']} | missing={s['missing']}"
                )
                for e in entries:
                    print(
                        f"{e['id']} | {e['status']} | tech={e['technicalCheck']} | "
                        f"approval={e['approvalStatus']} | {e['source']} | {e['group']}"
                    )
            return 0

        if args.command == "status":
            entry = get_demo_status(args.id, BASE)
            if args.json:
                print(json.dumps(entry, ensure_ascii=False, indent=2))
            else:
                print(
                    f"{entry['id']} | {entry['name']} | {entry['group']} | "
                    f"source={entry['source']} | renderer={entry['renderer']}"
                )
                print(
                    f"status={entry['status']} | technicalCheck={entry['technicalCheck']} | "
                    f"approvalStatus={entry['approvalStatus']} | editableSource={entry['editableSource']}"
                )
                if entry.get("html") or entry.get("project"):
                    print(f"sourceFiles: html={entry['html']} | project={entry['project']}")
                if entry.get("previewRef"):
                    print(f"previewRef: {entry['previewRef']}")
                print(f"license: {entry['license']}")
                if entry.get("note"):
                    print(f"note: {entry['note']}")
            return 0

        if args.command == "init":
            res = init_demo_source(
                args.id,
                args.out,
                base=BASE,
                workspace_root=args.root,
            )
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print(f"INIT=OK {res['id']} -> {res['outDir']}")
                print(f"status={res['status']} | approvalStatus={res['approvalStatus']}")
                print("files:", ", ".join(res["files"]))
            return 0

        if args.command == "inventory":
            inv = build_inventory(BASE)
            if args.json:
                out_obj = inv if args.source == "all" else {
                    "schemaVersion": inv["schemaVersion"],
                    "summary": inv["summary"],
                    "sources": {args.source: inv["sources"][args.source]},
                }
                print(json.dumps(out_obj, ensure_ascii=False, indent=2))
            else:
                _print_inventory_text(inv, args.source)
            return 0
    except DemoRegistryError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
