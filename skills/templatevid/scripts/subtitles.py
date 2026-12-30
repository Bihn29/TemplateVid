"""Word-synced subtitle builder, estimator fallback, and UTF-8 SRT/VTT exporter for TemplateVid.

Pure Python standard library (zero external dependencies).
Prefers real word-level timestamps; falls back to weighted Vietnamese estimation
and marks timingMode explicitly as "estimated" or "mixed".
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from pathlib import Path
from typing import Any

ESTIMATED_NOTE = "Ước lượng thời điểm từng từ theo độ dài từ và dấu câu (không có timestamps thật)"
MIXED_NOTE = "Kết hợp timestamps thật và ước lượng theo độ dài từ/dấu câu cho các cảnh thiếu timestamps"
REAL_NOTE = "Đồng bộ từng từ bằng timestamps thật"

ASPECT_SUBTITLE_LIMITS: dict[str, dict[str, int]] = {
    "9:16": {"maxCharsPerLine": 36, "maxLines": 2, "maxWordsPerCue": 10},
    "16:9": {"maxCharsPerLine": 52, "maxLines": 2, "maxWordsPerCue": 14},
}

SRT_TIME_RE = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3})$")
VTT_TIME_RE = re.compile(r"^(\d{2}):(\d{2}):(\d{2})\.(\d{3})$")
TINY_OVERLAP_TOL = 0.05
TINY_TAIL_TOL = 0.1


class SubtitleError(ValueError):
    """Raised when word timestamps or subtitle config are invalid."""


class SubtitleValidationError(AssertionError):
    """Raised when exported SRT/VTT files fail validation checks."""


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _finite_float(val: Any, label: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float, str)):
        raise SubtitleError(f"{label} phải là số hợp lệ.")
    try:
        out = float(val)
    except ValueError as exc:
        raise SubtitleError(f"{label} không phải số hợp lệ: {val!r}") from exc
    if not math.isfinite(out):
        raise SubtitleError(f"{label} phải hữu hạn.")
    return out


def format_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000.0)))
    h, rem = divmod(ms_total, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_vtt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000.0)))
    h, rem = divmod(ms_total, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def parse_timestamp(raw: str, fmt: str) -> float:
    pattern = SRT_TIME_RE if fmt == "srt" else VTT_TIME_RE
    m = pattern.fullmatch(raw.strip())
    if not m:
        raise SubtitleValidationError(f"Mốc thời gian {fmt.upper()} không hợp lệ: {raw!r}")
    h, mn, s, ms = (int(g) for g in m.groups())
    if mn >= 60 or s >= 60:
        raise SubtitleValidationError(f"Mốc thời gian {fmt.upper()} vượt phạm vi phút/giây: {raw!r}")
    return h * 3600.0 + mn * 60.0 + s + ms / 1000.0


def _word_weight(token: str) -> float:
    t = _nfc(token.strip())
    base = max(1, sum(1 for ch in t if ch.isalnum()))
    w = 0.6 + 0.24 * base
    if t.endswith((",", ";", "–", "—")):
        w += 0.45
    elif t.endswith((".", "!", "?", ":", "…")):
        w += 0.85
    return w


def estimate_word_timestamps(text: str, start_s: float, end_s: float) -> list[dict[str, Any]]:
    """Estimate contiguous non-overlapping word timestamps inside [start_s, end_s]."""
    cleaned = _nfc(re.sub(r"\s+", " ", text or "").strip())
    if not cleaned:
        return []
    tokens = cleaned.split(" ")
    dur = max(0.05, end_s - start_s)
    weights = [_word_weight(tok) for tok in tokens]
    total_w = sum(weights) or float(len(tokens))
    out: list[dict[str, Any]] = []
    cursor = float(start_s)
    for i, (tok, wt) in enumerate(zip(tokens, weights)):
        if i == len(tokens) - 1:
            w_end = float(end_s)
        else:
            w_end = cursor + dur * (wt / total_w)
            min_left = 0.01 * (len(tokens) - 1 - i)
            w_end = min(w_end, end_s - min_left)
        if w_end <= cursor:
            w_end = cursor + 0.005
        out.append(
            {
                "word": tok,
                "start": round(cursor, 3),
                "end": round(w_end, 3),
                "estimated": True,
            }
        )
        cursor = w_end
    # Final clamp for exact non-overlap after rounding
    if out:
        out[-1]["end"] = round(max(out[-1]["start"] + 0.005, float(end_s)), 3)
        for i in range(1, len(out)):
            if out[i]["start"] < out[i - 1]["end"]:
                out[i]["start"] = out[i - 1]["end"]
            if out[i]["end"] <= out[i]["start"]:
                out[i]["end"] = round(out[i]["start"] + 0.005, 3)
    return out


def _extract_raw_words_from_obj(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        if isinstance(data.get("words"), list):
            return data["words"]
        if isinstance(data.get("wordTimestamps"), list):
            return data["wordTimestamps"]
        segments = data.get("segments")
        if isinstance(segments, list):
            collected: list[dict[str, Any]] = []
            for seg in segments:
                if isinstance(seg, dict) and isinstance(seg.get("words"), list):
                    collected.extend(seg["words"])
            return collected
    raise SubtitleError("Định dạng dữ liệu timestamps từ không hợp lệ (cần mảng words hoặc Whisper segments).")


def _load_words_source(raw_source: Any, project_dir: Path | None) -> list[dict[str, Any]]:
    if isinstance(raw_source, list):
        return raw_source
    if isinstance(raw_source, dict):
        return _extract_raw_words_from_obj(raw_source)
    if isinstance(raw_source, str):
        p = Path(raw_source.strip())
        if not raw_source.strip():
            raise SubtitleError("Đường dẫn tệp timestamps không được để trống.")
        if project_dir is not None and not p.is_absolute():
            p = (project_dir / p).resolve()
        if not p.is_file():
            raise SubtitleError(f"Thiếu tệp timestamps: {p}")
        text = p.read_text(encoding="utf-8-sig")
        if p.suffix.lower() == ".jsonl":
            rows: list[dict[str, Any]] = []
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                if isinstance(obj, dict):
                    rows.append(obj)
            return rows
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise SubtitleError(f"Tệp timestamps JSON hỏng: {p.name}") from exc
        return _extract_raw_words_from_obj(data)
    raise SubtitleError("Nguồn timestamps từ không hợp lệ.")


def normalize_real_words(
    raw_words: list[Any],
    *,
    offset_s: float = 0.0,
    video_seconds: float,
    label: str = "timestamps",
) -> list[dict[str, Any]]:
    """Validate and normalize real word-level timestamps."""
    if not raw_words:
        raise SubtitleError(f"Danh sách {label} rỗng.")
    out: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_words):
        if not isinstance(item, dict):
            raise SubtitleError(f"{label}[{idx}] phải là đối tượng JSON.")
        raw_word = item.get("word")
        if raw_word is None:
            raw_word = item.get("text")
        if not isinstance(raw_word, str) or not raw_word.strip():
            raise SubtitleError(f"{label}[{idx}] thiếu từ hợp lệ.")
        word = _nfc(re.sub(r"\s+", " ", raw_word).strip())
        st = _finite_float(item.get("start"), f"{label}[{idx}].start") + offset_s
        en = _finite_float(item.get("end"), f"{label}[{idx}].end") + offset_s
        if st < -1e-6:
            raise SubtitleError(f"{label}[{idx}] có start âm ({st:.3f}s).")
        st = max(0.0, st)
        if en <= st:
            raise SubtitleError(f"{label}[{idx}] có end ({en:.3f}s) <= start ({st:.3f}s).")
        if en > video_seconds + TINY_TAIL_TOL:
            raise SubtitleError(
                f"{label}[{idx}] ('{word}') vượt quá thời lượng video ({en:.3f}s > {video_seconds:.3f}s)."
            )
        if en > video_seconds:
            en = video_seconds
            if en <= st:
                raise SubtitleError(f"{label}[{idx}] ('{word}') bị kẹp rỗng tại cuối video.")

        if out:
            prev = out[-1]
            if st < prev["start"] - 1e-6:
                raise SubtitleError(
                    f"{label}[{idx}] ('{word}') bị đảo ngược thứ tự thời gian ({st:.3f}s < {prev['start']:.3f}s)."
                )
            overlap = prev["end"] - st
            if overlap > TINY_OVERLAP_TOL:
                raise SubtitleError(
                    f"{label}[{idx}] ('{word}') chồng thời gian lớn với từ trước ({overlap:.3f}s)."
                )
            if overlap > 0.0:
                st = prev["end"]
                if en <= st:
                    raise SubtitleError(f"{label}[{idx}] ('{word}') bị rỗng sau khi xử lý chồng biên nhỏ.")

        out.append(
            {
                "word": word,
                "start": round(st, 3),
                "end": round(en, 3),
                "estimated": False,
            }
        )
    return out


def _balance_lines(words: list[str], max_chars_per_line: int, max_lines: int) -> list[str]:
    """Wrap words into at most max_lines balanced lines, each <= max_chars_per_line."""
    joined = " ".join(words)
    if len(joined) <= max_chars_per_line:
        return [joined]
    if max_lines == 1:
        return [joined]

    # Pick balanced split for 2 lines first
    if max_lines == 2:
        best_split = -1
        best_score = 10**9
        for k in range(1, len(words)):
            l1 = " ".join(words[:k])
            l2 = " ".join(words[k:])
            if len(l1) <= max_chars_per_line and len(l2) <= max_chars_per_line:
                diff = abs(len(l1) - len(l2))
                if diff < best_score:
                    best_score = diff
                    best_split = k
        if best_split > 0:
            return [" ".join(words[:best_split]), " ".join(words[best_split:])]

    # Greedy fallback for max_lines >= 2
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if not cur or len(cand) <= max_chars_per_line:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _chunk_words_into_cues(
    words: list[dict[str, Any]],
    *,
    max_chars_per_line: int,
    max_lines: int,
    max_words_per_cue: int,
    timing_mode: str,
    scene_index: int | None,
) -> list[dict[str, Any]]:
    if not words:
        return []
    max_cue_chars = max_chars_per_line * max_lines
    cues: list[dict[str, Any]] = []
    buf: list[dict[str, Any]] = []

    def flush() -> None:
        if not buf:
            return
        toks = [w["word"] for w in buf]
        lines = _balance_lines(toks, max_chars_per_line, max_lines)
        cues.append(
            {
                "sceneIndex": scene_index,
                "start": buf[0]["start"],
                "end": buf[-1]["end"],
                "text": "\n".join(lines),
                "lines": lines,
                "plainText": " ".join(toks),
                "timingMode": timing_mode,
                "estimated": timing_mode == "estimated",
                "words": list(buf),
            }
        )
        buf.clear()

    # Plan word-count breaks inside each sentence before enforcing pixel-independent
    # line limits. Prefer a nearby clause boundary and avoid one-word tails.
    breaks = set()
    first = 0
    for end, item in enumerate(words, 1):
        if not item["word"].rstrip("”’»)").endswith((".", "!", "?", "…")):
            continue
        while end - first > max_words_per_cue:
            count = end - first
            parts = math.ceil(count / max_words_per_cue)
            target = first + math.ceil(count / parts)
            low = max(first + min(3, max_words_per_cue), end - (parts - 1) * max_words_per_cue)
            high = min(first + max_words_per_cue, end - 3)
            clauses = [i for i in range(low, high + 1)
                       if words[i - 1]["word"].endswith((",", ";", ":"))]
            first = min(clauses, key=lambda i: abs(i - target), default=target)
            breaks.add(first)
        breaks.add(end)
        first = end

    for index, w in enumerate(words, 1):
        candidate = buf + [w]
        toks = [x["word"] for x in candidate]
        lines = _balance_lines(toks, max_chars_per_line, max_lines)
        too_many_words = len(candidate) > max_words_per_cue
        too_many_lines = len(lines) > max_lines
        too_long_line = any(len(ln) > max_chars_per_line for ln in lines)
        too_long_total = len(" ".join(toks)) > max_cue_chars

        if buf and (too_many_words or too_many_lines or too_long_line or too_long_total):
            flush()
        buf.append(w)

        if index in breaks or (
            index > first and len(buf) >= max(5, max_words_per_cue - 2)
            and w["word"].endswith((",", ";", ":"))
        ):
            flush()

    flush()
    return cues


def _resolve_subtitle_options(job: dict[str, Any], aspect: str) -> dict[str, Any]:
    defaults = ASPECT_SUBTITLE_LIMITS.get(aspect, ASPECT_SUBTITLE_LIMITS["9:16"])
    raw = job.get("subtitles")
    cfg = raw if isinstance(raw, dict) else {}
    max_chars = int(cfg.get("maxCharsPerLine", defaults["maxCharsPerLine"]))
    max_lines = int(cfg.get("maxLines", defaults["maxLines"]))
    max_words = int(cfg.get("maxWordsPerCue", defaults["maxWordsPerCue"]))
    export_flag = bool(cfg.get("export", True)) if raw is not False else False
    if not (12 <= max_chars <= 100):
        raise SubtitleError("subtitles.maxCharsPerLine phải trong [12, 100].")
    if not (1 <= max_lines <= 3):
        raise SubtitleError("subtitles.maxLines phải trong [1, 3].")
    if not (2 <= max_words <= 30):
        raise SubtitleError("subtitles.maxWordsPerCue phải trong [2, 30].")
    return {
        "maxCharsPerLine": max_chars,
        "maxLines": max_lines,
        "maxWordsPerCue": max_words,
        "export": export_flag,
    }


def _scene_spoken_text(scene: dict[str, Any]) -> str:
    for key in ("caption", "subtitle", "narration"):
        val = scene.get(key)
        if isinstance(val, str) and val.strip():
            return _nfc(re.sub(r"\s+", " ", val).strip())
    return ""


def _enforce_track_invariants(cues: list[dict[str, Any]], video_seconds: float) -> None:
    prev_end = 0.0
    for idx, cue in enumerate(cues):
        st = max(prev_end, min(video_seconds, float(cue["start"])))
        en = min(video_seconds, float(cue["end"]))
        if en <= st:
            raise SubtitleError(f"Cụm phụ đề #{idx + 1} có thời lượng không hợp lệ ({st:.3f}s -> {en:.3f}s).")
        cue["start"] = round(st, 3)
        cue["end"] = round(en, 3)
        words = cue.get("words") or []
        if words:
            w_prev = cue["start"]
            for w in words:
                ws = max(w_prev, min(cue["end"], float(w["start"])))
                we = min(cue["end"], float(w["end"]))
                if we <= ws:
                    we = min(cue["end"], round(ws + 0.005, 3))
                if we <= ws:
                    # Back-shift slightly inside cue if needed
                    ws = max(cue["start"], round(we - 0.005, 3))
                w["start"] = round(ws, 3)
                w["end"] = round(we, 3)
                w_prev = w["end"]
            cue["words"] = words
        cue["index"] = idx + 1
        prev_end = cue["end"]


def _filter_and_shift_trimmed_words(
    raw_words: list[Any],
    *,
    trim_start: float | None,
    trim_end: float | None,
    label: str,
) -> list[dict[str, Any]]:
    """Validate words lie within [trimStart, trimEnd] and rebase them relative to trimStart."""
    if trim_start is None and trim_end is None:
        return raw_words
    ts = float(trim_start or 0.0)
    te = float(trim_end) if trim_end is not None else None
    out: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_words):
        if not isinstance(item, dict):
            raise SubtitleError(f"{label}[{idx}] phải là đối tượng JSON.")
        st = _finite_float(item.get("start"), f"{label}[{idx}].start")
        en = _finite_float(item.get("end"), f"{label}[{idx}].end")
        if en <= st:
            raise SubtitleError(f"{label}[{idx}] có end ({en:.3f}s) <= start ({st:.3f}s).")
        if st < ts - 0.01:
            raise SubtitleError(
                f"Cấu hình mâu thuẫn: {label}[{idx}] bắt đầu tại {st:.3f}s < trimStart ({ts:.3f}s)."
            )
        if te is not None and en > te + 0.05:
            raise SubtitleError(
                f"Cấu hình mâu thuẫn: {label}[{idx}] kết thúc tại {en:.3f}s > trimEnd ({te:.3f}s)."
            )
        ni = dict(item)
        ni["start"] = max(0.0, st - ts)
        ni["end"] = max(ni["start"] + 0.005, (min(te, en) if te is not None else en) - ts)
        out.append(ni)
    return out


def build_subtitle_track(
    job: dict[str, Any],
    *,
    aspect: str = "9:16",
    project_dir: Path | None = None,
) -> dict[str, Any] | None:
    """Build a word-synced subtitle track from real timestamps or transparent estimation fallback.

    Returns None when the project has no narration, captions, or timestamps.
    """
    opts = _resolve_subtitle_options(job, aspect)
    video_seconds = _finite_float(job.get("seconds"), "seconds")
    if video_seconds <= 0.0:
        raise SubtitleError("seconds phải > 0 để tạo phụ đề.")

    scenes = [s for s in (job.get("scenes") or []) if isinstance(s, dict)]
    voice_spans_by_scene: dict[int, dict[str, Any]] = {}
    for sp_item in job.get("_voice_spans") or []:
        if isinstance(sp_item, dict) and isinstance(sp_item.get("sceneIndex"), int):
            voice_spans_by_scene[sp_item["sceneIndex"]] = sp_item

    # Case 1: Project-level real timestamps (job.words or job.wordTimestamps)
    proj_words_raw = job.get("words") if job.get("words") is not None else job.get("wordTimestamps")
    if proj_words_raw is not None:
        raw_list = _load_words_source(proj_words_raw, project_dir)
        master_trim = job.get("_master_audio_trim") if isinstance(job.get("_master_audio_trim"), dict) else None
        if master_trim is not None:
            raw_list = _filter_and_shift_trimmed_words(
                raw_list,
                trim_start=master_trim.get("trimStart"),
                trim_end=master_trim.get("trimEnd"),
                label="job.words",
            )
        norm_words = normalize_real_words(raw_list, offset_s=0.0, video_seconds=video_seconds, label="job.words")
        cues = _chunk_words_into_cues(
            norm_words,
            max_chars_per_line=opts["maxCharsPerLine"],
            max_lines=opts["maxLines"],
            max_words_per_cue=opts["maxWordsPerCue"],
            timing_mode="real",
            scene_index=None,
        )
        _enforce_track_invariants(cues, video_seconds)
        return {
            "aspect": aspect,
            "seconds": round(video_seconds, 3),
            "timingMode": "real",
            "estimated": False,
            "timingNote": REAL_NOTE,
            "maxCharsPerLine": opts["maxCharsPerLine"],
            "maxLines": opts["maxLines"],
            "maxWordsPerCue": opts["maxWordsPerCue"],
            "export": opts["export"],
            "cues": cues,
        }

    # Case 2: Per-scene real timestamps (inline / voice span) or transparent estimation fallback
    all_cues: list[dict[str, Any]] = []
    modes_used: set[str] = set()

    for idx, scene in enumerate(scenes):
        s_start = _finite_float(scene.get("start", 0.0), f"scenes[{idx}].start")
        s_end = _finite_float(scenes[idx + 1].get("start", video_seconds), f"scenes[{idx + 1}].start") if idx + 1 < len(scenes) else video_seconds
        s_end = min(video_seconds, s_end)
        if s_end <= s_start:
            continue

        span = voice_spans_by_scene.get(idx)
        scene_words_raw = scene.get("words") if scene.get("words") is not None else scene.get("wordTimestamps")
        from_inline_span = False
        if scene_words_raw is None and span and isinstance(span.get("inlineWords"), list):
            scene_words_raw = span["inlineWords"]
            from_inline_span = True

        if scene_words_raw is not None:
            raw_list = _load_words_source(scene_words_raw, project_dir)
            is_abs = bool(scene.get("wordTimestampsAbsolute", False))
            if not is_abs and not from_inline_span and span is not None and (
                span.get("trimStart") is not None or span.get("trimEnd") is not None
            ):
                raw_list = _filter_and_shift_trimmed_words(
                    raw_list,
                    trim_start=span.get("trimStart"),
                    trim_end=span.get("trimEnd"),
                    label=f"scenes[{idx}].words",
                )
            if is_abs:
                offset = 0.0
            elif span is not None:
                offset = float(span["voiceStart"])
            else:
                offset = s_start
            norm_words = normalize_real_words(
                raw_list,
                offset_s=offset,
                video_seconds=video_seconds,
                label=f"scenes[{idx}].words",
            )
            modes_used.add("real")
            all_cues.extend(
                _chunk_words_into_cues(
                    norm_words,
                    max_chars_per_line=opts["maxCharsPerLine"],
                    max_lines=opts["maxLines"],
                    max_words_per_cue=opts["maxWordsPerCue"],
                    timing_mode="real",
                    scene_index=idx,
                )
            )
            continue

        spoken = _scene_spoken_text(scene)
        if not spoken:
            continue

        if span is not None:
            win_start = max(s_start, float(span["voiceStart"]))
            win_end = min(video_seconds, max(win_start + 0.05, float(span["voiceEnd"])))
            # Keep cue strictly within scene window unless the scene itself holds trailing voice
            if idx + 1 < len(scenes):
                win_end = min(win_end, s_end)
        else:
            dur = s_end - s_start
            pad = min(0.18, dur * 0.08)
            win_start = s_start + pad
            win_end = max(win_start + 0.05, s_end - pad)

        est_words = estimate_word_timestamps(spoken, win_start, win_end)
        modes_used.add("estimated")
        all_cues.extend(
            _chunk_words_into_cues(
                est_words,
                max_chars_per_line=opts["maxCharsPerLine"],
                max_lines=opts["maxLines"],
                max_words_per_cue=opts["maxWordsPerCue"],
                timing_mode="estimated",
                scene_index=idx,
            )
        )

    if not all_cues:
        return None

    _enforce_track_invariants(all_cues, video_seconds)
    if modes_used == {"real"}:
        mode = "real"
        note = REAL_NOTE
    elif modes_used == {"estimated"}:
        mode = "estimated"
        note = ESTIMATED_NOTE
    else:
        mode = "mixed"
        note = MIXED_NOTE

    return {
        "aspect": aspect,
        "seconds": round(video_seconds, 3),
        "timingMode": mode,
        "estimated": mode != "real",
        "timingNote": note,
        "maxCharsPerLine": opts["maxCharsPerLine"],
        "maxLines": opts["maxLines"],
        "maxWordsPerCue": opts["maxWordsPerCue"],
        "export": opts["export"],
        "cues": all_cues,
    }


def render_srt(track: dict[str, Any]) -> str:
    blocks: list[str] = []
    for idx, cue in enumerate(track.get("cues") or [], start=1):
        start_s = format_srt_time(float(cue["start"]))
        end_s = format_srt_time(float(cue["end"]))
        text = _nfc(str(cue["text"]).strip())
        blocks.append(f"{idx}\n{start_s} --> {end_s}\n{text}")
    return ("\n\n".join(blocks) + "\n") if blocks else ""


def render_vtt(track: dict[str, Any]) -> str:
    mode = track.get("timingMode", "estimated")
    note = _nfc(str(track.get("timingNote", "")).replace("\n", " ").strip())
    header = f"WEBVTT\n\nNOTE timingMode={mode} | {note}\n"
    blocks: list[str] = []
    for idx, cue in enumerate(track.get("cues") or [], start=1):
        start_s = format_vtt_time(float(cue["start"]))
        end_s = format_vtt_time(float(cue["end"]))
        text = _nfc(str(cue["text"]).strip())
        blocks.append(f"{idx}\n{start_s} --> {end_s}\n{text}")
    if not blocks:
        return header + "\n"
    return header + "\n" + "\n\n".join(blocks) + "\n"


def write_subtitle_outputs(track: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    srt_path = out_dir / "subtitles.srt"
    vtt_path = out_dir / "subtitles.vtt"
    json_path = out_dir / "subtitles.json"
    srt_path.write_text(render_srt(track), encoding="utf-8", newline="\n")
    vtt_path.write_text(render_vtt(track), encoding="utf-8", newline="\n")
    json_path.write_text(json.dumps(track, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {"srt": srt_path, "vtt": vtt_path, "json": json_path}


def parse_srt(text: str) -> list[dict[str, Any]]:
    raw = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not raw:
        return []
    cues: list[dict[str, Any]] = []
    for block in re.split(r"\n{2,}", raw):
        lines = [ln for ln in block.split("\n")]
        if len(lines) < 3:
            raise SubtitleValidationError(f"Khối SRT thiếu dòng: {block!r}")
        if not lines[0].strip().isdigit():
            raise SubtitleValidationError(f"Số thứ tự SRT không hợp lệ: {lines[0]!r}")
        parts = lines[1].split("-->")
        if len(parts) != 2:
            raise SubtitleValidationError(f"Dòng thời gian SRT không hợp lệ: {lines[1]!r}")
        st = parse_timestamp(parts[0], "srt")
        en = parse_timestamp(parts[1], "srt")
        body = "\n".join(lines[2:]).strip()
        if not body:
            raise SubtitleValidationError("Cụm SRT có nội dung rỗng.")
        cues.append({"index": int(lines[0].strip()), "start": st, "end": en, "text": _nfc(body), "lines": body.split("\n")})
    return cues


def parse_vtt(text: str) -> list[dict[str, Any]]:
    raw = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if not raw.startswith("WEBVTT"):
        raise SubtitleValidationError("Tệp VTT thiếu tiêu đề WEBVTT.")
    blocks = re.split(r"\n{2,}", raw.strip())
    cues: list[dict[str, Any]] = []
    for block in blocks[1:]:
        lines = block.split("\n")
        if lines[0].strip().startswith("NOTE"):
            continue
        if "-->" in lines[0]:
            tline = lines[0]
            body_lines = lines[1:]
        elif len(lines) >= 2 and "-->" in lines[1]:
            tline = lines[1]
            body_lines = lines[2:]
        else:
            raise SubtitleValidationError(f"Khối VTT không hợp lệ: {block!r}")
        parts = tline.split("-->")
        if len(parts) != 2:
            raise SubtitleValidationError(f"Dòng thời gian VTT không hợp lệ: {tline!r}")
        st = parse_timestamp(parts[0], "vtt")
        en = parse_timestamp(parts[1], "vtt")
        body = "\n".join(body_lines).strip()
        if not body:
            raise SubtitleValidationError("Cụm VTT có nội dung rỗng.")
        cues.append({"start": st, "end": en, "text": _nfc(body), "lines": body.split("\n")})
    return cues


def validate_subtitle_files(
    srt_path: Path,
    vtt_path: Path,
    *,
    video_seconds: float,
    max_lines: int = 2,
    max_chars_per_line: int = 52,
) -> dict[str, Any]:
    """Strictly validate exported UTF-8 SRT and VTT files against timing and line invariants."""
    for p, label in ((srt_path, "SRT"), (vtt_path, "VTT")):
        if not p.is_file() or p.stat().st_size == 0:
            raise SubtitleValidationError(f"Thiếu hoặc rỗng tệp {label}: {p}")

    try:
        srt_text = srt_path.read_text(encoding="utf-8")
        vtt_text = vtt_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise SubtitleValidationError(f"Tệp phụ đề không phải UTF-8 hợp lệ: {exc}") from exc

    srt_cues = parse_srt(srt_text)
    vtt_cues = parse_vtt(vtt_text)
    if not srt_cues:
        raise SubtitleValidationError("Tệp SRT không có cụm phụ đề nào.")
    if len(srt_cues) != len(vtt_cues):
        raise SubtitleValidationError(f"Số cụm SRT ({len(srt_cues)}) không khớp VTT ({len(vtt_cues)}).")

    prev_end = -1e-6
    for i, (sc, vc) in enumerate(zip(srt_cues, vtt_cues), start=1):
        if sc["text"] != vc["text"]:
            raise SubtitleValidationError(f"Nội dung cụm #{i} khác nhau giữa SRT và VTT.")
        if abs(sc["start"] - vc["start"]) > 0.002 or abs(sc["end"] - vc["end"]) > 0.002:
            raise SubtitleValidationError(f"Thời gian cụm #{i} khác nhau giữa SRT và VTT.")
        if sc["start"] < 0.0 or sc["end"] <= sc["start"]:
            raise SubtitleValidationError(f"Cụm #{i} có mốc thời gian không hợp lệ ({sc['start']} -> {sc['end']}).")
        if sc["start"] < prev_end - 1e-4:
            raise SubtitleValidationError(f"Cụm #{i} chồng thời gian với cụm trước ({sc['start']} < {prev_end}).")
        if sc["end"] > video_seconds + 0.02:
            raise SubtitleValidationError(
                f"Cụm #{i} vượt quá thời lượng video ({sc['end']:.3f}s > {video_seconds:.3f}s)."
            )
        if len(sc["lines"]) > max_lines:
            raise SubtitleValidationError(f"Cụm #{i} vượt số dòng tối đa ({len(sc['lines'])} > {max_lines}).")
        for ln in sc["lines"]:
            if len(ln) > max_chars_per_line:
                raise SubtitleValidationError(
                    f"Cụm #{i} tràn chiều rộng dòng ({len(ln)} > {max_chars_per_line} ký tự): {ln!r}"
                )
        prev_end = sc["end"]

    return {
        "cueCount": len(srt_cues),
        "lastEnd": round(prev_end, 3),
        "srtPath": str(srt_path),
        "vttPath": str(vtt_path),
    }
