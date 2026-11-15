"""Değişmezlik (b) ortak parçaları: uç değerler ve eylem kümesi taraması (tez §3.3, K49)."""

from collections.abc import Callable, Mapping, Sequence
from itertools import product
from typing import Any

from rxlab.contracts.enums import FindingAction

AGE_ENDPOINTS = (18.0, 90.0)  # K49: yaş yazılmamışsa uç değerler
WEIGHT_ENDPOINTS = (40.0, 120.0)  # §3.3, T2 örneği
MEASURE_RANGE = (5.0, 120.0)  # §3.3: eGFR (ve CrCl, Ö4) taraması
PREGNANCY_AGE_RANGE = (15, 49)  # K43, T3 örneği ("15-49 yaş")


def action_set(
    candidates: Mapping[str, Sequence[Any]], evaluate: Callable[..., FindingAction]
) -> tuple[list[FindingAction], list[str]]:
    """adaylar'ın kartezyen çarpımında `degerlendir(**secim)`'i çalıştırır.

    Küme tek elemanlıysa eksik alan listesi boş döner (Bulgu değişmezi); değilse birden çok
    adayı olan alan adları döner. Küme Eylem sırasındadır (deterministik).
    """
    names = list(candidates)
    item_set = {evaluate(**dict(zip(names, s))) for s in product(*candidates.values())}
    sorted_items = [e for e in FindingAction if e in item_set]
    missing = (
        [a for a in names if len(candidates[a]) > 1] if len(sorted_items) > 1 else []
    )
    return sorted_items, missing
