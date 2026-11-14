"""İlaç adını TİTCK KÜB listesindeki etkin maddeye eşler (ikinci kanıt, K60).

liste.json indirilmiş güvenilmez veridir; yalnız JSON olarak okunur. Eşleme sırası: tam ad,
"(" öncesi önek, marka + ikinci sözcük, marka. Aynı eşleşme kümesi farklı etkin madde
veriyorsa (aynı markanın başka formu) sonuç yoktur.
"""

import re
from collections import defaultdict

_TR = str.maketrans("İIıŞşĞğÜüÖöÇç", "IIISSGGUUOOCC")


def _ad(metin: str) -> str:
    metin = re.sub(r"[^A-Z0-9%,./ ]", " ", metin.translate(_TR).upper())
    return re.sub(r"\s+", " ", metin).strip()


def titck_indeksi(kayitlar: list[dict]) -> dict[str, list[tuple[str, str]]]:
    """İlk sözcüğe göre (normalize ad, etkin madde) listesi."""
    indeks: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for k in kayitlar:
        ad = _ad(k["name"])
        if ad:
            indeks[ad.split()[0]].append((ad, k["element"]))
    return indeks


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

ADIMLAR = ("tam", "onek", "marka_form", "marka_ikinci", "marka")


def titck_etken(
    ad: str, indeks: dict[str, list[tuple[str, str]]]
) -> tuple[str, str] | None:
    """(etkin madde, eşleme adımı); eşleşme yoksa ya da etkin madde farklıysa None.

    Adımlar: tam ad; "(" öncesi önek; marka_form (adayın ad dışı sözcükleri yalnız form/doz);
    marka_ikinci (marka + ikinci sözcük); marka (yalnız ilk sözcük, zayıf kanıt).
    """
    tam, onek = _ad(ad), _ad(re.sub(r"\(.*", "", ad))
    sozcukler = tam.split()
    if not sozcukler:
        return None
    kume = set(sozcukler)
    adaylar = indeks.get(sozcukler[0], [])
    ikinci = sozcukler[1] if len(sozcukler) > 1 and sozcukler[1].isalpha() else None
    uygunlar = (
        lambda a: a == tam,
        lambda a: bool(onek) and a.startswith(onek),
        lambda a: all(not k.isalpha() or k in kume or k in _FORM for k in a.split()),
        lambda a: ikinci is not None and ikinci in a.split(),
        lambda a: True,
    )
    for adim, uygun in zip(ADIMLAR, uygunlar):
        etkenler = {_ad(e) or e: e for a, e in adaylar if uygun(a)}
        if etkenler:
            return (next(iter(etkenler.values())), adim) if len(etkenler) == 1 else None
    return None
