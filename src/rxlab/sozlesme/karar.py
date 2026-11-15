"""2. çağrının (karar) biçimi ve ayrıştırıcısı (§3.5, schemas/decision.regex.md).

Biçim: isteğe bağlı <think>…</think>, ardından sırayla [AKSIYON: …], [GEREKÇE: …],
[LAB: …] ve [EKSİK: …]. LAB ve EKSİK satırları boşsa yazılmayabilir (tezin çok bulgulu
örneği böyle); SOR kararında EKSİK zorunludur. Düşünme uzunluğu (≤ 250 token) burada
değil, tokenizer'ın olduğu yerde denetlenir.
"""

import re
from typing import Literal

from rxlab.sozlesme.etiketler import KararEtiketi
from rxlab.sozlesme.temel import Sozlesme

HataTuru = Literal[
    "DUSUNME_KAPANMADI",
    "SATIR_GECERSIZ",
    "SIRA_HATALI",
    "AKSIYON_GECERSIZ",
    "GEREKCE_BOS",
    "EKSIK_GEREKLI",
]

_DUSUNME = re.compile(r"\A\s*<think>(?P<metin>.*?)</think>", re.DOTALL)
# Why: değer kapanış köşeli parantezine kadar açgözlü alınır; gerekçe içinde ']' geçebilir
_SATIR = re.compile(r"\A\[(?P<ad>AKSIYON|GEREKÇE|LAB|EKSİK):[ \t]*(?P<deger>.*)\]\Z")
_SIRA = ("AKSIYON", "GEREKÇE", "LAB", "EKSİK")
_ZORUNLU = {"AKSIYON", "GEREKÇE"}


class BicimHatasi(ValueError):
    def __init__(self, tur: HataTuru, ayrinti: str):
        super().__init__(f"{tur}: {ayrinti}")
        self.tur = tur


class KararCiktisi(Sozlesme):
    dusunme: str | None
    aksiyon: KararEtiketi
    gerekce: str
    lab: str
    eksik: str


def ayristir_karar(metin: str) -> KararCiktisi:
    """Model çıktısını ayrıştırır; biçim bozuksa BicimHatasi (tür ödülde ayrı sayılır)."""
    dusunme = None
    govde = metin
    if govde.lstrip().startswith("<think>"):
        eslesme = _DUSUNME.match(govde)
        if eslesme is None:
            raise BicimHatasi("DUSUNME_KAPANMADI", "</think> yok")
        dusunme = eslesme["metin"].strip()
        govde = govde[eslesme.end() :]
    degerler: dict[str, str] = {}
    sira = 0
    for satir in (s.strip() for s in govde.strip().splitlines()):
        if not satir:
            continue
        eslesme = _SATIR.match(satir)
        if eslesme is None:
            raise BicimHatasi("SATIR_GECERSIZ", satir[:60])
        ad = eslesme["ad"]
        yeni_sira = _SIRA.index(ad)
        if ad in degerler or yeni_sira < sira:
            raise BicimHatasi("SIRA_HATALI", ad)
        sira = yeni_sira
        degerler[ad] = eslesme["deger"].strip()
    eksik_zorunlu = _ZORUNLU - degerler.keys()
    if eksik_zorunlu:
        raise BicimHatasi("SIRA_HATALI", f"eksik satır: {sorted(eksik_zorunlu)}")
    try:
        aksiyon = KararEtiketi(degerler["AKSIYON"])
    except ValueError:
        raise BicimHatasi("AKSIYON_GECERSIZ", degerler["AKSIYON"]) from None
    if not degerler["GEREKÇE"]:
        raise BicimHatasi("GEREKCE_BOS", "")
    eksik = degerler.get("EKSİK", "")
    if aksiyon is KararEtiketi.SOR and not eksik:
        raise BicimHatasi("EKSIK_GEREKLI", "SOR kararında [EKSİK] dolu olmalı")
    return KararCiktisi(
        dusunme=dusunme,
        aksiyon=aksiyon,
        gerekce=degerler["GEREKÇE"],
        lab=degerler.get("LAB", ""),
        eksik=eksik,
    )
