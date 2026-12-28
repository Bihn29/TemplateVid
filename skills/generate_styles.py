"""Generate 239 per-template style JSON files in skills/templatevid/styles/."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "skills" / "templatevid"
STYLES_DIR = PACK / "styles"
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b")


def hex_luma(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def hex_sat(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    mx, mn = max(r, g, b), min(r, g, b)
    return 0.0 if mx == 0 else (mx - mn) / mx


def unique_hex(colors: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for c in colors:
        u = c.lower()
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def pick_palette(swatches: list[str]) -> dict:
    clean = unique_hex(swatches)
    if not clean:
        clean = ["#0f172a", "#1e293b", "#38bdf8", "#f8fafc"]
    bg = clean[0]
    bg_luma = hex_luma(bg)
    text = "#f8fafc" if bg_luma < 0.48 else "#171e32"
    # Pick most saturated color that differs from background as accent
    accent_candidates = [c for c in clean[1:] if c != bg] or clean
    accent = max(accent_candidates, key=lambda c: (hex_sat(c), abs(hex_luma(c) - bg_luma)))
    surface = clean[1] if len(clean) > 1 else ("#1e293b" if bg_luma < 0.48 else "#ffffff")
    return {
        "background": bg,
        "surface": surface,
        "text": text,
        "accent": accent,
        "swatches": clean[:8],
    }


def detect_aspect(md: str) -> str:
    if re.search(r"Khung mặc định\s+16:9|Video ngang|1920\s*[×x]\s*1080", md, re.I):
        return "16:9"
    if re.search(r"Khung mặc định\s+9:16|dọc\s+9:16|1080\s*[×x]\s*1920", md, re.I):
        return "9:16"
    return "9:16"


def detect_renderer(md: str, tpl_id: str) -> str:
    if re.search(r"\bThree\.js\b|\bWebGL\b|\bCanvasTexture\b|\b3d\b", md + " " + tpl_id, re.I):
        return "threejs"
    return "canvas2d"


def detect_sfx(group: str, md: str) -> list[str]:
    g = group.lower()
    if any(k in g for k in ("khoa học", "3d", "sản phẩm", "công nghệ", "ai")):
        return ["whoosh", "click", "rise"]
    if any(k in g for k in ("tài chính", "bản đồ", "địa lý", "so sánh")):
        return ["tick", "whoosh", "chime"]
    if any(k in g for k in ("vẽ tay", "khóa học", "giáo dục")):
        return ["paper", "pop", "chime"]
    if any(k in g for k in ("an nhiên", "nhân sinh")):
        return ["chime", "soft-whoosh"]
    if "bật" in md.lower() or "pop-up" in md.lower():
        return ["paper", "pop", "whoosh"]
    return ["whoosh", "pop"]


def parse_beats(md: str, ref_duration: float | None, default_duration: int) -> tuple[list[float], int]:
    # 1. Check VidAI offline motion peaks
    m = re.search(r"Các mốc biến đổi hình mạnh.*?\(giây\)\s*gồm\s*([0-9.,\s]+)\.", md)
    if m and ref_duration and ref_duration > 0:
        raw = [float(x) for x in re.findall(r"[0-9]+(?:\.[0-9]+)?", m.group(1))]
        scaled = sorted({round(t * default_duration / ref_duration, 2) for t in raw if 0 < t < ref_duration})
        if scaled:
            return scaled[:8], max(3, min(6, len(scaled) + 1))

    # 2. Check markdown shot table (| 0–5 s | ... |)
    shots = re.findall(r"\|\s*(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)\s*s\s*\|", md)
    if shots:
        starts = sorted({round(float(a), 2) for a, _ in shots})
        return starts, max(2, len(shots))

    # 3. Default evenly spaced beats
    step = round(default_duration / 4, 2)
    return [0.0, step, round(step * 2, 2), round(step * 3, 2)], 4


def extract_summary(md: str, catalog_entry: dict | None) -> str:
    if catalog_entry and catalog_entry.get("reason"):
        return catalog_entry["reason"].strip()
    m = re.search(r'^description:\s*"([^"]+)"', md, re.M)
    if m:
        return m.group(1).strip()
    return ""


def main() -> None:
    templates = json.loads((PACK / "templates.json").read_text("utf-8-sig"))
    catalog_rows = json.loads((PACK / "catalog.json").read_text("utf-8-sig"))
    catalog_by_slug = {row["slug"]: row for row in catalog_rows}

    STYLES_DIR.mkdir(parents=True, exist_ok=True)
    expected_files: set[str] = set()

    for row in templates:
        tpl_id = row["id"]
        ref_file = row["file"]
        md = (PACK / "references" / ref_file).read_text("utf-8-sig")
        cat = catalog_by_slug.get(tpl_id)
        source = "vidai" if ref_file.startswith("vidai-") else "explainer-video"

        # Colors: prefer catalog colors, then hex colors from markdown
        md_colors = HEX_RE.findall(md)
        swatches = (cat.get("colors", []) if cat else []) + md_colors
        palette = pick_palette(swatches)

        # Offline duration & audio metrics (VidAI references)
        dur_m = re.search(r"Mẫu dài\s+([0-9]+(?:\.[0-9]+)?)\s*giây", md)
        ref_dur = float(dur_m.group(1)) if dur_m else None

        rms_m = re.search(r"Mức RMS trung vị[^-\d]*(-?[0-9]+(?:\.[0-9]+)?)\s*dBFS", md)
        ref_rms = float(rms_m.group(1)) if rms_m else None

        quiet_m = re.search(r"Khoảng\s+([0-9]+(?:\.[0-9]+)?)%\s*số cửa sổ", md)
        ref_quiet = round(float(quiet_m.group(1)) / 100.0, 4) if quiet_m else None

        # Shot table total duration for explainer-video styles
        shots = re.findall(r"\|\s*(\d+(?:\.\d+)?)\s*[–-]\s*(\d+(?:\.\d+)?)\s*s\s*\|", md)
        if shots:
            table_end = max(float(b) for _, b in shots)
            default_duration = int(round(table_end)) if 5 <= table_end <= 120 else 20
            if ref_dur is None:
                ref_dur = table_end
        else:
            default_duration = 30

        beats, scene_count = parse_beats(md, ref_dur, default_duration)
        aspect = detect_aspect(md)
        renderer = detect_renderer(md, tpl_id)

        audio_cfg: dict = {
            "defaultMusic": False,
            "voiceSync": True,
            "sfx": detect_sfx(row["group"], md),
        }
        if ref_rms is not None:
            audio_cfg["referenceRmsDbfs"] = ref_rms
        if ref_quiet is not None:
            audio_cfg["referenceQuietRatio"] = ref_quiet

        style_doc = {
            "id": tpl_id,
            "name": row["name"],
            "group": row["group"],
            "file": ref_file,
            "source": source,
            "aspect": aspect,
            "fps": 30,
            "duration": default_duration,
            "referenceDuration": ref_dur,
            "renderer": renderer,
            "palette": palette,
            "typography": {
                "fontFamily": "\"Segoe UI\", Arial, sans-serif",
                "titleWeight": 700,
                "captionWeight": 600,
                "maxLines": 2,
            },
            "pacing": {
                "beats": beats,
                "sceneCount": scene_count,
                "transition": "morph" if renderer == "threejs" else "smooth",
            },
            "audio": audio_cfg,
            "summary": extract_summary(md, cat),
        }

        out_path = STYLES_DIR / f"{tpl_id}.json"
        out_path.write_text(json.dumps(style_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        expected_files.add(out_path.name)

    # Remove any stale JSON files not in templates.json
    for existing in STYLES_DIR.glob("*.json"):
        if existing.name not in expected_files:
            existing.unlink()

    print(f"Generated {len(expected_files)} style JSON files in {STYLES_DIR}")


if __name__ == "__main__":
    main()
