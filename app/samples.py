import packs
import json
import re
import os
import subprocess
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG_DIR = ROOT / "app" / "catalog"
SAMPLES = ROOT / "video-mau"


def catalog():
    entries = json.loads((CATALOG_DIR / "danh-sach.json").read_text("utf8"))
    files = {}
    for folder in (ROOT, SAMPLES):
        for path in folder.iterdir():
            match = re.search(r"\[([\w-]{11})\]\.(mp4|webm|mkv)$", path.name, re.I)
            if match and path.is_file() and path.resolve().parent == folder and path.stat().st_size:
                files[match[1]] = path
    return entries, files


def skill_profiles():
    folder = ROOT / "skills"
    registry = json.loads((folder / "index.json").read_text("utf8"))
    for skill in registry.values():
        if not re.fullmatch(r"[a-z0-9-]+", skill["name"]):
            raise ValueError("Invalid skill name")
        file = folder / 'templatevid' / 'references' / (skill['name']+'.md')
        if file.is_file():
            skill["markdown"] = file.read_bytes().decode("utf-8-sig")
    registry = {key: value for key, value in registry.items() if value.get("markdown")}
    for row in packs.index():
        if row["match"] in registry:
            registry[row["match"]].setdefault("variants",[]).append(row)
    return registry


def show_library(handler):
    entries, files = catalog()
    skills = skill_profiles()
    topics = json.loads((CATALOG_DIR / "topics.json").read_text("utf8"))
    for item in entries:
        item["category"] = topics.get(item["topic"], item["topic"])
        item["skill"] = skills.get(item["video"])
        item["local"] = item["video"] in files
        item["cover"] = (SAMPLES/'covers'/(item['video']+'.png')).is_file()
    page = (CATALOG_DIR / "gallery.html").read_text("utf8")
    data = json.dumps(entries, ensure_ascii=False).replace("<", r"\u003c")
    handler.send(page.replace("/*VIDEOS*/[]", data).encode(), "text/html; charset=utf-8")


def stream_sample(handler, key):
    entries, files = catalog()
    if key not in files or not any(item["video"] == key for item in entries):
        return handler.send_error(404)
    path = files[key]
    mime = {".mp4": "video/mp4", ".webm": "video/webm", ".mkv": "video/x-matroska"}
    with path.open("rb") as source:
        size = path.stat().st_size
        start, end = 0, size - 1
        request = handler.headers.get("Range", "")
        match = re.fullmatch(r"bytes=(\d+)-(\d*)", request)
        if match:
            start = int(match[1])
            if match[2]:
                end = min(end, int(match[2]))
            if start > end:
                return handler.send_error(416)
        handler.send_response(206 if match else 200)
        handler.send_header("Content-Type", mime[path.suffix.lower()])
        handler.send_header("Accept-Ranges", "bytes")
        if match:
            handler.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        remaining = end - start + 1
        handler.send_header("Content-Length", str(remaining))
        handler.end_headers()
        source.seek(start)
        try:
            while remaining:
                block = source.read(min(remaining, 262144))
                if not block:
                    break
                handler.wfile.write(block)
                remaining -= len(block)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
def send_cover(handler, key):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{11}", key):
        return handler.send_error(404)
    file = SAMPLES / "covers" / (key + ".png")
    if not file.is_file():
        return handler.send_error(404)
    data = file.read_bytes()
    handler.send_response(200)
    handler.send_header("Content-Type", "image/png")
    handler.send_header("Content-Length", str(len(data)))
    handler.send_header("Cache-Control", "private, max-age=86400")
    handler.end_headers()
    handler.wfile.write(data)


IMPORT_LOCK = threading.Lock()


def import_sample(handler, key, length):
    entries, files = catalog()
    if not any(entry["video"] == key for entry in entries):
        return handler.send_error(404)
    if key in files:
        raise ValueError("Đã có video trên máy. Hãy tải lại thư viện.")
    if not 0 < length <= 2 * 1024**3:
        raise ValueError("Chọn video có dung lượng từ 1 byte đến 2 GB.")
    with tempfile.TemporaryDirectory(dir=SAMPLES) as directory:
        temp = Path(directory) / "input.bin"
        with temp.open("wb") as output:
            remaining = length
            while remaining:
                chunk = handler.rfile.read(min(remaining, 512 * 1024))
                if not chunk:
                    raise ValueError("Tệp chuyển chưa đủ. Hãy thử lại.")
                output.write(chunk)
                remaining -= len(chunk)
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-protocol_whitelist", "file",
             "-format_whitelist", "mov,matroska,webm", "-show_entries",
             "stream=codec_type:format=format_name:format_tags=comment",
             "-of", "json", str(temp)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if probe.returncode:
            raise ValueError("Không đọc được video. Hãy chọn bản MP4 hoặc WebM gốc.")
        data = json.loads(probe.stdout)
        if not any(stream.get("codec_type") == "video" for stream in data.get("streams", [])):
            raise ValueError("Tệp thiếu luồng hình ảnh.")
        fmt = data["format"]
        comment = fmt.get("tags", {}).get("comment", "")
        match = re.search(r"(?:v=|shorts/|youtu\.be/)([\w-]{11})", comment)
        if match and match[1] != key:
            raise ValueError("Mã nguồn trong video thuộc một mẫu khác.")
        ext = "mp4" if "mp4" in fmt["format_name"] else "webm"
        target = SAMPLES / f"TemplateVid [{key}].{ext}"
        with IMPORT_LOCK:
            if key in catalog()[1]:
                raise ValueError("Mẫu đã có tệp trên máy.")
            if os.name == "nt":
                temp.rename(target)
            else:
                os.link(temp, target)
    handler.send(b'{"saved":true}', "application/json")
