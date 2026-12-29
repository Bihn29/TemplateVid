"""Build a public gallery from an explicit allowlist. No local recordings."""
from pathlib import Path
import json, re, shutil

CDN_THREE = "https://cdn.jsdelivr.net/npm/three@0.170.0/"
MAX_TEXT_BYTES = 1_000_000
MAX_DEMO_HTML_BYTES = 5_000_000
MAX_GLB_BYTES = 5_000_000

root = Path(__file__).resolve().parents[1]
source = root / "skills" / "templatevid"
out = root / "dist"
if out.exists() or out.is_symlink():
    raise SystemExit("dist already exists. Move the previous build before rebuilding.")

rows = json.loads((source / "templates.json").read_text("utf8"))
assert len(rows) == 239

docs_files = [
    "index.html",
    "site.css",
    "site.js",
    "logo.svg",
    "og-cover.png",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
]
assets = {f: root / "docs" / f for f in docs_files}
assets.update({f: source / f for f in ["templates.json", "demos.json", "demo.html", "LICENSE"]})
assets.update({f: root / f for f in ["THIRD_PARTY_NOTICES.md", "README.md"]})
assets["LICENSE-TemplateVid.txt"] = root / "LICENSE"
for row in rows:
    assert re.fullmatch(r"[a-z0-9-]+[.]md", row["file"])
    f = "references/" + row["file"]
    assets[f] = source / f
    sf = "styles/" + row["id"] + ".json"
    assets[sf] = source / sf

for name, path in assets.items():
    assert path.resolve().is_relative_to(root) and not path.is_symlink()
    assert path.stat().st_size < MAX_TEXT_BYTES, name
    if path.suffix.lower() == ".png":
        assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), name
    else:
        assert not re.search(r"data:(audio|video)/", path.read_text("utf8"), re.I), name

for name, path in assets.items():
    dest = out / name
    dest.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(path, dest)


def _rewrite_for_pages(text: str, *, runtime_prefix: str) -> str:
    text = text.replace("/core/runtime/", runtime_prefix)
    text = text.replace("/node_modules/three/", CDN_THREE)
    return text


# Copy MIT runtime modules for live browser demos on GitHub Pages
rt_src = source / "scripts" / "core" / "runtime"
rt_out = out / "runtime"
rt_out.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source / "scripts" / "core" / "LICENSE", rt_out / "LICENSE")
rt_count = 0
for js_file in sorted(rt_src.glob("*.js")):
    assert js_file.resolve().is_relative_to(root) and not js_file.is_symlink()
    raw = js_file.read_text("utf8")
    assert not re.search(r"data:(audio|video)/", raw, re.I), js_file.name
    rewritten = _rewrite_for_pages(raw, runtime_prefix="./")
    (rt_out / js_file.name).write_text(rewritten, encoding="utf8", newline="\n")
    rt_count += 1

# Build standalone live demo pages for all 133 explainer-video styles
demos_doc = json.loads((source / "demos.json").read_text("utf-8-sig"))
demos_out = out / "demos"
demos_out.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source / "demos" / "LICENSE", demos_out / "LICENSE")

demo_count = 0
for entry in demos_doc["entries"]:
    if entry.get("status") not in ("standalone_verified", "standalone_unreviewed"):
        continue
    tid = entry["id"]
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", tid), tid
    html_src = source / entry["html"]
    assert html_src.resolve().is_relative_to(root) and not html_src.is_symlink()
    assert html_src.stat().st_size < MAX_DEMO_HTML_BYTES, f"Demo too large: {tid}"
    html_text = html_src.read_text("utf8")
    assert not re.search(r"data:(audio|video)/", html_text, re.I), f"Forbidden media URI in {tid}"

    if tid == "macbook-3d-showcase":
        # Provide minimal window.TV defaults when opened directly in a browser
        shim = "<script>window.TV=window.TV||{project:{brand:'Titan',seconds:20}};</script>\n"
        if "</head>" in html_text:
            html_text = html_text.replace("</head>", shim + "</head>", 1)
        else:
            html_text = shim + html_text

    html_text = _rewrite_for_pages(html_text, runtime_prefix="../../runtime/")
    target_dir = demos_out / tid
    target_dir.mkdir(parents=True, exist_ok=True)
    (target_dir / "index.html").write_text(html_text, encoding="utf8", newline="\n")

    for asset_rel in entry.get("assets") or []:
        asset_src = source / asset_rel
        assert asset_src.resolve().is_relative_to(root) and not asset_src.is_symlink()
        raw_bytes = asset_src.read_bytes()
        if asset_src.suffix.lower() == ".glb":
            assert len(raw_bytes) < MAX_GLB_BYTES and raw_bytes.startswith(b"glTF"), asset_rel
        rel_in_demo = Path(asset_rel).relative_to(Path(entry["html"]).parent)
        asset_dst = target_dir / rel_in_demo
        asset_dst.parent.mkdir(parents=True, exist_ok=True)
        asset_dst.write_bytes(raw_bytes)

    demo_count += 1

(out / ".nojekyll").write_text("", encoding="utf8")
print("Public gallery:", len(rows), "styles,", demo_count, "live demos,", rt_count, "runtime modules")
