#!/usr/bin/env python3
"""Schema, consistency, and contrast validator for TemplateVid's 239 style profiles."""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent / "templatevid" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audio as tv_audio  # noqa: E402

EXPECTED_TEMPLATE_COUNT = 239
VALID_SOURCES = frozenset({"vidai", "explainer-video"})
VALID_RENDERERS = frozenset({"canvas2d", "threejs"})
VALID_ASPECTS = frozenset({"9:16", "16:9"})
VALID_FPS = frozenset({24, 25, 30, 50, 60})
VALID_TRANSITIONS = frozenset({"smooth", "morph", "cut", "fade"})
VALID_WEIGHTS = frozenset({100, 200, 300, 400, 500, 600, 700, 800, 900})
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SAFE_MD_RE = re.compile(r"^[a-z0-9-]+\.md$")
HEX_COLOR_RE = re.compile(r"^#[0-9a-f]{6}$")
MIN_BEAT_GAP_S = 0.5
MIN_TEXT_CONTRAST = 3.0


class StyleValidationError(AssertionError):
    """Raised when one or more style profiles fail catalog validation."""


def _is_number(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


def _is_int(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, int)


def _hex_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    channels = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255.0
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    la = _hex_luminance(hex_a)
    lb = _hex_luminance(hex_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _main_markdown_section(ref_markdown: str) -> str:
    return ref_markdown.split("## Dữ liệu đối chiếu ngoại tuyến")[0].split("## Mẫu tham chiếu")[0]


def validate_style_doc(
    style: Any,
    template_row: dict[str, Any],
    ref_markdown: str,
    *,
    valid_sfx: frozenset[str] = tv_audio.VALID_SFX,
) -> list[str]:
    """Validate a single style JSON document against its templates.json row and reference Markdown."""
    tid = str(template_row.get("id", "<unknown>"))
    errors: list[str] = []

    if not isinstance(style, dict):
        return [f"{tid}: style JSON must be an object"]

    # Identity & reference metadata
    for key in ("id", "name", "group", "file"):
        if style.get(key) != template_row.get(key):
            errors.append(f"{tid}: field '{key}' mismatch (style={style.get(key)!r}, catalog={template_row.get(key)!r})")

    source = style.get("source")
    if source not in VALID_SOURCES:
        errors.append(f"{tid}: invalid source {source!r}")

    renderer = style.get("renderer")
    if renderer not in VALID_RENDERERS:
        errors.append(f"{tid}: invalid renderer {renderer!r}")

    summary = style.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append(f"{tid}: summary must be a non-empty string")

    # aspect / fps / duration / referenceDuration
    aspect = style.get("aspect")
    if aspect not in VALID_ASPECTS:
        errors.append(f"{tid}: invalid aspect {aspect!r}")

    fps = style.get("fps")
    if not _is_int(fps) or fps not in VALID_FPS:
        errors.append(f"{tid}: invalid fps {fps!r}")

    duration = style.get("duration")
    if not _is_number(duration) or not (0 < float(duration) <= 3600):
        errors.append(f"{tid}: invalid duration {duration!r}")
        dur_val = None
    else:
        dur_val = float(duration)

    if "referenceDuration" not in style:
        errors.append(f"{tid}: missing referenceDuration key")
    else:
        ref_dur = style["referenceDuration"]
        if ref_dur is None:
            if source == "vidai":
                errors.append(f"{tid}: vidai style must preserve positive referenceDuration")
        elif not _is_number(ref_dur) or float(ref_dur) <= 0:
            errors.append(f"{tid}: invalid referenceDuration {ref_dur!r}")

    # Pacing & beats
    pacing = style.get("pacing")
    if not isinstance(pacing, dict):
        errors.append(f"{tid}: pacing must be an object")
    else:
        beats = pacing.get("beats")
        if not isinstance(beats, list) or len(beats) < 2:
            errors.append(f"{tid}: pacing.beats must be a list with at least 2 entries")
        elif not all(_is_number(b) for b in beats):
            errors.append(f"{tid}: pacing.beats must contain only finite numbers")
        else:
            bvals = [float(b) for b in beats]
            if bvals[0] != 0.0:
                errors.append(f"{tid}: pacing.beats must start at 0 (got {bvals[0]})")
            if bvals != sorted(set(bvals)):
                errors.append(f"{tid}: pacing.beats must be strictly increasing ({bvals})")
            for a, b in zip(bvals, bvals[1:]):
                if b - a < MIN_BEAT_GAP_S - 1e-9:
                    errors.append(f"{tid}: pacing.beats gap < {MIN_BEAT_GAP_S}s ({a} -> {b})")
            if dur_val is not None:
                if any(b < 0.0 or b >= dur_val for b in bvals):
                    errors.append(f"{tid}: pacing.beats values must lie in [0, duration={dur_val})")
                if dur_val - bvals[-1] < MIN_BEAT_GAP_S - 1e-9:
                    errors.append(f"{tid}: last beat {bvals[-1]} too close to duration {dur_val}")

        scene_count = pacing.get("sceneCount")
        if not _is_int(scene_count):
            errors.append(f"{tid}: pacing.sceneCount must be an integer")
        elif isinstance(beats, list) and scene_count != len(beats):
            errors.append(f"{tid}: pacing.sceneCount ({scene_count}) != len(beats) ({len(beats)})")

        transition = pacing.get("transition")
        if not isinstance(transition, str) or transition not in VALID_TRANSITIONS:
            errors.append(f"{tid}: invalid pacing.transition {transition!r}")

    # Palette & contrast
    palette = style.get("palette")
    if not isinstance(palette, dict):
        errors.append(f"{tid}: palette must be an object")
    else:
        for pk in ("background", "surface", "text", "accent"):
            val = palette.get(pk)
            if not isinstance(val, str) or not HEX_COLOR_RE.fullmatch(val):
                errors.append(f"{tid}: palette.{pk} must be lowercase #rrggbb (got {val!r})")
        swatches = palette.get("swatches")
        if not isinstance(swatches, list) or len(swatches) < 2:
            errors.append(f"{tid}: palette.swatches must have at least 2 hex colors")
        elif not all(isinstance(c, str) and HEX_COLOR_RE.fullmatch(c) for c in swatches):
            errors.append(f"{tid}: palette.swatches contains invalid hex color")

        bg = palette.get("background")
        tx = palette.get("text")
        ac = palette.get("accent")
        if all(isinstance(v, str) and HEX_COLOR_RE.fullmatch(v) for v in (bg, tx, ac)):
            if bg == tx:
                errors.append(f"{tid}: palette.background must differ from palette.text")
            if bg == ac:
                errors.append(f"{tid}: palette.background must differ from palette.accent")
            ratio = contrast_ratio(bg, tx)
            if ratio < MIN_TEXT_CONTRAST:
                errors.append(f"{tid}: palette text/background contrast {ratio:.2f} < {MIN_TEXT_CONTRAST}")

    # Typography
    typography = style.get("typography")
    if not isinstance(typography, dict):
        errors.append(f"{tid}: typography must be an object")
    else:
        ff = typography.get("fontFamily")
        if not isinstance(ff, str) or not ff.strip():
            errors.append(f"{tid}: typography.fontFamily must be a non-empty string")
        for wk in ("titleWeight", "captionWeight"):
            wv = typography.get(wk)
            if not _is_int(wv) or wv not in VALID_WEIGHTS:
                errors.append(f"{tid}: invalid typography.{wk} {wv!r}")
        ml = typography.get("maxLines")
        if not _is_int(ml) or not (1 <= ml <= 3):
            errors.append(f"{tid}: typography.maxLines must be an int in 1..3 (got {ml!r})")

    # Audio
    audio_cfg = style.get("audio")
    if not isinstance(audio_cfg, dict):
        errors.append(f"{tid}: audio must be an object")
    else:
        for bk in ("defaultMusic", "voiceSync"):
            if not isinstance(audio_cfg.get(bk), bool):
                errors.append(f"{tid}: audio.{bk} must be a boolean")
        sfx = audio_cfg.get("sfx")
        if not isinstance(sfx, list) or not sfx:
            errors.append(f"{tid}: audio.sfx must be a non-empty list")
        else:
            seen_sfx: set[str] = set()
            for item in sfx:
                if not isinstance(item, str) or item not in valid_sfx:
                    errors.append(f"{tid}: invalid audio.sfx cue {item!r}")
                elif item in seen_sfx:
                    errors.append(f"{tid}: duplicate audio.sfx cue {item!r}")
                seen_sfx.add(item)
        if "referenceRmsDbfs" in audio_cfg:
            rms = audio_cfg["referenceRmsDbfs"]
            if not _is_number(rms) or not (-80.0 <= float(rms) <= 0.0):
                errors.append(f"{tid}: invalid audio.referenceRmsDbfs {rms!r}")
        if "referenceQuietRatio" in audio_cfg:
            qr = audio_cfg["referenceQuietRatio"]
            if not _is_number(qr) or not (0.0 <= float(qr) <= 1.0):
                errors.append(f"{tid}: invalid audio.referenceQuietRatio {qr!r}")

    # Cross-check explicit Vietnamese defaults in the main section of references/<file>
    main_md = _main_markdown_section(ref_markdown)
    if dur_val is not None:
        for m in re.finditer(r"Mặc định[^.\n]*?(\d+(?:[.,]\d+)?)\s*(?:giây|s\b)", main_md, re.I):
            md_dur = float(m.group(1).replace(",", "."))
            if abs(md_dur - dur_val) > 1e-6:
                errors.append(f"{tid}: reference default duration ({md_dur}s) conflicts with JSON duration ({dur_val}s)")

    if aspect in VALID_ASPECTS:
        for m in re.finditer(r"(?:Khung\s+)?[Mm]ặc định[^.\n]*?(16:9|9:16)", main_md):
            md_aspect = m.group(1)
            if md_aspect != aspect:
                errors.append(f"{tid}: reference default aspect ({md_aspect}) conflicts with JSON aspect ({aspect})")
        for m in re.finditer(r"[Mm]ặc định[^.\n]*?(1080\s*[×x]\s*1920|1920\s*[×x]\s*1080)", main_md):
            md_aspect = "9:16" if m.group(1).startswith("1080") else "16:9"
            if md_aspect != aspect:
                errors.append(f"{tid}: reference default resolution conflicts with JSON aspect ({aspect})")

    return errors


def validate_catalog(pack_dir: Path, *, expected_count: int = EXPECTED_TEMPLATE_COUNT) -> list[str]:
    """Validate templates.json, styles/*.json, and references/*.md under pack_dir."""
    errors: list[str] = []
    templates_path = pack_dir / "templates.json"
    styles_dir = pack_dir / "styles"
    refs_dir = pack_dir / "references"

    if not templates_path.is_file():
        return [f"Missing templates.json at {templates_path}"]
    try:
        rows = json.loads(templates_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"Unreadable templates.json: {exc}"]

    if not isinstance(rows, list):
        return ["templates.json root must be a list"]

    if len(rows) != expected_count:
        errors.append(f"Expected {expected_count} templates in templates.json, found {len(rows)}")

    seen_ids: set[str] = set()
    for idx, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"templates[{idx}]: entry must be an object")
            continue
        tid = row.get("id")
        ref_file = row.get("file")
        if not isinstance(tid, str) or not SLUG_RE.fullmatch(tid):
            errors.append(f"templates[{idx}]: invalid slug id {tid!r}")
            continue
        if tid in seen_ids:
            errors.append(f"{tid}: duplicate id in templates.json")
            continue
        seen_ids.add(tid)

        if not isinstance(ref_file, str) or not SAFE_MD_RE.fullmatch(ref_file) or tid not in ref_file:
            errors.append(f"{tid}: invalid reference filename {ref_file!r}")
            continue

        style_path = styles_dir / f"{tid}.json"
        if not style_path.is_file():
            errors.append(f"{tid}: missing style JSON {style_path.name}")
            continue
        try:
            style_doc = json.loads(style_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"{tid}: unreadable style JSON: {exc}")
            continue

        ref_path = refs_dir / ref_file
        if not ref_path.is_file():
            errors.append(f"{tid}: missing reference markdown {ref_file}")
            continue
        try:
            ref_md = ref_path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"{tid}: unreadable reference markdown: {exc}")
            continue
        if not ref_md.strip():
            errors.append(f"{tid}: empty reference markdown {ref_file}")
            continue

        errors.extend(validate_style_doc(style_doc, row, ref_md))

    # Check for orphan style JSON files
    if styles_dir.is_dir():
        actual_style_ids = {p.stem for p in styles_dir.glob("*.json")}
        for orphan in sorted(actual_style_ids - seen_ids):
            errors.append(f"{orphan}: orphan style JSON not present in templates.json")

    return errors


def assert_valid_catalog(pack_dir: Path, *, expected_count: int = EXPECTED_TEMPLATE_COUNT) -> None:
    errors = validate_catalog(pack_dir, expected_count=expected_count)
    if errors:
        preview = "\n".join(f"  - {err}" for err in errors[:30])
        more = f"\n  ... and {len(errors) - 30} more" if len(errors) > 30 else ""
        raise StyleValidationError(f"Style validation failed ({len(errors)} error(s)):\n{preview}{more}")


def main() -> int:
    pack_dir = Path(__file__).resolve().parent / "templatevid"
    errors = validate_catalog(pack_dir)
    if errors:
        for err in errors:
            print("ERROR:", err, file=sys.stderr)
        return 1
    print(f"OK {EXPECTED_TEMPLATE_COUNT} styles validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
