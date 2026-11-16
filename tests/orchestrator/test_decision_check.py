import pytest

from rxlab.contracts.decision import FormatError
from rxlab.contracts.enums import DecisionLabel
from rxlab.orchestrator.client import FakeClient
from rxlab.orchestrator.decision_check import check_decision

MULTI_FINDING = (
    "[AKSIYON: DOZ_DÜZELT]\n"
    "[GEREKÇE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer "
    "NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan "
    "alınır (MEVZUAT_UYUMSUZ)]"
)
ASK = "[AKSIYON: SOR]\n[GEREKÇE: tanı yok, aday tanılarda karar değişiyor]\n[EKSİK: ICD-10 kodu]"


def _think(n_words: int) -> str:
    return "<think>" + " ".join(["kelime"] * n_words) + "</think>\n"


def test_check_decision_multi_finding_example_parses():
    out = check_decision(MULTI_FINDING, FakeClient([]))
    assert out.decision is DecisionLabel.ADJUST_DOSE
    assert "MEVZUAT_UYUMSUZ" in out.rationale


def test_check_decision_ask_example_parses():
    out = check_decision(ASK, FakeClient([]))
    assert out.decision is DecisionLabel.ASK
    assert out.missing == "ICD-10 kodu"


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("[AKSIYON: YASAKLA]\n[GEREKÇE: x]", "DECISION_INVALID"),
        ("[GEREKÇE: x]", "ORDER_INVALID"),
        ("[AKSIYON: SOR]\n[GEREKÇE: x]\n[EKSİK: ]", "MISSING_REQUIRED"),
        ("<think>düşünüyorum\n" + MULTI_FINDING, "THINK_NOT_CLOSED"),
    ],
)
def test_check_decision_with_bad_format_raises_kind(text, kind):
    with pytest.raises(FormatError) as exc:
        check_decision(text, FakeClient([]))
    assert exc.value.kind == kind


def test_check_decision_think_at_limit_passes():
    out = check_decision(_think(250) + ASK, FakeClient([]))
    assert out.decision is DecisionLabel.ASK


def test_check_decision_think_over_limit_raises_think_too_long():
    with pytest.raises(FormatError) as exc:
        check_decision(_think(251) + ASK, FakeClient([]))
    assert exc.value.kind == "THINK_TOO_LONG"


def test_check_decision_without_think_skips_count():
    assert check_decision(ASK, FakeClient([])).thinking is None
