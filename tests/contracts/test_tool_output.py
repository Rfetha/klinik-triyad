import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.tool_output import (
    Conflict,
    Finding,
    Range,
    ToolOutput,
    is_regulatory_finding,
)

EXAMPLES = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _finding(**changed) -> Finding:
    fields = {
        "kontrol": "BOBREK",
        "ilaclar": ["metformin"],
        "kural": "eGFR < 30: KONTRENDIKASYON",
        "kaynak": "KÜB §4.2",
        "eylem_kumesi": ["KONTRENDIKASYON"],
        "eksik_alanlar": [],
    }
    return Finding(**{**fields, **changed})


def test_range_lower_above_upper_rejected():
    with pytest.raises(ValidationError):
        Range(alt=71, ust=24)


def test_range_exact_value_is_single_point():
    assert Range.exact(25.2) == Range(alt=25.2, ust=25.2)


def test_finding_uncertain_action_set_requires_missing_fields():
    with pytest.raises(ValidationError, match="eksik_alanlar"):
        _finding(eylem_kumesi=["KONTRENDIKASYON", "UYGUN"])


def test_finding_definite_action_set_carries_no_missing_fields():
    with pytest.raises(ValidationError, match="eksik_alanlar"):
        _finding(eksik_alanlar=["kilo"])


def test_finding_uncertain_set_with_missing_fields_passes():
    finding = _finding(eylem_kumesi=["DOZ_SINIRI", "UYGUN"], eksik_alanlar=["kilo"])
    assert finding.eylem_kumesi == [FindingAction.DOZ_SINIRI, FindingAction.UYGUN]


def test_finding_duplicate_action_rejected():
    with pytest.raises(ValidationError, match="tekrar"):
        _finding(eylem_kumesi=["UYAR", "UYAR"], eksik_alanlar=["kilo"])


def test_tool_output_thesis_t2_example_passes():
    document = json.loads(
        (EXAMPLES / "tool_output.example.json").read_text(encoding="utf-8")
    )
    output = ToolOutput.model_validate(document)
    assert output.bulgular[0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]
    assert output.bobrek.egfr == Range.exact(25.2)


def test_conflict_carries_pair_severity_and_source():
    c = Conflict(
        ilaclar=["kolsisin", "verapamil"],
        siddetler=["KONTRENDIKASYON", "UYAR"],
        kaynaklar=["KÜB kolşisin §4.5", "KÜB verapamil §4.5"],
    )
    assert c.siddetler == [FindingAction.KONTRENDIKASYON, FindingAction.UYAR]


def test_conflict_single_severity_is_not_conflict():
    with pytest.raises(ValidationError, match="şiddet"):
        Conflict(ilaclar=["a", "b"], siddetler=["UYAR"], kaynaklar=["x"])


def test_tool_output_conflicts_required():
    document = json.loads(
        (EXAMPLES / "tool_output.example.json").read_text(encoding="utf-8")
    )
    del document["celiskiler"]
    with pytest.raises(ValidationError, match="celiskiler"):
        ToolOutput.model_validate(document)


def _finding_check(
    check: CheckType, action: FindingAction = FindingAction.KURAL_EKSIK
) -> Finding:
    return Finding(
        kontrol=check, ilaclar=["x"], kural="k", kaynak="s",
        eylem_kumesi=[action], eksik_alanlar=[],
    )  # fmt: skip


@pytest.mark.parametrize("check", [CheckType.EK4D, CheckType.EK4E])
def test_is_regulatory_finding_ek4d_ek4e_are_regulatory(check):
    assert is_regulatory_finding(_finding_check(check))


@pytest.mark.parametrize(
    "check",
    [k for k in CheckType if k not in (CheckType.EK4D, CheckType.EK4E)],
)
def test_is_regulatory_finding_other_checks_are_clinical(check):
    assert not is_regulatory_finding(_finding_check(check))


def test_conflict_drug_pair_requires_exactly_two_drugs():
    with pytest.raises(ValidationError):
        Conflict(ilaclar=["a"], siddetler=["UYAR", "UYGUN"], kaynaklar=["x"])


def test_conflict_without_source_rejected():
    with pytest.raises(ValidationError):
        Conflict(ilaclar=["a", "b"], siddetler=["UYAR", "UYGUN"], kaynaklar=[])
