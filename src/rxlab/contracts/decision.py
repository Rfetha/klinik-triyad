"""2. çağrının (karar) biçimi ve ayrıştırıcısı (§3.5, schemas/decision.regex.md).

Biçim: isteğe bağlı <think>…</think>, ardından sırayla [AKSIYON: …], [GEREKÇE: …],
[LAB: …] ve [EKSİK: …]. LAB ve EKSİK satırları boşsa yazılmayabilir (tezin çok bulgulu
örneği böyle); SOR kararında EKSİK zorunludur. Düşünme uzunluğu (≤ 250 token) burada
değil, tokenizer'ın olduğu yerde denetlenir.
"""

import re
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.enums import DecisionLabel

FormatErrorKind = Literal[
    "DUSUNME_KAPANMADI",
    "SATIR_GECERSIZ",
    "SIRA_HATALI",
    "AKSIYON_GECERSIZ",
    "GEREKCE_BOS",
    "EKSIK_GEREKLI",
]

_THINKING = re.compile(r"\A\s*<think>(?P<metin>.*?)</think>", re.DOTALL)
# Why: değer kapanış köşeli parantezine kadar açgözlü alınır; gerekçe içinde ']' geçebilir
_LINE = re.compile(r"\A\[(?P<name>AKSIYON|GEREKÇE|LAB|EKSİK):[ \t]*(?P<value>.*)\]\Z")
_ORDER = ("AKSIYON", "GEREKÇE", "LAB", "EKSİK")
_REQUIRED = {"AKSIYON", "GEREKÇE"}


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
            raise FormatError("DUSUNME_KAPANMADI", "</think> yok")
        thinking = match["metin"].strip()
        body = body[match.end() :]
    values: dict[str, str] = {}
    position = 0
    for line in (s.strip() for s in body.strip().splitlines()):
        if not line:
            continue
        match = _LINE.match(line)
        if match is None:
            raise FormatError("SATIR_GECERSIZ", line[:60])
        name = match["name"]
        new_position = _ORDER.index(name)
        if name in values or new_position < position:
            raise FormatError("SIRA_HATALI", name)
        position = new_position
        values[name] = match["value"].strip()
    missing_required = _REQUIRED - values.keys()
    if missing_required:
        raise FormatError("SIRA_HATALI", f"eksik satır: {sorted(missing_required)}")
    try:
        decision = DecisionLabel(values["AKSIYON"])
    except ValueError:
        raise FormatError("AKSIYON_GECERSIZ", values["AKSIYON"]) from None
    if not values["GEREKÇE"]:
        raise FormatError("GEREKCE_BOS", "")
    missing = values.get("EKSİK", "")
    if decision is DecisionLabel.SOR and not missing:
        raise FormatError("EKSIK_GEREKLI", "SOR kararında [EKSİK] dolu olmalı")
    return DecisionOutput(
        thinking=thinking,
        decision=decision,
        rationale=values["GEREKÇE"],
        lab=values.get("LAB", ""),
        missing=missing,
    )
