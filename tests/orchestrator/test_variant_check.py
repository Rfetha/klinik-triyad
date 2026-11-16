"""Kart 1.3.e: yazım denetimi saf parçaları (K114)."""

from pathlib import Path

import pytest

from rxlab.contracts.enums import DecisionLabel
from rxlab.generator import note_generator as ng
from rxlab.orchestrator.variant_check import VariantCheck, combine, rewrites
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def rule_base() -> RuleBase:
    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        ROOT / "data" / "drug_identity.json",
    )


def test_variant_check_values_on_off():
    assert {v.name for v in VariantCheck} == {"ON", "OFF"}


def test_combine_conflicting_labels_defers():
    assert combine([DecisionLabel.APPROVE, DecisionLabel.WARN]) is DecisionLabel.DEFER


def test_combine_single_label_unchanged():
    assert combine([DecisionLabel.WARN]) is DecisionLabel.WARN


def test_combine_all_same_returns_it():
    labels = [DecisionLabel.CONTRAINDICATED] * 3
    assert combine(labels) is DecisionLabel.CONTRAINDICATED


def test_combine_empty_raises():
    with pytest.raises(ValueError):
        combine([])


def test_rewrites_returns_distinct_notes_up_to_n(rule_base):
    case = ng.generate_case(3, ng.GeneratorConfig(), rule_base)
    out = rewrites(case.note_text, case.gold_reading, 2, 7, rule_base)
    assert 0 < len(out) <= 2
    assert case.note_text not in out and len(set(out)) == len(out)


def test_rewrites_same_seed_same_result(rule_base):
    case = ng.generate_case(3, ng.GeneratorConfig(), rule_base)
    args = (case.note_text, case.gold_reading, 2, 7, rule_base)
    assert rewrites(*args) == rewrites(*args)
