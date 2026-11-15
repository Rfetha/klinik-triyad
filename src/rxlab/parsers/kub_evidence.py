"""Ürünün kendi KÜB'ünden "Etkin madde" kanıtı (K64, üçüncü kanıt).

Yol: ilaclardb ürün adı -> TİTCK ad eşlemesi (tam/önek/marka_form) -> liste.json documentPathKub URL'si
-> manifest url (tam eşitlik) -> txt. Etken kökü üzerinden başka firmanın KÜB'ü kullanılmaz (döngüsel
kanıt). Yalnız kanonik küme EŞİTLİĞİ kanıttır; alt küme ve kesişim değil.
"""

import json
import re
from pathlib import Path

from rxlab.contracts.drug_consistency import KubEvidence
from rxlab.parsers.drug_consistency import jetonlar
from rxlab.parsers.kub_text import (
    EtkinMaddeBulunamadi,
    EtkinMaddeKanitDisi,
    kub_etkin_maddeler,
)
from rxlab.parsers.titck_match import _ad, titck_eslesme

# marka ve marka_ikinci zayıf eşlemedir: başka ürünün KÜB'üne götürebilir
_GUVENILIR_ADIMLAR = ("tam", "onek", "marka_form")
_HREF = re.compile(r'href="(https?://[^"]+)"')
_KLAVULANAT = re.compile(r"klavulanat", re.IGNORECASE)


# Why: ilaclardb bazı ürünlerde birden çok etkeni tek dizgede yazar ("A HCl/B HCl", "A ve B", satır sonu
# "_x000D_") ve eş adı parantezde verir ("Makrogol 4000 (polietilen glikol 4000)"); karşılaştırmadan önce ayrılır.
_AYIRAC = re.compile(r"\s*/\s*|\s+ve\s+|_x000D_|\n")
_PARANTEZ = re.compile(r"\s*\([^()]*\)")


def _ayir(adlar: list[str]) -> list[str]:
    parcalar = (p for a in adlar for p in _AYIRAC.split(_PARANTEZ.sub("", a)))
    return [p for p in parcalar if p.strip()]


def _kanonik_kume(adlar: list[str]) -> frozenset[frozenset[str]]:
    # Why: KÜB ayrıştırıcısı klavulanat -> klavulanik asit yapar; ilaclardb iki biçimi de yazar (K68)
    return frozenset(
        frozenset(jetonlar(_KLAVULANAT.sub("klavulanik asit", a))) for a in adlar
    )


def _etken_sayisi(element: str) -> int:
    return len(
        [
            p
            for p in re.split(
                r"\s*[+/;]\s*|(?<!\d),(?!\d)\s*|\s+ve\s+", element, flags=re.IGNORECASE
            )
            if p.strip()
        ]
    )


# Güç: birime bağlı sayılar ("5/10 MG", "5MG/6,25 MG", "%1,5"); paket sayısı ("30 TABLET") ve parantez içi dışarıda
_SAYI = r"\d[\d.,]*"
_GUC = re.compile(
    rf"{_SAYI}(?:\s*(?:MG|MCG|IU|G)?\s*[/+]\s*{_SAYI})*\s*(?:MG|MCG|MIKROGRAM|I\.?U\.?|GR|G)\b|%\s*{_SAYI}"
)
# Çekirdek form sözcükleri (eş yazımlar tek anahtarda); film/kaplı/salımlı gibi alt tür sözcükleri form farkı sayılmaz
_FORM = {
    "TABLET": "TABLET", "TB": "TABLET", "KAPSUL": "KAPSUL", "SURUP": "SURUP", "KREM": "KREM",
    "JEL": "JEL", "POMAD": "POMAD", "MERHEM": "MERHEM", "ENJEKSIYONLUK": "ENJ", "ENJ": "ENJ",
    "ENJEKTABL": "ENJ", "COZELTI": "COZELTI", "COZ": "COZELTI", "SUSPANSIYON": "SUSP",
    "DAMLA": "DAMLA", "SPREY": "SPREY", "GRANUL": "GRANUL", "TOZ": "TOZ", "INFUZYON": "INF",
}  # fmt: skip


def _guc(ad: str) -> set[str]:
    ad = _ad(re.sub(r"\([^)]*\)", "", ad))
    return {
        x.replace(",", ".").rstrip(".")
        for m in _GUC.finditer(ad)
        for x in re.findall(_SAYI, m.group(0))
    }


def _form(ad: str) -> set[str]:
    return {_FORM[x] for x in _ad(ad).split() if x in _FORM}


def _kardes_mi(urun_adi: str, kayitlar: list[dict]) -> bool:
    """Hiçbir eşleşen kaydın gücü ve formu ürününkini kapsamıyorsa kayıt kardeş üründür."""
    return not any(
        _guc(urun_adi) <= _guc(k["name"]) and _form(urun_adi) <= _form(k["name"])
        for k in kayitlar
    )


class KubKaynagi:
    """manifest url -> txt dosyası eşlemesi ve ürün başına KÜB kanıtı."""

    def __init__(self, manifestler: list[Path], txt_dizini: Path):
        self._txt = Path(txt_dizini)
        self._dosya: dict[str, str] = {}
        for yol in manifestler:
            for g in json.loads(Path(yol).read_text(encoding="utf-8"))["indirilen"]:
                self._dosya[g["url"]] = f"{Path(g['dosya']).stem}.txt"

    def _belge(self, kayit: dict) -> str | None:
        eslesme = _HREF.search(kayit.get("documentPathKub") or "")
        ad = self._dosya.get(eslesme.group(1)) if eslesme else None
        return ad if ad and (self._txt / ad).is_file() else None

    def kanit(self, urun_adi: str, etkenler: list[str], indeks: dict) -> KubEvidence:
        eslesme = titck_eslesme(urun_adi, indeks)
        if not eslesme:
            return KubEvidence(durum="ulasilamadi", neden="titck_eslesmesi_yok")
        adim, kayitlar = eslesme
        if adim not in _GUVENILIR_ADIMLAR:
            return KubEvidence(durum="ulasilamadi", adim=adim, neden="zayif_eslesme")
        belgeler = sorted({b for k in kayitlar if (b := self._belge(k))})
        if not belgeler:
            return KubEvidence(durum="ulasilamadi", adim=adim, neden="kub_dosyasi_yok")
        sonuclar = [
            self._bir_belge(b, adim, etkenler, kayitlar[0]["element"]) for b in belgeler
        ]
        # Esit yalnız bütün ulaşılan belgeler eşitse; aksi halde en kötü durum gösterilir
        secilen = next(
            (
                s
                for durum in ("farkli", "kanit_disi", "bulunamadi")
                for s in sonuclar
                if s.durum == durum
            ),
            sonuclar[0],
        )
        if adim == "marka_form" and _kardes_mi(urun_adi, kayitlar):
            return secilen.model_copy(update={"kardes": True})
        return secilen

    def _bir_belge(
        self, dosya: str, adim: str, etkenler: list[str], element: str
    ) -> KubEvidence:
        metin = (self._txt / dosya).read_text(encoding="utf-8")
        adlar = kub_etkin_maddeler(metin)
        if isinstance(adlar, EtkinMaddeBulunamadi):
            return KubEvidence(
                durum="bulunamadi", adim=adim, dosya=dosya, neden=adlar.neden
            )
        if isinstance(adlar, EtkinMaddeKanitDisi):
            return KubEvidence(
                durum="kanit_disi",
                adim=adim,
                dosya=dosya,
                kume=adlar.adlar,
                neden=adlar.neden,
            )
        ortak = {"adim": adim, "dosya": dosya, "kume": adlar}
        if not etkenler or _kanonik_kume(adlar) != _kanonik_kume(_ayir(etkenler)):
            return KubEvidence(durum="farkli", **ortak)
        # Why: KÜB'ten adlar sessizce düşmüş olabilir (SİMGAST, POROKS-D3, PAXLOVID); TİTCK'te daha çok etken varsa eşitlik kanıt değil
        if _etken_sayisi(element) > len(adlar):
            return KubEvidence(durum="farkli", neden="titck_etken_sayisi_fazla", **ortak)
        return KubEvidence(durum="esit", **ortak)
