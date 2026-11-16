from pathlib import Path

import pytest

from rxlab.contracts.decision import FormatError, parse_decision
from rxlab.contracts.enums import DecisionLabel

THESIS = (
    Path(__file__).resolve().parents[2]
    / "docs"
    / "thesis"
    / "thesis_klinik_triyad_v0.md"
)

# Why: tez §3.5'teki çok bulgulu örnek, aynen (satır 651-652)
THESIS_RATIONALE = (
    "KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer "
    "NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan "
    "alınır (MEVZUAT_UYUMSUZ)"
)
THESIS_MULTI = f"[AKSIYON: DOZ_DÜZELT]\n[GEREKÇE: {THESIS_RATIONALE}]"
ASK_EXAMPLE = (
    "<think>\nKilo yok; CrCl 24-71 bant sınırını aşıyor.\n</think>\n\n"
    "[AKSIYON: SOR]\n"
    "[GEREKÇE: KÜB §4.2: CrCl 24-71 mL/dk, bant sınırı 30]\n"
    "[LAB: ]\n"
    "[EKSİK: kilo]"
)


def test_decision_thesis_multi_finding_example_parsed():
    verdict = parse_decision(THESIS_MULTI)
    assert verdict.decision is DecisionLabel.ADJUST_DOSE
    assert verdict.rationale == THESIS_RATIONALE
    assert (verdict.lab, verdict.missing, verdict.thinking) == ("", "", None)


def test_decision_thinking_and_missing_field_parsed():
    verdict = parse_decision(ASK_EXAMPLE)
    assert verdict.decision is DecisionLabel.ASK
    assert verdict.missing == "kilo"
    assert verdict.thinking == "Kilo yok; CrCl 24-71 bant sınırını aşıyor."


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        (ASK_EXAMPLE.replace("\n[EKSİK: kilo]", ""), "MISSING_REQUIRED"),
        ("[AKSIYON: ONAY]\n[GEREKÇE: x]", "DECISION_INVALID"),
        ("[AKSIYON: APPROVE]\n[GEREKÇE: x]", "DECISION_INVALID"),
        ("[GEREKÇE: x]\n[AKSIYON: ONAYLA]", "ORDER_INVALID"),
        ("[AKSIYON: ONAYLA]", "ORDER_INVALID"),
        ("<think> kapanmayan düşünce", "THINK_NOT_CLOSED"),
        ("[AKSIYON: ONAYLA]\n[GEREKÇE: x]\nfazladan metin", "LINE_INVALID"),
        ("[AKSIYON: ONAYLA]\n[GEREKÇE: ]", "RATIONALE_EMPTY"),
        ("[DECISION: ONAYLA]\n[GEREKÇE: x]", "LINE_INVALID"),
        ("[AKSIYON: ONAYLA]\n[RATIONALE: x]", "LINE_INVALID"),
        ("[AKSIYON: ONAYLA]\n[GEREKÇE: x]\n[MISSING: kilo]", "LINE_INVALID"),
    ],
)
def test_decision_format_error_rejected_with_kind(text, kind):
    with pytest.raises(FormatError) as error:
        parse_decision(text)
    assert error.value.kind == kind


def test_decision_thesis_file_multi_finding_block_parsed_verbatim():
    text = THESIS.read_text(encoding="utf-8")
    block = text[text.index("[AKSIYON: DOZ_DÜZELT]") :].split("\n```")[0]
    verdict = parse_decision(block)
    assert verdict.decision is DecisionLabel.ADJUST_DOSE
    assert verdict.rationale == THESIS_RATIONALE


def test_decision_think_block_before_turkish_lines_parsed():
    verdict = parse_decision("<think>kısa</think>\n[AKSIYON: DEVRET]\n[GEREKÇE: x]")
    assert (verdict.thinking, verdict.decision) == ("kısa", DecisionLabel.DEFER)
