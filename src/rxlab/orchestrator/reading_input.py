"""1. çağrı istemi; istemci içe aktarmaz, SFT verisi (Kart 1.4) HTTP'siz ulaşır."""

from pathlib import Path

PROMPTS_DIR = Path(__file__).parent / "prompts"


def load_prompt(name: str) -> str:
    """Tek yükleme noktası: SFT verisi ile çıkarım aynı istemi buradan alır (kopya yok)."""
    return (PROMPTS_DIR / name).read_text(encoding="utf-8").strip()


READING_PROMPT = load_prompt("reading.txt")


def reading_messages(note: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": READING_PROMPT},
        {"role": "user", "content": note},
    ]
