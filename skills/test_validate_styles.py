#!/usr/bin/env python3
"""Positive and negative tests for TemplateVid style catalog validator."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent
PACK_DIR = SKILLS_DIR / "templatevid"
if str(SKILLS_DIR) not in sys.path:
    sys.path.insert(0, str(SKILLS_DIR))

import validate_styles as vs  # noqa: E402


def _make_valid_fixture() -> tuple[dict, dict, str]:
    row = {
        "id": "demo-style",
        "name": "Demo Style",
        "group": "Thử nghiệm",
        "file": "demo-style.md",
    }
    style = {
        "id": "demo-style",
        "name": "Demo Style",
        "group": "Thử nghiệm",
        "file": "demo-style.md",
        "source": "vidai",
        "aspect": "9:16",
        "fps": 30,
        "duration": 30,
        "referenceDuration": 45.2,
        "renderer": "canvas2d",
        "palette": {
            "background": "#101820",
            "surface": "#1c2836",
            "text": "#f8fafc",
            "accent": "#f2aa4c",
            "swatches": ["#101820", "#1c2836", "#f2aa4c", "#f8fafc"],
        },
        "typography": {
            "fontFamily": '"Segoe UI", Arial, sans-serif',
            "titleWeight": 700,
            "captionWeight": 600,
            "maxLines": 2,
        },
        "pacing": {
            "beats": [0.0, 10.0, 20.0],
            "sceneCount": 3,
            "transition": "smooth",
        },
        "audio": {
            "defaultMusic": False,
            "voiceSync": True,
            "sfx": ["paper", "pop"],
            "referenceRmsDbfs": -19.2,
            "referenceQuietRatio": 0.2,
        },
        "summary": "Mẫu kiểm thử hợp lệ.",
    }
    md = "Mặc định tiếng Việt, dọc 9:16, 30 giây.\n\n## Dữ liệu đối chiếu ngoại tuyến\nMẫu dài 45.2 giây.\n"
    return row, style, md


class TestValidateStyles(unittest.TestCase):
    def test_live_catalog_passes_and_san_khau_giay_reconciled(self) -> None:
        errors = vs.validate_catalog(PACK_DIR)
        self.assertEqual(errors, [], "\n".join(errors[:20]))

        meta = json.loads((PACK_DIR / "templates.json").read_text(encoding="utf-8-sig"))
        aspects = {"16:9": 0, "9:16": 0}
        for r in meta:
            s = json.loads((PACK_DIR / "styles" / f"{r['id']}.json").read_text(encoding="utf-8-sig"))
            aspects[s["aspect"]] += 1
            self.assertEqual(s["pacing"]["beats"][0], 0.0, r["id"])
            self.assertEqual(s["pacing"]["sceneCount"], len(s["pacing"]["beats"]), r["id"])
        self.assertEqual(aspects, {"16:9": 50, "9:16": 189})

        skg = json.loads((PACK_DIR / "styles" / "san-khau-giay.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(skg["duration"], 30)
        self.assertEqual(skg["referenceDuration"], 69.37)
        self.assertEqual(skg["aspect"], "9:16")
        self.assertEqual(skg["fps"], 30)
        self.assertEqual(skg["pacing"]["beats"][0], 0.0)
        self.assertEqual(skg["pacing"]["sceneCount"], len(skg["pacing"]["beats"]))
        self.assertEqual(skg["palette"]["accent"], "#0c0402")

        skg_md = (PACK_DIR / "references" / "vidai-san-khau-giay.md").read_text(encoding="utf-8-sig")
        self.assertIn("Mặc định tiếng Việt, dọc 9:16, 30 giây.", skg_md)
        self.assertNotIn("Mặc định tiếng Việt, dọc 9:16, 60 giây.", skg_md)
        self.assertIn("69,37 giây", skg_md)

    def test_valid_fixture_has_no_errors(self) -> None:
        row, style, md = _make_valid_fixture()
        self.assertEqual(vs.validate_style_doc(style, row, md), [])

    def test_negative_identity_and_catalog_structure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = Path(tmp)
            (pack / "styles").mkdir()
            (pack / "references").mkdir()
            row, style, md = _make_valid_fixture()

            # Duplicate id + missing reference + orphan style JSON
            row_dup = copy.deepcopy(row)
            row_missing = {"id": "missing-ref", "name": "Missing", "group": "G", "file": "missing-ref.md"}
            (pack / "templates.json").write_text(json.dumps([row, row_dup, row_missing]), encoding="utf-8")
            (pack / "styles" / "demo-style.json").write_text(json.dumps(style), encoding="utf-8")
            (pack / "styles" / "orphan-style.json").write_text(json.dumps(style), encoding="utf-8")
            bad_style = copy.deepcopy(style)
            bad_style["id"] = "missing-ref"
            bad_style["file"] = "missing-ref.md"
            (pack / "styles" / "missing-ref.json").write_text(json.dumps(bad_style), encoding="utf-8")
            (pack / "references" / "demo-style.md").write_text(md, encoding="utf-8")

            errs = "\n".join(vs.validate_catalog(pack, expected_count=3))
            self.assertIn("duplicate id", errs)
            self.assertIn("missing reference markdown", errs)
            self.assertIn("orphan style JSON", errs)

        row, style, md = _make_valid_fixture()
        s_bad = copy.deepcopy(style)
        s_bad["file"] = "other.md"
        self.assertTrue(any("file" in e for e in vs.validate_style_doc(s_bad, row, md)))

    def test_negative_markdown_default_conflicts(self) -> None:
        row, style, _ = _make_valid_fixture()
        errs_dur = vs.validate_style_doc(style, row, "Mặc định tiếng Việt, dọc 9:16, 60 giây.")
        self.assertTrue(any("duration" in e and "60.0s" in e for e in errs_dur))

        errs_aspect = vs.validate_style_doc(style, row, "Mặc định tiếng Việt, ngang 16:9, 30 giây.")
        self.assertTrue(any("aspect" in e and "16:9" in e for e in errs_aspect))

    def test_negative_aspect_fps_duration_and_reference_duration(self) -> None:
        row, style, md = _make_valid_fixture()
        cases = [
            ("aspect", "4:3"),
            ("fps", 45),
            ("fps", True),
            ("duration", 0),
            ("duration", -10),
            ("duration", float("nan")),
            ("referenceDuration", 0),
            ("referenceDuration", -5),
            ("referenceDuration", None),  # vidai requires positive referenceDuration
        ]
        for key, bad_val in cases:
            s = copy.deepcopy(style)
            s[key] = bad_val
            errs = vs.validate_style_doc(s, row, md)
            self.assertTrue(errs, f"Expected error for {key}={bad_val!r}")

    def test_negative_pacing_beats(self) -> None:
        row, style, md = _make_valid_fixture()
        bad_pacings = [
            {"beats": [1.0, 10.0, 20.0], "sceneCount": 3, "transition": "smooth"},
            {"beats": [0.0, 15.0, 10.0], "sceneCount": 3, "transition": "smooth"},
            {"beats": [0.0, 10.0, 30.0], "sceneCount": 3, "transition": "smooth"},
            {"beats": [0.0, 0.2, 10.0], "sceneCount": 3, "transition": "smooth"},
            {"beats": [0.0, 10.0, 29.8], "sceneCount": 3, "transition": "smooth"},
            {"beats": [0.0, 10.0, 20.0], "sceneCount": 4, "transition": "smooth"},
            {"beats": [0.0, 10.0, 20.0], "sceneCount": 3, "transition": "wipe"},
        ]
        for bad in bad_pacings:
            s = copy.deepcopy(style)
            s["pacing"] = bad
            errs = vs.validate_style_doc(s, row, md)
            self.assertTrue(errs, f"Expected error for pacing={bad!r}")

    def test_negative_palette_typography_and_audio(self) -> None:
        row, style, md = _make_valid_fixture()

        # Palette errors
        for mutate in (
            lambda s: s["palette"].update(background="red"),
            lambda s: s["palette"].update(swatches=["#101820"]),
            lambda s: s["palette"].update(text="#101820"),
            lambda s: s["palette"].update(accent="#101820"),
            lambda s: s["palette"].update(background="#777777", text="#888888"),
        ):
            s = copy.deepcopy(style)
            mutate(s)
            self.assertTrue(vs.validate_style_doc(s, row, md))

        # Typography errors
        for mutate in (
            lambda s: s["typography"].update(fontFamily="  "),
            lambda s: s["typography"].update(titleWeight=750),
            lambda s: s["typography"].update(captionWeight=True),
            lambda s: s["typography"].update(maxLines=0),
            lambda s: s["typography"].update(maxLines=4),
        ):
            s = copy.deepcopy(style)
            mutate(s)
            self.assertTrue(vs.validate_style_doc(s, row, md))

        # Audio errors
        for mutate in (
            lambda s: s["audio"].update(sfx=["laser"]),
            lambda s: s["audio"].update(sfx=["pop", "pop"]),
            lambda s: s["audio"].update(defaultMusic="no"),
            lambda s: s["audio"].update(voiceSync=1),
            lambda s: s["audio"].update(referenceRmsDbfs=3.0),
            lambda s: s["audio"].update(referenceQuietRatio=1.2),
        ):
            s = copy.deepcopy(style)
            mutate(s)
            self.assertTrue(vs.validate_style_doc(s, row, md))


if __name__ == "__main__":
    unittest.main()
