"""TemplateVid CLI for agents. The agent authors the visual scene and timeline."""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import re
import shutil
import subprocess as sp
import sys
import unicodedata
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SKILL_DEFAULTS: dict[str, Any] = {
    "aspect": "9:16",
    "fps": 30,
    "duration": 30,
    "palette": {
        "background": "#0f172a",
        "surface": "#1e293b",
        "text": "#171e32",
        "accent": "#2563eb",
    },
    "typography": {
        "fontFamily": '"Segoe UI", Arial, sans-serif',
        "titleWeight": 700,
        "captionWeight": 600,
        "maxLines": 2,
    },
    "pacing": {
        "beats": [0.0, 15.0],
        "sceneCount": 2,
        "transition": "smooth",
    },
    "audio": {
        "defaultMusic": False,
        "voiceSync": True,
        "sfx": ["whoosh", "pop"],
    },
}


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def fail(msg: str) -> None:
    raise SystemExit(msg)


def parse(path: Path) -> Any:
    return json.loads(path.read_text("utf-8-sig"))


def norm(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", s.lower().replace("đ", "d")) if not unicodedata.combining(c)
    )


def deps() -> list[str]:
    return [name for name in ("node", "npm", "ffmpeg", "ffprobe") if not shutil.which(name)]


def call(cmd: list[Any], **kw: Any) -> sp.CompletedProcess[Any]:
    return sp.run(cmd, check=True, **kw)


def _configure_local_temp(root: Path) -> Path:
    cache = root / "cache"
    cache.mkdir(exist_ok=True, parents=True)
    os.environ.update(
        TEMP=str(cache),
        TMP=str(cache),
        TMPDIR=str(cache),
        npm_config_cache=str(cache / "npm"),
        PLAYWRIGHT_BROWSERS_PATH=str(cache / "browsers"),
    )
    return cache


def _even_dim(val: float) -> int:
    c = max(180, min(3840, int(round(val))))
    return c if c % 2 == 0 else max(180, c - 1)


def resolve_aspect_size(aspect: str, raw_job: dict[str, Any], aspect_override: dict[str, Any]) -> tuple[int, int]:
    """Compute even pixel dimensions matching aspect ratio (supports dual-aspect reflow without stretching)."""
    w_std, h_std = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    if "width" in aspect_override and "height" in aspect_override:
        return int(aspect_override["width"]), int(aspect_override["height"])
    raw_w = raw_job.get("width")
    raw_h = raw_job.get("height")
    raw_aspect = raw_job.get("aspect")
    if isinstance(raw_w, int) and isinstance(raw_h, int) and raw_w > 0 and raw_h > 0:
        if raw_aspect == aspect or (raw_aspect not in ("9:16", "16:9") and ((aspect == "9:16") == (raw_h > raw_w))):
            return raw_w, raw_h
        short_side = min(raw_w, raw_h)
        scale = short_side / 1080.0
        return _even_dim(w_std * scale), _even_dim(h_std * scale)
    return w_std, h_std


def _resolve_target_aspects(cli_aspect: str | None, raw_job: dict[str, Any], default_aspect: str) -> list[str]:
    if cli_aspect == "both":
        return ["9:16", "16:9"]
    if cli_aspect in ("9:16", "16:9"):
        return [cli_aspect]
    if raw_job.get("aspect") == "both":
        return ["9:16", "16:9"]
    raw_aspects = raw_job.get("aspects")
    if isinstance(raw_aspects, list) and raw_aspects:
        out: list[str] = []
        for item in raw_aspects:
            if item not in ("9:16", "16:9"):
                fail(f"Tỷ lệ trong aspects không hợp lệ: {item!r} (chỉ chọn 9:16 hoặc 16:9).")
            if item not in out:
                out.append(item)
        return out
    return [default_aspect if default_aspect in ("9:16", "16:9") else "9:16"]


def load_style(template_id: Any, base: Path = BASE) -> dict[str, Any]:
    """Safely load styles/<template_id>.json after slug, catalog, and symlink checks."""
    if not isinstance(template_id, str) or not SLUG_RE.fullmatch(template_id):
        fail("Mã mẫu không hợp lệ.")
    templates_path = base / "templates.json"
    if templates_path.is_symlink() or not templates_path.is_file():
        fail("Thiếu templates.json hợp lệ.")
    rows = parse(templates_path)
    if not any(isinstance(r, dict) and r.get("id") == template_id for r in rows):
        fail("Mã mẫu không có trong templates.json.")

    styles_root_raw = base / "styles"
    if styles_root_raw.is_symlink() or not styles_root_raw.is_dir():
        fail("Thiếu thư mục styles hợp lệ.")
    styles_root = styles_root_raw.resolve(strict=True)
    style_raw = styles_root_raw / f"{template_id}.json"
    if style_raw.is_symlink() or not style_raw.is_file():
        fail(f"Thiếu cấu hình phong cách cho mẫu {template_id}.")
    style_path = style_raw.resolve(strict=True)
    if style_path.parent != styles_root or style_path.suffix.lower() != ".json":
        fail("Đường dẫn cấu hình phong cách không hợp lệ.")
    doc = parse(style_path)
    if not isinstance(doc, dict) or doc.get("id") != template_id:
        fail(f"Cấu hình phong cách không khớp mã mẫu {template_id}.")
    return doc


def merge_job_with_style(raw_job: dict[str, Any], style: dict[str, Any]) -> dict[str, Any]:
    """Merge project config using precedence: user > style JSON > SKILL.md defaults.

    Never uses referenceDuration to override default seconds/duration.
    """
    job = copy.deepcopy(raw_job)
    default_aspect = style.get("aspect") if style.get("aspect") in ("9:16", "16:9") else SKILL_DEFAULTS["aspect"]
    default_fps = style.get("fps") if style.get("fps") in (24, 25, 30, 50, 60) else SKILL_DEFAULTS["fps"]
    default_duration = style.get("duration") if isinstance(style.get("duration"), (int, float)) and not isinstance(style.get("duration"), bool) and style.get("duration") > 0 else SKILL_DEFAULTS["duration"]

    user_locked_seconds = "seconds" in raw_job and raw_job["seconds"] is not None
    user_supplied_scenes = bool(raw_job.get("scenes"))
    user_supplied_beats = isinstance(raw_job.get("pacing"), dict) and "beats" in raw_job["pacing"]
    raw_aspect = raw_job.get("aspect")
    job["aspect"] = raw_aspect if raw_aspect in ("9:16", "16:9") else default_aspect
    job["fps"] = raw_job["fps"] if raw_job.get("fps") is not None else default_fps
    job["seconds"] = raw_job["seconds"] if user_locked_seconds else default_duration

    base_palette = copy.deepcopy(SKILL_DEFAULTS["palette"])
    base_palette.update(copy.deepcopy(style.get("palette") or {}))
    if isinstance(raw_job.get("palette"), dict):
        base_palette.update(copy.deepcopy(raw_job["palette"]))
    job["palette"] = base_palette

    base_typo = copy.deepcopy(SKILL_DEFAULTS["typography"])
    base_typo.update(copy.deepcopy(style.get("typography") or {}))
    if isinstance(raw_job.get("typography"), dict):
        base_typo.update(copy.deepcopy(raw_job["typography"]))
    job["typography"] = base_typo

    base_pacing = copy.deepcopy(SKILL_DEFAULTS["pacing"])
    base_pacing.update(copy.deepcopy(style.get("pacing") or {}))
    if isinstance(raw_job.get("pacing"), dict):
        base_pacing.update(copy.deepcopy(raw_job["pacing"]))

    seconds_val = job["seconds"]
    if (
        user_locked_seconds
        and not user_supplied_scenes
        and not user_supplied_beats
        and isinstance(seconds_val, (int, float))
        and not isinstance(seconds_val, bool)
        and math.isfinite(seconds_val)
        and seconds_val > 0
        and default_duration > 0
        and abs(float(seconds_val) - float(default_duration)) > 1e-6
    ):
        scale = float(seconds_val) / float(default_duration)
        raw_beats = base_pacing.get("beats") or [0.0]
        scaled = [0.0]
        for b in raw_beats:
            if isinstance(b, bool) or not isinstance(b, (int, float)):
                continue
            if float(b) <= 0:
                continue
            sb = round(float(b) * scale, 2)
            if sb > scaled[-1] and sb < float(seconds_val):
                scaled.append(sb)
        base_pacing["beats"] = scaled
        base_pacing["sceneCount"] = len(scaled)
    job["pacing"] = base_pacing

    base_audio = copy.deepcopy(SKILL_DEFAULTS["audio"])
    base_audio.update(copy.deepcopy(style.get("audio") or {}))
    if isinstance(raw_job.get("audioConfig"), dict):
        base_audio.update(copy.deepcopy(raw_job["audioConfig"]))
    job["audioConfig"] = base_audio

    if "syncVoice" not in raw_job:
        job["syncVoice"] = bool(base_audio.get("voiceSync", True))

    if not job.get("scenes"):
        beats = base_pacing.get("beats") or [0.0]
        job["scenes"] = [{"start": float(b)} for b in beats if isinstance(b, (int, float)) and 0 <= float(b) < float(job["seconds"])]
        if not job["scenes"] or job["scenes"][0]["start"] != 0:
            job["scenes"].insert(0, {"start": 0.0})

    job["style"] = copy.deepcopy(style)
    job["_user_locked_seconds"] = user_locked_seconds
    return job


def _fallback_storyboard_from_job(job: dict[str, Any]) -> dict[str, Any]:
    scenes = []
    for idx, sc in enumerate(job.get("scenes") or []):
        if isinstance(sc, dict):
            scenes.append(
                {
                    "scene": idx + 1,
                    "start": sc.get("start", 0.0),
                    "title": str(sc.get("title") or f"Cảnh {idx + 1}"),
                    "caption": str(sc.get("caption") or ""),
                    "characterIds": [],
                    "characterOverrides": {},
                    "action": str(sc.get("action") or sc.get("caption") or sc.get("title") or "Minh họa cảnh"),
                    "camera": str(sc.get("camera") or "auto"),
                    "lighting": "",
                    "visualDelta": str(sc.get("visualDelta") or ""),
                    "hook": idx == 0,
                }
            )
    return {
        "title": str(job.get("title") or job.get("template") or "Storyboard"),
        "hook": scenes[0]["caption"] if scenes else "",
        "aspect": job.get("aspect"),
        "seconds": job.get("seconds"),
        "template": job.get("template"),
        "characters": [],
        "characterMap": {},
        "scenes": scenes,
        "requireApproval": True,
        "warnings": [],
    }


def _ensure_scripts_path() -> None:
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))


def _hash_if_file(raw_path: Any, project_dir: Path, file_sha256: Any) -> str | None:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return None
    p = Path(raw_path.strip())
    p = p.resolve() if p.is_absolute() else (project_dir / p).resolve()
    if p.is_file() and not p.is_symlink():
        return file_sha256(p)
    return f"missing:{raw_path}"


def _collect_media_refs(raw_job: dict[str, Any]) -> list[Any]:
    refs: list[Any] = []
    if raw_job.get("audio"):
        refs.append(raw_job["audio"])
    for seg in raw_job.get("voiceSegments") or []:
        refs.append(seg)
    for sc in raw_job.get("scenes") or []:
        if not isinstance(sc, dict):
            continue
        v = sc.get("voice")
        if isinstance(v, list):
            refs.extend(v)
        elif v:
            refs.append(v)
    return refs


def _compute_fingerprints(
    raw_job: dict[str, Any],
    job: dict[str, Any],
    project_dir: Path,
    target_aspects: list[str],
    sb_doc: dict[str, Any] | None,
    tv_sb: Any,
) -> tuple[str, str]:
    """Compute deterministic (script_fingerprint, source_fingerprint) for approval validation."""
    words_hashes: list[Any] = []
    for key in ("words", "wordTimestamps"):
        if raw_job.get(key) is not None:
            val = raw_job[key]
            words_hashes.append((key, _hash_if_file(val, project_dir, tv_sb.file_sha256) if isinstance(val, str) else val))
    for idx, sc in enumerate(raw_job.get("scenes") or []):
        if isinstance(sc, dict):
            for key in ("words", "wordTimestamps"):
                if sc.get(key) is not None:
                    val = sc[key]
                    words_hashes.append(
                        (f"scene-{idx}-{key}", _hash_if_file(val, project_dir, tv_sb.file_sha256) if isinstance(val, str) else val)
                    )

    sb_serializable = {k: v for k, v in sb_doc.items() if k != "characterMap"} if sb_doc is not None else None
    script_payload = {
        "template": raw_job.get("template"),
        "title": raw_job.get("title"),
        "seconds": job.get("seconds"),
        "fps": job.get("fps"),
        "scenes": job.get("scenes"),
        "storyboard": sb_serializable,
        "words": words_hashes,
        "subtitles": raw_job.get("subtitles"),
        "palette": job.get("palette"),
    }
    script_fp = tv_sb.json_sha256(script_payload)

    media_hashes: list[dict[str, Any]] = []
    for ref in _collect_media_refs(raw_job):
        path_val = ref.get("path") if isinstance(ref, dict) else ref
        meta_part = {k: v for k, v in ref.items() if k != "path"} if isinstance(ref, dict) else {}
        media_hashes.append(
            {
                "path": str(path_val),
                "sha256": _hash_if_file(path_val, project_dir, tv_sb.file_sha256),
                "meta": meta_part,
            }
        )
    html_hash = _hash_if_file(job.get("html"), project_dir, tv_sb.file_sha256)
    sb_file_hash = _hash_if_file(raw_job.get("storyboard"), project_dir, tv_sb.file_sha256) if isinstance(raw_job.get("storyboard"), str) else None
    source_payload = {
        "scriptFingerprint": script_fp,
        "htmlHash": html_hash,
        "storyboardFileHash": sb_file_hash,
        "mediaHashes": media_hashes,
        "targetAspects": list(target_aspects),
        "aspectOverrides": raw_job.get("aspectOverrides"),
        "width": raw_job.get("width"),
        "height": raw_job.get("height"),
        "autoSfx": raw_job.get("autoSfx"),
        "sfx": raw_job.get("sfx"),
        "bgm": raw_job.get("bgm"),
        "loudnorm": raw_job.get("loudnorm"),
        "thumbnail": raw_job.get("thumbnail"),
    }
    source_fp = tv_sb.json_sha256(source_payload)
    return script_fp, source_fp


def main(argv: list[str] | None = None) -> None:
    _configure_stdio()
    a = argparse.ArgumentParser()
    a.add_argument(
        "action",
        choices=["find", "check", "setup", "storyboard", "approve", "review", "render", "thumbnail", "thumb-pack"],
    )
    a.add_argument("value", nargs="?", default="")
    a.add_argument("--out", type=Path)
    a.add_argument("--setup", action="store_true", help="Install pinned dependencies locally if missing")
    a.add_argument("--aspect", choices=["9:16", "16:9", "both"], default=None)
    a.add_argument("--review", action="store_true", help="Enforce two-step approval gate (script -> frames -> render)")
    a.add_argument("--stage", choices=["script", "frames"], default=None)
    a.add_argument("--note", default="")
    a.add_argument("--overwrite", action="store_true")
    a.add_argument("--at", type=str, default=None)
    a.add_argument("--scene", type=int, default=None)
    a.add_argument("--topic", default="")
    a.add_argument("--template", default="")
    a.add_argument("--video", type=Path, default=None)
    a.add_argument("--image", type=Path, default=None)
    a.add_argument("--badge", default="")
    a.add_argument("--subline", default="")
    a.add_argument("--hooks", default="")
    a.add_argument("--jpg", action="store_true")
    a.add_argument("--limit", type=int, default=3, help="Max template suggestions for find (1..50, default 3)")
    a.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output for find")
    a.add_argument("--exact", action="store_true", help="Strictly verify exact template ID without guessing")
    args = a.parse_args(argv)

    if args.action == "find":
        _ensure_scripts_path()
        import template_search as tv_search

        limit = args.limit
        if limit < 1 or limit > 50:
            fail("Giá trị --limit phải nằm trong khoảng 1..50.")
        idx = tv_search.TemplateSearchIndex(BASE)
        if args.exact:
            res = idx.lookup_exact_id(
                args.value,
                suggest_limit=min(limit, 3),
                topic=args.topic,
                review=args.review,
                aspect=args.aspect if args.aspect in ("9:16", "16:9") else None,
            )
            if args.as_json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
                if not res["found"]:
                    sys.exit(1)
                return
            if not res["found"]:
                print(res["error"], file=sys.stderr)
                if res["suggestions"]:
                    print("Gợi ý gần nhất (không tự chọn thay thế):", file=sys.stderr)
                    for i, row in enumerate(res["suggestions"], start=1):
                        print(f"  {i}. {row['id']} | {row['name']} | {row['group']}", file=sys.stderr)
                        print(f"     Lý do: {row['reason']}", file=sys.stderr)
                        print(f"     Lệnh: {row['command']}", file=sys.stderr)
                sys.exit(1)
            row = res["template"]
            print(row["id"], row["name"], row["group"], sep=" | ")
            print(f"  Lý do: {row['reason']}")
            print(f"  Lệnh: {row['command']}")
            return

        res = idx.search(
            args.value,
            limit=limit,
            topic=args.topic,
            review=args.review,
            aspect=args.aspect if args.aspect in ("9:16", "16:9") else None,
        )
        if args.as_json:
            payload = dict(res)
            if res.get("needsClarification"):
                payload["message"] = res.get("clarification")
            elif not res["results"]:
                payload["message"] = (
                    "Không tìm thấy mẫu phù hợp trong 239 hồ sơ TemplateVid. "
                    "Không tự bịa mẫu; hãy thử mô tả rõ phong cách hoặc từ khóa ngắn hơn."
                )
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return
        if res.get("needsClarification"):
            print(f"0 mẫu phù hợp. {res['clarification']}")
            return
        if not res["results"]:
            fail(
                "Không tìm thấy mẫu phù hợp trong 239 hồ sơ TemplateVid. "
                "Thử mô tả rõ phong cách hoặc từ khóa ngắn hơn."
            )
        for i, row in enumerate(res["results"], start=1):
            print(row["id"], row["name"], row["group"], sep=" | ")
            print(f"  [{i}] Lý do: {row['reason']}")
            print(f"      Lệnh: {row['command']}")
        return

    root = Path.cwd() / ".templatevid"
    _ensure_scripts_path()

    if args.action == "approve":
        if not args.value:
            fail("Cần đường dẫn thư mục đầu ra để duyệt.")
        if args.stage not in ("script", "frames"):
            fail("Cần chỉ định --stage script hoặc --stage frames.")
        import storyboard as tv_sb

        target_dir = Path(args.value).resolve()
        try:
            state = tv_sb.approve_stage(target_dir, args.stage, note=args.note)
        except tv_sb.ApprovalGateError as exc:
            fail(str(exc))
        print(f"APPROVAL={state['stage']} ({target_dir / 'approval.json'})")
        return

    if args.action == "storyboard":
        _configure_local_temp(root)
        path = Path(args.value).resolve()
        if not path.is_file():
            fail("Thiếu tệp dự án JSON.")
        raw_job = parse(path)
        if not isinstance(raw_job, dict):
            fail("Tệp dự án JSON phải là đối tượng.")
        style = load_style(raw_job.get("template"), BASE)
        job = merge_job_with_style(raw_job, style)
        out = (args.out or Path("outputs") / path.stem).resolve()
        import storyboard as tv_sb

        try:
            sb_doc = tv_sb.validate_storyboard(job, project_dir=path.parent)
        except tv_sb.StoryboardError as exc:
            fail(f"Lỗi storyboard: {exc}")
        if sb_doc is None:
            sb_doc = _fallback_storyboard_from_job(job)
        app_state = tv_sb.load_approval(out)
        exported = tv_sb.export_storyboard(sb_doc, out, app_state)
        target_aspects = _resolve_target_aspects(args.aspect, raw_job, job["aspect"])
        script_fp, source_fp = _compute_fingerprints(raw_job, job, path.parent, target_aspects, sb_doc, tv_sb)
        if tv_sb.approval_path(out).is_file() or sb_doc.get("requireApproval"):
            tv_sb.record_review_context(
                out,
                script_fingerprint=script_fp,
                source_fingerprint=source_fp,
                aspects=target_aspects,
                scene_count=len(job.get("scenes") or []),
                require_review=bool(sb_doc.get("requireApproval")),
            )
        print(f"STORYBOARD=OK {exported['md']} {exported['json']}")
        for warn in sb_doc.get("warnings") or []:
            print("WARN:", warn)
        return

    if args.action == "thumbnail":
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            fail("Cần ffmpeg và ffprobe để xuất thumbnail.")
        _configure_local_temp(root)
        video_path = Path(args.value).resolve()
        if not video_path.is_file():
            fail(f"Thiếu tệp video: {video_path}")
        if args.out is None:
            dest = video_path.parent / "thumbnail.jpg"
        elif args.out.suffix.lower() in (".jpg", ".jpeg", ".png"):
            dest = args.out.resolve()
        else:
            dest = (args.out / "thumbnail.jpg").resolve()
        at_val: float | None = None
        if args.at is not None:
            try:
                at_val = float(args.at)
            except ValueError:
                fail(f"Mốc thời gian --at không hợp lệ: {args.at!r}")
        import thumbnail as tv_thumb

        try:
            rep = tv_thumb.extract_thumbnail(
                video_path,
                dest,
                at=at_val,
                scene=args.scene,
                overwrite=bool(args.overwrite),
            )
        except tv_thumb.ThumbnailError as exc:
            fail(f"Lỗi thumbnail: {exc}")
        print(f"THUMB=OK {rep['path']} t={rep['timestamp']}s score={rep['score']} ({rep['width']}x{rep['height']})")
        return

    if args.action == "thumb-pack":
        if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
            fail("Cần ffmpeg và ffprobe để tạo bộ thumbnail.")
        _configure_local_temp(root)
        if not args.topic.strip():
            fail("Cần --topic để tạo bộ thumbnail.")
        if args.out is None:
            fail("Cần --out <thư mục mới> để xuất bộ thumbnail.")
        if args.aspect == "both":
            fail("thumb-pack hỗ trợ --aspect 16:9 hoặc 9:16.")
        style_doc: dict[str, Any] = {}
        if args.template.strip():
            style_doc = load_style(args.template.strip(), BASE)
        asp = args.aspect or (style_doc.get("aspect") if style_doc.get("aspect") in ("16:9", "9:16") else "16:9")
        pal = style_doc.get("palette") if isinstance(style_doc.get("palette"), dict) else None
        hook_list: list[str] | None = None
        if args.hooks.strip():
            hp = Path(args.hooks.strip())
            if hp.is_file():
                loaded = parse(hp)
                if not isinstance(loaded, list):
                    fail("Tệp --hooks phải là mảng JSON chuỗi.")
                hook_list = [str(x) for x in loaded]
            else:
                hook_list = [x.strip() for x in args.hooks.split("|") if x.strip()]
        at_list: list[float] | None = None
        if args.at is not None:
            try:
                at_list = [float(x.strip()) for x in args.at.split(",") if x.strip()]
            except ValueError:
                fail(f"Tham số --at không hợp lệ: {args.at!r} (ví dụ 2,5,8).")
        if args.jpg:
            if deps():
                fail("Cần bổ sung " + ", ".join(deps()) + " để xuất --jpg.")
            for f in ("package.json", "package-lock.json"):
                shutil.copyfile(HERE / f, root / f)
            expected = parse(root / "package.json")["dependencies"]
            ready = all(
                (root / "node_modules" / n / "package.json").is_file()
                and parse(root / "node_modules" / n / "package.json")["version"] == v
                for n, v in expected.items()
            )
            if not ready:
                if not args.setup:
                    fail("Chưa có thư viện dựng cho --jpg. Chạy `run.py setup` hoặc thêm --setup.")
                call([shutil.which("npm"), "ci", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=root)
        import thumbnail as tv_thumb

        try:
            manifest = tv_thumb.build_thumbnail_pack(
                args.out.resolve(),
                topic=args.topic,
                hooks=hook_list,
                badge=args.badge,
                subline=args.subline,
                aspect=asp,
                palette=pal,
                video_path=args.video.resolve() if args.video else None,
                image_path=args.image.resolve() if args.image else None,
                at=at_list,
                export_jpg=bool(args.jpg),
                render_root=root,
            )
        except tv_thumb.ThumbnailError as exc:
            fail(f"Lỗi thumb-pack: {exc}")
        files = [v["svg"] for v in manifest["variants"]]
        if args.jpg:
            files += [v["jpg"] for v in manifest["variants"] if v.get("jpg")]
        print(f"THUMB_PACK=OK {args.out.resolve()} ({manifest['width']}x{manifest['height']}) {' '.join(files)}")
        return

    missing_deps = deps()
    if missing_deps:
        fail(
            "Cần bổ sung "
            + ", ".join(missing_deps)
            + ". Cài Python 3.10+, Node.js 18+ (kèm npm), FFmpeg và FFprobe rồi kiểm tra PATH."
        )
    expected = parse(HERE / "package.json")["dependencies"]
    ready = all(
        (root / "node_modules" / n / "package.json").is_file()
        and parse(root / "node_modules" / n / "package.json")["version"] == v
        for n, v in expected.items()
    )
    setup = args.action == "setup" or args.setup
    if not ready and not setup:
        fail(
            "Chưa có thư viện dựng cục bộ trong .templatevid/. "
            f'Lần đầu chạy: python -B -X utf8 "{HERE / "run.py"}" setup '
            "(cần mạng cho npm ci, chỉ chạy 1 lần) hoặc thêm --setup."
        )
    _configure_local_temp(root)
    for f in ("package.json", "package-lock.json"):
        shutil.copyfile(HERE / f, root / f)
    if not ready:
        try:
            call([shutil.which("npm"), "ci", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=root)
        except sp.CalledProcessError as exc:
            fail(
                f"Cài thư viện dựng (npm ci) thất bại (mã thoát {exc.returncode}). "
                "Kiểm tra kết nối mạng, proxy hoặc bộ nhớ đệm npm rồi chạy lại setup."
            )
    cmd = [shutil.which("node"), str(HERE / "render.cjs"), str(root)]
    if args.action in ("check", "setup"):
        try:
            call(cmd + ["setup" if setup else "check"])
        except sp.CalledProcessError as exc:
            fail(
                f"Kiểm tra trình duyệt/môi trường dựng thất bại (mã thoát {exc.returncode}). "
                "Xem thông báo ở trên hoặc chạy lại `run.py setup` khi có mạng."
            )
        return

    path = Path(args.value).resolve()
    if not path.is_file():
        fail("Thiếu tệp dự án JSON.")
    raw_job = parse(path)
    if not isinstance(raw_job, dict):
        fail("Tệp dự án JSON phải là đối tượng.")
    style = load_style(raw_job.get("template"), BASE)
    job = merge_job_with_style(raw_job, style)

    out = (args.out or Path("outputs") / path.stem).resolve()
    out.mkdir(parents=True, exist_ok=True)

    import audio as tv_audio
    import qa as tv_qa
    import storyboard as tv_sb
    import subtitles as tv_sub
    import thumbnail as tv_thumb

    # P1.7: Validate & export storyboard when provided
    try:
        sb_doc = tv_sb.validate_storyboard(job, project_dir=path.parent)
    except tv_sb.StoryboardError as exc:
        fail(f"Lỗi storyboard: {exc}")

    target_aspects = _resolve_target_aspects(args.aspect, raw_job, job["aspect"])
    aspect_outputs = (
        [(target_aspects[0], out)]
        if len(target_aspects) == 1
        else [(asp, out / asp.replace(":", "x")) for asp in target_aspects]
    )

    approval_state = tv_sb.load_approval(out)
    require_review = (
        bool(args.review)
        or bool(sb_doc and sb_doc.get("requireApproval"))
        or bool(approval_state.get("reviewRequired"))
    )
    script_fp, source_fp = _compute_fingerprints(raw_job, job, path.parent, target_aspects, sb_doc, tv_sb)

    if sb_doc is not None:
        tv_sb.export_storyboard(sb_doc, out, approval_state)
        job["characters"] = copy.deepcopy(sb_doc["characters"])
        job["storyboard"] = {k: v for k, v in sb_doc.items() if k != "characterMap"}

    if require_review:
        approval_state = tv_sb.record_review_context(
            out,
            script_fingerprint=script_fp,
            source_fingerprint=source_fp,
            aspects=target_aspects,
            scene_count=len(job.get("scenes") or []),
            require_review=True,
        )
        ok_appr, appr_reason, approval_state = tv_sb.validate_approval_for_run(
            out,
            action=args.action,
            script_fingerprint=script_fp,
            source_fingerprint=source_fp,
            target_aspects=target_aspects,
            scene_count=len(job.get("scenes") or []),
        )
        if args.action == "review" and not ok_appr:
            sb_export = sb_doc if sb_doc is not None else _fallback_storyboard_from_job(job)
            approval_state["stage"] = "awaiting_script_approval"
            approval_state["reviewRequired"] = True
            tv_sb.save_approval(out, approval_state)
            tv_sb.export_storyboard(sb_export, out, approval_state)
            tv_sb.record_review_context(
                out,
                script_fingerprint=script_fp,
                source_fingerprint=source_fp,
                aspects=target_aspects,
                scene_count=len(job.get("scenes") or []),
                require_review=True,
            )
            print(
                f"Đang chờ duyệt bước 1 (kịch bản & khóa nhân vật) tại {out}. "
                f"{appr_reason} Xem storyboard.md rồi chạy: approve \"{out}\" --stage script"
            )
            return
        if args.action == "render" and not ok_appr:
            fail(
                f"Chưa thể xuất video.mp4: {appr_reason} "
                "Đảm bảo đã duyệt đúng bản storyboard mới nhất (approve --stage script), "
                "chạy review tạo đủ scene-N.jpg rồi duyệt khung (approve --stage frames)."
            )

    # Refuse overwrite across ALL target aspect outputs and validate thumbnail paths BEFORE running audio/Playwright
    thumb_cfg_top = job.get("thumbnail")
    if args.action == "render":
        for _, asp_out in aspect_outputs:
            if (asp_out / "video.mp4").exists():
                fail(f"Đã có video.mp4 tại {asp_out}. Chọn --out khác để giữ bản cũ.")
            if thumb_cfg_top is not False:
                t_opts_chk = thumb_cfg_top if isinstance(thumb_cfg_top, dict) else {}
                thumb_name_chk = t_opts_chk.get("file", "thumbnail.jpg")
                try:
                    t_path_chk = tv_thumb.resolve_safe_thumbnail_path(asp_out, thumb_name_chk)
                except tv_thumb.ThumbnailError as exc:
                    fail(f"Đường dẫn thumbnail không hợp lệ: {exc}")
                if t_path_chk.exists():
                    fail(f"Đã có ảnh bìa tại {t_path_chk}. Chọn tên tệp hoặc --out khác để không ghi đè tệp hiện có.")

    has_voice_input = (
        bool(raw_job.get("audio"))
        or bool(raw_job.get("voiceSegments"))
        or any(isinstance(s, dict) and s.get("voice") for s in (job.get("scenes") or []))
    )
    user_locked_seconds = bool(job.pop("_user_locked_seconds", False))

    # P1.3 + P1.6: Normalize multi-source voice inputs, sync scenes, mix SFX, run two-pass LUFS loudnorm
    tv_audio.prepare_audio(job, path.parent, out, lock_seconds=user_locked_seconds)

    seconds = job["seconds"]
    if not (isinstance(seconds, (int, float)) and not isinstance(seconds, bool) and 0 < seconds <= 3600 and math.isfinite(seconds)):
        fail("Thời lượng không hợp lệ.")
    if isinstance(job.get("fps"), bool) or job.get("fps") not in (24, 25, 30, 50, 60):
        fail("Sai FPS.")

    starts = [s["start"] for s in job["scenes"]]
    if not starts or starts[0] != 0 or starts != sorted(set(starts)) or not all(0 <= t < seconds for t in starts):
        fail("Mốc cảnh phải tăng dần từ 0 và nhỏ hơn thời lượng.")

    for key in ("html", "audio"):
        if key == "audio" and not job.get(key):
            continue
        f = Path(job[key]) if Path(job[key]).is_absolute() else (path.parent / job[key]).resolve()
        if not f.is_file():
            fail("Thiếu " + str(f))
        job[key] = str(f)
    if job.get("audio"):
        info = json.loads(
            sp.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", job["audio"]])
        )
        if not any(s["codec_type"] == "audio" for s in info["streams"]):
            fail("Không tìm thấy đường âm thanh.")
        if float(info["format"]["duration"]) > seconds + 0.05:
            fail("Lời dài hơn phim. Căn lại cảnh để giữ đủ lời.")

    if setup:
        call(cmd + ["setup"])

    aspect_overrides = raw_job.get("aspectOverrides") if isinstance(raw_job.get("aspectOverrides"), dict) else {}
    rendered_summaries: list[dict[str, Any]] = []

    for asp, asp_out in aspect_outputs:
        asp_out.mkdir(parents=True, exist_ok=True)
        override = aspect_overrides.get(asp) if isinstance(aspect_overrides.get(asp), dict) else {}
        job_i = copy.deepcopy(job)
        job_i["aspect"] = asp
        w, h = resolve_aspect_size(asp, raw_job, override)
        job_i["width"] = w
        job_i["height"] = h
        if "scenes" in override and isinstance(override["scenes"], list):
            job_i["scenes"] = copy.deepcopy(override["scenes"])
        if "palette" in override and isinstance(override["palette"], dict):
            job_i["palette"].update(copy.deepcopy(override["palette"]))

        w_std, h_std = (1080, 1920) if asp == "9:16" else (1920, 1080)
        if not all(type(job_i[k]) is int and 180 <= job_i[k] <= 3840 and job_i[k] % 2 == 0 for k in ("width", "height")) or job_i["width"] * h_std != job_i["height"] * w_std:
            fail(f"Sai kích thước khung hình cho {asp}: {job_i['width']}x{job_i['height']}.")

        # P1.4 + P1.5: Build word-synced subtitles (real timestamps or explicit estimation fallback) & export SRT/VTT UTF-8
        try:
            sub_track = tv_sub.build_subtitle_track(job_i, aspect=asp, project_dir=path.parent)
        except tv_sub.SubtitleError as exc:
            fail(f"Lỗi phụ đề: {exc}")

        sub_report: dict[str, Any] | None = None
        if sub_track is not None:
            job_i["subtitleTrack"] = sub_track
            if sub_track.get("export", True):
                sub_files = tv_sub.write_subtitle_outputs(sub_track, asp_out)
                try:
                    sub_val = tv_sub.validate_subtitle_files(
                        sub_files["srt"],
                        sub_files["vtt"],
                        video_seconds=float(seconds),
                        max_lines=int(sub_track["maxLines"]),
                        max_chars_per_line=int(sub_track["maxCharsPerLine"]),
                    )
                except tv_sub.SubtitleValidationError as exc:
                    fail(f"Kiểm tra phụ đề thất bại: {exc}")
                sub_report = {
                    "timingMode": sub_track["timingMode"],
                    "estimated": sub_track["estimated"],
                    "timingNote": sub_track["timingNote"],
                    **sub_val,
                }
                if sub_track["estimated"]:
                    print(f"SUB={sub_track['timingMode']} ({asp}) · {sub_track['timingNote']}")
                else:
                    print(f"SUB=real ({asp}) · {sub_val['cueCount']} cụm")

        # Strip private internal metadata before passing to browser
        job_i.pop("_voice_spans", None)
        job_i.pop("_master_audio_trim", None)
        job_i["out"] = str(asp_out)

        call(cmd + [args.action], input=json.dumps(job_i).encode())

        if args.action == "render":
            f = asp_out / "video.mp4"
            try:
                report = tv_qa.verify_mp4(
                    f,
                    expected_seconds=float(seconds),
                    expected_width=job_i["width"],
                    expected_height=job_i["height"],
                    expect_audio=bool(job_i.get("audio")),
                    expect_speech=has_voice_input,
                    allow_static_scenes=bool(job_i.get("allowStatic", False)),
                    scene_windows=job_i["scenes"],
                )
            except tv_qa.MP4QAError as exc:
                fail(f"QA MP4 thất bại: {exc}")

            # P1.8: Automatic thumbnail extraction from best non-black frame
            thumb_cfg = job_i.get("thumbnail")
            thumb_report: dict[str, Any] | None = None
            if thumb_cfg is not False:
                t_opts = thumb_cfg if isinstance(thumb_cfg, dict) else {}
                thumb_name = t_opts.get("file", "thumbnail.jpg")
                try:
                    thumb_path = tv_thumb.resolve_safe_thumbnail_path(asp_out, thumb_name)
                    thumb_report = tv_thumb.extract_thumbnail(
                        f,
                        thumb_path,
                        scenes=job_i["scenes"],
                        at=t_opts.get("at"),
                        scene=t_opts.get("scene"),
                        overwrite=False,
                        allowed_dir=asp_out,
                    )
                except tv_thumb.ThumbnailError as exc:
                    fail(f"Xuất thumbnail thất bại: {exc}")

            render_report = {
                "aspect": asp,
                "width": job_i["width"],
                "height": job_i["height"],
                "duration": report["duration"],
                "streams": report["streams"],
                "qa": report,
                "bgm": job.get("bgmReport"),
                "loudnorm": job.get("loudnormReport"),
                "subtitles": sub_report,
                "thumbnail": thumb_report,
                "voiceMeta": job.get("voiceMeta"),
                "storyboard": str(out / "storyboard.md") if sb_doc is not None else None,
            }
            (asp_out / "render-report.json").write_text(
                json.dumps(render_report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            rendered_summaries.append(render_report)
            thumb_tag = "THUMB=OK" if thumb_report else "THUMB=OFF"
            sub_tag = f"SUB={sub_report['timingMode']}" if sub_report else "SUB=NONE"
            print(f, f"{report['duration']:.3f}s", report["streams"], "QA=OK", sub_tag, thumb_tag)

    if args.action == "review":
        if require_review:
            try:
                tv_sb.record_reviewed_frames(
                    out,
                    aspect_outputs=aspect_outputs,
                    scene_count=len(job.get("scenes") or []),
                    source_fingerprint=source_fp,
                    script_fingerprint=script_fp,
                )
            except tv_sb.ApprovalGateError as exc:
                fail(f"Không thể ghi nhận khung xem trước: {exc}")
            print(
                f"Đang chờ duyệt bước 2 (khung xem trước scene-N.jpg) tại {out}. "
                f"Xem ảnh rồi chạy: approve \"{out}\" --stage frames"
            )
        else:
            print("Đang chờ duyệt tại", out)


if __name__ == "__main__":
    main()
