"""Değişmezlik (b) ortak parçaları: uç değerler ve eylem kümesi taraması (tez §3.3, K49)."""

from collections.abc import Callable, Mapping, Sequence
from itertools import product
from typing import Any

from rxlab.sozlesme.arac_cikti import Bulgu
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru

YAS_UCLARI = (18.0, 90.0)  # K49: yaş yazılmamışsa uç değerler
KILO_UCLARI = (40.0, 120.0)  # §3.3, T2 örneği
OLCU_ARALIGI = (5.0, 120.0)  # §3.3: eGFR (ve CrCl, Ö4) taraması
GEBELIK_YAS_ARALIGI = (15, 49)  # K43, T3 örneği ("15-49 yaş")

# Why: SUT EK-4/D (muafiyet) ve EK-4/E (yetki) mevzuattır, klinik değildir (CLAUDE.md kural 4,
# K23); KURAL_EKSIK bu kontrollerden geliyorsa mevzuat DEVRET'i olur. Tek tanım burada.
MEVZUAT_KONTROLLERI = frozenset({KontrolTuru.EK4D, KontrolTuru.EK4E})


def mevzuat_bulgusu_mu(bulgu: Bulgu) -> bool:
    return bulgu.kontrol in MEVZUAT_KONTROLLERI


def eylem_kumesi(
    adaylar: Mapping[str, Sequence[Any]], degerlendir: Callable[..., Eylem]
) -> tuple[list[Eylem], list[str]]:
    """adaylar'ın kartezyen çarpımında `degerlendir(**secim)`'i çalıştırır.

    Küme tek elemanlıysa eksik alan listesi boş döner (Bulgu değişmezi); değilse birden çok
    adayı olan alan adları döner. Küme Eylem sırasındadır (deterministik).
    """
    adlar = list(adaylar)
    kume = {degerlendir(**dict(zip(adlar, s))) for s in product(*adaylar.values())}
    sirali = [e for e in Eylem if e in kume]
    eksik = [a for a in adlar if len(adaylar[a]) > 1] if len(sirali) > 1 else []
    return sirali, eksik
