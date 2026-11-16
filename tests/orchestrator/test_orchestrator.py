"""Kart 1.3.c ve 1.3.e: tek geçiş, P13, yazım denetimi akışı ve hata yolları (K114, K117)."""

import json
import os

import httpx
import pytest

from rxlab.contracts.decision import FormatError
from rxlab.contracts.enums import DecisionLabel
from rxlab.contracts.reading import MAX_DRUGS
from rxlab.generator import note_generator as ng
from rxlab.orchestrator.client import (
    FakeClient,
    LlamaServerClient,
    Thinking,
    TruncatedOutput,
)
from rxlab.orchestrator.decision_input import decision_messages
from rxlab.orchestrator.orchestrator import (
    DECISION_MAX_TOKENS,
    VARIANT_SEED,
    Orchestrator,
)
from rxlab.orchestrator.variant_check import VariantCheck
from rxlab.orchestrator.variant_check import rewrites as variant_rewrites
from tests.tools.conftest import ROOT

P13 = json.loads((ROOT / "tests" / "fixtures" / "p13.json").read_text(encoding="utf-8"))
APPROVE = (
    "<think>Sorunlu bulgu yok.</think>\n[AKSIYON: ONAYLA]\n[GEREKÇE: sorun bulunmadı]"
)
WARN = "<think>Mükerrer.</think>\n[AKSIYON: UYAR]\n[GEREKÇE: ATC M01A: mükerrer (UYAR)]"
NOTE = "72 yaşında erkek, kreatinin 1,8 mg/dL. Glifor 1000 mg 2x1."


def _reading_json(make_reading) -> str:
    return make_reading(
        [("Glifor", 1000, 2)], age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL"
    ).model_dump_json()


@pytest.mark.parametrize(
    "v",
    [pytest.param(v, id=f"{v['yas']}{v['cinsiyet']}-{v['kre_v']}") for v in P13],
)
def test_run_p13_case_with_gold_reading_gives_pilot_egfr(rule_base, make_reading, v):
    gold = make_reading(
        [("Glifor", 1000, 2)], age=v["yas"], sex=v["cinsiyet"],
        creatinine=v["kre_mg"], creatinine_unit="mg/dL",
    )  # fmt: skip
    client = FakeClient([gold.model_dump_json(), APPROVE])
    result = Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(NOTE)
    assert result.tool_output.renal.egfr.lower == pytest.approx(
        v["egfr_hesap"], abs=0.2
    )
    assert result.reading == gold
    assert result.label is DecisionLabel.APPROVE


def test_run_single_pass_requests_reading_thinking_off_then_decision_thinking_on(
    rule_base, make_reading
):
    client = FakeClient([_reading_json(make_reading), APPROVE])
    result = Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(NOTE)
    read_call, decision_call = client.calls
    assert read_call["thinking"] is Thinking.OFF and read_call["json_schema"]
    assert decision_call["thinking"] is Thinking.ON
    assert decision_call["json_schema"] is None
    assert decision_call["max_tokens"] == DECISION_MAX_TOKENS
    assert decision_call["messages"] == decision_messages(
        result.reading, result.tool_output, rule_base
    )
    assert result.note == NOTE and result.variant_labels == ()


def test_run_variant_check_off_makes_exactly_two_calls(rule_base, make_reading):
    client = FakeClient([_reading_json(make_reading), APPROVE])
    Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(
        NOTE, rewrites=["a", "b"]
    )
    assert len(client.calls) == 2


def _flow(make_reading, *decisions: str) -> FakeClient:
    answers = []
    for d in decisions:
        answers += [_reading_json(make_reading), d]
    return FakeClient(answers)


def test_run_variant_check_on_two_given_rewrites_makes_six_calls(
    rule_base, make_reading
):
    client = _flow(make_reading, APPROVE, APPROVE, APPROVE)
    result = Orchestrator(client, rule_base).run(NOTE, rewrites=["yazım 1", "yazım 2"])
    assert len(client.calls) == 6
    assert [c["thinking"] for c in client.calls] == [Thinking.OFF, Thinking.ON] * 3
    assert client.calls[2]["messages"][1]["content"] == "yazım 1"
    assert client.calls[4]["messages"][1]["content"] == "yazım 2"
    assert result.variant_labels == (DecisionLabel.APPROVE,) * 2
    assert result.label is DecisionLabel.APPROVE


def test_run_one_rewrite_with_different_decision_defers(rule_base, make_reading):
    client = _flow(make_reading, WARN, WARN, APPROVE)
    result = Orchestrator(client, rule_base).run(NOTE, rewrites=["a", "b"])
    assert result.decision.decision is DecisionLabel.WARN
    assert result.variant_labels == (DecisionLabel.WARN, DecisionLabel.APPROVE)
    assert result.label is DecisionLabel.DEFER


def test_run_without_rewrites_uses_variant_check_rewrites_with_fixed_seed(rule_base):
    case = ng.generate_case(3, ng.GeneratorConfig(), rule_base)
    expected = variant_rewrites(
        case.note_text, case.gold_reading, 2, VARIANT_SEED, rule_base
    )
    assert expected
    gold = case.gold_reading.model_dump_json()
    client = FakeClient([gold, APPROVE] * (1 + len(expected)))
    result = Orchestrator(client, rule_base).run(case.note_text)
    assert len(client.calls) == 2 * (1 + len(expected))
    assert [c["messages"][1]["content"] for c in client.calls[2::2]] == expected
    assert len(result.variant_labels) == len(expected)


def test_run_second_call_format_error_propagates(rule_base, make_reading):
    client = FakeClient([_reading_json(make_reading), "ONAYLA"])
    with pytest.raises(FormatError):
        Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(NOTE)


def test_run_truncated_decision_propagates(rule_base, make_reading):
    client = FakeClient([_reading_json(make_reading), TruncatedOutput("kesildi")])
    with pytest.raises(TruncatedOutput):
        Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(NOTE)


def _full_drugs_json(make_reading, count: int) -> str:
    return make_reading([("Glifor", 1000, 2)] * count).model_dump_json()


def test_run_reading_with_full_list_raises_truncated_like_max_tokens(
    rule_base, make_reading
):
    client = FakeClient([_full_drugs_json(make_reading, MAX_DRUGS)])
    with pytest.raises(TruncatedOutput):
        Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(NOTE)
    assert len(client.calls) == 1  # karar çağrısına geçilmez


def test_run_reading_one_below_list_limit_passes(rule_base, make_reading):
    client = FakeClient([_full_drugs_json(make_reading, MAX_DRUGS - 1), APPROVE])
    result = Orchestrator(client, rule_base, variant_check=VariantCheck.OFF).run(NOTE)
    assert len(result.reading.drugs) == MAX_DRUGS - 1


SERVER_URL = os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")


@pytest.fixture
def server() -> LlamaServerClient:
    return LlamaServerClient(SERVER_URL)


@pytest.mark.slow
def test_decision_prompt_length_with_tools_measured_on_200_cases(server, rule_base):
    import statistics

    from rxlab.tools.tool_output import run_checks

    http = httpx.Client(base_url=SERVER_URL, timeout=60)
    lengths = []
    for seed in range(200):
        reading = ng.generate_case(seed, ng.GeneratorConfig(), rule_base).gold_reading
        messages = decision_messages(reading, run_checks(reading, rule_base), rule_base)
        prompt = http.post("/apply-template", json={"messages": messages}).json()
        lengths.append(server.count_tokens(prompt["prompt"]))
    lengths.sort()
    # Tez tahmini 300-400 belirteç (§3.6); aşarsa test düşmez, sayı rapora yazılır
    print(
        f"\nistem belirteç: ortalama {statistics.mean(lengths):.0f}, "
        f"p95 {lengths[189]}, en fazla {lengths[-1]}"
    )
    assert lengths[-1] + DECISION_MAX_TOKENS < 4096


@pytest.mark.slow
def test_run_raw_ckpt0_five_cases_end_to_end(server, rule_base):
    config = ng.GeneratorConfig()
    orchestrator = Orchestrator(server, rule_base, variant_check=VariantCheck.OFF)
    for seed in range(5):
        case = ng.generate_case(seed, config, rule_base)
        try:
            result = orchestrator.run(case.note_text)
        except TruncatedOutput:
            # Why: ham ckpt0 düşünme açıkken max_tokens içinde bitiremiyor (test_client.py ile
            # aynı gerekçe); SFT / Kart 1.4 düzeltir, hata değil bilinen durum
            pytest.xfail("ham ckpt0 düşünmeyi bitirmedi (TruncatedOutput)")
        print(f"\nseed {seed}: {result.label}")
