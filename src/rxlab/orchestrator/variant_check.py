"""Yazım denetimi parçaları (K114, tez §3.3); çağrı akışı Orchestrator'dadır."""

from collections.abc import Sequence
from enum import StrEnum

from rxlab.contracts.enums import DecisionLabel
from rxlab.contracts.reading import Reading
from rxlab.generator.note_generator import Case
from rxlab.generator.perturbation import variant_notes
from rxlab.tools.rule_base import RuleBase


class VariantCheck(StrEnum):
    ON = "on"
    OFF = "off"


def rewrites(
    note: str, reading: Reading, n: int, seed: int, rule_base: RuleBase
) -> list[str]:
    """Notun en çok n ek yazımı; 1. çağrının okuması altın yerine geçer.

    Az dönebilir (uygulanamayan tür, kararı değişen ek yazım atılır; tekrarla
    doldurulmaz): çağıran eksik sayıyla devam eder. Aynı tohum aynı çıktıyı verir."""
    return variant_notes(Case(note, reading, None), n, seed, rule_base)


def combine(labels: Sequence[DecisionLabel]) -> DecisionLabel:
    """Hepsi aynıysa o etiket, değilse DEFER; boş dizi programcı hatasıdır."""
    if not labels:
        raise ValueError("combine: boş etiket dizisi")
    return labels[0] if len(set(labels)) == 1 else DecisionLabel.DEFER
