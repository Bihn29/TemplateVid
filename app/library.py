import sys
sys.dont_write_bytecode = True
import packs
import json
import re
import subprocess
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from samples import catalog, import_sample, send_cover, show_library, skill_profiles, stream_sample

EXPLAINER_PREVIEWS = {
    "macbook-3d-showcase": packs.ROOT / "work" / "review" / "Titan-Laptop-3D.mp4",
}
UI_DIR = packs.ROOT / "app" / "ui"


def stream_mp4(handler, path: Path):
    if not path.is_file():
        return handler.send_error(404)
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
        handler.send_header("Content-Type", "video/mp4")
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


SAVED=packs.ROOT/'work'/'favorites.json'
save_lock=threading.Lock()

def favorites():
    return set(json.loads(SAVED.read_text("utf8"))) if SAVED.is_file() else set()

class Library(BaseHTTPRequestHandler):
    def send(self, content, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path in ("/ui/app.js","/ui/app.css"):
            name = self.path[4:]
            self.send((UI_DIR/name).read_bytes(), "text/javascript; charset=utf-8" if name.endswith(".js") else "text/css; charset=utf-8")
        elif self.path=="/favorites":
            with save_lock:
                data=sorted(favorites())
            self.send(json.dumps(data).encode(),"application/json")
        elif self.path in ("/", "/video-mau","/saved"):
            show_library(self)
        elif self.path=="/doi-giong":
            guide=packs.ROOT/'work'/'review'/'voice-guide.html'
            if not guide.is_file() or not (packs.ROOT/'ui'/'vieneu-tts'/'SKILL.md').is_file():
                guide=UI_DIR/'Doi-giong-doc.html'
            self.send(guide.read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/vieneu-tts.zip" and (packs.ROOT/"ui"/"vieneu-tts"/"SKILL.md").is_file():
            buf=packs.io.BytesIO()
            with packs.zipfile.ZipFile(buf,'w',packs.zipfile.ZIP_DEFLATED) as z:
                for name in ['SKILL.md','VOICE.md','narrate.py','voice-requirements.txt']:
                    z.write(packs.ROOT/'ui'/'vieneu-tts'/name,'vieneu-tts/'+name)
            self.send(buf.getvalue(),"application/zip")
        elif self.path in ("/explainer","/demo"):
            path=packs.demo_path() if self.path=="/demo" else packs.PACK/"explorer.html"
            self.send(path.read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/styles.json":
            rows=packs.index()
            metadata=packs.ROOT/'work'/'review'/'preview.json'
            if metadata.is_file():
                local=json.loads(metadata.read_text('utf8'))
                for row in rows:
                    slug=row['slug']
                    if slug in EXPLAINER_PREVIEWS and EXPLAINER_PREVIEWS[slug].is_file():
                        row.update(local.get(slug,{}))
            self.send(json.dumps(rows,ensure_ascii=False).encode(),'application/json')
        elif self.path.startswith("/style/"):
            row=next((r for r in packs.index() if r["slug"]==self.path[7:]),None)
            if not row: return self.send_error(404)
            self.send(packs.content(row).encode(),"text/plain; charset=utf-8")
        elif self.path.startswith("/explainer-preview/"):
            slug = self.path.split("?", 1)[0][19:]
            path = EXPLAINER_PREVIEWS.get(slug)
            if not path:
                return self.send_error(404)
            stream_mp4(self, path)
        elif self.path.startswith("/skills/") and self.path.endswith(".zip"):
            self.send_skill(self.path[8:-4])
        elif self.path.startswith("/covers/"):
            send_cover(self, self.path[8:])
        elif self.path == "/video-mau/status":
            entries, files = catalog()
            available = [item["video"] for item in entries if item["video"] in files]
            self.send(json.dumps(available).encode(), "application/json")
        elif self.path.startswith("/video-mau/"):
            stream_sample(self, self.path.split("/")[-1])
        else:
            self.send_error(404)

    def send_skill(self, key):
        result=packs.archive(key.removesuffix(".full"),skill_profiles(),key.endswith(".full"))
        if not result:return self.send_error(404)
        name,data=result
        if key.endswith(".full"):name+="-full"
        self.send_response(200)
        self.send_header("Content-Type", "application/zip")
        self.send_header("Content-Disposition", f'attachment; filename="{name}.zip"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.headers.get("Origin") != self.server.origin or self.headers.get("X-Studio") != "1":
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if self.path=="/favorites":
                if not 0<length<512:return self.send_error(400)
                payload=json.loads(self.rfile.read(length))
                if not isinstance(payload,dict) or type(payload.get("add")) is not bool:return self.send_error(400)
                key=payload.get("id")
                valid={v["video"] for v in catalog()[0]}|{v["slug"] for v in packs.index()}
                if not isinstance(key,str) or key not in valid:return self.send_error(400)
                with save_lock:
                    keys=favorites()
                    (keys.add if payload["add"] else keys.discard)(key)
                    data=json.dumps(sorted(keys))
                    SAVED.parent.mkdir(exist_ok=True)
                    tmp=SAVED.with_suffix(".tmp")
                    tmp.write_text(data,encoding="utf8")
                    tmp.replace(SAVED)
                return self.send(data.encode(),"application/json")
            if self.path.startswith("/import-sample/"):
                return import_sample(self, self.path.split("/")[-1], length)
            self.send_error(404)
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            message = str(error) if isinstance(error, ValueError) else "Kiểm tra file video, FFprobe và quyền ghi thư mục."
            self.send(message.encode(), "text/plain; charset=utf-8", 400)


def serve():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Library)
    server.origin = f"http://127.0.0.1:{server.server_port}"
    print(server.origin, flush=True)
    threading.Timer(0.5, webbrowser.open, args=[server.origin]).start()
    server.serve_forever()




if __name__ == "__main__":
    serve()
