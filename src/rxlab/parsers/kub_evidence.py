"""Ürünün kendi KÜB'ünden "Etkin madde" kanıtı (K64, üçüncü kanıt).

Yol: ilaclardb ürün adı -> TİTCK ad eşlemesi (exact/prefix/brand_form) -> liste.json documentPathKub URL'si
-> manifest url (tam eşitlik) -> txt. Etken kökü üzerinden başka firmanın KÜB'ü kullanılmaz (döngüsel
kanıt). Yalnız kanonik küme EŞİTLİĞİ kanıttır; alt küme ve kesişim değil.
"""

import json
import re
from pathlib import Path

from rxlab.contracts.drug_consistency import KubEvidence
from rxlab.parsers.drug_consistency import tokens
from rxlab.parsers.kub_text import (
    ActiveIngredientNotFound,
    ActiveIngredientOutOfEvidence,
    kub_active_ingredients,
)
from rxlab.parsers.titck_match import _name, titck_match

# brand ve brand_second zayıf eşlemedir: başka ürünün KÜB'üne götürebilir
_RELIABLE_STEPS = ("exact", "prefix", "brand_form")
_HREF = re.compile(r'href="(https?://[^"]+)"')
_CLAVULANATE = re.compile(r"klavulanat", re.IGNORECASE)


# Why: ilaclardb bazı ürünlerde birden çok etkeni tek dizgede yazar ("A HCl/B HCl", "A ve B", satır sonu
# "_x000D_") ve eş adı parantezde verir ("Makrogol 4000 (polietilen glikol 4000)"); karşılaştırmadan önce ayrılır.
_SEPARATOR = re.compile(r"\s*/\s*|\s+ve\s+|_x000D_|\n")
_PARENTHESIS = re.compile(r"\s*\([^()]*\)")


def _split(names: list[str]) -> list[str]:
    parts = (p for a in names for p in _SEPARATOR.split(_PARENTHESIS.sub("", a)))
    return [p for p in parts if p.strip()]


def _canonical_set(names: list[str]) -> frozenset[frozenset[str]]:
    # Why: KÜB ayrıştırıcısı klavulanat -> klavulanik asit yapar; ilaclardb iki biçimi de yazar (K68)
    return frozenset(
        frozenset(tokens(_CLAVULANATE.sub("klavulanik asit", a))) for a in names
    )


def _ingredient_count(element: str) -> int:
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
_NUMBER = r"\d[\d.,]*"
_STRENGTH = re.compile(
    rf"{_NUMBER}(?:\s*(?:MG|MCG|IU|G)?\s*[/+]\s*{_NUMBER})*\s*(?:MG|MCG|MIKROGRAM|I\.?U\.?|GR|G)\b|%\s*{_NUMBER}"
)
# Çekirdek form sözcükleri (eş yazımlar tek anahtarda); film/kaplı/salımlı gibi alt tür sözcükleri form farkı sayılmaz
_FORM = {
    "TABLET": "TABLET", "TB": "TABLET", "KAPSUL": "KAPSUL", "SURUP": "SURUP", "KREM": "KREM",
    "JEL": "JEL", "POMAD": "POMAD", "MERHEM": "MERHEM", "ENJEKSIYONLUK": "ENJ", "ENJ": "ENJ",
    "ENJEKTABL": "ENJ", "COZELTI": "COZELTI", "COZ": "COZELTI", "SUSPANSIYON": "SUSP",
    "DAMLA": "DAMLA", "SPREY": "SPREY", "GRANUL": "GRANUL", "TOZ": "TOZ", "INFUZYON": "INF",
}  # fmt: skip


def _strength(name: str) -> set[str]:
    name = _name(re.sub(r"\([^)]*\)", "", name))
    return {
        x.replace(",", ".").rstrip(".")
        for m in _STRENGTH.finditer(name)
        for x in re.findall(_NUMBER, m.group(0))
    }


def _form(name: str) -> set[str]:
    return {_FORM[x] for x in _name(name).split() if x in _FORM}


def _is_sibling(product_name: str, records: list[dict]) -> bool:
    """Hiçbir eşleşen kaydın gücü ve formu ürününkini kapsamıyorsa kayıt kardeş üründür."""
    return not any(
        _strength(product_name) <= _strength(k["name"])
        and _form(product_name) <= _form(k["name"])
        for k in records
    )


class KubSource:
    """manifest url -> txt dosyası eşlemesi ve ürün başına KÜB kanıtı."""

    def __init__(self, manifests: list[Path], txt_dir: Path):
        self._txt = Path(txt_dir)
        self._dosya: dict[str, str] = {}
        for path in manifests:
            for g in json.loads(Path(path).read_text(encoding="utf-8"))["indirilen"]:
                self._dosya[g["url"]] = f"{Path(g['dosya']).stem}.txt"

    def _document(self, record: dict) -> str | None:
        matched = _HREF.search(record.get("documentPathKub") or "")
        name = self._dosya.get(matched.group(1)) if matched else None
        return name if name and (self._txt / name).is_file() else None

    def evidence(
        self, product_name: str, ingredients: list[str], index: dict
    ) -> KubEvidence:
        matched = titck_match(product_name, index)
        if not matched:
            return KubEvidence(status="unreachable", reason="titck_match_missing")
        step, records = matched
        if step not in _RELIABLE_STEPS:
            return KubEvidence(status="unreachable", step=step, reason="weak_match")
        documents = sorted({b for k in records if (b := self._document(k))})
        if not documents:
            return KubEvidence(
                status="unreachable", step=step, reason="kub_file_missing"
            )
        results = [
            self._one_document(b, step, ingredients, records[0]["element"])
            for b in documents
        ]
        # Esit yalnız bütün ulaşılan belgeler eşitse; aksi halde en kötü durum gösterilir
        chosen = next(
            (
                s
                for status in ("different", "out_of_evidence", "not_found")
                for s in results
                if s.status == status
            ),
            results[0],
        )
        if step == "brand_form" and _is_sibling(product_name, records):
            return chosen.model_copy(update={"sibling": True})
        return chosen

    def _one_document(
        self, file: str, step: str, ingredients: list[str], element: str
    ) -> KubEvidence:
        text = (self._txt / file).read_text(encoding="utf-8")
        names = kub_active_ingredients(text)
        if isinstance(names, ActiveIngredientNotFound):
            return KubEvidence(
                status="not_found", step=step, file=file, reason=names.reason
            )
        if isinstance(names, ActiveIngredientOutOfEvidence):
            return KubEvidence(
                status="out_of_evidence",
                step=step,
                file=file,
                set=names.names,
                reason=names.reason,
            )
        shared = {"step": step, "file": file, "set": names}
        if not ingredients or _canonical_set(names) != _canonical_set(
            _split(ingredients)
        ):
            return KubEvidence(status="different", **shared)
        # Why: KÜB'ten adlar sessizce düşmüş olabilir (SİMGAST, POROKS-D3, PAXLOVID); TİTCK'te daha çok etken varsa eşitlik kanıt değil
        if _ingredient_count(element) > len(names):
            return KubEvidence(
                status="different", reason="titck_ingredient_count_exceeded", **shared
            )
        return KubEvidence(status="equal", **shared)
