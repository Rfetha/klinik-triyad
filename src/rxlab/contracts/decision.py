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
_LINE = re.compile(r"\A\[(?P<ad>AKSIYON|GEREKÇE|LAB|EKSİK):[ \t]*(?P<deger>.*)\]\Z")
_ORDER = ("AKSIYON", "GEREKÇE", "LAB", "EKSİK")
_REQUIRED = {"AKSIYON", "GEREKÇE"}


class FormatError(ValueError):
    def __init__(self, tur: FormatErrorKind, ayrinti: str):
        super().__init__(f"{tur}: {ayrinti}")
        self.tur = tur


class DecisionOutput(Contract):
    dusunme: str | None
    aksiyon: DecisionLabel
    gerekce: str
    lab: str
    eksik: str


def parse_decision(metin: str) -> DecisionOutput:
    """Model çıktısını ayrıştırır; biçim bozuksa FormatError (tür ödülde ayrı sayılır)."""
    dusunme = None
    govde = metin
    if govde.lstrip().startswith("<think>"):
        eslesme = _THINKING.match(govde)
        if eslesme is None:
            raise FormatError("DUSUNME_KAPANMADI", "</think> yok")
        dusunme = eslesme["metin"].strip()
        govde = govde[eslesme.end() :]
    degerler: dict[str, str] = {}
    sira = 0
    for satir in (s.strip() for s in govde.strip().splitlines()):
        if not satir:
            continue
        eslesme = _LINE.match(satir)
        if eslesme is None:
            raise FormatError("SATIR_GECERSIZ", satir[:60])
        ad = eslesme["ad"]
        yeni_sira = _ORDER.index(ad)
        if ad in degerler or yeni_sira < sira:
            raise FormatError("SIRA_HATALI", ad)
        sira = yeni_sira
        degerler[ad] = eslesme["deger"].strip()
    eksik_zorunlu = _REQUIRED - degerler.keys()
    if eksik_zorunlu:
        raise FormatError("SIRA_HATALI", f"eksik satır: {sorted(eksik_zorunlu)}")
    try:
        aksiyon = DecisionLabel(degerler["AKSIYON"])
    except ValueError:
        raise FormatError("AKSIYON_GECERSIZ", degerler["AKSIYON"]) from None
    if not degerler["GEREKÇE"]:
        raise FormatError("GEREKCE_BOS", "")
    eksik = degerler.get("EKSİK", "")
    if aksiyon is DecisionLabel.SOR and not eksik:
        raise FormatError("EKSIK_GEREKLI", "SOR kararında [EKSİK] dolu olmalı")
    return DecisionOutput(
        dusunme=dusunme,
        aksiyon=aksiyon,
        gerekce=degerler["GEREKÇE"],
        lab=degerler.get("LAB", ""),
        eksik=eksik,
    )
