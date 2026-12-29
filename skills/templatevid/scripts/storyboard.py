"""Storyboard schema validator, cross-scene character locking, and two-step approval gate.

Pure Python standard library (zero external dependencies).
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEX_COLOR_RE = re.compile(r"^#[0-9a-f]{6}$")
VALID_STAGES = frozenset({"script", "frames"})


class StoryboardError(ValueError):
    """Raised when storyboard structure or character locks fail validation."""


class ApprovalGateError(RuntimeError):
    """Raised when rendering or approving out of order under two-step review."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def file_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a regular file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def json_sha256(obj: Any) -> str:
    """Compute deterministic SHA-256 hex digest of a JSON-serializable object."""
    payload = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _normalize_palette(raw: Any, label: str) -> list[str]:
    if not isinstance(raw, list) or len(raw) < 2:
        raise StoryboardError(f"{label} phải có tối thiểu 2 mã màu #rrggbb.")
    out: list[str] = []
    for i, c in enumerate(raw):
        if not isinstance(c, str):
            raise StoryboardError(f"{label}[{i}] phải là chuỗi mã màu.")
        norm = c.strip().lower()
        if not HEX_COLOR_RE.fullmatch(norm):
            raise StoryboardError(f"{label}[{i}] không đúng định dạng #rrggbb: {c!r}")
        out.append(norm)
    return out


def load_storyboard_source(raw: Any, project_dir: Path | None) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        p = Path(raw.strip())
        if not raw.strip():
            raise StoryboardError("Đường dẫn storyboard không được để trống.")
        if project_dir is not None and not p.is_absolute():
            p = (project_dir / p).resolve()
        if not p.is_file():
            raise StoryboardError(f"Thiếu tệp storyboard: {p}")
        try:
            doc = json.loads(p.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise StoryboardError(f"Tệp storyboard JSON không hợp lệ: {p.name}") from exc
        if not isinstance(doc, dict):
            raise StoryboardError("Tệp storyboard JSON phải là đối tượng.")
        return doc
    raise StoryboardError("Trường storyboard phải là đối tượng JSON hoặc đường dẫn tệp JSON.")


def validate_storyboard(
    job: dict[str, Any],
    *,
    project_dir: Path | None = None,
) -> dict[str, Any] | None:
    """Validate storyboard characters, cross-scene locks, and scene entries.

    Returns normalized storyboard dict, or None when the project has no storyboard field.
    """
    raw_sb = job.get("storyboard")
    if raw_sb is None:
        return None
    sb = load_storyboard_source(raw_sb, project_dir)

    raw_chars = sb.get("characters")
    if raw_chars is None:
        raw_chars = []
    if not isinstance(raw_chars, list):
        raise StoryboardError("storyboard.characters phải là danh sách.")

    characters: list[dict[str, Any]] = []
    char_map: dict[str, dict[str, Any]] = {}
    for idx, ch in enumerate(raw_chars):
        if not isinstance(ch, dict):
            raise StoryboardError(f"storyboard.characters[{idx}] phải là đối tượng.")
        cid = ch.get("id")
        if not isinstance(cid, str) or not SLUG_RE.fullmatch(cid):
            raise StoryboardError(f"storyboard.characters[{idx}].id phải là slug hợp lệ (a-z0-9-).")
        if cid in char_map:
            raise StoryboardError(f"Trùng mã nhân vật trong storyboard: {cid}")
        name = ch.get("name")
        if not isinstance(name, str) or not name.strip():
            raise StoryboardError(f"Nhân vật '{cid}' thiếu name.")
        silhouette = ch.get("silhouette")
        if not isinstance(silhouette, str) or not silhouette.strip():
            raise StoryboardError(f"Nhân vật '{cid}' thiếu silhouette (hình khối/tỷ lệ khóa).")
        palette = _normalize_palette(ch.get("palette"), f"characters[{cid}].palette")
        props = ch.get("props") if isinstance(ch.get("props"), list) else []
        forbidden = ch.get("forbiddenDrift") if isinstance(ch.get("forbiddenDrift"), list) else []

        norm_ch = {
            "id": cid,
            "name": name.strip(),
            "role": str(ch.get("role") or "").strip(),
            "silhouette": silhouette.strip(),
            "palette": palette,
            "outfit": str(ch.get("outfit") or "").strip(),
            "props": [str(x).strip() for x in props if str(x).strip()],
            "facing": str(ch.get("facing") or "front").strip(),
            "forbiddenDrift": [str(x).strip() for x in forbidden if str(x).strip()],
        }
        characters.append(norm_ch)
        char_map[cid] = norm_ch

    # Storyboard scenes list (optional fallback to job.scenes when omitted)
    raw_scenes = sb.get("scenes")
    job_scenes = [s for s in (job.get("scenes") or []) if isinstance(s, dict)]
    if raw_scenes is None:
        raw_scenes = []
    if not isinstance(raw_scenes, list):
        raise StoryboardError("storyboard.scenes phải là danh sách.")
    if raw_scenes and job_scenes and len(raw_scenes) != len(job_scenes):
        raise StoryboardError(
            f"Số cảnh storyboard ({len(raw_scenes)}) không khớp project.scenes ({len(job_scenes)})."
        )

    norm_scenes: list[dict[str, Any]] = []
    warnings: list[str] = []
    for idx, sc in enumerate(raw_scenes):
        if not isinstance(sc, dict):
            raise StoryboardError(f"storyboard.scenes[{idx}] phải là đối tượng.")
        scene_num = idx + 1
        action = sc.get("action")
        if not isinstance(action, str) or not action.strip():
            raise StoryboardError(f"Cảnh #{scene_num} trong storyboard thiếu mô tả action.")
        raw_cids = sc.get("characterIds") or []
        if not isinstance(raw_cids, list):
            raise StoryboardError(f"storyboard.scenes[{idx}].characterIds phải là danh sách.")
        cids: list[str] = []
        for cid in raw_cids:
            if not isinstance(cid, str) or cid not in char_map:
                raise StoryboardError(
                    f"Cảnh #{scene_num} tham chiếu nhân vật chưa khai báo khóa: {cid!r}."
                )
            if cid not in cids:
                cids.append(cid)

        overrides = sc.get("characterOverrides")
        norm_overrides: dict[str, Any] = {}
        if overrides is not None:
            if not isinstance(overrides, dict):
                raise StoryboardError(f"storyboard.scenes[{idx}].characterOverrides phải là đối tượng.")
            for ocid, ov in overrides.items():
                if ocid not in char_map:
                    raise StoryboardError(
                        f"Cảnh #{scene_num} characterOverrides tham chiếu nhân vật không tồn tại: {ocid!r}."
                    )
                if not isinstance(ov, dict):
                    raise StoryboardError(
                        f"Cảnh #{scene_num} characterOverrides['{ocid}'] phải là đối tượng."
                    )
                base_ch = char_map[ocid]
                drifted_fields: list[str] = []
                if "palette" in ov:
                    ov_pal = _normalize_palette(ov["palette"], f"scenes[{idx}].characterOverrides[{ocid}].palette")
                    if ov_pal != base_ch["palette"]:
                        drifted_fields.append("palette")
                if "silhouette" in ov:
                    ov_sil = str(ov["silhouette"] or "").strip()
                    if ov_sil != base_ch["silhouette"]:
                        drifted_fields.append("silhouette")
                if drifted_fields:
                    intentional = ov.get("intentionalChange") is True
                    reason = str(ov.get("changeReason") or "").strip()
                    if not intentional or not reason:
                        raise StoryboardError(
                            f"Phát hiện trôi nhân vật '{ocid}' ở cảnh #{scene_num} "
                            f"(thay đổi {', '.join(drifted_fields)}). "
                            "Giữ nguyên khóa gốc hoặc khai báo intentionalChange=true kèm changeReason."
                        )
                norm_overrides[ocid] = dict(ov)

        visual_delta = str(sc.get("visualDelta") or "").strip()
        if idx > 0 and not visual_delta:
            warnings.append(f"Cảnh #{scene_num} chưa mô tả visualDelta (thay đổi thị giác so với cảnh trước).")

        j_sc = job_scenes[idx] if idx < len(job_scenes) else {}
        norm_scenes.append(
            {
                "scene": scene_num,
                "start": sc.get("start", j_sc.get("start", 0.0)),
                "title": str(sc.get("title") or j_sc.get("title") or f"Cảnh {scene_num}").strip(),
                "caption": str(sc.get("caption") or j_sc.get("caption") or "").strip(),
                "characterIds": cids,
                "characterOverrides": norm_overrides,
                "action": action.strip(),
                "camera": str(sc.get("camera") or "static-frame").strip(),
                "lighting": str(sc.get("lighting") or "").strip(),
                "visualDelta": visual_delta,
                "hook": bool(sc.get("hook", idx == 0)),
            }
        )

    approval_raw = sb.get("approval")
    require_approval = False
    if isinstance(approval_raw, dict):
        require_approval = bool(approval_raw.get("requireApproval", False))

    return {
        "title": str(sb.get("title") or job.get("title") or job.get("template") or "Storyboard").strip(),
        "hook": str(sb.get("hook") or "").strip(),
        "aspect": job.get("aspect"),
        "seconds": job.get("seconds"),
        "template": job.get("template"),
        "characters": characters,
        "characterMap": char_map,
        "scenes": norm_scenes,
        "requireApproval": require_approval,
        "warnings": warnings,
    }


def render_storyboard_markdown(sb: dict[str, Any], approval_state: dict[str, Any] | None = None) -> str:
    lines: list[str] = [
        f"# Storyboard · {sb['title']}",
        "",
        f"- **Mẫu phong cách:** `{sb.get('template') or ''}`",
        f"- **Thời lượng:** `{sb.get('seconds')}s` · **Tỷ lệ:** `{sb.get('aspect')}`",
    ]
    if sb.get("hook"):
        lines.append(f"- **Hook mở đầu:** {sb['hook']}")
    if approval_state:
        lines.append(f"- **Trạng thái duyệt:** `{approval_state.get('stage', 'draft')}`")
    lines.append("")

    lines.append("## Khóa nhân vật xuyên cảnh")
    lines.append("")
    if not sb["characters"]:
        lines.append("_Không khai báo nhân vật cố định._")
    else:
        lines.append("| ID | Tên | Hình khối khóa | Bảng màu | Trang phục / Đạo cụ | Sai lệch bị cấm |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for ch in sb["characters"]:
            pal = ", ".join(f"`{c}`" for c in ch["palette"])
            outfit_props = "; ".join(p for p in [ch["outfit"], ", ".join(ch["props"])] if p) or "—"
            forb = ", ".join(ch["forbiddenDrift"]) or "—"
            lines.append(f"| `{ch['id']}` | {ch['name']} | {ch['silhouette']} | {pal} | {outfit_props} | {forb} |")
    lines.append("")

    lines.append("## Danh sách cảnh")
    lines.append("")
    if not sb["scenes"]:
        lines.append("_Chưa có mô tả chi tiết từng cảnh._")
    else:
        lines.append("| # | Bắt đầu | Tiêu đề | Nhân vật | Hành động | Máy quay | Thay đổi thị giác |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for sc in sb["scenes"]:
            chars = ", ".join(f"`{c}`" for c in sc["characterIds"]) or "—"
            delta = sc["visualDelta"] or "—"
            lines.append(
                f"| {sc['scene']} | {sc['start']}s | {sc['title']} | {chars} | {sc['action']} | {sc['camera']} | {delta} |"
            )
    lines.append("")

    if sb.get("warnings"):
        lines.append("## Cảnh báo kiểm tra")
        lines.append("")
        for w in sb["warnings"]:
            lines.append(f"- {w}")
        lines.append("")

    lines.append("## Quy trình duyệt 2 bước")
    lines.append("")
    s_done = bool(approval_state and approval_state.get("scriptApproved"))
    f_done = bool(approval_state and approval_state.get("framesApproved"))
    lines.append(f"- [{'x' if s_done else ' '}] **Bước 1:** Duyệt kịch bản & khóa nhân vật (`approve <out> --stage script`)")
    lines.append(f"- [{'x' if f_done else ' '}] **Bước 2:** Duyệt khung xem trước `scene-N.jpg` (`approve <out> --stage frames`)")
    lines.append("")
    return "\n".join(lines)


def export_storyboard(sb: dict[str, Any], out_dir: Path, approval_state: dict[str, Any] | None = None) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "storyboard.json"
    md_path = out_dir / "storyboard.md"
    serializable = {k: v for k, v in sb.items() if k != "characterMap"}
    json_path.write_text(json.dumps(serializable, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    md_path.write_text(render_storyboard_markdown(sb, approval_state), encoding="utf-8", newline="\n")
    return {"json": json_path, "md": md_path}


def approval_path(out_dir: Path) -> Path:
    return out_dir / "approval.json"


def load_approval(out_dir: Path) -> dict[str, Any]:
    p = approval_path(out_dir)
    if not p.is_file() or p.is_symlink():
        return {
            "stage": "draft",
            "reviewRequired": False,
            "scriptApproved": False,
            "framesReviewed": False,
            "framesApproved": False,
            "history": [],
        }
    return json.loads(p.read_text(encoding="utf-8-sig"))


def save_approval(out_dir: Path, state: dict[str, Any]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    p = approval_path(out_dir)
    if p.is_symlink():
        raise ApprovalGateError(f"Tệp approval.json không được là symlink: {p}")
    p.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return p


def _read_and_validate_real_storyboard(out_dir: Path) -> tuple[dict[str, Any], str]:
    sb_json = out_dir / "storyboard.json"
    sb_md = out_dir / "storyboard.md"
    if sb_json.is_symlink() or sb_md.is_symlink():
        raise ApprovalGateError("Tệp storyboard không được là symlink.")
    if not sb_json.is_file() or not sb_md.is_file():
        raise ApprovalGateError(
            "Chưa có storyboard thật (thiếu storyboard.json hoặc storyboard.md). "
            "Chạy 'run.py storyboard' hoặc 'run.py review --review' trước khi duyệt kịch bản."
        )
    if sb_json.stat().st_size == 0 or sb_md.stat().st_size == 0:
        raise ApprovalGateError("Tệp storyboard bị rỗng, không thể duyệt kịch bản.")
    try:
        doc = json.loads(sb_json.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ApprovalGateError(f"storyboard.json không hợp lệ: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("scenes"), list) or len(doc["scenes"]) == 0:
        raise ApprovalGateError("storyboard.json phải chứa danh sách scenes không rỗng để duyệt kịch bản.")
    return doc, file_sha256(sb_json)


def _clear_frame_approval(state: dict[str, Any]) -> None:
    state["framesReviewed"] = False
    state["framesApproved"] = False
    state["reviewedScriptHash"] = None
    state["reviewedScriptFingerprint"] = None
    state["reviewedSourceFingerprint"] = None
    state["reviewedAspects"] = None
    state["frameManifest"] = None
    state["approvedFrameManifest"] = None
    state["approvedSourceFingerprint"] = None
    state["approvedAspects"] = None


def _verify_frame_manifest(out_dir: Path, manifest: Any) -> tuple[bool, str]:
    if not isinstance(manifest, dict) or not manifest:
        return False, "Thiếu danh sách ảnh khung xem trước đã duyệt."
    out_res = out_dir.resolve()
    for rel, expected_hash in manifest.items():
        if not isinstance(rel, str) or not rel or rel.startswith("/") or "\\" in rel or ".." in rel.split("/"):
            return False, f"Đường dẫn ảnh xem trước trong manifest không hợp lệ: {rel!r}"
        fp = out_dir / rel
        if fp.is_symlink() or not fp.is_file() or fp.stat().st_size == 0:
            return False, f"Thiếu ảnh xem trước đã kiểm tra: {rel}"
        if not fp.resolve().is_relative_to(out_res):
            return False, f"Ảnh xem trước nằm ngoài thư mục đầu ra: {rel}"
        if file_sha256(fp) != expected_hash:
            return False, f"Ảnh xem trước đã bị thay đổi sau khi duyệt/review: {rel}"
    return True, ""


def record_review_context(
    out_dir: Path,
    *,
    script_fingerprint: str,
    source_fingerprint: str,
    aspects: list[str],
    scene_count: int,
    require_review: bool,
) -> dict[str, Any]:
    """Update approval context and invalidate stale approvals if script or sources changed."""
    state = load_approval(out_dir)
    if require_review:
        state["reviewRequired"] = True
    sb_json = out_dir / "storyboard.json"
    sb_hash = file_sha256(sb_json) if sb_json.is_file() and not sb_json.is_symlink() else None

    if state.get("scriptApproved"):
        script_changed = False
        if state.get("approvedStoryboardHash") and sb_hash != state.get("approvedStoryboardHash"):
            script_changed = True
        if state.get("approvedScriptFingerprint") and state.get("approvedScriptFingerprint") != script_fingerprint:
            script_changed = True
        if script_changed:
            state["scriptApproved"] = False
            state["approvedStoryboardHash"] = None
            state["approvedScriptFingerprint"] = None
            _clear_frame_approval(state)
            state["stage"] = "awaiting_script_approval"

    if state.get("framesApproved") or state.get("framesReviewed"):
        source_changed = False
        if state.get("reviewedSourceFingerprint") and state.get("reviewedSourceFingerprint") != source_fingerprint:
            source_changed = True
        if state.get("reviewedAspects") and list(state["reviewedAspects"]) != list(aspects):
            source_changed = True
        if state.get("expectedSceneCount") is not None and int(state["expectedSceneCount"]) != int(scene_count):
            source_changed = True
        if source_changed:
            _clear_frame_approval(state)
            if state.get("scriptApproved"):
                state["stage"] = "script_approved"
            elif state.get("reviewRequired"):
                state["stage"] = "awaiting_script_approval"

    state["scriptFingerprint"] = script_fingerprint
    state["sourceFingerprint"] = source_fingerprint
    state["storyboardHash"] = sb_hash
    state["expectedAspects"] = list(aspects)
    state["expectedSceneCount"] = int(scene_count)
    save_approval(out_dir, state)
    return state


def record_reviewed_frames(
    out_dir: Path,
    *,
    aspect_outputs: list[tuple[str, Path]],
    scene_count: int,
    source_fingerprint: str,
    script_fingerprint: str,
) -> dict[str, Any]:
    """Verify every expected scene-N.jpg exists and record their hashes after review."""
    state = load_approval(out_dir)
    if not state.get("scriptApproved"):
        raise ApprovalGateError("Chưa duyệt kịch bản trước khi ghi nhận khung xem trước.")
    _, sb_hash = _read_and_validate_real_storyboard(out_dir)
    if state.get("approvedStoryboardHash") and state["approvedStoryboardHash"] != sb_hash:
        raise ApprovalGateError("Storyboard đã thay đổi so với bản đã duyệt kịch bản.")

    out_res = out_dir.resolve()
    manifest: dict[str, str] = {}
    for asp, asp_out in aspect_outputs:
        for i in range(1, scene_count + 1):
            img = asp_out / f"scene-{i}.jpg"
            if img.is_symlink() or not img.is_file() or img.stat().st_size == 0:
                raise ApprovalGateError(
                    f"Thiếu ảnh xem trước sau khi review ({asp}): {img.name}"
                )
            rel = img.resolve().relative_to(out_res).as_posix()
            manifest[rel] = file_sha256(img)

    state["framesReviewed"] = True
    state["framesApproved"] = False
    state["approvedFrameManifest"] = None
    state["approvedSourceFingerprint"] = None
    state["approvedAspects"] = None
    state["reviewedScriptHash"] = sb_hash
    state["reviewedScriptFingerprint"] = script_fingerprint
    state["reviewedSourceFingerprint"] = source_fingerprint
    state["reviewedAspects"] = [asp for asp, _ in aspect_outputs]
    state["expectedSceneCount"] = int(scene_count)
    state["frameManifest"] = manifest
    state["awaitingFramesApproval"] = True
    state["stage"] = "awaiting_frames_approval"
    save_approval(out_dir, state)
    return state


def validate_approval_for_run(
    out_dir: Path,
    *,
    action: str,
    script_fingerprint: str,
    source_fingerprint: str,
    target_aspects: list[str],
    scene_count: int,
) -> tuple[bool, str, dict[str, Any]]:
    """Check whether existing approvals are strictly valid for the current inputs."""
    state = load_approval(out_dir)
    sb_json = out_dir / "storyboard.json"
    sb_hash = file_sha256(sb_json) if sb_json.is_file() and not sb_json.is_symlink() else None

    if not state.get("scriptApproved"):
        return False, "Chưa duyệt bước 1 (kịch bản & khóa nhân vật).", state
    if not sb_hash or not state.get("approvedStoryboardHash") or sb_hash != state.get("approvedStoryboardHash"):
        return False, "Storyboard đã thay đổi hoặc bị thiếu sau khi duyệt kịch bản.", state
    if state.get("approvedScriptFingerprint") and state.get("approvedScriptFingerprint") != script_fingerprint:
        return False, "Nội dung project.json/lời/phụ đề đã thay đổi sau khi duyệt kịch bản.", state

    if action == "review":
        return True, "", state

    # Render requires valid step-2 frame approval bound to the exact source & output frames
    if not state.get("framesApproved"):
        return False, "Chưa duyệt bước 2 (khung xem trước scene-N.jpg).", state
    if not state.get("framesReviewed"):
        return False, "Chưa chạy review dựng khung xem trước sau khi duyệt kịch bản.", state
    if state.get("reviewedScriptHash") != state.get("approvedStoryboardHash"):
        return False, "Khung xem trước không khớp với bản storyboard đã duyệt.", state
    if state.get("approvedSourceFingerprint") != source_fingerprint:
        return False, "Dữ liệu nguồn (HTML, âm thanh, mốc từ, kịch bản hoặc tỷ lệ khung) đã thay đổi sau khi duyệt khung.", state
    if list(state.get("approvedAspects") or []) != list(target_aspects):
        return False, "Tỷ lệ khung hình yêu cầu khác với tỷ lệ đã review và duyệt.", state

    manifest = state.get("approvedFrameManifest")
    expected_count = scene_count * len(target_aspects)
    if not isinstance(manifest, dict) or len(manifest) != expected_count:
        return False, "Số lượng ảnh xem trước đã duyệt không khớp số cảnh/tỷ lệ hiện tại.", state
    ok, reason = _verify_frame_manifest(out_dir, manifest)
    if not ok:
        return False, reason, state
    return True, "", state


def approve_stage(out_dir: Path, stage: str, note: str = "") -> dict[str, Any]:
    if stage not in VALID_STAGES:
        raise ApprovalGateError(f"Bước duyệt không hợp lệ: {stage!r} (chỉ nhận 'script' hoặc 'frames').")
    state = load_approval(out_dir)
    ts = _now_iso()
    if stage == "script":
        _, sb_hash = _read_and_validate_real_storyboard(out_dir)
        state["reviewRequired"] = True
        state["scriptApproved"] = True
        state["scriptApprovedAt"] = ts
        state["approvedStoryboardHash"] = sb_hash
        state["approvedScriptFingerprint"] = state.get("scriptFingerprint")
        state["storyboardHash"] = sb_hash
        _clear_frame_approval(state)
        state["awaitingFramesApproval"] = False
        state["stage"] = "script_approved"
    else:
        if not state.get("scriptApproved"):
            raise ApprovalGateError(
                "Chưa thể duyệt khung hình trước khi duyệt kịch bản (chạy --stage script trước)."
            )
        _, sb_hash = _read_and_validate_real_storyboard(out_dir)
        if not state.get("approvedStoryboardHash") or sb_hash != state.get("approvedStoryboardHash"):
            raise ApprovalGateError(
                "Storyboard đã thay đổi sau khi duyệt kịch bản. Hãy duyệt lại --stage script."
            )
        if not state.get("framesReviewed") or state.get("reviewedScriptHash") != sb_hash:
            raise ApprovalGateError(
                "Chưa có kết quả review khung xem trước hợp lệ sau khi duyệt kịch bản. "
                "Chạy 'run.py review ... --review' sau bước duyệt script rồi mới duyệt --stage frames."
            )
        reviewed_aspects = list(state.get("reviewedAspects") or [])
        expected_scenes = int(state.get("expectedSceneCount") or 0)
        manifest = state.get("frameManifest")
        if expected_scenes <= 0 or not reviewed_aspects or not isinstance(manifest, dict):
            raise ApprovalGateError("Thiếu thông tin ảnh xem trước từ bước review.")
        if len(manifest) != expected_scenes * len(reviewed_aspects):
            raise ApprovalGateError("Danh sách ảnh xem trước không đủ số cảnh/tỷ lệ yêu cầu.")
        ok, reason = _verify_frame_manifest(out_dir, manifest)
        if not ok:
            raise ApprovalGateError(reason)
        state["framesApproved"] = True
        state["framesApprovedAt"] = ts
        state["approvedSourceFingerprint"] = state.get("reviewedSourceFingerprint")
        state["approvedFrameManifest"] = dict(manifest)
        state["approvedAspects"] = reviewed_aspects
        state["awaitingFramesApproval"] = False
        state["stage"] = "frames_approved"
    history = list(state.get("history") or [])
    history.append({"stage": stage, "at": ts, "note": note.strip()})
    state["history"] = history
    save_approval(out_dir, state)
    return state
