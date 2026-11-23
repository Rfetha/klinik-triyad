import hashlib

import pytest

from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.note_generator import GeneratorConfig, NoteStyle, generate_case
from rxlab.generator.perturbation import _style_of, variant_cases

# generate_case 0-299 + 9 tür × generate_hard_case 0-29 not metinlerinin sha256'sı, K173 öncesi (gerçek taban); K200 azami doz düzeltmesi zor vaka seçimini değiştirdi, sha yenilendi
_DEFAULT_NOTES_SHA256 = (
    "7f6bd9037ccdc208c3c24a50ce64d96e698b25bb475c25213c71467254b2636d"
)
_NO_TABLE = GeneratorConfig(excluded_styles=frozenset({NoteStyle.TABLE}))


def test_generator_config_default_excluded_styles_keep_notes_unchanged(real_rule_base):
    config, h = GeneratorConfig(), hashlib.sha256()
    for s in range(300):
        h.update(generate_case(s, config, real_rule_base).note_text.encode())
    for kind in HardCaseType:
        for s in range(30):
            note = generate_hard_case(s, kind, config, real_rule_base).note_text
            h.update(note.encode())
    assert h.hexdigest() == _DEFAULT_NOTES_SHA256


def test_generate_case_table_excluded_never_writes_table_units_stay_plain(
    real_rule_base,
):
    for s in range(300):
        case = generate_case(s, _NO_TABLE, real_rule_base)
        style = _style_of(case.note_text)
        assert style is not NoteStyle.TABLE, s
        if case.gold_reading.creatinine_unit is not None:
            assert style is NoteStyle.PLAIN, s


@pytest.mark.parametrize("kind", list(HardCaseType))
def test_generate_hard_case_table_excluded_never_writes_table(real_rule_base, kind):
    for s in range(30):
        case = generate_hard_case(s, kind, _NO_TABLE, real_rule_base)
        assert _style_of(case.note_text) is not NoteStyle.TABLE, s


def test_variant_cases_table_excluded_never_converts_to_table(real_rule_base):
    for s in range(30):
        case = generate_case(s, _NO_TABLE, real_rule_base)
        for v in variant_cases(case, 6, s, real_rule_base, _NO_TABLE):
            assert _style_of(v.note_text) is not NoteStyle.TABLE, s


def test_generate_case_all_styles_excluded_raises_value_error(real_rule_base):
    config = GeneratorConfig(excluded_styles=frozenset(NoteStyle))
    with pytest.raises(ValueError):
        generate_case(0, config, real_rule_base)


def test_generate_case_unitless_excluded_raises_value_error_on_unitless_draw(
    real_rule_base,
):
    config = GeneratorConfig(excluded_styles=frozenset({NoteStyle.UNITLESS}))
    with pytest.raises(ValueError):
        for s in range(30):
            generate_case(s, config, real_rule_base)


def test_generate_hard_case_all_styles_excluded_raises_value_error(real_rule_base):
    config = GeneratorConfig(excluded_styles=frozenset(NoteStyle))
    with pytest.raises(ValueError):
        generate_hard_case(0, HardCaseType.EGFR_NEAR_THRESHOLD, config, real_rule_base)
