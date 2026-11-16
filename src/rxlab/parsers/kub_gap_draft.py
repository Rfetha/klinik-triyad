"""Etkeni boş ürünler için KÜB kanıt taslağı yardımcıları (Kart 1.1.n, K86/K100).

Ürün adı KÜB'ün "1. ... ÜRÜNÜN ADI" satırıyla marka düzeyinde eşleşirse (zayıf TİTCK eşlemesinin yerine) KÜB
Bölüm 2 "Etkin madde" bloğu birebir alıntı olur; alıntı kub_evidence_check'in boşluk indirgemesiyle doğrulanır.
"""

import re

from rxlab.parsers.kub_evidence_check import _pages, _squash
from rxlab.parsers.kub_text import ActiveIngredientNotFound, _raw_block
from rxlab.parsers.titck_match import _FORM, _name

_TITLE = re.compile(
    r"1\.\s*BE[ŞS]ER[İI]\s+T[İI]BB[İI]\s+[ÜU]R[ÜU]N[ÜU]N\s+ADI(.{0,400}?)2\.\s*KAL",
    re.DOTALL | re.IGNORECASE,
)
_QUOTE_LIMIT = 300


def kub_title(text: str) -> str | None:
    m = _TITLE.search(text[:6000])
    return _squash(m.group(1)) if m else None


def _key(name: str) -> list[str]:
    """Adın başındaki harf sözcükleri; sayı, yüzde ve form sözcüğünde durur."""
    words: list[str] = []
    for w in _name(name).split():
        if not w.isalpha() or w in _FORM:
            break
        words.append(w)
    return words


def title_matches(product_name: str, title: str) -> bool:
    """Ürünün marka anahtarı KÜB adının başıyla aynı mı ("PROGRAFTM" = PROGRAF); anahtarsız ad eşleşmez."""
    key, head = _key(product_name), _key(title)
    # Why: sondaki TM/R yalnız KÜB'ün ticari işaretidir, sözcüğün parçası değil
    head = [w[:-2] if w.endswith("TM") and len(w) > 4 else w for w in head]
    return bool(key) and head[: len(key)] == key


def ingredient_quote(text: str) -> tuple[str, int | None] | None:
    """(birebir alıntı, sayfa) ya da None: etiketli "Etkin madde" bloğu bulunamadıysa."""
    block = _raw_block(text)
    if isinstance(block, ActiveIngredientNotFound) or not block[1]:
        return None
    quote = re.sub(
        r"^(?:\(ler\)|ler)?\s*:?\s*", "", _squash(block[0].split("<<<SAYFA")[0])
    )
    if len(quote) > _QUOTE_LIMIT:
        quote = quote[:_QUOTE_LIMIT].rsplit(" ", 1)[0]
    if not quote or quote not in _squash(text):
        return None
    page = next((n for n, body in _pages(text).items() if quote in body), None)
    return quote, page
