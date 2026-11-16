"""2. çağrının (karar) biçimi ve ayrıştırıcısı (§3.5, schemas/decision.regex.md).

Biçim: isteğe bağlı <think>…</think>, ardından sırayla [DECISION: …], [RATIONALE: …],
[LAB: …] ve [MISSING: …]. LAB ve MISSING satırları boşsa yazılmayabilir (tezin çok bulgulu
örneği böyle); ASK kararında MISSING zorunludur. Düşünme uzunluğu (≤ 250 token) burada
değil, tokenizer'ın olduğu yerde denetlenir.
"""

import re
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.enums import DecisionLabel

FormatErrorKind = Literal[
    "THINK_NOT_CLOSED",
    "LINE_INVALID",
    "ORDER_INVALID",
    "DECISION_INVALID",
    "RATIONALE_EMPTY",
    "MISSING_REQUIRED",
]

_THINKING = re.compile(r"\A\s*<think>(?P<text>.*?)</think>", re.DOTALL)
# Why: değer kapanış köşeli parantezine kadar açgözlü alınır; gerekçe içinde ']' geçebilir
_LINE = re.compile(
    r"\A\[(?P<name>DECISION|RATIONALE|LAB|MISSING):[ \t]*(?P<value>.*)\]\Z"
)
_ORDER = ("DECISION", "RATIONALE", "LAB", "MISSING")
_REQUIRED = {"DECISION", "RATIONALE"}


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
        new_position = _ORDER.index(name)
        if name in values or new_position < position:
            raise FormatError("ORDER_INVALID", name)
        position = new_position
        values[name] = match["value"].strip()
    missing_required = _REQUIRED - values.keys()
    if missing_required:
        raise FormatError("ORDER_INVALID", f"eksik satır: {sorted(missing_required)}")
    try:
        decision = DecisionLabel(values["DECISION"])
    except ValueError:
        raise FormatError("DECISION_INVALID", values["DECISION"]) from None
    if not values["RATIONALE"]:
        raise FormatError("RATIONALE_EMPTY", "")
    missing = values.get("MISSING", "")
    if decision is DecisionLabel.ASK and not missing:
        raise FormatError("MISSING_REQUIRED", "ASK kararında [MISSING] dolu olmalı")
    return DecisionOutput(
        thinking=thinking,
        decision=decision,
        rationale=values["RATIONALE"],
        lab=values.get("LAB", ""),
        missing=missing,
    )
