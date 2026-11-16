"""İki çağrılı akış: 1. çağrı (okuma) burada; Orchestrator sınıfı 5.3'te eklenir (K53)."""

from rxlab.contracts.reading import Reading
from rxlab.orchestrator.client import ModelClient, Thinking
from rxlab.orchestrator.reading_input import READING_PROMPT, reading_messages

__all__ = ["READING_MAX_TOKENS", "READING_PROMPT", "read_note", "reading_messages"]

# Why: Faz 4 üreticisinin 1.000 altın okuması (tohum 0-999) /tokenize ile ölçüldü. Sunucu
# JSON'u girintili yazıyor (indent=2); girintili ölçüm: ortanca 417, p95 673, en uzun 906
# belirteç (sıkı biçimde en uzun 532; 768 ham modelde kesildi). En uzun + ~%41 pay = 1280.
# Taşarsa istemci TruncatedOutput yükseltir.
READING_MAX_TOKENS = 1280


def read_note(client: ModelClient, note: str) -> Reading:
    """1. çağrı: notu okuma JSON'una döker; şemaya uymayan cevap ValidationError yükseltir."""
    answer = client.complete(
        reading_messages(note),
        json_schema=Reading.model_json_schema(),
        thinking=Thinking.OFF,  # K53: okumada düşünme kapalı
        max_tokens=READING_MAX_TOKENS,
    )
    return Reading.model_validate_json(answer)
