"""İlaç adını TİTCK KÜB listesindeki etkin maddeye eşler (ikinci kanıt, K60).

liste.json indirilmiş güvenilmez veridir; yalnız JSON olarak okunur. Eşleme sırası: exact (tam ad),
prefix ("(" öncesi önek), brand_second (marka + ikinci sözcük), brand. Aynı eşleşme kümesi farklı etkin madde
veriyorsa (aynı markanın başka formu) sonuç yoktur.
"""

import re
from collections import defaultdict

_TR = str.maketrans("İIıŞşĞğÜüÖöÇç", "IIISSGGUUOOCC")


def _name(text: str) -> str:
    text = re.sub(r"[^A-Z0-9%,./ ]", " ", text.translate(_TR).upper())
    # Why: uygulama yolu yazımları tek biçime iner: I.V. / I.M. / S.C. → IV / IM / SC, IM/IV → IM IV
    text = re.sub(r"\b([ISM])\.([VCM])\b\.?", r"\1\2", text)
    text = re.sub(r"\b(IM|IV|SC)/(?=IM|IV|SC\b)", r"\1 ", text)
    return re.sub(r"\s+", " ", text).strip()


def titck_index(records: list[dict]) -> dict[str, list[tuple[str, str, dict]]]:
    """İlk sözcüğe göre (normalize ad, etkin madde, ham kayıt) listesi."""
    index: dict[str, list[tuple[str, str, dict]]] = defaultdict(list)
    for k in records:
        name = _name(k["name"])
        if name:
            index[name.split()[0]].append((name, k["element"], k))
    return index


# Form ve doz sözcükleri: marka eşlemesinde aday adda fazladan bulunmasına izin verilir
_FORM = frozenset(
    [
        "MG",
        "MCG",
        "ML",
        "G",
        "GR",
        "IU",
        "FILM",
        "KAPLI",
        "TABLET",
        "TB",
        "KAPSUL",
        "SERT",
        "YUMUSAK",
        "SURUP",
        "KREM",
        "JEL",
        "POMAD",
        "MERHEM",
        "AMPUL",
        "FLAKON",
        "ENJEKSIYONLUK",
        "COZELTI",
        "COZ",
        "ENJ",
        "ENJEKTABL",
        "IV",
        "IM",
        "SC",
        "INFUZYON",
        "SUSPANSIYON",
        "DAMLA",
        "SPREY",
        "SASE",
        "GRANUL",
        "TOZ",
        "EFERVESAN",
        "CIGNEME",
        "UZATILMIS",
        "SALIMLI",
        "ADET",
        "ICEREN",
    ]
)

# Uygulama yolu sözcükleri form listesinde olsa da ayırt edicidir (IV infüzyon ≠ film tablet)
_PATH = frozenset(["IV", "IM", "SC"])


def _distinguishing(word: str) -> bool:
    """Marka adının parçası: alfabetik (form dışı ya da uygulama yolu) ve harf+rakam (B12, D3)."""
    if word.isalpha():
        return word not in _FORM or word in _PATH
    return re.fullmatch(r"[A-Z]+\d+", word) is not None


STEPS = ("exact", "prefix", "brand_form", "brand_second", "brand")


def titck_match(
    name: str, index: dict[str, list[tuple[str, str, dict]]]
) -> tuple[str, list[dict]] | None:
    """(eşleme adımı, eşleşen ham kayıtlar); eşleşme yoksa ya da etkin madde farklıysa None.

    Adımlar: exact (tam ad); prefix ("(" öncesi önek); brand_form (adayın ad dışı sözcükleri yalnız form/doz, üründeki ayırt edici sözcükler adayda);
    brand_second (marka + ikinci sözcük); brand (yalnız ilk sözcük, zayıf kanıt). Eşleşen kayıtların hepsi aynı etkin maddeyi taşır.
    """
    full_match, prefix = _name(name), _name(re.sub(r"\(.*", "", name))
    words = full_match.split()
    if not words:
        return None
    item_set = set(words)
    # Why: ürün adındaki ayırt edici sözcük (PLUS, FORT, IV) adayda yoksa aday başka üründür
    distinguish = {k for k in item_set if _distinguishing(k)}
    candidates = index.get(words[0], [])
    second = words[1] if len(words) > 1 and words[1].isalpha() else None
    predicates = (
        lambda a: a == full_match,
        lambda a: bool(prefix) and a.startswith(prefix),
        lambda a: (
            distinguish <= set(a.split())
            and all(k in item_set or not _distinguishing(k) for k in a.split())
        ),
        lambda a: second is not None and second in a.split(),
        lambda a: True,
    )
    for step, predicate in zip(STEPS, predicates):
        matched = [(e, k) for a, e, k in candidates if predicate(a)]
        if matched:
            ingredients = {_name(e) or e for e, _ in matched}
            return (step, [k for _, k in matched]) if len(ingredients) == 1 else None
    return None


def titck_ingredient(
    name: str, index: dict[str, list[tuple[str, str, dict]]]
) -> tuple[str, str] | None:
    """(etkin madde, eşleme adımı); eşleşme yoksa ya da etkin madde farklıysa None."""
    matched = titck_match(name, index)
    return (matched[1][-1]["element"], matched[0]) if matched else None
