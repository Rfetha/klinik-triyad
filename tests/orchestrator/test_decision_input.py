"""Kart 1.3.c: araç çıktısının modele giden metni (K26, K31, K107-K109, K114)."""

import re

import pytest

from rxlab.contracts.decision import parse_decision
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.model_boundary import ACTION_TR, MISSING_FIELD_TR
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


def _section(user: str, header: str) -> list[str]:
    """Başlıktan sonraki "- " satırları (bir sonraki başlığa kadar)."""
    lines = user.split("\n")
    if header not in lines:
        return []
    start = lines.index(header) + 1
    out = []
    for line in lines[start:]:
        if not line.startswith("- "):
            break
        out.append(line)
    return out


def _is_band_kind(f) -> bool:
    return f.check in (CheckType.RENAL, CheckType.LAB) and f.action_set != [
        FindingAction.RULE_MISSING
    ]


def test_decision_messages_findings_section_has_exactly_band_rules_and_problematic_others(
    cases, rule_base
):
    seen_no_issue_band = seen_no_issue_other = 0
    for case in cases[:100]:
        output = run_checks(case.gold_reading, rule_base)
        user = _user(case, rule_base)
        expected = [f for f in output.findings if _is_band_kind(f) or is_problematic(f)]
        if not expected:
            assert "Bulgular: sorun bulunmadı" in user
            continue
        assert len(_section(user, "Bulgular:")) == len(expected), user
        seen_no_issue_band += any(
            _is_band_kind(f) and not is_problematic(f) for f in output.findings
        )
        seen_no_issue_other += any(
            not _is_band_kind(f) and not is_problematic(f) for f in output.findings
        )
    assert seen_no_issue_band and seen_no_issue_other


_ACTION_IN_PARENS = re.compile(
    r"\((?:" + "|".join(map(re.escape, ACTION_TR.values())) + r")\)"
)


def test_decision_messages_renal_and_lab_lines_carry_no_finding_action_label(
    cases, rule_base
):
    seen_dose_limit = 0
    for case in cases:
        output = run_checks(case.gold_reading, rule_base)
        lines = [
            line
            for line in _section(_user(case, rule_base), "Bulgular:")
            if line.startswith(("- böbrek ", "- lab "))
            and "kural yok" not in line.split(": ", 1)[1][-12:]
        ]
        for line in lines:
            assert not _ACTION_IN_PARENS.search(line), line
            assert "eylem belirsiz" not in line, line
            assert "DOZ_DÜZELT" not in line, line
        seen_dose_limit += any(
            f.check is CheckType.RENAL and f.action_set == [FindingAction.DOSE_LIMIT]
            for f in output.findings
        )
    assert seen_dose_limit > 0


def _metformin_user(rule_base, make_reading, **field) -> str:
    reading = make_reading([("Glifor", 1000, 2)], **field)
    return decision_messages(reading, run_checks(reading, rule_base), rule_base)[1][
        "content"
    ]


def _renal_line(user: str) -> str:
    (line,) = [x for x in _section(user, "Bulgular:") if x.startswith("- böbrek ")]
    return line


def test_decision_messages_renal_line_shows_measure_bands_and_prescribed_dose(
    rule_base, make_reading
):
    line = _renal_line(
        _metformin_user(
            rule_base,
            make_reading,
            age=72,
            sex="E",
            creatinine=1.8,
            creatinine_unit="mg/dL",
        )
    )
    assert re.search(r"eGFR ~\d+", line) and "eksik" not in line
    assert "<30 KONTRENDİKASYON" in line
    assert "30-<45 en fazla 1000 mg/gün" in line
    assert "45-<60 en fazla 2000 mg/gün" in line
    assert "reçete 2000 mg/gün" in line
    assert "KÜB §4.2" in line or "KÜB" in line


@pytest.mark.parametrize("creatinine", [0.6, 1.0, 1.4, 1.8, 2.4, 3.0, 4.0])
def test_decision_messages_unknown_sex_interval_names_missing_field_in_same_format(
    rule_base, make_reading, creatinine
):
    line = _renal_line(
        _metformin_user(
            rule_base,
            make_reading,
            age=72,
            creatinine=creatinine,
            creatinine_unit="mg/dL",
        )
    )
    assert re.search(r"eGFR ~\d+-\d+ \(eksik: cinsiyet\), bantlar:", line), line


def test_decision_messages_unknown_sex_intervals_include_one_crossing_and_one_not_crossing_a_band(
    rule_base, make_reading
):
    crossing = set()
    for creatinine in (0.6, 1.0, 1.4, 1.8, 2.4, 3.0, 4.0):
        reading = make_reading(
            [("Glifor", 1000, 2)],
            age=72,
            creatinine=creatinine,
            creatinine_unit="mg/dL",
        )
        (f,) = [
            f
            for f in run_checks(reading, rule_base).findings
            if f.check is CheckType.RENAL
        ]
        crossing.add(len(f.action_set) > 1)
    assert crossing == {True, False}


def test_decision_messages_missing_dose_field_named_in_renal_line(
    rule_base, make_reading
):
    reading = make_reading(
        [("Glifor", None, 2)], age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL"
    )
    user = decision_messages(reading, run_checks(reading, rule_base), rule_base)[1][
        "content"
    ]
    assert "eksik: doz" in _renal_line(user)


def test_decision_messages_lab_line_shows_value_bands_and_no_action_label(
    rule_base, make_reading
):
    from rxlab.contracts.reading import LabResult

    reading = make_reading(
        [("Aldactone", 25, 1)], age=60, sex="E",
        lab=[LabResult(test="K", value=5.9, unit="mmol/L")],
    )  # fmt: skip
    output = run_checks(reading, rule_base)
    if not any(f.check is CheckType.LAB for f in output.findings):
        pytest.skip("fikstürde Aldactone spironolaktona eşlenmiyor")
    user = decision_messages(reading, output, rule_base)[1]["content"]
    (line,) = [x for x in _section(user, "Bulgular:") if x.startswith("- lab ")]
    assert "K 5,9 mmol/L" in line and "KONTRENDİKASYON" in line and "× ÜSN" in line
    assert re.search(r"\(ÜSN [\d,]+ mmol/L\)", line)
    assert not _ACTION_IN_PARENS.search(line)


def test_decision_messages_multi_action_non_band_finding_shows_every_action_and_missing(
    cases, rule_base
):
    seen = 0
    for case in cases:
        output = run_checks(case.gold_reading, rule_base)
        lines = _section(_user(case, rule_base), "Bulgular:")
        for f in output.findings:
            if len(f.action_set) > 1 and not _is_band_kind(f):
                seen += 1
                shown = " / ".join(ACTION_TR[a] for a in f.action_set)
                missing = ", ".join(MISSING_FIELD_TR[m] for m in f.missing_fields)
                assert any(
                    f"(eylem belirsiz: {shown}; eksik: {missing})" in x for x in lines
                ), (f, lines)
    assert seen > 0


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
