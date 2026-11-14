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


def titck_etken(ad: str, indeks: dict[str, list[tuple[str, str]]]) -> str | None:
    """Eşleşen ürünlerin tek etkin maddesi; eşleşme yok ya da etkin madde farklıysa None."""
    tam, onek = _ad(ad), _ad(re.sub(r"\(.*", "", ad))
    sozcukler = tam.split()
    if not sozcukler:
        return None
    adaylar = indeks.get(sozcukler[0], [])
    asamalar = (
        lambda a: a == tam,
        lambda a: bool(onek) and a.startswith(onek),
        lambda a: (
            len(sozcukler) > 1 and sozcukler[1].isalpha() and sozcukler[1] in a.split()
        ),
        lambda a: True,
    )
    for uygun in asamalar:
        etkenler = {_ad(e) or e: e for a, e in adaylar if uygun(a)}
        if etkenler:
            return next(iter(etkenler.values())) if len(etkenler) == 1 else None
    return None
