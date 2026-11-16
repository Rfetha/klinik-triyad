"""Kart 1.8.e-f: etiketleyici ve model tarafı hedefleri (K104)."""

import pytest

from rxlab.contracts.decision import parse_decision
from rxlab.contracts.enums import DecisionLabel
from rxlab.contracts.reading import DrugReading, LabResult, Reading
from rxlab.generator import note_generator as ng
from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.labeler import (
    decision_target,
    label_case,
    reading_target,
)

_EMPTY = {
    "age": None, "sex": None, "weight_kg": None, "pregnancy": None, "allergies": [],
    "creatinine": None, "creatinine_unit": None, "egfr_stated": None, "lab": [],
    "culture": None, "diagnosis": [], "diagnosis_icd10": [], "drugs": [],
    "physician_specialty": None, "prescription_date": None,
}  # fmt: skip
CONFIG = ng.GeneratorConfig()


def _case(reading: Reading) -> ng.Case:
    return ng.Case(note_text="", gold_reading=reading, hard_case_type=None)


def _reading(drugs, **field) -> Reading:
    items = [DrugReading(name=a, dose_mg=d, times_per_day=k) for a, d, k in drugs]
    return Reading(**{**_EMPTY, "drugs": items, **field})


def test_label_case_thesis_multi_finding_example_is_adjust_dose_with_all_findings(
    rule_base,
):
    reading = _reading(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL",
        diagnosis=["HT"], diagnosis_icd10=["I10"],
    )  # fmt: skip
    labeled = label_case(_case(reading), rule_base)
    assert labeled.decision.label is DecisionLabel.ADJUST_DOSE
    out = parse_decision(decision_target(labeled))
    assert out.decision is DecisionLabel.ADJUST_DOSE
    assert "WARN" in out.rationale and "REGULATORY_MISMATCH" in out.rationale
    assert "KÜB böbrek kademesi" in out.rationale


def test_decision_target_no_findings_approve_has_fixed_nonempty_rationale(rule_base):
    labeled = label_case(_case(_reading([])), rule_base)
    out = parse_decision(decision_target(labeled))
    assert out.decision is DecisionLabel.APPROVE
    assert out.rationale and out.lab == "" and out.missing == ""
    assert out.thinking


def test_decision_target_lab_flag_writes_lab_line(rule_base):
    reading = _reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="K", value=5.9, unit="mmol/L")]
    )
    labeled = label_case(_case(reading), rule_base)
    assert labeled.tool_output.lab_flags
    out = parse_decision(decision_target(labeled))
    assert "K" in out.lab and "5,9" in out.lab


def test_reading_target_roundtrips_through_schema(rule_base):
    case = ng.generate_case(3, CONFIG, rule_base)
    assert Reading.model_validate_json(reading_target(case)) == case.gold_reading


@pytest.fixture(scope="module")
def scanned(rule_base):
    cases = [ng.generate_case(seed, CONFIG, rule_base) for seed in range(300)]
    cases += [
        generate_hard_case(seed, kind, CONFIG, rule_base)
        for kind in HardCaseType
        for seed in range(40)
    ]
    return [label_case(c, rule_base) for c in cases]


def test_decision_target_roundtrip_every_label_ask_has_missing(scanned):
    seen = set()
    for labeled in scanned:
        out = parse_decision(decision_target(labeled))
        assert out.decision is labeled.decision.label
        if out.decision is DecisionLabel.ASK:
            assert out.missing
        seen.add(out.decision)
    assert seen == set(DecisionLabel)


def test_decision_target_lab_line_keeps_reference_limits_and_value_unrounded(rule_base):
    # rules/ozarda.json Mg E+K: 0,77-1,06 mmol/L
    reading = _reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="Mg", value=0.45, unit="mmol/L")]
    )
    out = parse_decision(decision_target(label_case(_case(reading), rule_base)))
    assert "0,45" in out.lab and "0,77-1,06" in out.lab


def test_num_keeps_two_decimals_and_drops_float_noise():
    from rxlab.generator.labeler import _num

    assert [_num(v) for v in (0.27, 0.05, 1.45, 4.25, 0.25, 2.0, 0.1 + 0.2)] == [
        "0,27", "0,05", "1,45", "4,25", "0,25", "2", "0,3",
    ]  # fmt: skip
