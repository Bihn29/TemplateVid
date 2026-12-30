"""Optional Edge TTS narration. Network only on explicit invocation."""
import argparse
import asyncio
import json
import math
import unicodedata
from pathlib import Path
import re

VOICES = {
    "nam-minh": "vi-VN-NamMinhNeural", "hoai-my": "vi-VN-HoaiMyNeural",
    "christopher": "en-US-ChristopherNeural", "aria": "en-US-AriaNeural",
}


def restore_punctuation(text, words):
    """Restore script punctuation only for a complete, unambiguous token match."""
    tokens = unicodedata.normalize("NFC", text).split()
    if len(tokens) != len(words):
        return words
    result = []
    for token, item in zip(tokens, words):
        spoken = unicodedata.normalize("NFC", item["word"])
        if spoken != token and spoken != token.strip(".,!?…:;“”‘’«»()"):
            # Numbers and abbreviations may have been expanded by the voice.
            return words
        result.append({**item, "word": token})
    return result


async def collect(stream):
    audio = bytearray()
    words = []
    async for part in stream:
        if part["type"] == "audio":
            audio.extend(part["data"])
        elif part["type"] == "WordBoundary":
            start = part["offset"] / 10_000_000
            end = start + part["duration"] / 10_000_000
            text = part["text"].strip()
            if not text or not (0 <= start < end and math.isfinite(end)):
                raise ValueError("Mốc từ không hợp lệ.")
            if words and start < words[-1]["end"]:
                if start <= words[-1]["start"]:
                    raise ValueError("Mốc từ không tăng.")
                words[-1]["end"] = start
            words.append({"word": text, "start": start, "end": round(end, 7)})
    if not audio:
        raise ValueError("Dịch vụ không trả âm thanh.")
    return audio, words


def main():
    p = argparse.ArgumentParser(description="Tạo bản thu bằng Edge TTS khi đã được phép gửi lời đọc tới Microsoft.")
    p.add_argument("source", type=Path, help="Lời đọc TXT UTF-8")
    p.add_argument("--voice", default="nam-minh", help="nam-minh, hoai-my, christopher, aria hoặc mã giọng Edge")
    p.add_argument("--rate", default=0, type=int, choices=range(-50, 51), metavar="PERCENT")
    p.add_argument("--out", type=Path, required=True, help="Thư mục mới")
    p.add_argument("--allow-online", action="store_true")
    a = p.parse_args()
    if not a.allow_online:
        p.error("Chưa cho phép gửi lời đọc. Dùng giọng AI hoặc tệp có sẵn.")
    voice = VOICES.get(a.voice, a.voice)
    if not re.fullmatch(r"[a-z]{2,3}-[A-Z]{2}-[a-zA-Z0-9]+Neural", voice):
        p.error("Sai mã giọng Edge.")
    if a.out.exists() or a.out.is_symlink():
        p.error("Đã có thư mục đầu ra. Chọn nơi khác để giữ bản cũ.")
    if a.source.suffix.lower() != ".txt" or not a.source.is_file():
        p.error("Cần tệp lời đọc .txt.")
    text = a.source.read_text(encoding="utf-8-sig").strip()
    if not text:
        p.error("Lời đọc trống.")
    try:
        import edge_tts
    except ImportError:
        p.error("Thiếu edge-tts tùy chọn. Có thể dùng tệp giọng đọc bên ngoài.")
    try:
        stream = edge_tts.Communicate(text, voice=voice, rate=f"{a.rate:+d}%", boundary="WordBoundary")
        audio, words = asyncio.run(collect(stream.stream()))
    except Exception as exc:
        p.error(f"Không tạo được bản thu Edge ({type(exc).__name__}). Thử lại hoặc dùng tệp giọng đọc.")
    words = restore_punctuation(text, words)
    a.out.mkdir(parents=True, exist_ok=False)
    with (a.out / "voice.mp3").open("xb") as f:
        f.write(audio)
    with (a.out / "words.json").open("x", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=2)
    print(voice, len(audio), "bytes", len(words), "mốc từ" if words else "chưa có mốc từ, cần ước lượng")


if __name__ == "__main__":
    main()
