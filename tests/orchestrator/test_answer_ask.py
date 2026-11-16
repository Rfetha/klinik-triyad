"""Kart 1.3.f: SOR → hekim cevabı → yeniden değerlendirme (K25, K28, K114)."""

import pytest

from rxlab.contracts.enums import DecisionLabel
from rxlab.orchestrator.client import FakeClient, LlamaServerClient, TruncatedOutput
from rxlab.orchestrator.orchestrator import Orchestrator
from rxlab.orchestrator.variant_check import VariantCheck
from rxlab.verifier.verifier import decide
from tests.orchestrator.test_orchestrator import (
    APPROVE,
    NOTE,
    SERVER_URL,
    _reading_json,
)

NOTE_NO_DIAGNOSIS = "Rp/ Glifor 1000 2x1"
ASK = "<think>Tanı yok.</think>\n[AKSIYON: SOR]\n[GEREKÇE: tanı yok]\n[EKSİK: ICD-10 kodu]"


def _gold(make_reading, **field):
    # Why: normal böbrek (eGFR yüksek) kreatinin eksikliğini ve böbrek bulgusunu SOR nedeni olmaktan çıkarır
    return make_reading(
        [("Glifor", 1000, 2)],
        age=55, sex="E", creatinine=0.9, creatinine_unit="mg/dL", **field,
    )  # fmt: skip


def test_answer_ask_missing_diagnosis_asks_then_approves_with_answer(
    rule_base, make_reading
):
    before = _gold(make_reading, diagnosis=[], diagnosis_icd10=[])
    after = _gold(
        make_reading, diagnosis=["Tip 2 diabetes mellitus"], diagnosis_icd10=["E11"]
    )
    from rxlab.tools.tool_output import run_checks

    first = decide(run_checks(before, rule_base).findings)
    assert first.label is DecisionLabel.ASK and first.missing == ("diagnosis_icd10",)
    assert decide(run_checks(after, rule_base).findings).label is DecisionLabel.APPROVE

    client = FakeClient(
        [before.model_dump_json(), ASK, after.model_dump_json(), APPROVE]
    )
    orchestrator = Orchestrator(client, rule_base, variant_check=VariantCheck.OFF)
    asked = orchestrator.run(NOTE_NO_DIAGNOSIS)
    assert decide(asked.tool_output.findings).label is DecisionLabel.ASK
    assert asked.label is DecisionLabel.ASK
    assert asked.decision.missing == "ICD-10 kodu"

    answered = orchestrator.answer_ask(asked, "Tip 2 DM")
    assert decide(answered.tool_output.findings).label is DecisionLabel.APPROVE
    assert answered.label is DecisionLabel.APPROVE
    assert answered.note == NOTE_NO_DIAGNOSIS + "\nEk bilgi: Tip 2 DM"
    assert "Ek bilgi: Tip 2 DM" in client.calls[2]["messages"][1]["content"]


def test_answer_ask_non_ask_result_raises_value_error(rule_base, make_reading):
    client = FakeClient([_reading_json(make_reading), APPROVE])
    orchestrator = Orchestrator(client, rule_base, variant_check=VariantCheck.OFF)
    result = orchestrator.run(NOTE)
    with pytest.raises(ValueError):
        orchestrator.answer_ask(result, "Tip 2 DM")


def test_answer_ask_variant_check_on_makes_two_calls_per_pass(rule_base, make_reading):
    reading = _gold(make_reading, diagnosis=[], diagnosis_icd10=[]).model_dump_json()
    client = FakeClient([reading, ASK] * 3 + [reading, APPROVE] * 3)
    orchestrator = Orchestrator(client, rule_base)
    asked = orchestrator.run(NOTE_NO_DIAGNOSIS)
    assert asked.label is DecisionLabel.ASK
    done = len(client.calls)
    assert done == 2 * (1 + len(asked.variant_labels))
    orchestrator.answer_ask(asked, "Tip 2 DM")
    assert len(client.calls) - done == 2 * (1 + len(asked.variant_labels))


@pytest.mark.slow
def test_answer_ask_raw_ckpt0_end_to_end(rule_base):
    orchestrator = Orchestrator(
        LlamaServerClient(SERVER_URL), rule_base, variant_check=VariantCheck.OFF
    )
    try:
        asked = orchestrator.run(NOTE_NO_DIAGNOSIS)
        print(f"\nilk etiket: {asked.label}")
        if asked.label is DecisionLabel.ASK:
            print(f"son etiket: {orchestrator.answer_ask(asked, 'Tip 2 DM').label}")
    except TruncatedOutput:
        # Why: ham ckpt0 düşünme açıkken max_tokens içinde bitiremiyor (test_client.py ile
        # aynı gerekçe); SFT / Kart 1.4 düzeltir, hata değil bilinen durum
        pytest.xfail("ham ckpt0 düşünmeyi bitirmedi (TruncatedOutput)")
