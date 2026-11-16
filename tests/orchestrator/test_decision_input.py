"""Kart 1.3.c: araç çıktısının modele giden metni (K26, K31, K107-K109, K114)."""

import re

import pytest

from rxlab.contracts.decision import parse_decision
from rxlab.contracts.model_boundary import ACTION_TR
from rxlab.generator import note_generator as ng
from rxlab.generator.labeler import decision_target, is_problematic, label_case
from rxlab.orchestrator.decision_input import DECISION_PROMPT, decision_messages
from rxlab.tools.tool_output import run_checks
from tests.generator.test_labeler import _forbidden_patterns

CONFIG = ng.GeneratorConfig()


@pytest.fixture(scope="module")
def cases(rule_base):
    return [ng.generate_case(seed, CONFIG, rule_base) for seed in range(200)]


def _user(case, rule_base) -> str:
    reading = case.gold_reading
    return decision_messages(reading, run_checks(reading, rule_base), rule_base)[1][
        "content"
    ]


def test_decision_messages_system_is_prompt_file_then_user(cases, rule_base):
    reading = cases[0].gold_reading
    messages = decision_messages(reading, run_checks(reading, rule_base), rule_base)
    assert [m["role"] for m in messages] == ["system", "user"]
    assert messages[0]["content"] == DECISION_PROMPT
    assert '"yas"' in messages[1]["content"]


def test_decision_messages_200_cases_have_no_file_paths_or_english_names(
    cases, rule_base
):
    patterns = _forbidden_patterns()
    for case in cases:
        reading = case.gold_reading
        for message in decision_messages(
            reading, run_checks(reading, rule_base), rule_base
        ):
            # "LAB" yalnız [LAB] / [LAB: ...] satır etiketi olarak geçer; sözcük olarak yasak kalır
            text = message["content"].replace("[LAB]", "[").replace("[LAB:", "[")
            for pattern in patterns:
                assert not pattern.search(text), (pattern.pattern, text)


def test_decision_messages_short_sources_equal_labeler_target_sources(cases, rule_base):
    checked = 0
    for case in cases[:80]:
        labeled = label_case(case, rule_base)
        rationale = parse_decision(decision_target(labeled)).rationale
        if rationale == "sorun bulunmadı":
            continue
        user = _user(case, rule_base)
        for segment in rationale.split("; "):
            source = segment.split(": ", 1)[0]
            assert f"{source}: " in user, (source, user)
            checked += 1
    assert checked > 30


def test_decision_messages_multi_action_finding_shows_every_action(cases, rule_base):
    seen = 0
    for case in cases:
        output = run_checks(case.gold_reading, rule_base)
        user = _user(case, rule_base)
        for f in output.findings:
            if len(f.action_set) > 1:
                seen += 1
                assert all(ACTION_TR[a] in user for a in f.action_set)
    assert seen > 0


def test_decision_messages_problematic_findings_listed_no_issue_omitted(
    cases, rule_base
):
    for case in cases[:60]:
        output = run_checks(case.gold_reading, rule_base)
        user = _user(case, rule_base)
        n = sum(1 for f in output.findings if is_problematic(f))
        assert user.count("\n- ") >= n
        if n == 0:
            assert "Bulgular: sorun bulunmadı" in user


def test_decision_messages_thesis_multi_finding_case_shows_tilde_egfr_atc_and_dates(
    rule_base, make_reading
):
    reading = make_reading(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL",
        diagnosis=["HT"], prescription_date="2026-05-10",
    )  # fmt: skip
    output = run_checks(reading, rule_base)
    user = decision_messages(reading, output, rule_base)[1]["content"]
    assert "Glifor → metformin" in user and "A10BA02" in user
    assert "2000 mg/gün" in user
    assert re.search(r"eGFR ~\d+", user)
    assert "Kural sürümü:" in user and "reçete tarihi: 2026-05-10" in user
    assert "KÜB §4.2" in user


def test_decision_messages_lab_flag_uses_thesis_lab_format(rule_base, make_reading):
    from rxlab.contracts.reading import LabResult

    reading = make_reading(
        [("Glifor", 1000, 2)], age=60, sex="E",
        lab=[LabResult(test="K", value=5.9, unit="mmol/L")],
    )  # fmt: skip
    user = decision_messages(reading, run_checks(reading, rule_base), rule_base)[1][
        "content"
    ]
    assert "[LAB] K 5,9 mmol/L (yüksek)" in user


def test_decision_messages_rule_version_is_oldest_valid_date(cases, rule_base):
    reading = cases[0].gold_reading
    output = run_checks(reading, rule_base)
    oldest = min(m.rule_version_date for m in output.rule_versions)
    assert f"Kural sürümü: {oldest.isoformat()}" in _user(cases[0], rule_base)


def test_decision_prompt_names_every_decision_label_in_turkish():
    from rxlab.contracts.model_boundary import DECISION_LABEL_TR

    for label in DECISION_LABEL_TR.values():
        assert label in DECISION_PROMPT
