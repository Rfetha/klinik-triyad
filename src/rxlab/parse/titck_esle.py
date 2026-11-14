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
    # Why: uygulama yolu yazımları tek biçime iner: I.V. / I.M. / S.C. → IV / IM / SC, IM/IV → IM IV
    metin = re.sub(r"\b([ISM])\.([VCM])\b\.?", r"\1\2", metin)
    metin = re.sub(r"\b(IM|IV|SC)/(?=IM|IV|SC\b)", r"\1 ", metin)
    return re.sub(r"\s+", " ", metin).strip()


def titck_indeksi(kayitlar: list[dict]) -> dict[str, list[tuple[str, str, dict]]]:
    """İlk sözcüğe göre (normalize ad, etkin madde, ham kayıt) listesi."""
    indeks: dict[str, list[tuple[str, str, dict]]] = defaultdict(list)
    for k in kayitlar:
        ad = _ad(k["name"])
        if ad:
            indeks[ad.split()[0]].append((ad, k["element"], k))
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

# Uygulama yolu sözcükleri form listesinde olsa da ayırt edicidir (IV infüzyon ≠ film tablet)
_YOL = frozenset(["IV", "IM", "SC"])


def _ayirt_edici(sozcuk: str) -> bool:
    """Marka adının parçası: alfabetik (form dışı ya da uygulama yolu) ve harf+rakam (B12, D3)."""
    if sozcuk.isalpha():
        return sozcuk not in _FORM or sozcuk in _YOL
    return re.fullmatch(r"[A-Z]+\d+", sozcuk) is not None


ADIMLAR = ("tam", "onek", "marka_form", "marka_ikinci", "marka")


def titck_eslesme(
    ad: str, indeks: dict[str, list[tuple[str, str, dict]]]
) -> tuple[str, list[dict]] | None:
    """(eşleme adımı, eşleşen ham kayıtlar); eşleşme yoksa ya da etkin madde farklıysa None.

    Adımlar: tam ad; "(" öncesi önek; marka_form (adayın ad dışı sözcükleri yalnız form/doz, üründeki ayırt edici sözcükler adayda);
    marka_ikinci (marka + ikinci sözcük); marka (yalnız ilk sözcük, zayıf kanıt). Eşleşen kayıtların hepsi aynı etkin maddeyi taşır.
    """
    tam, onek = _ad(ad), _ad(re.sub(r"\(.*", "", ad))
    sozcukler = tam.split()
    if not sozcukler:
        return None
    kume = set(sozcukler)
    # Why: ürün adındaki ayırt edici sözcük (PLUS, FORT, IV) adayda yoksa aday başka üründür
    ayirt = {k for k in kume if _ayirt_edici(k)}
    adaylar = indeks.get(sozcukler[0], [])
    ikinci = sozcukler[1] if len(sozcukler) > 1 and sozcukler[1].isalpha() else None
    uygunlar = (
        lambda a: a == tam,
        lambda a: bool(onek) and a.startswith(onek),
        lambda a: (
            ayirt <= set(a.split())
            and all(k in kume or not _ayirt_edici(k) for k in a.split())
        ),
        lambda a: ikinci is not None and ikinci in a.split(),
        lambda a: True,
    )
    for adim, uygun in zip(ADIMLAR, uygunlar):
        eslesen = [(e, k) for a, e, k in adaylar if uygun(a)]
        if eslesen:
            etkenler = {_ad(e) or e for e, _ in eslesen}
            return (adim, [k for _, k in eslesen]) if len(etkenler) == 1 else None
    return None


def titck_etken(
    ad: str, indeks: dict[str, list[tuple[str, str, dict]]]
) -> tuple[str, str] | None:
    """(etkin madde, eşleme adımı); eşleşme yoksa ya da etkin madde farklıysa None."""
    eslesme = titck_eslesme(ad, indeks)
    return (eslesme[1][-1]["element"], eslesme[0]) if eslesme else None
