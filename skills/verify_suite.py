#!/usr/bin/env python3
"""Unified verification runner for TemplateVid CI, Release, and local checks.

Features:
- Auto-discovers Python unit/integration tests (`skills/test_*.py`) and Node tests
  (`skills/**/*.test.{cjs,js,mjs}`) so newly added tests automatically gate CI & Release.
- Enforces mandatory core test presence (including `test_install.py`) and zero
  unexpected skips (`--max-skips 0` by default).
- Runs lockfile-based dependency setup (`run.py setup` -> `npm ci --ignore-scripts`)
  and offline technical render fixtures when `--with-render` is enabled.
- Writes a privacy-filtered report bundle (`summary.json`, `verify.log`, and optional
  validated fixture preview images) safe for CI artifact upload.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess as sp
import sys
import tempfile
import time
from typing import Any
import zlib

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import packs  # noqa: E402

RENDER_PY_TESTS = frozenset({"test_render_pipeline.py", "test_p1_e2e_render.py"})

REQUIRED_CORE_PY_TESTS = frozenset({
    "test_audio.py",
    "test_edge_voice.py",
    "test_install.py",
    "test_mcp.py",
    "test_p1_audio_loudnorm.py",
    "test_p1_storyboard_thumb.py",
    "test_p1_subtitles.py",
    "test_p2_audio_thumb_pack.py",
    "test_p2_demos.py",
    "test_plugins_mcp.py",
    "test_qa.py",
    "test_sync_metadata.py",
    "test_template_search.py",
    "test_validate_styles.py",
    "test_verify_suite.py",
})

REQUIRED_NODE_TESTS = frozenset({
    "skills/templatevid/scripts/layout.test.cjs",
    "skills/templatevid/scripts/reflow.test.cjs",
})

CORE_TRACKED_FILES: tuple[str, ...] = (
    "package.json",
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".cursor-plugin/plugin.json",
    ".github/workflows/_verify.yml",
    ".github/workflows/mcp-matrix.yml",
    "skills/check.py",
    "skills/sync_metadata.py",
    "skills/test_template_search.py",
    "skills/verify_suite.py",
    "skills/templatevid/demos.json",
    "skills/templatevid/LICENSE",
    "skills/templatevid/LICENSE-TemplateVid.txt",
    "skills/templatevid/THIRD_PARTY_NOTICES.md",
    "skills/templatevid/demos/LICENSE",
    "skills/templatevid/guides/dao-dien.md",
    "skills/templatevid/guides/hook-tieng-viet.md",
    "skills/templatevid/guides/demo-doc-lap-va-kiem-ke.md",
    "skills/templatevid/scripts/demos.py",
    "skills/templatevid/scripts/mcp_launcher.cjs",
    "skills/templatevid/scripts/mcp_server.py",
    "skills/templatevid/scripts/template_search.py",
    "skills/templatevid/scripts/package.json",
    "skills/templatevid/scripts/package-lock.json",
    "skills/templatevid/scripts/subtitles.py",
    "skills/templatevid/scripts/storyboard.py",
    "skills/templatevid/scripts/thumbnail.py",
    "skills/templatevid/scripts/narrate_edge.py",
    "skills/templatevid/scripts/core/runtime/reflow.js",
    "skills/templatevid/scripts/core/runtime/cinema.js",
    "skills/templatevid/scripts/core/runtime/cinema-fx.js",
    "skills/templatevid/scripts/core/runtime/glb-loader.js",
    "skills/templatevid/scripts/core/runtime/primitives.js",
    "skills/templatevid/scripts/core/runtime/shaders.js",
    "skills/templatevid/scripts/core/runtime/sketch-fx.js",
)

SAFE_REPORT_TEXT_EXTS = frozenset({".json", ".log", ".txt"})
SAFE_REPORT_IMAGE_EXTS = frozenset({".jpg", ".jpeg", ".png", ".webp"})
SAFE_IMAGE_NAME_RE = re.compile(
    r"^(?:scene-\d+|thumbnail|contact-sheet(?:-[a-z0-9-]+)?|preview(?:-[a-z0-9-]+)?|frame-\d+)\.(?:jpe?g|png|webp)$",
    re.I,
)
MAX_SAFE_IMAGE_BYTES = 2 * 1024 * 1024
MAX_COLLECTED_IMAGES = 12
PROTECTED_REPORT_TOP_DIRS = frozenset({
    ".git",
    ".agents",
    ".claude",
    ".templatevid",
    "skills",
    "app",
    "docs",
    "video-mau",
    "outputs",
    "dist",
})

_EXTRA_REPORT_SECURITY_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "authorization-bearer",
        re.compile(r"\bBearer\s+(?!<REDACTED_TOKEN>)[A-Za-z0-9._~+/=-]{8,}", re.I),
    ),
    (
        "secret-assignment",
        re.compile(
            r"""(?:"?[A-Za-z0-9_]*(?:API_KEY|APIKEY|ACCESS_KEY|SECRET_KEY|AUTH_TOKEN|ACCESS_TOKEN|PRIVATE_TOKEN|PASSWORD|PASSWD)"?\s*[:=]\s*"?(?!<REDACTED_SECRET>)[A-Za-z0-9._~+/=-]{4,})""",
            re.I,
        ),
    ),
    (
        "email-address",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ),
    (
        "json-escaped-windows-user-path",
        re.compile(r"[A-Za-z]:(?:\\\\)+Users(?:\\\\)+", re.I),
    ),
    (
        "json-escaped-local-project-path",
        re.compile(r"[A-Za-z]:(?:\\\\)+tai_lieu(?:(?:\\\\)|$)", re.I),
    ),
)

_FONT_5X7: dict[str, tuple[str, ...]] = {
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00100", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "11110", "10001", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
}

_TAP_COUNT_RE = re.compile(r"^#\s+(tests|pass|fail|cancelled|skipped|todo)\s+(\d+)\s*$", re.M)
_PY_RESULT_MARKER = "__TV_PY_RESULT_JSON__:"

_PY_SUBPROCESS_HARNESS = r"""
import importlib.util
import io
import json
import os
import sys
import traceback
import unittest
from pathlib import Path

repo_root = Path(sys.argv[1]).resolve(strict=True)
module_paths = [Path(p).resolve(strict=True) for p in sys.argv[2:]]

if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

loader = unittest.TestLoader()
suite = unittest.TestSuite()
load_errors = []
module_counts = {}

for mod_path in module_paths:
    rel = mod_path.relative_to(repo_root).as_posix()
    mod_name = "skills." + mod_path.stem
    try:
        mod_suite = loader.loadTestsFromName(mod_name)
    except Exception:
        load_errors.append({"file": rel, "traceback": traceback.format_exc()})
        module_counts[rel] = 0
        continue
    cnt = mod_suite.countTestCases()
    module_counts[rel] = cnt
    suite.addTests(mod_suite)

runner = unittest.TextTestRunner(stream=sys.stderr, verbosity=2)
res = runner.run(suite)

payload = {
    "tests_run": res.testsRun,
    "failures": [{"test": str(t), "detail": tb} for t, tb in res.failures],
    "errors": [{"test": str(t), "detail": tb} for t, tb in res.errors],
    "skipped": [{"test": str(t), "reason": str(reason)} for t, reason in res.skipped],
    "unexpected_successes": [str(t) for t in res.unexpectedSuccesses],
    "expected_failures": [str(t) for t in res.expectedFailures],
    "load_errors": load_errors,
    "module_counts": module_counts,
    "was_successful": bool(res.wasSuccessful()) and not load_errors,
}
sys.stdout.write("\n__TV_PY_RESULT_JSON__:" + json.dumps(payload, ensure_ascii=False) + "\n")
sys.stdout.flush()
raise SystemExit(0 if payload["was_successful"] else 1)
"""


@dataclass
class StepRecord:
    name: str
    status: str  # "passed" | "failed" | "skipped"
    duration_sec: float
    kind: str = "test"  # "test" (Python/Node tests) | "check" (syntax, metadata, setup, site, git)
    tests_run: int = 0
    passed: int = 0
    failed: int = 0
    errors: int = 0
    skipped: int = 0
    checks_run: int = 0
    checks_passed: int = 0
    checks_failed: int = 0
    discovered: list[str] | None = None
    skip_details: list[dict[str, str]] | None = None
    failure_details: list[str] | None = None


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def discover_python_tests(repo_root: Path) -> tuple[list[Path], list[Path]]:
    """Return (core_py_tests, render_py_tests) sorted by filename."""
    skills_dir = repo_root / "skills"
    all_tests = sorted(
        p for p in skills_dir.glob("test_*.py") if p.is_file() and not p.is_symlink()
    )
    core = [p for p in all_tests if p.name not in RENDER_PY_TESTS]
    render = [p for p in all_tests if p.name in RENDER_PY_TESTS]
    return core, render


def discover_js_syntax_targets(repo_root: Path) -> list[Path]:
    targets: list[Path] = []
    for rel in ("app/ui/app.js", "docs/site.js"):
        p = repo_root / rel
        if p.is_file() and not p.is_symlink():
            targets.append(p)
    scripts_dir = repo_root / "skills" / "templatevid" / "scripts"
    if scripts_dir.is_dir():
        for p in sorted(scripts_dir.rglob("*")):
            if not p.is_file() or p.is_symlink():
                continue
            rel_parts = p.relative_to(scripts_dir).parts
            if any(seg in packs._FORBIDDEN_ZIP_SEGMENTS for seg in rel_parts):
                continue
            if p.suffix.lower() in (".cjs", ".mjs", ".js"):
                targets.append(p)
    return targets


def discover_node_tests(repo_root: Path) -> list[Path]:
    skills_dir = repo_root / "skills"
    found: list[Path] = []
    for p in sorted(skills_dir.rglob("*.test.*")):
        if not p.is_file() or p.is_symlink():
            continue
        if p.suffix.lower() not in (".cjs", ".js", ".mjs"):
            continue
        rel_parts = p.relative_to(skills_dir).parts
        if any(seg in packs._FORBIDDEN_ZIP_SEGMENTS for seg in rel_parts):
            continue
        found.append(p)
    return found


def sanitize_report_text(text: str, *, repo_root: Path = ROOT) -> str:
    """Redact local machine paths (plain & JSON-escaped), usernames, secrets, emails, and media URIs."""
    out = text
    root_resolved = repo_root.resolve()
    variants: list[str] = []
    for raw_v in (
        str(root_resolved),
        root_resolved.as_posix(),
        str(repo_root),
        repo_root.as_posix(),
    ):
        if raw_v:
            variants.append(raw_v)
            escaped = raw_v.replace("\\", "\\\\")
            if escaped != raw_v:
                variants.append(escaped)
    for variant in sorted(set(variants), key=len, reverse=True):
        out = re.sub(re.escape(variant), "<WORKSPACE>", out, flags=re.I)

    out = re.sub(
        r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----[\s\S]*?-----END (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
        "<REDACTED_PRIVATE_KEY>",
        out,
    )
    out = re.sub(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----", "<REDACTED_PRIVATE_KEY>", out)
    out = re.sub(
        r"(\bAuthorization\s*[:=]\s*\"?Bearer\s+)[^\s\"',;}\]]+",
        r"\1<REDACTED_TOKEN>",
        out,
        flags=re.I,
    )
    out = re.sub(
        r"\b(Bearer\s+)(?!<REDACTED_TOKEN>)[A-Za-z0-9._~+/=-]{8,}",
        r"\1<REDACTED_TOKEN>",
        out,
        flags=re.I,
    )
    out = re.sub(
        r"""("?[A-Za-z0-9_]*(?:API_KEY|APIKEY|ACCESS_KEY|SECRET_KEY|AUTH_TOKEN|ACCESS_TOKEN|PRIVATE_TOKEN|PASSWORD|PASSWD)"?\s*[:=]\s*)("[^"]*"|'[^']*'|[^\s,;}\]]+)""",
        lambda m: f'{m.group(1)}"<REDACTED_SECRET>"' if m.group(2).startswith('"') else f"{m.group(1)}<REDACTED_SECRET>",
        out,
        flags=re.I,
    )
    out = re.sub(
        r"\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35})\b",
        "<REDACTED_TOKEN>",
        out,
    )
    out = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "<REDACTED_EMAIL>", out)
    out = re.sub(r"data\s*:\s*(?:audio|video)/[^\s\"'<>)]+", "<REDACTED_MEDIA_URI>", out, flags=re.I)
    out = re.sub(r"[A-Za-z]:(?:\\\\|[\\/])+Users(?:\\\\|[\\/])+[^\\/\s\"'<>]+", "<USER_HOME>", out, flags=re.I)
    out = re.sub(
        r"[A-Za-z]:(?:\\\\|[\\/])+tai_lieu(?:(?:\\\\|[\\/])+[^\\/\s\"'<>]+)*",
        "<LOCAL_PROJECT>",
        out,
        flags=re.I,
    )
    out = re.sub(r"/(?:Users|home)/[A-Za-z0-9._-]+", "<USER_HOME>", out)

    home_user = Path.home().name.strip()
    if len(home_user) >= 4 and home_user.lower() not in packs._GENERIC_USERNAMES:
        out = re.sub(
            rf"(?<![A-Za-z0-9]){re.escape(home_user)}(?![A-Za-z0-9])",
            "<USER>",
            out,
            flags=re.I,
        )
    elif len(home_user) >= 3:
        out = re.sub(
            rf"(?:\\\\|[\\/]|~){re.escape(home_user)}(?=(?:\\\\|[\\/])|$)",
            "/<USER>",
            out,
            flags=re.I,
        )
    return out


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def generate_summary_png(summary: dict[str, Any]) -> bytes:
    """Render a deterministic, numeric-only diagnostic PNG card (zero paths, zero external images)."""
    width, height = 460, 176
    bg = (15, 23, 42)
    header = (22, 163, 74) if summary.get("ok") else (220, 38, 38)
    fg = (241, 245, 249)
    muted = (148, 163, 184)

    buf = bytearray(width * height * 3)
    for y in range(height):
        row_col = header if y < 38 else bg
        r, g, b = row_col
        row_off = y * width * 3
        for x in range(width):
            i = row_off + x * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b

    def draw_text(text: str, x0: int, y0: int, color: tuple[int, int, int], scale: int = 2) -> None:
        cx = x0
        for ch in text.upper():
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        for sy in range(scale):
                            py = y0 + gy * scale + sy
                            if not (0 <= py < height):
                                continue
                            for sx in range(scale):
                                px = cx + gx * scale + sx
                                if 0 <= px < width:
                                    idx = (py * width + px) * 3
                                    buf[idx] = color[0]
                                    buf[idx + 1] = color[1]
                                    buf[idx + 2] = color[2]
            cx += 6 * scale

    t = summary.get("totals") or {}
    status_line = "TEMPLATEVID VERIFY: OK" if summary.get("ok") else "TEMPLATEVID VERIFY: FAILED"
    draw_text(status_line, 18, 12, fg, scale=2)
    draw_text(
        f"TESTS: {int(t.get('tests_run', 0))}  PASS: {int(t.get('passed', 0))}  SKIP: {int(t.get('skipped', 0))}",
        18,
        54,
        fg,
        scale=2,
    )
    draw_text(
        f"TFAIL: {int(t.get('failed', 0))}  ERR: {int(t.get('errors', 0))}",
        18,
        82,
        fg,
        scale=2,
    )
    draw_text(
        f"CHECKS: {int(t.get('checks_run', 0))}  PASS: {int(t.get('checks_passed', 0))}  FAIL: {int(t.get('checks_failed', 0))}",
        18,
        110,
        fg,
        scale=2,
    )
    draw_text(
        f"STEPS: {int(t.get('steps', 0))}  TIME: {float(summary.get('duration_sec', 0.0)):.1f}S",
        18,
        142,
        muted,
        scale=2,
    )

    raw_rows = bytearray()
    stride = width * 3
    for y in range(height):
        raw_rows.append(0)
        raw_rows.extend(buf[y * stride : (y + 1) * stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    return b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")


def validate_report_dir_target(report_dir: Path, *, repo_root: Path = ROOT) -> Path:
    """Validate report output directory strictly without deleting any existing files."""
    if not str(report_dir).strip() or ".." in report_dir.parts:
        raise ValueError(f"Unsafe report directory path (traversal/empty): {report_dir}")

    abs_raw = report_dir if report_dir.is_absolute() else (Path.cwd() / report_dir)
    # Reject symlinks and Windows reparse points/junctions anywhere along existing path segments
    cur = Path(abs_raw.anchor) if abs_raw.anchor else Path(".")
    for part in abs_raw.parts[1:] if abs_raw.anchor else abs_raw.parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"Refusing symlink in report directory path: {cur.name}")
        if sys.platform == "win32" and cur.exists():
            try:
                attrs = getattr(cur.lstat(), "st_file_attributes", 0)
            except OSError:
                attrs = 0
            if attrs & 0x400:  # FILE_ATTRIBUTE_REPARSE_POINT (junction/symlink)
                raise ValueError(f"Refusing reparse point/junction in report directory path: {cur.name}")

    resolved = abs_raw.resolve(strict=False)
    repo_resolved = repo_root.resolve(strict=True)
    home_resolved = Path.home().resolve(strict=False)

    if resolved == resolved.parent:
        raise ValueError("Refusing filesystem root as report directory")
    if resolved == home_resolved:
        raise ValueError("Refusing user home directory as report directory")
    if resolved == repo_resolved or repo_resolved.is_relative_to(resolved):
        raise ValueError("Refusing repository root or ancestor as report directory")
    if resolved.is_relative_to(repo_resolved):
        rel = resolved.relative_to(repo_resolved)
        if rel.parts and rel.parts[0] in PROTECTED_REPORT_TOP_DIRS:
            raise ValueError(f"Refusing protected repository directory as report target: {rel.parts[0]}")

    if resolved.exists():
        if not resolved.is_dir():
            raise ValueError("Report target exists and is not a directory")
        if any(resolved.iterdir()):
            raise ValueError("Refusing to write into non-empty report directory (existing files preserved)")

    return resolved


def _is_valid_image_bytes(suffix: str, data: bytes) -> bool:
    if not data or len(data) > MAX_SAFE_IMAGE_BYTES:
        return False
    suf = suffix.lower()
    if suf in (".jpg", ".jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    if suf == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if suf == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def collect_safe_preview_images(source_dir: Path, report_dir: Path) -> list[str]:
    """Copy only validated technical preview images (no private folders or arbitrary binaries)."""
    if not source_dir.is_dir() or source_dir.is_symlink():
        return []
    src_resolved = source_dir.resolve(strict=True)
    img_out = report_dir / "images"
    collected: list[str] = []

    for p in sorted(src_resolved.rglob("*")):
        if len(collected) >= MAX_COLLECTED_IMAGES:
            break
        if not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(src_resolved)
        if any(seg in packs._FORBIDDEN_ZIP_SEGMENTS for seg in rel.parts):
            continue
        if p.suffix.lower() not in SAFE_REPORT_IMAGE_EXTS:
            continue
        if not SAFE_IMAGE_NAME_RE.fullmatch(p.name):
            continue
        resolved = p.resolve(strict=True)
        if not resolved.is_relative_to(src_resolved):
            continue
        raw = resolved.read_bytes()
        if not _is_valid_image_bytes(p.suffix, raw):
            continue
        img_out.mkdir(parents=True, exist_ok=True)
        safe_name = f"{len(collected) + 1:02d}-{p.name}"
        (img_out / safe_name).write_bytes(raw)
        collected.append(f"images/{safe_name}")
    return collected


def assert_safe_report_dir(report_dir: Path) -> None:
    """Verify every file in report_dir is safe for public CI artifact upload."""
    if not report_dir.is_dir() or report_dir.is_symlink():
        raise ValueError(f"Invalid report directory: {report_dir}")
    base = report_dir.resolve(strict=True)
    home_user = Path.home().name.strip()
    user_path_pat = (
        re.compile(rf"(?:[\\/]|~){re.escape(home_user)}(?:[\\/]|$)", re.I)
        if len(home_user) >= 3
        else None
    )
    user_word_pat = (
        re.compile(rf"(?<![A-Za-z0-9]){re.escape(home_user)}(?![A-Za-z0-9])", re.I)
        if len(home_user) >= 4 and home_user.lower() not in packs._GENERIC_USERNAMES
        else None
    )

    for p in sorted(base.rglob("*")):
        if p.is_symlink():
            raise ValueError(f"Symlink forbidden in CI report dir: {p.name}")
        if not p.is_file():
            continue
        rel = p.relative_to(base)
        for part in rel.parts:
            if part in packs._FORBIDDEN_ZIP_SEGMENTS or part == ".env" or part.startswith(".env."):
                raise ValueError(f"Forbidden segment in CI report dir: {rel.as_posix()}")
            if part in packs._FORBIDDEN_CREDENTIAL_NAMES:
                raise ValueError(f"Forbidden credential filename in CI report dir: {rel.as_posix()}")

        suf = p.suffix.lower()
        if suf in SAFE_REPORT_IMAGE_EXTS:
            raw = p.read_bytes()
            if not _is_valid_image_bytes(suf, raw):
                raise ValueError(f"Invalid or oversized image in CI report dir: {rel.as_posix()}")
            continue
        if suf not in SAFE_REPORT_TEXT_EXTS:
            raise ValueError(f"Unsupported file extension in CI report dir: {rel.as_posix()}")

        text = p.read_text(encoding="utf-8")
        for rule_name, pattern in (*packs._TEXT_SECURITY_RULES, *_EXTRA_REPORT_SECURITY_RULES):
            if pattern.search(text):
                raise ValueError(f"Unsanitized content ({rule_name}) in CI report file: {rel.as_posix()}")
        if (user_path_pat and user_path_pat.search(text)) or (user_word_pat and user_word_pat.search(text)):
            raise ValueError(f"Unsanitized username in CI report file: {rel.as_posix()}")


def parse_node_tap_counts(tap_output: str) -> dict[str, int]:
    counts = {
        "tests": 0,
        "pass": 0,
        "fail": 0,
        "cancelled": 0,
        "skipped": 0,
        "todo": 0,
    }
    matches = _TAP_COUNT_RE.findall(tap_output)
    if not matches:
        return counts
    for key, val in matches:
        counts[key] = int(val)
    return counts


def _run_subprocess(
    cmd: list[str],
    *,
    cwd: Path,
    env: dict[str, str] | None = None,
) -> tuple[int, str, str, float]:
    t0 = time.monotonic()
    res = sp.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return res.returncode, res.stdout, res.stderr, round(time.monotonic() - t0, 3)


def _step_git_tracked(repo_root: Path, log_chunks: list[str]) -> StepRecord:
    t0 = time.monotonic()
    if not (repo_root / ".git").exists():
        return StepRecord(
            name="git_tracked_guard",
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            kind="check",
            checks_run=1,
            checks_failed=1,
            failure_details=["--check-git-tracked requested but .git directory is absent"],
        )
    rc, out, err, dur = _run_subprocess(["git", "ls-files"], cwd=repo_root)
    log_chunks.append(f"=== git_tracked_guard (rc={rc}) ===\n{err}")
    if rc != 0:
        return StepRecord(
            name="git_tracked_guard",
            status="failed",
            duration_sec=dur,
            kind="check",
            checks_run=1,
            checks_failed=1,
            failure_details=[f"git ls-files failed (rc={rc})"],
        )
    tracked = set(out.splitlines())
    missing = [rel for rel in CORE_TRACKED_FILES if rel not in tracked]
    if missing:
        return StepRecord(
            name="git_tracked_guard",
            status="failed",
            duration_sec=dur,
            kind="check",
            checks_run=len(CORE_TRACKED_FILES),
            checks_passed=len(CORE_TRACKED_FILES) - len(missing),
            checks_failed=len(missing),
            failure_details=[f"Untracked required core files: {missing}"],
        )
    return StepRecord(
        name="git_tracked_guard",
        status="passed",
        duration_sec=dur,
        kind="check",
        checks_run=len(CORE_TRACKED_FILES),
        checks_passed=len(CORE_TRACKED_FILES),
    )


def _step_simple_cmd(
    name: str,
    cmd: list[str],
    repo_root: Path,
    log_chunks: list[str],
    env: dict[str, str] | None = None,
) -> StepRecord:
    rc, out, err, dur = _run_subprocess(cmd, cwd=repo_root, env=env)
    log_chunks.append(f"=== {name} (rc={rc}, {dur}s) ===\n{out}\n{err}")
    if rc != 0:
        excerpt = (err or out).strip().splitlines()[-12:]
        return StepRecord(
            name=name,
            status="failed",
            duration_sec=dur,
            kind="check",
            checks_run=1,
            checks_failed=1,
            failure_details=["\n".join(excerpt) or f"exit code {rc}"],
        )
    return StepRecord(
        name=name,
        status="passed",
        duration_sec=dur,
        kind="check",
        checks_run=1,
        checks_passed=1,
    )


def _step_js_syntax(repo_root: Path, log_chunks: list[str]) -> StepRecord:
    t0 = time.monotonic()
    node_bin = shutil.which("node")
    if not node_bin:
        return StepRecord(
            name="js_syntax",
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            kind="check",
            checks_run=1,
            checks_failed=1,
            failure_details=["Node.js (`node`) not found on PATH"],
        )
    targets = discover_js_syntax_targets(repo_root)
    rel_list = [p.relative_to(repo_root).as_posix() for p in targets]
    if not targets:
        return StepRecord(
            name="js_syntax",
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            kind="check",
            checks_run=1,
            checks_failed=1,
            discovered=[],
            failure_details=["No JavaScript files discovered for syntax check"],
        )
    failures: list[str] = []
    for p in targets:
        rc, out, err, _ = _run_subprocess([node_bin, "--check", str(p)], cwd=repo_root)
        if rc != 0:
            failures.append(f"{p.relative_to(repo_root).as_posix()}: {(err or out).strip()}")
    dur = round(time.monotonic() - t0, 3)
    log_chunks.append(f"=== js_syntax ({len(targets)} files, failures={len(failures)}, {dur}s) ===\n" + "\n".join(failures))
    return StepRecord(
        name="js_syntax",
        status="passed" if not failures else "failed",
        duration_sec=dur,
        kind="check",
        checks_run=len(targets),
        checks_passed=len(targets) - len(failures),
        checks_failed=len(failures),
        discovered=rel_list,
        failure_details=failures or None,
    )


def _step_node_tests(
    repo_root: Path,
    log_chunks: list[str],
    *,
    max_skips: int,
    require_floor: bool = True,
) -> StepRecord:
    t0 = time.monotonic()
    node_bin = shutil.which("node")
    if not node_bin:
        return StepRecord(
            name="node_tests",
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            failed=1,
            failure_details=["Node.js (`node`) not found on PATH"],
        )
    test_files = discover_node_tests(repo_root)
    rel_list = [p.relative_to(repo_root).as_posix() for p in test_files]
    failures: list[str] = []

    if require_floor:
        missing_floor = sorted(REQUIRED_NODE_TESTS - set(rel_list))
        if missing_floor:
            failures.append(f"Missing mandatory Node test files: {missing_floor}")
    if not test_files:
        failures.append("No Node test files (*.test.cjs/js/mjs) discovered under skills/")
        return StepRecord(
            name="node_tests",
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            failed=1,
            discovered=rel_list,
            failure_details=failures,
        )

    rc, out, err, dur = _run_subprocess(
        [node_bin, "--test", "--test-reporter=tap", *[str(p) for p in test_files]],
        cwd=repo_root,
    )
    log_chunks.append(f"=== node_tests (rc={rc}, files={len(test_files)}, {dur}s) ===\n{out}\n{err}")
    counts = parse_node_tap_counts(out)

    if rc != 0:
        failures.append(f"node --test exited with code {rc}")
    if counts["tests"] <= 0:
        failures.append("node --test reported 0 executed tests")
    if counts["fail"] > 0 or counts["cancelled"] > 0:
        failures.append(f"node --test failures={counts['fail']}, cancelled={counts['cancelled']}")
    if counts["skipped"] > max_skips:
        failures.append(f"Unexpected Node test skips: {counts['skipped']} (max allowed: {max_skips})")
    if counts["todo"] > max_skips:
        failures.append(f"Unexpected Node todo tests: {counts['todo']} (max allowed: {max_skips})")

    return StepRecord(
        name="node_tests",
        status="passed" if not failures else "failed",
        duration_sec=dur,
        tests_run=counts["tests"],
        passed=counts["pass"],
        failed=counts["fail"] + counts["cancelled"] + (1 if rc != 0 and counts["fail"] == 0 else 0),
        skipped=counts["skipped"],
        discovered=rel_list,
        failure_details=failures or None,
    )


def _step_python_tests(
    name: str,
    test_files: list[Path],
    repo_root: Path,
    log_chunks: list[str],
    *,
    max_skips: int,
    required_names: frozenset[str] = frozenset(),
    env: dict[str, str] | None = None,
) -> StepRecord:
    t0 = time.monotonic()
    rel_list = [p.relative_to(repo_root).as_posix() for p in test_files]
    failures: list[str] = []

    found_names = {p.name for p in test_files}
    missing_req = sorted(required_names - found_names)
    if missing_req:
        failures.append(f"Missing mandatory Python test files: {missing_req}")
    if not test_files:
        failures.append(f"No Python test files discovered for step '{name}'")
        return StepRecord(
            name=name,
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            failed=1,
            discovered=rel_list,
            failure_details=failures,
        )

    rc, out, err, dur = _run_subprocess(
        [sys.executable, "-B", "-X", "utf8", "-c", _PY_SUBPROCESS_HARNESS, str(repo_root), *[str(p) for p in test_files]],
        cwd=repo_root,
        env=env,
    )
    log_chunks.append(f"=== {name} (rc={rc}, files={len(test_files)}, {dur}s) ===\n{err}\n{out}")

    parsed: dict[str, Any] | None = None
    for line in reversed(out.splitlines()):
        if line.startswith(_PY_RESULT_MARKER):
            try:
                parsed = json.loads(line[len(_PY_RESULT_MARKER):])
            except json.JSONDecodeError:
                parsed = None
            break

    if parsed is None:
        failures.append(f"Could not parse Python unittest JSON summary (rc={rc})")
        return StepRecord(
            name=name,
            status="failed",
            duration_sec=dur,
            failed=1,
            discovered=rel_list,
            failure_details=failures,
        )

    tests_run = int(parsed.get("tests_run", 0))
    py_failures = parsed.get("failures") or []
    py_errors = parsed.get("errors") or []
    py_skipped = parsed.get("skipped") or []
    py_unexp = parsed.get("unexpected_successes") or []
    load_errors = parsed.get("load_errors") or []
    module_counts = parsed.get("module_counts") or {}

    if tests_run <= 0:
        failures.append(f"Step '{name}' executed 0 Python tests")
    empty_modules = [m for m, cnt in module_counts.items() if cnt == 0]
    if empty_modules:
        failures.append(f"Discovered test module(s) with 0 tests: {empty_modules}")
    if load_errors:
        for le in load_errors:
            failures.append(f"Load error in {le['file']}: {le['traceback'].strip().splitlines()[-1]}")
    for item in py_failures:
        failures.append(f"FAIL {item['test']}: {item['detail'].strip().splitlines()[-1]}")
    for item in py_errors:
        failures.append(f"ERROR {item['test']}: {item['detail'].strip().splitlines()[-1]}")
    for item in py_unexp:
        failures.append(f"UNEXPECTED_SUCCESS {item}")
    if len(py_skipped) > max_skips:
        reasons = "; ".join(f"{s['test']} ({s['reason']})" for s in py_skipped[:8])
        failures.append(f"Unexpected Python skips: {len(py_skipped)} (max allowed: {max_skips}): {reasons}")
    if rc != 0 and not failures:
        failures.append(f"Python test harness exited with code {rc}")

    passed = max(0, tests_run - len(py_failures) - len(py_errors) - len(py_skipped) - len(py_unexp))
    return StepRecord(
        name=name,
        status="passed" if not failures else "failed",
        duration_sec=dur,
        tests_run=tests_run,
        passed=passed,
        failed=len(py_failures) + len(py_unexp),
        errors=len(py_errors) + len(load_errors),
        skipped=len(py_skipped),
        discovered=rel_list,
        skip_details=py_skipped or None,
        failure_details=failures or None,
    )


def _step_lockfile_setup(repo_root: Path, log_chunks: list[str], env: dict[str, str] | None = None) -> StepRecord:
    t0 = time.monotonic()
    scripts_dir = repo_root / "skills" / "templatevid" / "scripts"
    lock_src = scripts_dir / "package-lock.json"
    pkg_src = scripts_dir / "package.json"
    if not lock_src.is_file() or not pkg_src.is_file():
        return StepRecord(
            name="lockfile_setup",
            status="failed",
            duration_sec=round(time.monotonic() - t0, 3),
            kind="check",
            checks_run=1,
            checks_failed=1,
            failure_details=["Missing skills/templatevid/scripts/package.json or package-lock.json"],
        )
    rec = _step_simple_cmd(
        "lockfile_setup",
        [sys.executable, "-B", "-X", "utf8", str(scripts_dir / "run.py"), "setup"],
        repo_root,
        log_chunks,
        env=env,
    )
    if rec.status != "passed":
        return rec
    lock_dst = repo_root / ".templatevid" / "package-lock.json"
    if not lock_dst.is_file() or lock_dst.read_bytes() != lock_src.read_bytes():
        return StepRecord(
            name="lockfile_setup",
            status="failed",
            duration_sec=rec.duration_sec,
            kind="check",
            checks_run=1,
            checks_failed=1,
            failure_details=[".templatevid/package-lock.json missing or drifted from scripts/package-lock.json"],
        )
    return rec


def _step_build_site(repo_root: Path, log_chunks: list[str], *, preserve_existing_dist: bool = True) -> StepRecord:
    dist_dir = repo_root / "dist"
    if dist_dir.exists():
        if preserve_existing_dist:
            return StepRecord(
                name="build_site",
                status="failed",
                duration_sec=0.0,
                kind="check",
                checks_run=1,
                checks_failed=1,
                failure_details=["dist/ already exists before build_site.py; clean or use a fresh clone"],
            )
    return _step_simple_cmd(
        "build_site",
        [sys.executable, "-B", "-X", "utf8", str(repo_root / "skills" / "build_site.py")],
        repo_root,
        log_chunks,
    )


def run_verification(
    *,
    repo_root: Path = ROOT,
    only: str = "all",
    with_render: bool = False,
    with_site: bool = False,
    check_git_tracked: bool = False,
    max_skips: int = 0,
    report_dir: Path | None = None,
    collect_images_from: Path | None = None,
    temp_dir: Path | None = None,
    keep_dist: bool = False,
) -> dict[str, Any]:
    """Execute the unified verification suite and optionally emit a sanitized report bundle."""
    repo_root = repo_root.resolve(strict=True)
    validated_report_dir: Path | None = None
    if report_dir is not None:
        validated_report_dir = validate_report_dir_target(report_dir, repo_root=repo_root)
    t_start = time.monotonic()
    steps: list[StepRecord] = []
    log_chunks: list[str] = []

    run_env = dict(os.environ)
    if temp_dir is not None:
        temp_dir.mkdir(parents=True, exist_ok=True)
        resolved_tmp = str(temp_dir.resolve())
        run_env["TMP"] = resolved_tmp
        run_env["TEMP"] = resolved_tmp
        run_env["TMPDIR"] = resolved_tmp

    if only in ("all", "meta"):
        if check_git_tracked:
            steps.append(_step_git_tracked(repo_root, log_chunks))
        steps.append(
            _step_simple_cmd(
                "sync_metadata_check",
                [sys.executable, "-B", "-X", "utf8", str(repo_root / "skills" / "sync_metadata.py"), "--check"],
                repo_root,
                log_chunks,
                env=run_env,
            )
        )
        steps.append(
            _step_simple_cmd(
                "skills_check",
                [sys.executable, "-B", "-X", "utf8", str(repo_root / "skills" / "check.py")],
                repo_root,
                log_chunks,
                env=run_env,
            )
        )

    if only in ("all", "js"):
        steps.append(_step_js_syntax(repo_root, log_chunks))
        steps.append(_step_node_tests(repo_root, log_chunks, max_skips=max_skips))

    core_py_tests, render_py_tests = discover_python_tests(repo_root)
    if only in ("all", "python"):
        steps.append(
            _step_python_tests(
                "python_core_tests",
                core_py_tests,
                repo_root,
                log_chunks,
                max_skips=max_skips,
                required_names=REQUIRED_CORE_PY_TESTS,
                env=run_env,
            )
        )

    if with_render and only in ("all", "render"):
        setup_rec = _step_lockfile_setup(repo_root, log_chunks, env=run_env)
        steps.append(setup_rec)
        if setup_rec.status == "passed":
            steps.append(
                _step_python_tests(
                    "python_render_fixtures",
                    render_py_tests,
                    repo_root,
                    log_chunks,
                    max_skips=max_skips,
                    required_names=RENDER_PY_TESTS,
                    env=run_env,
                )
            )

    if with_site and only in ("all", "site"):
        dist_path = repo_root / "dist"
        existed_before = dist_path.exists()
        site_rec = _step_build_site(repo_root, log_chunks)
        steps.append(site_rec)
        if not keep_dist and not existed_before and dist_path.is_dir():
            shutil.rmtree(dist_path, ignore_errors=True)

    test_steps = [s for s in steps if s.kind == "test"]
    check_steps = [s for s in steps if s.kind == "check"]
    total_tests = sum(s.tests_run for s in test_steps)
    total_passed = sum(s.passed for s in test_steps)
    total_failed = sum(s.failed for s in test_steps)
    total_errors = sum(s.errors for s in test_steps)
    total_skipped = sum(s.skipped for s in test_steps)
    total_checks = sum(s.checks_run for s in check_steps)
    total_checks_passed = sum(s.checks_passed for s in check_steps)
    total_checks_failed = sum(s.checks_failed for s in check_steps)

    has_work = (total_tests > 0) if test_steps else (total_checks > 0)
    overall_ok = (
        bool(steps)
        and all(s.status == "passed" for s in steps)
        and has_work
        and total_checks_failed == 0
        and total_skipped <= max_skips
    )

    summary: dict[str, Any] = {
        "ok": overall_ok,
        "platform": platform.system(),
        "python": platform.python_version(),
        "only": only,
        "with_render": with_render,
        "with_site": with_site,
        "max_skips": max_skips,
        "duration_sec": round(time.monotonic() - t_start, 3),
        "totals": {
            "steps": len(steps),
            "steps_failed": sum(1 for s in steps if s.status != "passed"),
            "tests_run": total_tests,
            "passed": total_passed,
            "failed": total_failed,
            "errors": total_errors,
            "skipped": total_skipped,
            "checks_run": total_checks,
            "checks_passed": total_checks_passed,
            "checks_failed": total_checks_failed,
        },
        "steps": [
            {
                **asdict(s),
                "failure_details": (
                    [sanitize_report_text(d, repo_root=repo_root) for d in s.failure_details]
                    if s.failure_details
                    else None
                ),
                "skip_details": (
                    [
                        {
                            "test": sanitize_report_text(item["test"], repo_root=repo_root),
                            "reason": sanitize_report_text(item["reason"], repo_root=repo_root),
                        }
                        for item in s.skip_details
                    ]
                    if s.skip_details
                    else None
                ),
            }
            for s in steps
        ],
        "collected_images": [],
    }

    if validated_report_dir is not None:
        stage_parent = temp_dir.resolve() if temp_dir is not None else None
        with tempfile.TemporaryDirectory(prefix="tv-report-stage-", dir=stage_parent) as stage_raw:
            stage_dir = Path(stage_raw).resolve(strict=True)
            img_dir = stage_dir / "images"
            img_dir.mkdir(parents=True, exist_ok=True)
            (img_dir / "verify-summary.png").write_bytes(generate_summary_png(summary))
            collected_imgs = ["images/verify-summary.png"]
            if collect_images_from is not None:
                collected_imgs.extend(collect_safe_preview_images(collect_images_from, stage_dir))
            summary["collected_images"] = collected_imgs

            raw_log = "\n".join(log_chunks)
            safe_log = sanitize_report_text(raw_log, repo_root=repo_root)
            (stage_dir / "verify.log").write_text(safe_log, encoding="utf-8", newline="\n")
            safe_json = sanitize_report_text(
                json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                repo_root=repo_root,
            )
            (stage_dir / "summary.json").write_text(safe_json, encoding="utf-8", newline="\n")

            # Verify staged bundle BEFORE writing anything to validated_report_dir
            assert_safe_report_dir(stage_dir)

            validated_report_dir.mkdir(parents=True, exist_ok=True)
            for staged_file in sorted(stage_dir.rglob("*")):
                if not staged_file.is_file():
                    continue
                rel_p = staged_file.relative_to(stage_dir)
                dst_file = validated_report_dir / rel_p
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(staged_file, dst_file)

    return summary


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Unified TemplateVid verification suite for CI & Release.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root to verify.")
    parser.add_argument(
        "--only",
        choices=("all", "meta", "js", "python", "render", "site"),
        default="all",
        help="Run a specific subset or the full suite (default: all).",
    )
    parser.add_argument("--with-render", action="store_true", help="Run lockfile setup + offline render fixtures.")
    parser.add_argument("--with-site", action="store_true", help="Run public gallery build (`skills/build_site.py`).")
    parser.add_argument("--keep-dist", action="store_true", help="Keep generated dist/ after --with-site.")
    parser.add_argument("--check-git-tracked", action="store_true", help="Enforce clean-clone git ls-files check.")
    parser.add_argument("--max-skips", type=int, default=0, help="Maximum allowed skipped tests (default: 0).")
    parser.add_argument("--report-dir", type=Path, default=None, help="Directory to write sanitized CI report bundle.")
    parser.add_argument(
        "--collect-images-from",
        type=Path,
        default=None,
        help="Optional fixture directory to collect validated safe preview images into report-dir/images/.",
    )
    parser.add_argument("--temp-dir", type=Path, default=None, help="Optional isolated TEMP/TMP/TMPDIR for child tests.")
    args = parser.parse_args(argv)

    try:
        summary = run_verification(
            repo_root=args.root,
            only=args.only,
            with_render=args.with_render,
            with_site=args.with_site,
            check_git_tracked=args.check_git_tracked,
            max_skips=args.max_skips,
            report_dir=args.report_dir,
            collect_images_from=args.collect_images_from,
            temp_dir=args.temp_dir,
            keep_dist=args.keep_dist,
        )
    except ValueError as exc:
        safe_err = sanitize_report_text(str(exc), repo_root=args.root.resolve(strict=False))
        sys.stderr.write(f"VERIFY=ERROR {safe_err}\n")
        return 2

    t = summary["totals"]
    status_tag = "VERIFY=OK" if summary["ok"] else "VERIFY=FAILED"
    print(
        f"{status_tag} steps={t['steps']} (failed={t['steps_failed']}) "
        f"tests={t['tests_run']} (pass={t['passed']}, fail={t['failed']}, err={t['errors']}, skip={t['skipped']}) "
        f"checks={t['checks_run']} (pass={t['checks_passed']}, fail={t['checks_failed']}) "
        f"duration={summary['duration_sec']}s"
    )
    for step in summary["steps"]:
        if step.get("kind") == "check":
            print(
                f"  - {step['name']}: {step['status']} "
                f"(checks={step['checks_run']}, pass={step['checks_passed']}, fail={step['checks_failed']}, "
                f"{step['duration_sec']}s)"
            )
        else:
            print(
                f"  - {step['name']}: {step['status']} "
                f"(tests={step['tests_run']}, pass={step['passed']}, fail={step['failed']}, "
                f"err={step['errors']}, skip={step['skipped']}, {step['duration_sec']}s)"
            )
        if step.get("failure_details"):
            for detail in step["failure_details"][:5]:
                print(f"      ! {sanitize_report_text(detail, repo_root=args.root.resolve(strict=False))}")

    return 0 if summary["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
