"""2. çağrının (karar) biçimi ve ayrıştırıcısı (§3.5, K106, schemas/decision.regex.md).

Biçim: isteğe bağlı <think>…</think>, ardından sırayla [AKSIYON: …], [GEREKÇE: …],
[LAB: …] ve [EKSİK: …] (Türkçe; İngilizce satır ve etiket geçersizdir). [AKSIYON] değeri
Türkçe karar etiketidir (ONAYLA, DOZ_DÜZELT…), İngilizce DecisionLabel döner. LAB ve EKSİK
satırları boşsa yazılmayabilir (tezin çok bulgulu örneği böyle); SOR kararında EKSİK zorunludur;
`missing` modelin yazdığı Türkçe metindir. Düşünme uzunluğu (≤ 250 token) burada değil,
tokenizer'ın olduğu yerde denetlenir.
"""

import re
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.enums import DecisionLabel
from rxlab.contracts.model_boundary import (
    DECISION_LABEL_FROM_TR,
    LINE_ACTION,
    LINE_LAB,
    LINE_MISSING,
    LINE_ORDER,
    LINE_RATIONALE,
)

FormatErrorKind = Literal[
    "THINK_NOT_CLOSED",
    "THINK_TOO_LONG",
    "LINE_INVALID",
    "ORDER_INVALID",
    "DECISION_INVALID",
    "RATIONALE_EMPTY",
    "MISSING_REQUIRED",
]

_THINKING = re.compile(r"\A\s*<think>(?P<text>.*?)</think>", re.DOTALL)
# Why: değer kapanış köşeli parantezine kadar açgözlü alınır; gerekçe içinde ']' geçebilir
_LINE = re.compile(rf"\A\[(?P<name>{'|'.join(LINE_ORDER)}):[ \t]*(?P<value>.*)\]\Z")
_REQUIRED = {LINE_ACTION, LINE_RATIONALE}


class FormatError(ValueError):
    def __init__(self, kind: FormatErrorKind, detail: str):
        super().__init__(f"{kind}: {detail}")
        self.kind = kind


class DecisionOutput(Contract):
    thinking: str | None
    decision: DecisionLabel
    rationale: str
    lab: str
    missing: str


def parse_decision(text: str) -> DecisionOutput:
    """Model çıktısını ayrıştırır; biçim bozuksa FormatError (tür ödülde ayrı sayılır)."""
    thinking = None
    body = text
    if body.lstrip().startswith("<think>"):
        match = _THINKING.match(body)
        if match is None:
            raise FormatError("THINK_NOT_CLOSED", "</think> yok")
        thinking = match["text"].strip()
        body = body[match.end() :]
    values: dict[str, str] = {}
    position = 0
    for line in (s.strip() for s in body.strip().splitlines()):
        if not line:
            continue
        match = _LINE.match(line)
        if match is None:
            raise FormatError("LINE_INVALID", line[:60])
        name = match["name"]
        new_position = LINE_ORDER.index(name)
        if name in values or new_position < position:
            raise FormatError("ORDER_INVALID", name)
        position = new_position
        values[name] = match["value"].strip()
    missing_required = _REQUIRED - values.keys()
    if missing_required:
        raise FormatError("ORDER_INVALID", f"eksik satır: {sorted(missing_required)}")
    try:
        decision = DECISION_LABEL_FROM_TR[values[LINE_ACTION]]
    except KeyError:
        raise FormatError("DECISION_INVALID", values[LINE_ACTION]) from None
    if not values[LINE_RATIONALE]:
        raise FormatError("RATIONALE_EMPTY", "")
    missing = values.get(LINE_MISSING, "")
    if decision is DecisionLabel.ASK and not missing:
        raise FormatError("MISSING_REQUIRED", "SOR kararında [EKSİK] dolu olmalı")
    return DecisionOutput(
        thinking=thinking,
        decision=decision,
        rationale=values[LINE_RATIONALE],
        lab=values.get(LINE_LAB, ""),
        missing=missing,
    )
