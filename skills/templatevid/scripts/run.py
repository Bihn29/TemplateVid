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
    job["aspect"] = raw_job["aspect"] if raw_job.get("aspect") is not None else default_aspect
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


def main(argv: list[str] | None = None) -> None:
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=["find", "check", "setup", "review", "render"])
    a.add_argument("value", nargs="?", default="")
    a.add_argument("--out", type=Path)
    a.add_argument("--setup", action="store_true", help="Install pinned dependencies locally if missing")
    args = a.parse_args(argv)
    if args.action == "find":
        q = norm(args.value)
        rows = parse(BASE / "templates.json")
        hits = [r for r in rows if q == r["id"] or q == norm(r["name"])]
        if not hits:
            hits = [
                r
                for r in rows
                if all(word in norm(" ".join(r.values())).replace("-", " ") for word in q.replace("-", " ").split())
            ]
        if not hits:
            fail("Không tìm thấy mẫu. Thử từ khóa ngắn hơn.")
        for row in hits[:12]:
            print(row["id"], row["name"], row["group"], sep=" | ")
        return
    if deps():
        fail("Cần bổ sung " + ", ".join(deps()) + ". Kiểm tra PATH hoặc dùng công cụ dựng sẵn có.")
    root = Path.cwd() / ".templatevid"
    cache = root / "cache"
    cache.mkdir(exist_ok=True, parents=True)
    os.environ.update(
        TEMP=str(cache),
        TMP=str(cache),
        TMPDIR=str(cache),
        npm_config_cache=str(cache / "npm"),
        PLAYWRIGHT_BROWSERS_PATH=str(cache / "browsers"),
    )
    for f in ("package.json", "package-lock.json"):
        shutil.copyfile(HERE / f, root / f)
    expected = parse(root / "package.json")["dependencies"]
    ready = all(
        (root / "node_modules" / n / "package.json").is_file()
        and parse(root / "node_modules" / n / "package.json")["version"] == v
        for n, v in expected.items()
    )
    setup = args.action == "setup" or args.setup
    if not ready:
        if not setup:
            fail("Chưa có thư viện dựng. Dùng setup hoặc thêm --setup cho lần đầu.")
        call([shutil.which("npm"), "ci", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=root)
    cmd = [shutil.which("node"), str(HERE / "render.cjs"), str(root)]
    if args.action in ("check", "setup"):
        call(cmd + ["setup" if setup else "check"])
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
    if args.action == "render" and (out / "video.mp4").exists():
        fail("Đã có video.mp4. Chọn --out khác để giữ bản cũ.")

    has_voice_input = bool(raw_job.get("audio")) or any(
        isinstance(s, dict) and s.get("voice") for s in (job.get("scenes") or [])
    )
    user_locked_seconds = bool(job.pop("_user_locked_seconds", False))

    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import audio as tv_audio

    tv_audio.prepare_audio(job, path.parent, out, lock_seconds=user_locked_seconds)
    seconds = job["seconds"]
    if not (isinstance(seconds, (int, float)) and not isinstance(seconds, bool) and 0 < seconds <= 3600 and math.isfinite(seconds)):
        fail("Thời lượng không hợp lệ.")
    if isinstance(job.get("fps"), bool) or job.get("fps") not in (24, 25, 30, 50, 60):
        fail("Sai FPS.")
    aspect = job.get("aspect")
    if aspect not in ("9:16", "16:9"):
        fail("Chọn 9:16 hoặc 16:9.")
    w, h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    job.setdefault("width", w)
    job.setdefault("height", h)
    if not all(type(job[k]) is int and 180 <= job[k] <= 3840 and job[k] % 2 == 0 for k in ("width", "height")) or job["width"] * h != job["height"] * w:
        fail("Sai kích thước khung hình.")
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
    job["aspect"] = aspect
    job["out"] = str(out)
    if setup:
        call(cmd + ["setup"])
    call(cmd + [args.action], input=json.dumps(job).encode())
    if args.action == "render":
        import qa as tv_qa

        f = out / "video.mp4"
        try:
            report = tv_qa.verify_mp4(
                f,
                expected_seconds=float(seconds),
                expected_width=job["width"],
                expected_height=job["height"],
                expect_audio=bool(job.get("audio")),
                expect_speech=has_voice_input,
                allow_static_scenes=bool(job.get("allowStatic", False)),
                scene_windows=job["scenes"],
            )
        except tv_qa.MP4QAError as exc:
            fail(f"QA MP4 thất bại: {exc}")
        print(f, f"{report['duration']:.3f}s", report["streams"], "QA=OK")
    else:
        print("Đang chờ duyệt tại", out)


if __name__ == "__main__":
    main()
