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
        "check": "RENAL",
        "drugs": ["metformin"],
        "rule": "eGFR < 30: CONTRAINDICATED",
        "source": "KÜB §4.2",
        "action_set": ["CONTRAINDICATED"],
        "missing_fields": [],
    }
    return Finding(**{**fields, **changed})


def test_range_lower_above_upper_rejected():
    with pytest.raises(ValidationError):
        Range(lower=71, upper=24)


def test_range_exact_value_is_single_point():
    assert Range.exact(25.2) == Range(lower=25.2, upper=25.2)


def test_finding_uncertain_action_set_requires_missing_fields():
    with pytest.raises(ValidationError, match="missing_fields"):
        _finding(action_set=["CONTRAINDICATED", "NO_ISSUE"])


def test_finding_definite_action_set_carries_no_missing_fields():
    with pytest.raises(ValidationError, match="missing_fields"):
        _finding(missing_fields=["kilo"])


def test_finding_uncertain_set_with_missing_fields_passes():
    finding = _finding(action_set=["DOSE_LIMIT", "NO_ISSUE"], missing_fields=["kilo"])
    assert finding.action_set == [FindingAction.DOSE_LIMIT, FindingAction.NO_ISSUE]


def test_finding_duplicate_action_rejected():
    with pytest.raises(ValidationError, match="tekrar"):
        _finding(action_set=["WARN", "WARN"], missing_fields=["kilo"])


def test_tool_output_thesis_t2_example_passes():
    document = json.loads(
        (EXAMPLES / "tool_output.example.json").read_text(encoding="utf-8")
    )
    output = ToolOutput.model_validate(document)
    assert output.findings[0].action_set == [FindingAction.CONTRAINDICATED]
    assert output.renal.egfr == Range.exact(25.2)


def test_conflict_carries_pair_severity_and_source():
    c = Conflict(
        drugs=["kolsisin", "verapamil"],
        severities=["CONTRAINDICATED", "WARN"],
        sources=["KÜB kolşisin §4.5", "KÜB verapamil §4.5"],
    )
    assert c.severities == [FindingAction.CONTRAINDICATED, FindingAction.WARN]


def test_conflict_single_severity_is_not_conflict():
    with pytest.raises(ValidationError, match="şiddet"):
        Conflict(drugs=["a", "b"], severities=["WARN"], sources=["x"])


def test_tool_output_conflicts_required():
    document = json.loads(
        (EXAMPLES / "tool_output.example.json").read_text(encoding="utf-8")
    )
    del document["conflicts"]
    with pytest.raises(ValidationError, match="conflicts"):
        ToolOutput.model_validate(document)


def _finding_check(
    check: CheckType, action: FindingAction = FindingAction.RULE_MISSING
) -> Finding:
    return Finding(
        check=check, drugs=["x"], rule="k", source="s",
        action_set=[action], missing_fields=[],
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
        Conflict(drugs=["a"], severities=["WARN", "NO_ISSUE"], sources=["x"])


def test_conflict_without_source_rejected():
    with pytest.raises(ValidationError):
        Conflict(drugs=["a", "b"], severities=["WARN", "NO_ISSUE"], sources=[])
