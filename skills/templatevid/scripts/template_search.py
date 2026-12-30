#!/usr/bin/env python3
"""Lightweight offline template search & recommendation engine for TemplateVid.

Shared by both CLI (`scripts/run.py find`) and stdio MCP (`scripts/mcp_server.py`).
Supports:
- All 239 style profiles (135 runnable standalone demos + 104 profiles pending demos)
- Exact ID and exact name (VI/EN) matching prioritized before negation parsing
- Accented & unaccented Vietnamese (including đ/Đ <-> d) with accented disambiguation
  (e.g. "30 giây" duration is never confused with paper "giấy"; "trí tuệ" never collides with "giải trí")
- Atomic Vietnamese/English concept-unit matching + corpus-wide IDF weighting
- Technical-only / empty / generic queries return 0 results + 1 clear clarifying question
- Relative relevance dropoff so unrelated tail matches are never padded just to fill 3 slots
- Basic VI/EN negation ("không 3d", "không dùng roblox", "tránh bảng trắng", "without 3d", "-3d")
  while protecting positive Vietnamese compounds ("hàng không", "không gian", "không chổi than", ...)
- Honest demo status, concise match reasons, and copyable `$templatevid` commands preserving original query/options
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import unicodedata
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SAFE_MD_FILE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,199}\.md$")
TOKEN_RE = re.compile(r"[a-z0-9]+")
ACCENTED_TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
_VI_CHAR_MAP = str.maketrans({"đ": "d", "Đ": "D"})

CLARIFICATION_QUESTION = "Bạn muốn làm video về chủ đề hoặc phong cách nào?"

# Duration expressions stripped BEFORE accent folding so "30 giây" never collides with "giấy" (paper)
_DURATION_EXPR_RE = re.compile(
    r"(?:(?<!\w)\d+(?:[.,]\d+)?\s*(?:giây|giay|phút|phut|seconds?|secs?|minutes?|mins?|s)\b|\bgiây\b)",
    re.IGNORECASE | re.UNICODE,
)

# Technical / resolution / format / fps tokens stripped as non-topical specs
_TECH_SPEC_RE = re.compile(
    r"\b(?:full\s*hd|ultra\s*hd|1080p|720p|480p|2160p|4k|2k|uhd|fhd|hd|mp4|mov|webm|mkv|srt|vtt|lufs|loudnorm|tts|"
    r"\d+\s*fps|fps|1080\s*[x×]\s*1920|1920\s*[x×]\s*1080)\b",
    re.IGNORECASE | re.UNICODE,
)

MAX_ID_LENGTH = 128
MAX_CATALOG_BYTES = 4 * 1024 * 1024
MAX_STYLE_BYTES = 512 * 1024

STANDALONE_READY_STATUSES = frozenset({"standalone_verified", "standalone_unreviewed"})

# Protected positive Vietnamese compounds containing "khong" that are NEVER negations
_PROTECTED_COMPOUNDS: tuple[tuple[str, str], ...] = (
    ("khong choi than", "khongchoithan"),
    ("khong nguoi lai", "khongnguoilai"),
    ("khong trong luc", "khongtrongluc"),
    ("hang khong", "hangkhong"),
    ("khong gian", "khonggian"),
    ("khong khi", "khongkhi"),
    ("khong lo", "khonglo"),
    ("khong day", "khongday"),
    ("khong minh", "khongminh"),
)

# Audio/rendering preference phrases starting with "khong"/"no" that do not exclude visual styles
_NON_VISUAL_NO_PHRASES: tuple[str, ...] = (
    "khong nhac nen",
    "khong co nhac",
    "khong nhac",
    "khong can nhac",
    "no background music",
    "no music",
    "no bgm",
    "without music",
    "without bgm",
)

# Non-topical production/technical/request phrases (normalized, accent-free).
# Stripped AFTER exact ID/name lookup so queries like "một video 30 giây có phụ đề" or "làm video giải thích AI"
# don't match stray syllables ("phu" -> "Phù Thủy", "giai" -> "Giải trí") and technical-only requests ask 1 clarifying question.
_TECHNICAL_AND_ACTION_PHRASES: tuple[str, ...] = (
    "highlight tung tu",
    "hieu ung am thanh",
    "chat luong cao",
    "co phu de",
    "phu de tieng viet",
    "phu de tieng anh",
    "phu de",
    "subtitles",
    "subtitle",
    "captions",
    "caption",
    "giong doc",
    "thuyet minh",
    "loi binh",
    "loi thoai",
    "voice over",
    "voiceover",
    "narration",
    "nhac nen",
    "co nhac",
    "am thanh",
    "bgm",
    "sfx",
    "full hd",
    "ultra hd",
    "khung hinh",
    "man hinh doc",
    "man hinh ngang",
    "khung doc",
    "khung ngang",
    "ty le",
    "ti le",
    "tieng viet",
    "tieng anh",
    "vietnamese",
    "english",
    "song ngu",
    "duyet truoc",
    "xem truoc",
    "xuat video",
    "xuat phim",
    "xuat mp4",
    "render",
    "export",
    "giai thich",
    "gioi thieu",
    "trinh bay",
    "tom tat",
    "huong dan",
    "phan tich",
    "chia se",
    "lam video",
    "tao video",
    "dung video",
    "lam phim",
    "tao phim",
    "dung phim",
    "ngan gon",
    "chuyen nghiep",
    "ro net",
)

# Soft aspect/orientation modifiers: boost matching aspect when a topic/style exists,
# but do NOT constitute a topic on their own.
_ASPECT_MODIFIERS: dict[str, str] = {
    "9 16": "9:16",
    "16 9": "16:9",
    "doc": "9:16",
    "portrait": "9:16",
    "vertical": "9:16",
    "ngang": "16:9",
    "landscape": "16:9",
    "horizontal": "16:9",
    "widescreen": "16:9",
}

# Generic filler/connector tokens (Vietnamese & English) that never form a topic on their own.
# NOTE: "ai" is intentionally NOT a filler token because AI (Artificial Intelligence) is a core catalog domain!
_FILLER_TOKENS: frozenset[str] = frozenset(
    {
        # Vietnamese connectors, pronouns, generic video request words
        "a",
        "anh",
        "ban",
        "bang",
        "bo",
        "cac",
        "cach",
        "cai",
        "can",
        "chi",
        "cho",
        "clip",
        "co",
        "cua",
        "cung",
        "da",
        "dang",
        "de",
        "den",
        "di",
        "do",
        "du",
        "dung",
        "duoc",
        "gi",
        "giup",
        "hay",
        "hien",
        "hoac",
        "khac",
        "khi",
        "kieu",
        "la",
        "lai",
        "lam",
        "len",
        "mau",
        "minh",
        "mot",
        "muon",
        "nam",
        "nay",
        "nen",
        "neu",
        "ngay",
        "nha",
        "nhe",
        "nhieu",
        "nhu",
        "nhung",
        "noi",
        "o",
        "phim",
        "phong",
        "qua",
        "ra",
        "rat",
        "review",
        "roi",
        "se",
        "tai",
        "tao",
        "template",
        "theo",
        "thi",
        "thich",
        "thu",
        "tim",
        "toi",
        "tren",
        "trong",
        "tu",
        "va",
        "vao",
        "ve",
        "video",
        "viet",
        "voi",
        "xem",
        "xuat",
        # English fillers
        "about",
        "an",
        "and",
        "any",
        "are",
        "as",
        "at",
        "be",
        "by",
        "create",
        "explain",
        "explaining",
        "find",
        "for",
        "from",
        "how",
        "i",
        "in",
        "into",
        "is",
        "it",
        "like",
        "make",
        "me",
        "my",
        "of",
        "on",
        "or",
        "please",
        "search",
        "show",
        "style",
        "styles",
        "suggest",
        "templates",
        "that",
        "the",
        "this",
        "to",
        "use",
        "using",
        "want",
        "with",
    }
)

# Multi-word & single-word negation triggers (normalized, accent-free)
_NEG_MULTI_TRIGGERS: tuple[tuple[str, ...], ...] = (
    ("khong", "phai"),
    ("khong", "dung"),
    ("khong", "lay"),
    ("khong", "can"),
    ("khong", "co"),
    ("khong", "muon"),
    ("bo", "qua"),
    ("ngoai", "tru"),
    ("loai", "tru"),
    ("tranh", "dung"),
    ("khac", "voi"),
    ("not", "like"),
)
_NEG_SINGLE_TRIGGERS: frozenset[str] = frozenset(
    {"khong", "tranh", "tru", "without", "avoid", "exclude", "except", "no", "not"}
)
_NEG_STOP_WORDS: frozenset[str] = frozenset(
    {"nhung", "ma", "va", "hay", "hoac", "nhu", "bang", "cho", "ve", "but", "and", "or", "with", "for"}
)

# Tight, domain-focused offline bilingual concept groups (normalized, accent-free).
# Multi-word compounds in these groups are treated as ATOMIC concept units during scoring
# so individual Vietnamese syllables (e.g. "tri" in "tri tue nhan tao" -> "giai tri",
# or "van" in "phong van" -> "van chuyen") never create false cross-domain matches!
_CONCEPT_GROUPS: tuple[tuple[str, ...], ...] = (
    (
        "mo hinh ngon ngu lon",
        "mo hinh ngon ngu",
        "large language model",
        "llm",
        "transformer",
    ),
    (
        "tri tue nhan tao",
        "artificial intelligence",
        "ai",
        "hoc may",
        "machine learning",
        "llm",
        "mang than kinh",
        "neural",
        "tac tu",
        "agent",
        "tu dong hoa",
        "automation",
    ),
    ("nen toi", "tone toi", "ton toi", "mau toi", "dark", "noir"),
    ("nen sang", "tone sang", "ton sang", "mau sang", "light", "sang sach"),
    ("san khau giay", "san khau", "paper stage", "paper theater", "paper theatre", "kich roi", "roi giay"),
    ("giay cat", "paper cut", "papercut", "cutout", "cut out", "paper diorama", "diorama"),
    ("sach bat", "pop up", "popup", "sach giay", "paper book"),
    ("dan gian", "folk", "fable", "ngu ngon", "co tich", "truyen co", "storybook"),
    ("ke chuyen", "story", "storytelling", "truyen", "tale", "narrative"),
    ("roi bong", "shadow puppet", "ke sach", "book review"),
    ("nguoi que", "stick", "stickman", "cgpgrey"),
    ("roblox", "khoi vuong", "blocky"),
    ("bang den", "chalkboard", "blackboard", "phan trang", "viet phan", "chalk"),
    ("toan", "toan hoc", "math", "dinh ly", "hinh hoc", "dai so", "phan so", "phuong trinh", "geometry", "algebra"),
    ("hoa hoc", "chemistry", "thi nghiem", "phan ung", "phong thi nghiem", "cau tao chat"),
    ("vat ly", "physics", "co hoc", "quang hoc", "luc"),
    ("sinh hoc", "biology", "te bao", "giai phau", "anatomy", "cellular"),
    ("giao duc", "education", "bai giang", "hoc sinh", "sinh vien", "lop hoc", "day hoc", "giai bai tap"),
    ("bang trang", "whiteboard", "ve tay", "hand drawn", "sketch", "doodle", "but chi", "paper hand", "paper sketch"),
    ("ban do", "map", "atlas", "cartography", "dia ly", "geopolitical", "lanh tho", "chinh tri"),
    ("bat dong san", "bds", "real estate", "nha o", "kien truc", "architecture", "residential", "quy hoach", "land map"),
    ("tai chinh", "finance", "financial", "economy", "econ", "kinh te", "cashflow", "wealth", "stock", "so cai"),
    ("quang cao", "san pham", "product", "showcase", "launch", "ban hang", "affiliate", "showroom", "promo", "commercial"),
    ("iphone", "dien thoai", "smartphone", "mobile"),
    ("macbook", "laptop", "may tinh xach tay"),
    ("so sanh", "comparison", "compare", "vs", "versus", "before after", "showdown", "doi chieu"),
    ("thoi su", "news", "headline", "briefing", "ban tin", "bao chi", "editorial", "vox"),
    ("lich su", "history", "historical", "empire", "ancient", "war", "battle", "campaign", "chronicle", "timeline"),
    ("khoa hoc", "science", "engineering", "quantum", "mat cat"),
    ("chua lanh", "healing", "calm", "mindful", "thien", "an nhien", "phat phap", "triet ly", "nhan sinh"),
    ("cong nghe", "tech", "technology", "software", "developer", "cli", "terminal", "code", "saas", "cyberpunk", "github"),
    ("hangkhong", "aviation", "may bay", "flight", "radar"),
    ("du lich", "travel", "postcard"),
    ("the thao", "sports", "sport"),
    ("giai tri", "entertainment", "tap chi", "magazine"),
    ("suc khoe", "health", "lam dep", "beauty", "medical", "clinical"),
    ("xe co", "xe", "car", "auto"),
    ("phong van", "podcast", "talkshow", "interview", "tro chuyen", "doi thoai", "radio"),
    ("3d", "threejs"),
    ("2d", "canvas2d", "canvas"),
    ("khonggian", "spatial", "space", "cosmos"),
)

# Pre-build fast phrase/token -> sibling terms lookup
_CONCEPT_MAP: dict[str, frozenset[str]] = {}
for _grp in _CONCEPT_GROUPS:
    _grp_set = frozenset(_grp)
    for _term in _grp:
        _prev = _CONCEPT_MAP.get(_term, frozenset())
        _CONCEPT_MAP[_term] = _prev | (_grp_set - {_term})


class SearchCatalogError(RuntimeError):
    """Raised when catalog storage violates schema or path constraints."""


def normalize_vi(text: str) -> str:
    """Fold case and strip Vietnamese diacritics including đ/Đ."""
    mapped = text.translate(_VI_CHAR_MAP)
    decomposed = unicodedata.normalize("NFD", mapped)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", stripped).casefold()


def _is_safe_md_filename(file_name: str) -> bool:
    return (
        isinstance(file_name, str)
        and bool(SAFE_MD_FILE_RE.fullmatch(file_name))
        and ".." not in file_name
        and "/" not in file_name
        and "\\" not in file_name
        and Path(file_name).name == file_name
    )


def _tokenize_norm(norm_text: str) -> list[str]:
    return TOKEN_RE.findall(norm_text)


def _tokenize_accented(text: str) -> list[str]:
    return [t.casefold() for t in ACCENTED_TOKEN_RE.findall(unicodedata.normalize("NFC", text))]


def _apply_protected_compounds(norm_text: str) -> str:
    out = norm_text
    for src, dst in _PROTECTED_COMPOUNDS:
        pat = r"\b" + r"[\s-]+".join(re.escape(p) for p in src.split()) + r"\b"
        out = re.sub(pat, dst, out)
    return out


def _strip_non_visual_no_phrases(norm_text: str) -> str:
    out = norm_text
    for phrase in _NON_VISUAL_NO_PHRASES:
        out = re.sub(rf"\b{re.escape(phrase)}\b", " ", out)
    return out


def _strip_technical_and_action_phrases(norm_text: str) -> str:
    out = norm_text
    for phrase in _TECHNICAL_AND_ACTION_PHRASES:
        out = re.sub(rf"\b{re.escape(phrase)}\b", " ", out)
    return out


def _strip_duration_and_tech_specs(raw_nfc: str) -> str:
    """Strip duration ('30 giây', '20s') & technical format tokens ('1080p', '30fps', 'mp4') BEFORE accent folding."""
    out = _DURATION_EXPR_RE.sub(" ", raw_nfc)
    out = _TECH_SPEC_RE.sub(" ", out)
    return out


def _exact_name_key(text: str) -> str:
    """Canonical accent-insensitive key for exact template-name lookup (before negation parsing)."""
    return " ".join(_tokenize_norm(normalize_vi(text)))


def _contains_term(term: str, spaced_field: str, token_set: frozenset[str]) -> bool:
    """Check whole-word/whole-phrase containment inside a space-separated normalized field."""
    if not term or not spaced_field:
        return False
    if " " not in term:
        return term in token_set
    return f" {term} " in f" {spaced_field} "


@dataclass(frozen=True, slots=True)
class ParsedQuery:
    raw: str
    clean: str
    fold: str
    norm: str
    phrase: str
    accented_tokens: frozenset[str]
    accented_bigrams: frozenset[str]
    positive_tokens: tuple[str, ...]
    concept_units: tuple[str, ...]
    standalone_tokens: tuple[str, ...]
    content_tokens: tuple[str, ...]
    filler_tokens: tuple[str, ...]
    negated_terms: tuple[str, ...]
    positive_phrases: tuple[str, ...]
    preferred_aspect: str | None


def parse_query(query: str) -> ParsedQuery:
    """Extract atomic concept units, standalone topic tokens, aspect hints, accented disambiguators, and negations."""
    clean = " ".join(query.strip().split())
    nfc_clean = unicodedata.normalize("NFC", clean)
    fold = nfc_clean.casefold()

    # Strip duration & technical format specs BEFORE accent folding
    # so "30 giây" never collides with "giấy" (paper).
    no_dur_nfc = _strip_duration_and_tech_specs(nfc_clean)
    raw_norm = normalize_vi(no_dur_nfc)

    # Extract explicit dash-negations like " -3d", "-roblox" (only when dash is preceded by start/whitespace)
    dash_negs: list[str] = []

    def _collect_dash(match: re.Match[str]) -> str:
        tok = match.group(1)
        if tok:
            dash_negs.append(tok)
        return " "

    work = re.sub(r"(?:^|(?<=\s))-([a-z0-9]+)\b", _collect_dash, raw_norm)
    work = _strip_non_visual_no_phrases(work)
    work = _apply_protected_compounds(work)

    # Detect explicit aspect preference (9:16 / 16:9 / dọc / ngang / portrait / landscape) and strip it
    # from topical tokens so technical-only queries like "video dọc 9:16 30 giây có phụ đề" ask for a topic.
    preferred_aspect: str | None = None
    for pat, asp in (
        (r"\b9\s*[:x×\s]\s*16\b", "9:16"),
        (r"\b16\s*[:x×\s]\s*9\b", "16:9"),
    ):
        if re.search(pat, work):
            preferred_aspect = asp
            work = re.sub(pat, " ", work)

    work = _strip_technical_and_action_phrases(work)

    # Preserve clause boundaries (commas, semicolons, slashes, pipes) so negation stops at punctuation
    clause_parts = re.split(r"[,;/|()]+", work)
    pos_tokens: list[str] = []
    neg_phrases: list[str] = list(dash_negs)

    for clause in clause_parts:
        toks = _tokenize_norm(clause)
        i = 0
        n = len(toks)
        while i < n:
            matched_multi = False
            for trig in _NEG_MULTI_TRIGGERS:
                tlen = len(trig)
                if i + tlen <= n and tuple(toks[i : i + tlen]) == trig:
                    i += tlen
                    matched_multi = True
                    break
            is_neg = matched_multi
            if not is_neg and toks[i] in _NEG_SINGLE_TRIGGERS:
                if i + 1 < n:
                    i += 1
                    is_neg = True
            if is_neg:
                neg_buf: list[str] = []
                while i < n and len(neg_buf) < 3:
                    w = toks[i]
                    if w in _NEG_STOP_WORDS or w in _NEG_SINGLE_TRIGGERS:
                        break
                    if any(
                        i + len(tr) <= n and tuple(toks[i : i + len(tr)]) == tr
                        for tr in _NEG_MULTI_TRIGGERS
                    ):
                        break
                    if w in {"dung", "phai", "la", "kieu", "mau", "video", "phong", "cach"} and not neg_buf:
                        i += 1
                        continue
                    neg_buf.append(w)
                    i += 1
                    if len(neg_buf) == 1 and w in {
                        "3d",
                        "2d",
                        "threejs",
                        "canvas",
                        "roblox",
                        "whiteboard",
                        "map",
                        "atlas",
                        "podcast",
                        "pixel",
                    }:
                        break
                    if len(neg_buf) == 2 and " ".join(neg_buf) in _CONCEPT_MAP:
                        break
                if neg_buf:
                    neg_phrases.append(" ".join(neg_buf))
                continue
            pos_tokens.append(toks[i])
            i += 1

    # Extract single-word aspect modifiers from positive tokens (only when not part of a known multi-word concept)
    cleaned_pos: list[str] = []
    for tok in pos_tokens:
        if tok in _ASPECT_MODIFIERS:
            if preferred_aspect is None:
                preferred_aspect = _ASPECT_MODIFIERS[tok]
            continue
        cleaned_pos.append(tok)
    pos_tokens = cleaned_pos

    # Greedy longest-match extraction of multi-word concept phrases (5-gram -> 4-gram -> 3-gram -> 2-gram)
    # Absorbed tokens are evaluated as ATOMIC concept units so individual Vietnamese syllables
    # ("tri" from "tri tue nhan tao", "van" from "phong van") never collide with unrelated compounds!
    concept_units: list[str] = []
    absorbed_indices: set[int] = set()
    i = 0
    n_pos = len(pos_tokens)
    while i < n_pos:
        matched_span = 0
        matched_phrase = ""
        for span in (5, 4, 3, 2):
            if i + span <= n_pos:
                cand = " ".join(pos_tokens[i : i + span])
                if cand in _CONCEPT_MAP:
                    matched_span = span
                    matched_phrase = cand
                    break
        if matched_span:
            concept_units.append(matched_phrase)
            for j in range(i, i + matched_span):
                absorbed_indices.add(j)
            i += matched_span
        else:
            i += 1

    # Remaining non-absorbed tokens split into standalone content tokens vs filler/pure numbers
    standalone_tokens: list[str] = []
    filler_tokens: list[str] = []
    for idx, tok in enumerate(pos_tokens):
        if idx in absorbed_indices:
            continue
        if tok in _FILLER_TOKENS or tok.isdigit():
            filler_tokens.append(tok)
        else:
            standalone_tokens.append(tok)

    # Non-absorbed n-grams (for non-dictionary multi-word phrases like "do thi", "hat dau", "chi tiet")
    pos_phrases: list[str] = list(concept_units)
    for span in (2, 3):
        if n_pos >= span:
            for idx in range(n_pos - span + 1):
                span_indices = range(idx, idx + span)
                # Do not build cross-boundary phrases slicing inside an absorbed atomic concept
                if any(j in absorbed_indices for j in span_indices) and not all(j in absorbed_indices for j in span_indices):
                    continue
                if all(j in absorbed_indices for j in span_indices):
                    continue
                phr = " ".join(pos_tokens[idx : idx + span])
                non_filler = sum(1 for j in span_indices if pos_tokens[j] not in _FILLER_TOKENS and not pos_tokens[j].isdigit())
                if non_filler >= (1 if span == 2 else 2):
                    pos_phrases.append(phr)

    # Accented tokens/bigrams strictly from surviving non-filler topical words
    surviving_norm_set = set(standalone_tokens)
    for cu in concept_units:
        surviving_norm_set.update(cu.split())
    acc_toks = _tokenize_accented(no_dur_nfc)
    diacritic_toks = frozenset(
        t for t in acc_toks if not t.isascii() and normalize_vi(t) in surviving_norm_set
    )
    diacritic_bigrams = frozenset(
        f"{acc_toks[k]} {acc_toks[k + 1]}"
        for k in range(len(acc_toks) - 1)
        if (not acc_toks[k].isascii() or not acc_toks[k + 1].isascii())
        and normalize_vi(acc_toks[k]) in surviving_norm_set
        and normalize_vi(acc_toks[k + 1]) in surviving_norm_set
    )

    content_tokens = tuple(dict.fromkeys([*standalone_tokens, *(t for cu in concept_units for t in cu.split())]))
    dedup_neg = tuple(dict.fromkeys(p for p in neg_phrases if p))

    return ParsedQuery(
        raw=query,
        clean=clean,
        fold=fold,
        norm=normalize_vi(clean),
        phrase=" ".join(pos_tokens),
        accented_tokens=diacritic_toks,
        accented_bigrams=diacritic_bigrams,
        positive_tokens=tuple(pos_tokens),
        concept_units=tuple(dict.fromkeys(concept_units)),
        standalone_tokens=tuple(dict.fromkeys(standalone_tokens)),
        content_tokens=content_tokens,
        filler_tokens=tuple(filler_tokens),
        negated_terms=dedup_neg,
        positive_phrases=tuple(dict.fromkeys(pos_phrases)),
        preferred_aspect=preferred_aspect,
    )


@dataclass(frozen=True, slots=True)
class IndexedProfile:
    id: str
    name: str
    group: str
    file: str
    order: int
    en_name: str
    summary: str
    aspect: str
    renderer: str
    source: str
    demo_status: str
    approval_status: str
    has_demo: bool
    norm_id: str
    exact_name_key: str
    exact_en_key: str
    id_spaced: str
    name_spaced: str
    en_spaced: str
    group_spaced: str
    summary_spaced: str
    id_tokens: frozenset[str]
    name_tokens: frozenset[str]
    en_tokens: frozenset[str]
    group_tokens: frozenset[str]
    summary_tokens: frozenset[str]
    strong_tokens: frozenset[str]
    all_tokens: frozenset[str]
    accented_tokens: frozenset[str]
    accented_bigrams: frozenset[str]
    strong_norm: str
    combined_norm: str
    name_fold: str
    combined_fold: str


def _parse_index_md(skill_dir: Path) -> dict[str, str]:
    """Parse `- Name · references/<file> · <description>` lines from index.md."""
    out: dict[str, str] = {}
    idx_raw = skill_dir / "index.md"
    if not idx_raw.exists() or idx_raw.is_symlink():
        return out
    try:
        idx_path = idx_raw.resolve(strict=True)
    except OSError:
        return out
    if idx_path.parent != skill_dir or not idx_path.is_file() or idx_path.stat().st_size > MAX_CATALOG_BYTES:
        return out
    try:
        lines = idx_path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError):
        return out
    for line in lines:
        s = line.strip()
        if not s.startswith("- "):
            continue
        parts = [p.strip() for p in s[2:].split("·")]
        if len(parts) < 3:
            continue
        ref_part = ""
        desc_parts: list[str] = []
        for idx, p in enumerate(parts):
            if p.startswith("references/") and p.endswith(".md"):
                ref_part = p[len("references/") :]
                desc_parts = parts[idx + 1 :]
                break
        if ref_part and desc_parts:
            desc = " · ".join(desc_parts).strip()
            if desc:
                out[ref_part] = desc
    return out


def _parse_catalog_json(skill_dir: Path) -> dict[str, dict[str, str]]:
    """Parse optional catalog.json (`slug` -> `en`, `reason`) for bilingual EN/VI recall."""
    out: dict[str, dict[str, str]] = {}
    cat_raw = skill_dir / "catalog.json"
    if not cat_raw.exists() or cat_raw.is_symlink():
        return out
    try:
        cat_path = cat_raw.resolve(strict=True)
    except OSError:
        return out
    if cat_path.parent != skill_dir or not cat_path.is_file() or cat_path.stat().st_size > MAX_CATALOG_BYTES:
        return out
    try:
        data = json.loads(cat_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return out
    if not isinstance(data, list):
        return out
    for row in data:
        if not isinstance(row, dict):
            continue
        slug = row.get("slug")
        if isinstance(slug, str) and SLUG_RE.fullmatch(slug):
            out[slug] = {
                "en": str(row.get("en") or "").strip(),
                "reason": str(row.get("reason") or "").strip(),
            }
    return out


def _load_demos_map(skill_dir: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    raw = skill_dir / "demos.json"
    if not raw.exists() or raw.is_symlink():
        return out
    try:
        path = raw.resolve(strict=True)
    except OSError:
        return out
    if path.parent != skill_dir or not path.is_file() or path.stat().st_size > MAX_CATALOG_BYTES:
        return out
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return out
    entries = doc.get("entries") if isinstance(doc, dict) else None
    if not isinstance(entries, list):
        return out
    for e in entries:
        if isinstance(e, dict) and isinstance(e.get("id"), str):
            out[e["id"]] = e
    return out


def _read_style_json(styles_dir: Path | None, tid: str) -> dict[str, Any]:
    if styles_dir is None:
        return {}
    raw = styles_dir / f"{tid}.json"
    if not raw.exists() or raw.is_symlink():
        return {}
    try:
        path = raw.resolve(strict=True)
    except OSError:
        return {}
    if path.parent != styles_dir or not path.is_file() or path.stat().st_size > MAX_STYLE_BYTES:
        return {}
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return doc if isinstance(doc, dict) else {}


def build_chat_command(
    template_id: str,
    *,
    topic: str = "",
    review: bool = False,
    aspect: str | None = None,
    direct_id: bool = False,
) -> str:
    """Build a copyable chat command preserving user topic & flags."""
    parts = ["$templatevid"]
    if direct_id:
        parts.append(template_id)
    else:
        parts.extend(["--template", template_id])
    if aspect in ("9:16", "16:9"):
        parts.extend(["--aspect", aspect])
    if review:
        parts.append("--review")
    clean_topic = " ".join(topic.strip().split())
    if clean_topic:
        parts.append(clean_topic)
    else:
        parts.append("<chủ đề hoặc nội dung của bạn>")
    return " ".join(parts)


def _trim_sentence(text: str, max_len: int = 125) -> str:
    s = " ".join(text.strip().split())
    if not s:
        return ""
    s = re.sub(
        r"^Dựng video theo mẫu [^.]+\.\s*(?:Chọn khi [^.]+\.\s*)?",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()
    if len(s) <= max_len:
        return s.rstrip(".")
    cut = s[:max_len].rsplit(" ", 1)[0].rstrip(".,;:")
    return cut + "…"


def _format_demo_badge(item: IndexedProfile) -> str:
    renderer_label = "Three.js 3D" if item.renderer == "threejs" else "Canvas 2D"
    if item.has_demo:
        return f"có demo độc lập chạy ngay · {item.aspect} · {renderer_label}"
    return f"hồ sơ phong cách, chưa có demo sẵn · {item.aspect} · {renderer_label}"


def _build_reason(
    item: IndexedProfile,
    *,
    exact_match: bool,
    matched_signals: list[str],
) -> str:
    desc = _trim_sentence(item.summary, 110)
    badge = _format_demo_badge(item)
    if exact_match:
        lead = f"Khớp chính xác `{item.id}` ({item.name}, nhóm {item.group})"
    elif matched_signals:
        lead = f"Phù hợp ({', '.join(matched_signals[:3])}) · nhóm {item.group}"
    else:
        lead = f"Nhóm {item.group}"
    if desc:
        return f"{lead}: {desc} ({badge})."
    return f"{lead} ({badge})."


def _expand_negation_terms(neg_terms: tuple[str, ...]) -> tuple[frozenset[str], frozenset[str]]:
    """Expand negated phrases into (neg_phrases, neg_single_tokens) using tight synonym groups."""
    phrases: set[str] = set()
    singles: set[str] = set()
    for term in neg_terms:
        phrases.add(term)
        if " " not in term:
            singles.add(term)
        siblings = _CONCEPT_MAP.get(term, frozenset())
        for sib in siblings:
            phrases.add(sib)
            if " " not in sib:
                singles.add(sib)
    return frozenset(phrases), frozenset(singles)


def _matches_negation(item: IndexedProfile, neg_phrases: frozenset[str], neg_singles: frozenset[str]) -> bool:
    """Return True if candidate matches a user-negated visual concept."""
    if not neg_phrases and not neg_singles:
        return False
    if "3d" in neg_singles or "threejs" in neg_singles:
        if item.renderer == "threejs" or "3d" in item.id_tokens or "3d" in item.name_tokens or "3d" in item.group_tokens:
            return True
    if "2d" in neg_singles or "canvas2d" in neg_singles:
        if item.renderer == "canvas2d" and "3d" not in item.id_tokens:
            return True

    for phrase in neg_phrases:
        if " " in phrase:
            if _contains_term(phrase, item.strong_norm, item.strong_tokens) or _contains_term(
                phrase, item.summary_spaced, item.summary_tokens
            ):
                return True
    for tok in neg_singles:
        if tok in {"3d", "threejs", "2d", "canvas2d"}:
            continue
        if tok in item.strong_tokens:
            return True
        if len(tok) >= 4 and tok in item.summary_tokens:
            return True
    return False


class TemplateSearchIndex:
    """Read-only offline search index covering all 239 TemplateVid style profiles."""

    def __init__(self, skill_dir: Path = SKILL_DIR) -> None:
        self._skill_dir = skill_dir.resolve()
        self._items: list[IndexedProfile] | None = None
        self._by_id: dict[str, IndexedProfile] | None = None
        self._by_exact_name: dict[str, list[IndexedProfile]] | None = None
        self._by_exact_en: dict[str, list[IndexedProfile]] | None = None
        self._tok_idf: dict[str, float] = {}

    def _ensure_loaded(self) -> None:
        if self._items is not None and self._by_id is not None:
            return

        templates_raw = self._skill_dir / "templates.json"
        if templates_raw.is_symlink():
            raise SearchCatalogError("Catalog file must not be a symlink")
        try:
            templates_path = templates_raw.resolve(strict=True)
        except OSError as exc:
            raise SearchCatalogError("Catalog file is unavailable") from exc
        if (
            templates_path.parent != self._skill_dir
            or not templates_path.is_relative_to(self._skill_dir)
            or not templates_path.is_file()
        ):
            raise SearchCatalogError("Catalog path is invalid")
        if templates_path.stat().st_size > MAX_CATALOG_BYTES:
            raise SearchCatalogError("Catalog file exceeds maximum allowed size")

        try:
            raw_data = json.loads(templates_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SearchCatalogError("Catalog JSON is unreadable") from exc
        if not isinstance(raw_data, list):
            raise SearchCatalogError("Catalog root must be an array")

        styles_dir_raw = self._skill_dir / "styles"
        styles_dir: Path | None = None
        if styles_dir_raw.exists() and not styles_dir_raw.is_symlink():
            try:
                resolved = styles_dir_raw.resolve(strict=True)
                if resolved.parent == self._skill_dir and resolved.is_dir():
                    styles_dir = resolved
            except OSError:
                styles_dir = None

        index_descs = _parse_index_md(self._skill_dir)
        catalog_map = _parse_catalog_json(self._skill_dir)
        demos_map = _load_demos_map(self._skill_dir)

        items: list[IndexedProfile] = []
        by_id: dict[str, IndexedProfile] = {}
        by_exact_name: dict[str, list[IndexedProfile]] = {}
        by_exact_en: dict[str, list[IndexedProfile]] = {}
        doc_freq: dict[str, int] = {}

        for idx, entry in enumerate(raw_data):
            if not isinstance(entry, dict):
                raise SearchCatalogError("Catalog entry must be an object")
            tid = entry.get("id")
            name = entry.get("name")
            group = entry.get("group")
            file_name = entry.get("file")
            if (
                not isinstance(tid, str)
                or not (1 <= len(tid) <= MAX_ID_LENGTH)
                or not SLUG_RE.fullmatch(tid)
                or not isinstance(name, str)
                or not name.strip()
                or not isinstance(group, str)
                or not group.strip()
                or not isinstance(file_name, str)
                or not _is_safe_md_filename(file_name)
            ):
                raise SearchCatalogError("Catalog entry failed schema validation")
            if tid in by_id:
                raise SearchCatalogError("Duplicate template id in catalog")

            style = _read_style_json(styles_dir, tid)
            demo = demos_map.get(tid) or {}
            cat = catalog_map.get(tid) or {}

            en_name = cat.get("en", "")
            idx_desc = index_descs.get(file_name, "")
            style_summary = str(style.get("summary") or "").strip()
            cat_reason = cat.get("reason", "")

            display_summary = idx_desc or style_summary or cat_reason
            search_summary_raw = " ".join(p for p in (style_summary, idx_desc, cat_reason) if p)

            aspect = str(style.get("aspect") or "9:16")
            renderer = str(style.get("renderer") or demo.get("renderer") or "canvas2d").lower()
            source = str(style.get("source") or demo.get("source") or "")
            demo_status = str(demo.get("status") or "missing")
            approval_status = str(demo.get("approvalStatus") or "pending_review")
            has_demo = demo_status in STANDALONE_READY_STATUSES

            tech_bits = [renderer]
            if renderer == "threejs":
                tech_bits.append("3d")
            elif renderer == "canvas2d":
                tech_bits.append("2d canvas")

            norm_id = normalize_vi(tid)
            exact_name_k = _exact_name_key(name)
            exact_en_k = _exact_name_key(en_name) if en_name else ""

            norm_name = _apply_protected_compounds(normalize_vi(name))
            norm_en = _apply_protected_compounds(normalize_vi(en_name))
            norm_group = _apply_protected_compounds(normalize_vi(group))
            norm_summary = _apply_protected_compounds(
                normalize_vi(f"{search_summary_raw} {' '.join(tech_bits)}")
            )

            id_tok_list = _tokenize_norm(norm_id)
            name_tok_list = _tokenize_norm(norm_name)
            en_tok_list = _tokenize_norm(norm_en)
            group_tok_list = _tokenize_norm(norm_group)
            summary_tok_list = _tokenize_norm(norm_summary)

            id_spaced = " ".join(id_tok_list)
            name_spaced = " ".join(name_tok_list)
            en_spaced = " ".join(en_tok_list)
            group_spaced = " ".join(group_tok_list)
            summary_spaced = " ".join(summary_tok_list)

            id_tokens = frozenset(id_tok_list)
            name_tokens = frozenset(name_tok_list)
            en_tokens = frozenset(en_tok_list)
            group_tokens = frozenset(group_tok_list)
            summary_tokens = frozenset(summary_tok_list)
            strong_tokens = id_tokens | name_tokens | en_tokens | group_tokens
            all_tokens = strong_tokens | summary_tokens

            acc_src = f"{name} {group} {search_summary_raw}"
            acc_list = _tokenize_accented(acc_src)
            accented_tokens = frozenset(t for t in acc_list if not t.isascii())
            accented_bigrams = frozenset(
                f"{acc_list[i]} {acc_list[i + 1]}"
                for i in range(len(acc_list) - 1)
                if not acc_list[i].isascii() or not acc_list[i + 1].isascii()
            )

            strong_norm = " ".join(p for p in (id_spaced, name_spaced, en_spaced, group_spaced) if p)
            combined_norm = f"{strong_norm} {summary_spaced}".strip()

            profile = IndexedProfile(
                id=tid,
                name=name,
                group=group,
                file=file_name,
                order=idx,
                en_name=en_name,
                summary=display_summary,
                aspect=aspect,
                renderer=renderer,
                source=source,
                demo_status=demo_status,
                approval_status=approval_status,
                has_demo=has_demo,
                norm_id=norm_id,
                exact_name_key=exact_name_k,
                exact_en_key=exact_en_k,
                id_spaced=id_spaced,
                name_spaced=name_spaced,
                en_spaced=en_spaced,
                group_spaced=group_spaced,
                summary_spaced=summary_spaced,
                id_tokens=id_tokens,
                name_tokens=name_tokens,
                en_tokens=en_tokens,
                group_tokens=group_tokens,
                summary_tokens=summary_tokens,
                strong_tokens=strong_tokens,
                all_tokens=all_tokens,
                accented_tokens=accented_tokens,
                accented_bigrams=accented_bigrams,
                strong_norm=strong_norm,
                combined_norm=combined_norm,
                name_fold=unicodedata.normalize("NFC", name).casefold(),
                combined_fold=unicodedata.normalize("NFC", f"{tid} {name} {en_name} {group}").casefold(),
            )
            items.append(profile)
            by_id[tid] = profile
            if exact_name_k:
                by_exact_name.setdefault(exact_name_k, []).append(profile)
            if exact_en_k:
                by_exact_en.setdefault(exact_en_k, []).append(profile)
            for tok in all_tokens:
                doc_freq[tok] = doc_freq.get(tok, 0) + 1

        total_docs = max(1, len(items))
        self._tok_idf = {
            tok: math.log((total_docs + 1.0) / (df + 1.0)) + 1.0
            for tok, df in doc_freq.items()
        }
        self._items = items
        self._by_id = by_id
        self._by_exact_name = by_exact_name
        self._by_exact_en = by_exact_en

    def _idf(self, tok: str) -> float:
        return self._tok_idf.get(tok, 4.5)

    def _phrase_idf(self, phrase: str) -> float:
        toks = phrase.split()
        if not toks:
            return 1.0
        return sum(self._idf(t) for t in toks) / len(toks)

    @property
    def items(self) -> list[IndexedProfile]:
        self._ensure_loaded()
        assert self._items is not None
        return self._items

    def get_by_id(self, template_id: str) -> IndexedProfile | None:
        self._ensure_loaded()
        assert self._by_id is not None
        return self._by_id.get(template_id.strip().lower())

    def _resolve_effective_topic(self, query: str, topic: str, *, is_bare_template_ref: bool) -> str:
        clean_topic = " ".join(topic.strip().split())
        if clean_topic:
            return clean_topic
        if is_bare_template_ref:
            return ""
        return " ".join(query.strip().split())

    def _clarification_payload(self, query: str, limit: int, negated: list[str] | None = None) -> dict[str, Any]:
        return {
            "query": query,
            "limit": limit,
            "total": 0,
            "exactId": None,
            "negated": negated or [],
            "needsClarification": True,
            "clarification": CLARIFICATION_QUESTION,
            "results": [],
        }

    def lookup_exact_id(
        self,
        raw_id: str,
        *,
        suggest_limit: int = 3,
        topic: str = "",
        review: bool = False,
        aspect: str | None = None,
    ) -> dict[str, Any]:
        """Strictly validate a template ID; never silently fall back on invalid ID."""
        self._ensure_loaded()
        clean = raw_id.strip()
        profile = self.get_by_id(clean)
        if profile is not None:
            return {
                "found": True,
                "id": profile.id,
                "template": self._format_hit(
                    profile,
                    score=3000,
                    exact_match=True,
                    signals=["ID chính xác"],
                    topic=topic,
                    review=review,
                    aspect=aspect,
                ),
                "suggestions": [],
            }
        suggestions: list[dict[str, Any]] = []
        if clean:
            res = self.search(
                clean.replace("-", " "),
                limit=suggest_limit,
                topic=topic,
                review=review,
                aspect=aspect,
            )
            if not topic.strip():
                for item in res["results"]:
                    item["command"] = build_chat_command(item["id"], topic="", review=review, aspect=aspect)
            suggestions = res["results"]
        return {
            "found": False,
            "id": clean,
            "error": f"Không tìm thấy mẫu có ID '{clean}' trong {len(self.items)} hồ sơ TemplateVid. Không tự chọn thay thế.",
            "suggestions": suggestions,
        }

    def _format_hit(
        self,
        item: IndexedProfile,
        *,
        score: int,
        exact_match: bool,
        signals: list[str],
        topic: str = "",
        review: bool = False,
        aspect: str | None = None,
    ) -> dict[str, Any]:
        return {
            "id": item.id,
            "name": item.name,
            "group": item.group,
            "file": item.file,
            "score": score,
            "exactMatch": exact_match,
            "aspect": item.aspect,
            "renderer": item.renderer,
            "demoStatus": item.demo_status,
            "hasDemo": item.has_demo,
            "reason": _build_reason(item, exact_match=exact_match, matched_signals=signals),
            "command": build_chat_command(item.id, topic=topic, review=review, aspect=aspect),
        }

    def search(
        self,
        query: str,
        *,
        limit: int = 10,
        topic: str = "",
        review: bool = False,
        aspect: str | None = None,
    ) -> dict[str, Any]:
        """Search all 239 profiles with exact ID/name priority, concept-unit IDF scoring, clarification detection, and dropoff gating."""
        self._ensure_loaded()
        assert self._items is not None and self._by_id is not None
        assert self._by_exact_name is not None and self._by_exact_en is not None

        clean = " ".join(query.strip().split())
        if not clean:
            return self._clarification_payload(query, limit)

        # STEP 1: Exact ID & exact template name priority BEFORE negation or technical stripping!
        direct_id_key = clean.lower()
        exact_id_profile = self._by_id.get(direct_id_key)
        if exact_id_profile is not None:
            eff_topic = self._resolve_effective_topic(clean, topic, is_bare_template_ref=True)
            return {
                "query": query,
                "limit": limit,
                "total": 1,
                "exactId": exact_id_profile.id,
                "negated": [],
                "needsClarification": False,
                "clarification": None,
                "results": [
                    self._format_hit(
                        exact_id_profile,
                        score=3000,
                        exact_match=True,
                        signals=[f"ID `{exact_id_profile.id}`"],
                        topic=eff_topic,
                        review=review,
                        aspect=aspect,
                    )
                ][:limit],
            }

        name_key = _exact_name_key(clean)
        exact_name_hits = self._by_exact_name.get(name_key) or self._by_exact_en.get(name_key)
        if exact_name_hits:
            clean_fold = unicodedata.normalize("NFC", clean).casefold()
            ordered_exact = sorted(
                exact_name_hits,
                key=lambda p: (0 if p.name_fold == clean_fold else 1, p.order),
            )
            eff_topic = self._resolve_effective_topic(clean, topic, is_bare_template_ref=True)
            results = [
                self._format_hit(
                    p,
                    score=2800 - idx * 5,
                    exact_match=True,
                    signals=[f"tên '{p.name}'"],
                    topic=eff_topic,
                    review=review,
                    aspect=aspect,
                )
                for idx, p in enumerate(ordered_exact[:limit])
            ]
            return {
                "query": query,
                "limit": limit,
                "total": len(ordered_exact),
                "exactId": ordered_exact[0].id if len(ordered_exact) == 1 else None,
                "negated": [],
                "needsClarification": False,
                "clarification": None,
                "results": results,
            }

        # STEP 2: Full query parsing (duration/tech stripping, protected compounds, negation, atomic concept units)
        pq = parse_query(clean)
        neg_phrases, neg_singles = _expand_negation_terms(pq.negated_terms)

        # If ZERO concept units AND ZERO standalone topical tokens remain, the user only provided
        # empty/filler/technical specs (e.g. "làm video", "một video 30 giây có phụ đề", "không 3d").
        # Return 0 results with ONE clear clarifying question (never guess or fabricate!).
        if not pq.concept_units and not pq.standalone_tokens:
            return self._clarification_payload(query, limit, list(pq.negated_terms))

        # Precompute bilingual concept sets for atomic multi-word concept units and standalone tokens
        concept_unit_sets: list[tuple[str, frozenset[str]]] = [
            (cu, frozenset({cu}) | _CONCEPT_MAP.get(cu, frozenset())) for cu in pq.concept_units
        ]
        expanded_singles: list[tuple[str, frozenset[str]]] = [
            (tok, _CONCEPT_MAP.get(tok, frozenset()))
            for tok in pq.standalone_tokens
            if tok in _CONCEPT_MAP
        ]
        non_concept_phrases = [p for p in pq.positive_phrases if p not in pq.concept_units]

        total_units = len(pq.concept_units) + len(pq.standalone_tokens)
        unit_weights: dict[str, float] = {}
        for cu in pq.concept_units:
            unit_weights[f"c:{cu}"] = max(2.2, self._phrase_idf(cu))
        for tok in pq.standalone_tokens:
            unit_weights[f"t:{tok}"] = self._idf(tok)
        total_weight_sum = sum(unit_weights.values()) or 1.0

        eff_topic = self._resolve_effective_topic(clean, topic, is_bare_template_ref=False)
        eff_aspect = aspect if aspect in ("9:16", "16:9") else None
        scored: list[tuple[float, bool, int, int, IndexedProfile, list[str]]] = []

        for item in self._items:
            if _matches_negation(item, neg_phrases, neg_singles):
                continue

            score = 0.0
            exact_match = False
            signals: list[str] = []
            matched_units: set[str] = set()
            strong_unit_hits = 0
            concept_unit_hits = 0
            phrase_hits = 0

            # 1. Exact/near-exact full-query field matches
            if pq.phrase and item.id_spaced == pq.phrase:
                score += 2200.0
                exact_match = True
                signals.append(f"ID `{item.id}`")
            if pq.phrase and (item.name_spaced == pq.phrase or (item.en_spaced and item.en_spaced == pq.phrase)):
                score += 2000.0
                exact_match = True
                signals.append(f"tên '{item.name}'")
            if pq.phrase and item.group_spaced == pq.phrase:
                score += 1100.0
                signals.append(f"nhóm {item.group}")
                strong_unit_hits += 1

            if pq.phrase and len(pq.phrase) >= 2:
                phrase_idf = self._phrase_idf(pq.phrase)
                if item.norm_id.startswith(pq.norm) or item.name_spaced.startswith(pq.phrase):
                    score += 110.0 * phrase_idf
                if _contains_term(pq.phrase, item.name_spaced, item.name_tokens):
                    score += 125.0 * phrase_idf
                    if f"tên '{item.name}'" not in signals:
                        signals.append(f"tên '{item.name}'")
                if _contains_term(pq.phrase, item.id_spaced, item.id_tokens):
                    score += 110.0 * phrase_idf
                if item.en_spaced and _contains_term(pq.phrase, item.en_spaced, item.en_tokens):
                    score += 100.0 * phrase_idf
                    signals.append(f"EN '{item.en_name}'")
                if _contains_term(pq.phrase, item.group_spaced, item.group_tokens):
                    score += 90.0 * phrase_idf
                    if f"nhóm {item.group}" not in signals:
                        signals.append(f"nhóm {item.group}")
                if _contains_term(pq.phrase, item.summary_spaced, item.summary_tokens):
                    score += 65.0 * phrase_idf

            # 2. Atomic multi-word concept unit scoring (direct phrase > strong sibling > summary sibling)
            for cu, term_set in concept_unit_sets:
                best_cu_score = 0.0
                best_cu_strong = False
                best_cu_label = ""

                # Direct exact compound match scores highest
                cu_idf = max(2.2, self._phrase_idf(cu))
                cu_mult = 1.6 if cu.count(" ") >= 2 else 1.2
                if _contains_term(cu, item.name_spaced, item.name_tokens):
                    best_cu_score = max(best_cu_score, 175.0 * cu_idf * cu_mult)
                    best_cu_strong = True
                    best_cu_label = f"khớp '{item.name}'"
                if _contains_term(cu, item.id_spaced, item.id_tokens):
                    best_cu_score = max(best_cu_score, 165.0 * cu_idf * cu_mult)
                    best_cu_strong = True
                if item.en_spaced and _contains_term(cu, item.en_spaced, item.en_tokens):
                    best_cu_score = max(best_cu_score, 155.0 * cu_idf * cu_mult)
                    best_cu_strong = True
                if _contains_term(cu, item.group_spaced, item.group_tokens):
                    best_cu_score = max(best_cu_score, 125.0 * cu_idf * cu_mult)
                    best_cu_strong = True
                    if not best_cu_label:
                        best_cu_label = f"nhóm {item.group}"
                if _contains_term(cu, item.summary_spaced, item.summary_tokens):
                    best_cu_score = max(best_cu_score, 105.0 * cu_idf * cu_mult)

                # Concept sibling matching (e.g. "tri tue nhan tao" -> "ai", "llm", "neural", "tac tu")
                matched_sib_in_name = False
                matched_sib_in_group = False
                matched_sib_count = 0
                for sib in term_set:
                    if sib == cu:
                        continue
                    sib_idf = self._phrase_idf(sib)
                    w_mult = 1.35 if sib.count(" ") >= 2 else (1.15 if " " in sib else 1.0)
                    in_name_or_id = (
                        _contains_term(sib, item.name_spaced, item.name_tokens)
                        or _contains_term(sib, item.id_spaced, item.id_tokens)
                        or (item.en_spaced and _contains_term(sib, item.en_spaced, item.en_tokens))
                    )
                    in_group = _contains_term(sib, item.group_spaced, item.group_tokens)
                    in_summary = _contains_term(sib, item.summary_spaced, item.summary_tokens)
                    if in_name_or_id or in_group or in_summary:
                        matched_sib_count += 1
                    if in_name_or_id:
                        matched_sib_in_name = True
                        cand_s = 115.0 * min(sib_idf, 4.8) * w_mult
                        if cand_s > best_cu_score:
                            best_cu_score = cand_s
                            best_cu_strong = True
                            best_cu_label = "khớp chủ đề/phong cách"
                    if in_group:
                        matched_sib_in_group = True
                        cand_s = 88.0 * min(sib_idf, 4.2) * w_mult
                        if cand_s > best_cu_score:
                            best_cu_score = cand_s
                            best_cu_strong = True
                            best_cu_label = f"nhóm {item.group}"
                    if not in_name_or_id and not in_group and in_summary:
                        cand_s = 54.0 * min(sib_idf, 4.2) * w_mult
                        if cand_s > best_cu_score:
                            best_cu_score = cand_s

                if matched_sib_in_name and matched_sib_in_group:
                    best_cu_score += 85.0
                if matched_sib_count >= 2:
                    best_cu_score += min(matched_sib_count - 1, 3) * 45.0
                if best_cu_score > 0.0:
                    score += best_cu_score
                    matched_units.add(f"c:{cu}")
                    concept_unit_hits += 1
                    phrase_hits += 1
                    if best_cu_strong:
                        strong_unit_hits += 1
                    if best_cu_label and best_cu_label not in signals:
                        signals.append(best_cu_label)

            # 3. Non-concept multi-word phrases (e.g. "do thi", "hat dau")
            for phr in non_concept_phrases:
                w_count = phr.count(" ") + 1
                p_idf = self._phrase_idf(phr) * (1.5 if w_count >= 3 else 1.0)
                if _contains_term(phr, item.name_spaced, item.name_tokens):
                    score += 120.0 * p_idf
                    phrase_hits += 1
                    if f"khớp '{item.name}'" not in signals:
                        signals.append(f"khớp '{item.name}'")
                elif _contains_term(phr, item.id_spaced, item.id_tokens):
                    score += 110.0 * p_idf
                    phrase_hits += 1
                elif item.en_spaced and _contains_term(phr, item.en_spaced, item.en_tokens):
                    score += 95.0 * p_idf
                    phrase_hits += 1
                elif _contains_term(phr, item.group_spaced, item.group_tokens):
                    score += 78.0 * p_idf
                    phrase_hits += 1
                    if f"nhóm {item.group}" not in signals:
                        signals.append(f"nhóm {item.group}")
                elif _contains_term(phr, item.summary_spaced, item.summary_tokens):
                    score += 62.0 * p_idf
                    phrase_hits += 1

            # 4. Standalone topical tokens (IDF-weighted direct + tight concept siblings)
            for tok in pq.standalone_tokens:
                idf = self._idf(tok)
                tok_hit = False
                tok_strong = False
                if tok in item.name_tokens:
                    score += 62.0 * idf
                    tok_hit = True
                    tok_strong = True
                elif len(tok) >= 4 and tok in item.name_spaced:
                    score += 20.0 * idf
                    tok_hit = True
                    tok_strong = True

                if tok in item.id_tokens:
                    score += 58.0 * idf
                    tok_hit = True
                    tok_strong = True
                elif len(tok) >= 4 and tok in item.id_spaced:
                    score += 18.0 * idf
                    tok_hit = True
                    tok_strong = True

                if tok in item.en_tokens:
                    score += 50.0 * idf
                    tok_hit = True
                    tok_strong = True

                if tok in item.group_tokens:
                    score += 36.0 * idf
                    tok_hit = True
                    tok_strong = True
                elif len(tok) >= 4 and tok in item.group_spaced:
                    score += 12.0 * idf
                    tok_hit = True
                    tok_strong = True

                if tok in item.summary_tokens:
                    score += 26.0 * idf
                    tok_hit = True

                if tok_hit:
                    matched_units.add(f"t:{tok}")
                    if tok_strong:
                        strong_unit_hits += 1

            for tok, sibs in expanded_singles:
                if f"t:{tok}" in matched_units:
                    continue
                best_s = 0.0
                best_strong = False
                for sib in sibs:
                    sib_idf = min(self._phrase_idf(sib), 4.5)
                    if (
                        _contains_term(sib, item.name_spaced, item.name_tokens)
                        or _contains_term(sib, item.id_spaced, item.id_tokens)
                        or (item.en_spaced and _contains_term(sib, item.en_spaced, item.en_tokens))
                    ):
                        cand_s = 48.0 * sib_idf
                        if cand_s > best_s:
                            best_s = cand_s
                            best_strong = True
                    elif _contains_term(sib, item.group_spaced, item.group_tokens):
                        cand_s = 34.0 * sib_idf
                        if cand_s > best_s:
                            best_s = cand_s
                            best_strong = True
                    elif _contains_term(sib, item.summary_spaced, item.summary_tokens):
                        cand_s = 22.0 * sib_idf
                        if cand_s > best_s:
                            best_s = cand_s
                if best_s > 0.0:
                    score += best_s
                    matched_units.add(f"t:{tok}")
                    if best_strong:
                        strong_unit_hits += 1

            # 5. Accented Vietnamese disambiguation bonus
            acc_bg_hits = len(pq.accented_bigrams & item.accented_bigrams)
            if acc_bg_hits:
                score += acc_bg_hits * 145.0
            acc_tok_hits = len(pq.accented_tokens & item.accented_tokens)
            if acc_tok_hits:
                score += acc_tok_hits * 28.0
            if pq.fold and pq.fold in item.name_fold:
                score += 65.0
            elif pq.fold and pq.fold in item.combined_fold:
                score += 25.0

            # Soft aspect preference boost (only AFTER real topical match exists)
            covered_count = len(matched_units)
            if covered_count > 0 and pq.preferred_aspect and item.aspect == pq.preferred_aspect:
                score += 40.0

            # Weighted unit coverage across concept units + standalone tokens
            coverage = covered_count / total_units if total_units else 0.0
            matched_weight = sum(unit_weights[u] for u in matched_units)
            weight_coverage = matched_weight / total_weight_sum

            # No-fabrication relevance floor!
            if not exact_match:
                if total_units == 1:
                    if covered_count == 0:
                        continue
                elif total_units == 2:
                    if covered_count < 2 and not (strong_unit_hits >= 1 and score >= 190.0):
                        continue
                else:
                    if covered_count == 0:
                        continue
                    has_phrase_signal = phrase_hits > 0 or acc_bg_hits > 0
                    if coverage < 0.40 and weight_coverage < 0.45 and not (has_phrase_signal and score >= 360.0):
                        continue
                    if not has_phrase_signal and strong_unit_hits == 0:
                        continue
                    # Guard against pure diacritic-stripped homograph collisions on accented Vietnamese queries
                    # (e.g. "phở"->"phố", "hỏa"->"hóa") when zero accented words and zero concepts actually match.
                    if (
                        len(pq.accented_tokens) >= 2
                        and acc_tok_hits == 0
                        and acc_bg_hits == 0
                        and concept_unit_hits == 0
                    ):
                        continue
                    if score < 140.0:
                        continue

            score += weight_coverage * 180.0
            if covered_count == total_units and total_units >= 2:
                score += 120.0

            if score > 0.0:
                scored.append((score, exact_match, covered_count, strong_unit_hits, item, signals))

        # When a complete subject + tone match exists, omit suggestions that
        # only share the topic or the palette (e.g. light news for a dark brief).
        tones = [terms for _, terms in concept_unit_sets if terms & {"dark", "light"}]
        subjects = [cu for cu, terms in concept_unit_sets if terms not in tones]
        if tones and subjects:
            def matches_brief(profile: IndexedProfile) -> bool:
                return any(_contains_term(cu, profile.strong_norm, profile.strong_tokens)
                           for cu in subjects) and all(
                    any(_contains_term(term, profile.strong_norm, profile.strong_tokens)
                        or _contains_term(term, profile.summary_spaced, profile.summary_tokens)
                        for term in group) for group in tones
                )

            complete = [entry for entry in scored if matches_brief(entry[4])]
            if complete:
                scored = complete

        scored.sort(key=lambda tup: (-tup[0], not tup[1], tup[4].order))

        # Relative relevance dropoff gate: never pad weak unrelated tail matches just to fill limit=3!
        if len(scored) > 1:
            top_score = scored[0][0]
            top_exact = scored[0][1]
            top_cov = scored[0][2]
            top_strong = scored[0][3]
            filtered: list[tuple[float, bool, int, int, IndexedProfile, list[str]]] = [scored[0]]
            for entry in scored[1:]:
                sc, ex, cov, st_hits, _, _ = entry
                if ex:
                    filtered.append(entry)
                    continue
                if top_exact and sc < top_score * 0.30:
                    continue
                if top_score >= 600.0 and sc < top_score * 0.25:
                    continue
                if top_score >= 600.0 and sc < top_score * 0.36 and (st_hits == 0 or (top_strong >= 1 and cov < top_cov)):
                    continue
                if top_score >= 900.0 and st_hits == 0 and sc < top_score * 0.45:
                    continue
                filtered.append(entry)
            scored = filtered

        bounded = scored[:limit]

        return {
            "query": query,
            "limit": limit,
            "total": len(scored),
            "exactId": None,
            "negated": list(pq.negated_terms),
            "needsClarification": False,
            "clarification": None,
            "results": [
                self._format_hit(
                    item,
                    score=int(round(sc)),
                    exact_match=ex,
                    signals=sigs,
                    topic=eff_topic,
                    review=review,
                    aspect=eff_aspect,
                )
                for sc, ex, _, _, item, sigs in bounded
            ],
        }


def search_templates(
    query: str,
    *,
    skill_dir: Path = SKILL_DIR,
    limit: int = 10,
    topic: str = "",
    review: bool = False,
    aspect: str | None = None,
) -> dict[str, Any]:
    """Convenience one-shot offline search helper."""
    return TemplateSearchIndex(skill_dir).search(
        query,
        limit=limit,
        topic=topic,
        review=review,
        aspect=aspect,
    )
