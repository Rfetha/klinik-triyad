"""Kart 1.8.d: ek yazımlar; ölçüm `uv run pytest -m slow tests/generator/test_perturbation.py -s`."""

import collections
import random

import pytest

from rxlab.contracts.reading import DrugReading, Reading
from rxlab.generator import note_generator as ng
from rxlab.generator import perturbation as pt
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.tool_output import run_checks
from rxlab.verifier.verifier import decide


def _decision(reading, rule_base):
    d = decide(run_checks(reading, rule_base).findings)
    return d.label, d.missing


@pytest.fixture(scope="module")
def cases(rule_base):
    config = ng.GeneratorConfig()
    return [ng.generate_case(s, config, rule_base) for s in range(30)]


def _glifor_case(rule_base):
    reading = ng.generate_case(0, ng.GeneratorConfig(), rule_base).gold_reading
    reading = Reading.model_validate(
        reading.model_copy(
            update={
                "drugs": [DrugReading(name="Glifor", dose_mg=1000, times_per_day=2)]
            }
        ).model_dump()
    )
    text = ng.render_note(reading, ng.NoteStyle.PLAIN, random.Random(1))
    return ng.Case(text, reading, None)


def _full_case(rule_base, **update):
    base = _glifor_case(rule_base).gold_reading
    fields = {
        "diagnosis": ["HT"],
        "diagnosis_icd10": ["I10"],
        "creatinine": 1.1,
        "creatinine_unit": "mg/dL",
    }
    fields.update(update)
    reading = Reading.model_validate(base.model_copy(update=fields).model_dump())
    text = ng.render_note(reading, ng.NoteStyle.PLAIN, random.Random(1))
    return ng.make_case(text, reading, None)


def _first(kind, case, rule_base):
    resolver = IdentityResolver(rule_base)
    for seed in range(30):
        v = pt.make_variant(case, kind, random.Random(seed), rule_base, resolver)
        if v is not None:
            return v
    raise AssertionError(f"{kind} üretilemedi")


def test_make_variant_drug_name_changes_name_keeps_ingredient(rule_base):
    case = _full_case(rule_base)
    v = _first(pt.VariantKind.DRUG_NAME, case, rule_base)
    new = v.gold_reading.drugs[0]
    assert new.name != "Glifor" and new.name in v.note_text
    assert (new.dose_mg, new.times_per_day) == (1000, 2)
    r = IdentityResolver(rule_base).resolve(new)
    assert r.ingredients == ("metformin",)


def test_make_variant_format_changes_style(rule_base):
    case = _full_case(rule_base)
    v = _first(pt.VariantKind.FORMAT, case, rule_base)
    assert pt._style_of(v.note_text) is not pt.NoteStyle.PLAIN


def test_make_variant_format_to_unitless_drops_units(rule_base):
    case = _full_case(rule_base)
    styles = set()
    for seed in range(40):
        v = pt.make_variant(case, pt.VariantKind.FORMAT, random.Random(seed), rule_base)
        styles.add(pt._style_of(v.note_text))
        if pt._style_of(v.note_text) is pt.NoteStyle.UNITLESS:
            assert v.gold_reading.creatinine_unit is None
            assert "mg/dL" not in v.note_text and "mg/dl" not in v.note_text
    assert pt.NoteStyle.UNITLESS in styles


def test_make_variant_format_never_unitless_for_micromolar(rule_base):
    case = _full_case(rule_base, creatinine=97.0, creatinine_unit="µmol/L")
    for seed in range(60):
        v = pt.make_variant(case, pt.VariantKind.FORMAT, random.Random(seed), rule_base)
        assert pt._style_of(v.note_text) is not pt.NoteStyle.UNITLESS
        assert v.gold_reading.creatinine_unit == "µmol/L"


def test_make_variant_abbreviation_changes_dose_writing_or_diagnosis(rule_base):
    case = _full_case(rule_base)
    for seed in range(30):
        v = pt.make_variant(
            case, pt.VariantKind.ABBREVIATION, random.Random(seed), rule_base
        )
        assert v is not None
        assert v.gold_reading.diagnosis != case.gold_reading.diagnosis or (
            pt._drug_part(v.note_text) != pt._drug_part(case.note_text)
        )
        assert v.gold_reading.diagnosis_icd10 == []  # K127: notta kod yok
        assert v.true_icd10 == ["I10"]
    diagnoses = {
        tuple(
            pt.make_variant(
                case, pt.VariantKind.ABBREVIATION, random.Random(s), rule_base
            ).gold_reading.diagnosis
        )
        for s in range(30)
    }
    assert ("Hipertansiyon",) in diagnoses


def test_make_variant_abbreviation_changes_drug_line_without_synonym(rule_base):
    case = _full_case(rule_base, diagnosis=["Epilepsi"], diagnosis_icd10=["G40"])
    v = _first(pt.VariantKind.ABBREVIATION, case, rule_base)
    assert v.gold_reading == case.gold_reading
    assert pt._drug_part(v.note_text) != pt._drug_part(case.note_text)


def test_make_variant_typo_applies_pattern_keeps_values(rule_base):
    case = _full_case(rule_base)
    v = _first(pt.VariantKind.TYPO, case, rule_base)
    assert v.gold_reading == case.gold_reading
    assert v.note_text != case.note_text
    assert any(b in v.note_text for _, b in pt._TYPOS)
    assert "Glifor" in v.note_text and "1,1" in v.note_text.replace(".", ",")


def test_glifor_matofin_resolve_to_metformin(rule_base):
    resolver = IdentityResolver(rule_base)
    for name in ("Glifor", "Matofin"):
        r = resolver.resolve(DrugReading(name=name, dose_mg=1000, times_per_day=2))
        assert r.ingredients == ("metformin",)


def test_variant_cases_glifor_gets_equivalent_name(rule_base):
    case = _glifor_case(rule_base)
    resolver = IdentityResolver(rule_base)
    names = set()
    for seed in range(20):
        for v in pt.variant_cases(case, 6, seed, rule_base):
            name = v.gold_reading.drugs[0].name
            if name != "Glifor":
                assert resolver.resolve(v.gold_reading.drugs[0]).ingredients == (
                    "metformin",
                )
                assert name in v.note_text
                names.add(name)
    assert names


def test_variant_cases_decision_equals_original(rule_base, cases):
    for case in cases:
        expected = _decision(case.gold_reading, rule_base)
        for v in pt.variant_cases(case, 4, 7, rule_base):
            assert _decision(v.gold_reading, rule_base) == expected


def test_variant_cases_text_differs_and_gold_validates(rule_base, cases):
    seen = 0
    for case in cases:
        variants = pt.variant_cases(case, 4, 7, rule_base)
        assert len({v.note_text for v in variants}) == len(variants)
        for v in variants:
            seen += 1
            assert v.note_text != case.note_text
            Reading.model_validate(v.gold_reading.model_dump())
    assert seen


def test_variant_cases_same_args_same_output(rule_base, cases):
    for case in cases[:10]:
        assert pt.variant_cases(case, 3, 5, rule_base) == pt.variant_cases(
            case, 3, 5, rule_base
        )
        assert pt.variant_notes(case, 3, 5, rule_base) == [
            v.note_text for v in pt.variant_cases(case, 3, 5, rule_base)
        ]


def test_variant_cases_returns_fewer_without_silent_repeat(
    rule_base, cases, monkeypatch
):
    case = cases[0]
    monkeypatch.setattr(
        pt,
        "make_variant",
        lambda c, k, rng, rb, resolver=None, config=None: ng.Case(
            "tek ek yazım", c.gold_reading, None
        ),
    )
    got = pt.variant_cases(case, 5, 1, rule_base)
    assert [v.note_text for v in got] == ["tek ek yazım"]


def test_typo_never_touches_drug_name(rule_base, cases):
    for case in cases:
        for v in pt.variant_cases(case, 6, 3, rule_base):
            for d in v.gold_reading.drugs:
                assert d.name in v.note_text


@pytest.mark.slow
def test_measure_variants_over_1000_seeds(rule_base):
    config, n = ng.GeneratorConfig(), 1000
    applicable, dropped, produced = (collections.Counter() for _ in range(3))
    for seed in range(n):
        case = ng.generate_case(seed, config, rule_base)
        produced["variant_cases(n=4)"] += len(
            pt.variant_cases(case, 4, seed, rule_base)
        )
        expected = _decision(case.gold_reading, rule_base)
        resolver = IdentityResolver(rule_base)
        for kind in pt.VariantKind:
            v = pt.make_variant(case, kind, random.Random(seed), rule_base, resolver)
            if v is None:
                continue
            applicable[kind.value] += 1
            if _decision(v.gold_reading, rule_base) != expected:
                dropped[kind.value] += 1
    print(f"\nvariant_cases(n=4) toplam: {produced['variant_cases(n=4)']} ({n} tohum)")
    for kind in pt.VariantKind:
        k = kind.value
        print(f"{k:12s} uygulanabilir {applicable[k]:5d}  atılan {dropped[k]:5d}")
    print(
        f"toplam uygulanabilir {sum(applicable.values())}, atılan {sum(dropped.values())}"
    )
    assert produced["variant_cases(n=4)"] > 0
