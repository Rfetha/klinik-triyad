import pytest

from rxlab.contracts.decision import FormatError, parse_decision
from rxlab.contracts.enums import DecisionLabel

# Why: tez §3.5'teki çok bulgulu örnek, aynen
THESIS_MULTI = (
    "[DECISION: ADJUST_DOSE]\n"
    "[RATIONALE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer "
    "NSAİİ (WARN); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan "
    "alınır (REGULATORY_MISMATCH)]"
)
ASK_EXAMPLE = (
    "<think>\nKilo yok; CrCl 24-71 bant sınırını aşıyor.\n</think>\n\n"
    "[DECISION: ASK]\n"
    "[RATIONALE: KÜB §4.2: CrCl 24-71 mL/dk, bant sınırı 30]\n"
    "[LAB: ]\n"
    "[MISSING: kilo]"
)


def test_decision_thesis_multi_finding_example_parsed():
    verdict = parse_decision(THESIS_MULTI)
    assert verdict.decision is DecisionLabel.ADJUST_DOSE
    assert verdict.rationale.startswith("KÜB §4.2")
    assert (verdict.lab, verdict.missing, verdict.thinking) == ("", "", None)


def test_decision_thinking_and_missing_field_parsed():
    verdict = parse_decision(ASK_EXAMPLE)
    assert verdict.decision is DecisionLabel.ASK
    assert verdict.missing == "kilo"
    assert verdict.thinking == "Kilo yok; CrCl 24-71 bant sınırını aşıyor."


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        (ASK_EXAMPLE.replace("\n[MISSING: kilo]", ""), "MISSING_REQUIRED"),
        ("[DECISION: ONAY]\n[RATIONALE: x]", "DECISION_INVALID"),
        ("[RATIONALE: x]\n[DECISION: APPROVE]", "ORDER_INVALID"),
        ("[DECISION: APPROVE]", "ORDER_INVALID"),
        ("<think> kapanmayan düşünce", "THINK_NOT_CLOSED"),
        ("[DECISION: APPROVE]\n[RATIONALE: x]\nfazladan metin", "LINE_INVALID"),
        ("[DECISION: APPROVE]\n[RATIONALE: ]", "RATIONALE_EMPTY"),
    ],
)
def test_decision_format_error_rejected_with_kind(text, kind):
    with pytest.raises(FormatError) as error:
        parse_decision(text)
    assert error.value.kind == kind
