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
        lambda c, k, rng, rb, resolver=None: ng.Case(
            "tek ek yazım", c.gold_reading, None
        ),
    )
    got = pt.variant_cases(case, 5, 1, rule_base)
    assert [v.note_text for v in got] == ["tek ek yazım"]


def test_variant_cases_unitless_format_gold_drops_units(rule_base):
    case = _glifor_case(rule_base)
    base = case.gold_reading.model_copy(
        update={"creatinine": 1.1, "creatinine_unit": "mg/dL"}
    )
    case = ng.Case(case.note_text, base, None)
    for seed in range(30):
        for v in pt.variant_cases(case, 6, seed, rule_base):
            if "kre " in v.note_text:  # birimsiz telegrafik biçim
                assert v.gold_reading.creatinine_unit is None
                assert " mg/dL" not in v.note_text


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
