import pytest

from rxlab.generator import feasibility
from rxlab.generator.feasibility import (
    _RUN_INFO_TITLE,
    _dose_forms,
    build_report,
    error_key,
    expected_seeds,
    problem_kinds,
    run_hard,
    run_normal,
    run_seeds,
)
from rxlab.generator.hard_case import HardCaseType
from rxlab.generator.labeler import is_problematic, label_case
from rxlab.generator.note_generator import GeneratorConfig, generate_case

SEEDS = range(900000, 900012)
HARD_SEEDS = range(900000, 900003)


def _stable_report(rule_base, run_info: str) -> str:
    normal = run_normal(SEEDS, rule_base)
    hard = {k: run_hard(k, HARD_SEEDS, rule_base) for k in HardCaseType}
    return build_report(normal, hard, rule_base, "# başlık", run_info)


def test_build_report_same_seeds_same_text_outside_run_info(rule_base):
    a = _stable_report(rule_base, "koşu A").split(_RUN_INFO_TITLE)[0]
    b = _stable_report(rule_base, "koşu B").split(_RUN_INFO_TITLE)[0]
    assert a == b


def test_build_report_run_info_section_holds_the_variable_part(rule_base):
    report = _stable_report(rule_base, "- Tarih: X")
    assert "- Tarih: X" in report.split(_RUN_INFO_TITLE)[1]
    assert "- Tarih: X" not in report.split(_RUN_INFO_TITLE)[0]


def test_problem_kinds_matches_is_problematic_by_hand(rule_base):
    for seed in SEEDS:
        case = generate_case(seed, GeneratorConfig(), rule_base)
        labeled = label_case(case, rule_base)
        by_hand = {f.check for f in labeled.tool_output.findings if is_problematic(f)}
        assert problem_kinds(labeled) == by_hand


@pytest.mark.parametrize(
    ("note", "expected"),
    [
        ("40 yaşında hasta. Rp/ Glifor 500 mg günde 2 kez", ("mg günde N kez",)),
        ("Rp/ Betaserc 16 3x1, Mivux 100 2x1", ("sayı NxM (mg yok)",) * 2),
        ("Rp/ Sef 1x0,5 gr/gün", ("gram (NxG gr, N*G gr/gün)",)),
        ("Rp/ Dekort 8 mg", ("yalnız doz mg",)),
        ("Rp/ Dekort 8 mg 2x1", ("mg NxM",)),
        ("not metninde ilaç satırı yok", ()),
    ],
)
def test_dose_forms_known_notes_classified(note, expected):
    assert _dose_forms(note) == expected


def test_run_seeds_generation_value_error_counted_by_variable_free_key(rule_base):
    def failing(seed):
        raise ValueError(f"etken{seed}: ürün adı yok, {seed} deneme")

    run = run_seeds(failing, range(5), rule_base)
    assert dict(run.errors) == {"ürün adı yok, N deneme": 5}
    assert run.stats == []


def test_run_seeds_labeling_error_propagates(rule_base, monkeypatch):
    def broken(case, rb):
        raise RuntimeError("etiketleme hatası")

    monkeypatch.setattr(feasibility, "label_case", broken)
    with pytest.raises(RuntimeError):
        run_normal(range(900000, 900002), rule_base)


def test_error_key_pydantic_message_uses_first_line_only():
    class Pydanticlike(ValueError):
        pass

    key = error_key(Pydanticlike("2 validation error for Reading\nage\n  değer: 5"))
    assert key == "N validation error for Reading"


def test_expected_seeds_zero_hits_is_unmeasurable():
    assert expected_seeds(100, 0, 2500) is None
    assert expected_seeds(100, 5, 2500) == 50000
