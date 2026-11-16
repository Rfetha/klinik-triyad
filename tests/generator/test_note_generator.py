import random
import re
from datetime import date

import pytest

from rxlab.contracts.reading import (
    AntibiogramResult,
    CultureResult,
    DrugReading,
    LabResult,
    Reading,
)
from rxlab.contracts.validate import errors
from rxlab.generator.hard_case import HardCaseType
from rxlab.generator.note_generator import (
    GeneratorConfig,
    NoteStyle,
    generate_case,
    kub_drug_name,
    render_note,
)
from rxlab.tools.identity import IdentityResolver

SEEDS = range(300)
CONFIG = GeneratorConfig()


@pytest.fixture(scope="module")
def cases(rule_base):
    return [generate_case(s, CONFIG, rule_base) for s in SEEDS]


def _num_in_text(value: float, text: str) -> bool:
    text = text.replace(",", ".")
    return f"{value:g}" in text or f"{value / 1000:g}" in text


def test_hard_case_type_members_k104():
    assert {t.name for t in HardCaseType} == {
        "POLYPHARMACY", "EGFR_NEAR_THRESHOLD", "UNITLESS_VALUE", "MEASURE_MISMATCH",
        "MISSING_WEIGHT", "INTERACTING_PAIR", "LAB_NEAR_THRESHOLD",
        "PREGNANCY_UNSTATED", "INTERMEDIATE_SUSCEPTIBILITY",
    }  # fmt: skip


def test_generate_case_same_seed_gives_same_case(rule_base):
    assert generate_case(7, CONFIG, rule_base) == generate_case(7, CONFIG, rule_base)


def test_generate_case_different_seeds_give_different_notes(cases):
    assert len({c.note_text for c in cases}) > 0.95 * len(cases)


def test_generate_case_standard_case_has_no_hard_case_type(cases):
    assert all(c.hard_case_type is None for c in cases)


def test_gold_reading_passes_model_and_json_schema(cases):
    for c in cases:
        dumped = c.gold_reading.model_dump(mode="json")
        assert Reading.model_validate(dumped) == c.gold_reading
        assert errors("reading", dumped) == []


def test_gold_numbers_and_drug_names_appear_in_note(cases):
    for c in cases:
        g, t = c.gold_reading, c.note_text
        scalars = [g.age, g.weight_kg, g.creatinine, g.egfr_stated, g.pregnancy_weeks]
        for v in scalars:
            assert v is None or _num_in_text(v, t), (v, t)
        for lab in g.lab:
            assert lab.test in t and _num_in_text(lab.value, t), (lab, t)
        for d in g.drugs:
            assert d.name in t, (d, t)
            assert d.dose_mg is None or _num_in_text(d.dose_mg, t), (d, t)
            assert d.times_per_day is None or str(d.times_per_day) in t, (d, t)
        for k in g.culture or []:
            assert k.organism in t
            for a in k.antibiogram:
                assert a.antibiotic in t
                assert a.mic is None or _num_in_text(a.mic, t), (a, t)
        for a in g.allergies:
            assert a in t
        if g.physician_specialty:
            assert g.physician_specialty in t
        if g.prescription_date:
            assert any(
                s in t
                for s in (
                    g.prescription_date.strftime("%d.%m.%Y"),
                    g.prescription_date.isoformat(),
                )
            )


def test_gold_none_fields_are_absent_from_note(cases):
    for c in cases:
        g, t = c.gold_reading, c.note_text.lower()
        if g.age is None:
            assert not re.search(r"yaş|\d\s?y\b", t), t
        if g.weight_kg is None:
            assert not re.search(r"kg|kilo", t), t
        if g.creatinine is None:
            assert not re.search(r"kreatin|\bkre\b", t), t
        if g.pregnancy is None:
            assert not re.search(r"gebe", t), t
        if g.egfr_stated is None:
            assert "gfr" not in t, t
        if g.sex is None:
            assert not re.search(r"(kadın|erkek) hasta\b|cinsiyet", t), t
    for key in ("age", "weight_kg", "creatinine", "pregnancy"):
        assert any(getattr(c.gold_reading, key) is None for c in cases), key


def test_pregnancy_only_in_women_and_weeks_only_when_pregnant(cases):
    stated = [c.gold_reading for c in cases if c.gold_reading.pregnancy is not None]
    assert stated and all(g.sex == "K" for g in stated)
    assert all(
        g.pregnancy_weeks is None or g.pregnancy is True
        for g in (c.gold_reading for c in cases)
    )
    assert any(c.gold_reading.pregnancy_weeks for c in cases)


def test_unit_variants_creatinine_formats_are_thirds(cases):
    units = [c.gold_reading.creatinine_unit for c in cases if c.gold_reading.creatinine]
    for kind in ("mg/dL", "µmol/L", None):
        assert 0.22 < units.count(kind) / len(units) < 0.45, kind


def test_unitless_creatinine_is_mg_dl_scale_and_lab_units_none(cases):
    for c in cases:
        g = c.gold_reading
        if g.creatinine_unit is None and g.creatinine is not None:
            assert 0.2 <= g.creatinine <= 20
            assert all(lab.unit is None for lab in g.lab)


def test_umol_creatinine_value_matches_mg_scale(cases):
    values = [
        c.gold_reading.creatinine
        for c in cases
        if c.gold_reading.creatinine_unit == "µmol/L"
    ]
    assert values and all(40 <= v <= 360 for v in values)


def test_diagnosis_texts_pair_with_ek4d_icd_codes(cases, rule_base):
    rows = {r.icd: r.name for r in rule_base.ek4d.rows}
    for c in cases:
        g = c.gold_reading
        assert len(g.diagnosis) == len(g.diagnosis_icd10)
        assert all(code in rows and "*" not in rows[code] for code in g.diagnosis_icd10)
    assert any(d == "Tip 2 DM" for c in cases for d in c.gold_reading.diagnosis)


def test_specialty_and_date_come_from_rule_tables(cases, rule_base):
    specialties = {s for r in rule_base.ek4e.rows for s in r.specialties}
    metas = rule_base.table_metas()
    start = max(m.rule_version_date for m in metas)
    for c in cases:
        g = c.gold_reading
        assert g.physician_specialty is None or g.physician_specialty in specialties
        if g.prescription_date:
            assert g.prescription_date >= start
            assert all(m.is_valid_on(g.prescription_date) for m in metas)


def test_lab_values_come_from_ozarda_tests(cases, rule_base):
    codes = {t.code for t in rule_base.ozarda.tests}
    aliases = {"Potasyum", "Sodyum", "SGPT", "SGOT"}
    seen = [lab for c in cases for lab in c.gold_reading.lab]
    assert seen and all(lab.test in codes | aliases for lab in seen)
    assert all(lab.value > 0 for lab in seen)


def test_culture_uses_k58_organisms_and_eucast_mapping_names(cases, rule_base):
    organisms = {
        "Escherichia coli", "E. coli", "Klebsiella pneumoniae", "K. pneumoniae",
        "Proteus mirabilis", "P. mirabilis", "Enterococcus faecalis", "E. faecalis",
        "Pseudomonas aeruginosa", "P. aeruginosa", "Staphylococcus aureus",
        "S. aureus", "Streptococcus pyogenes", "S. pyogenes", "Streptococcus pneumoniae",
        "S. pneumoniae", "Haemophilus influenzae", "H. influenzae",
        "Moraxella catarrhalis", "M. catarrhalis",
    }  # fmt: skip
    names = {m.eucast_name for m in rule_base.eucast_name_mapping.mapping} | {
        i
        for m in rule_base.eucast_name_mapping.mapping
        for i in m.ilaclardb_ingredients
    }
    found = [k for c in cases for k in c.gold_reading.culture or []]
    assert found
    for k in found:
        assert k.organism in organisms
        assert k.antibiogram
        for a in k.antibiogram:
            assert a.antibiotic in names
            assert (a.result is None) != (a.mic is None)
    assert any(c.gold_reading.culture is None for c in cases)


def test_kub_drug_name_resolves_to_requested_ingredient(rule_base):
    resolver = IdentityResolver(rule_base)
    rng = random.Random(1)
    resolved_any = 0
    for ingredient in sorted(rule_base.kub_ingredients()):
        for _ in range(6):
            drawn = kub_drug_name(ingredient, rule_base, rng)
            if drawn is None:
                continue
            name, _strength = drawn
            resolved_any += 1
            got = resolver.resolve(
                DrugReading(name=name, dose_mg=None, times_per_day=None)
            )
            assert got.ingredients == (ingredient,), (name, ingredient)
    assert resolved_any >= 6 * 10


def test_drugs_include_kub_and_non_kub_names(cases, rule_base):
    resolver = IdentityResolver(rule_base)
    kub = rule_base.kub_ingredients()
    flags = [
        bool(set(resolver.resolve(d).ingredients) & kub)
        for c in cases[:80]
        for d in c.gold_reading.drugs
    ]
    assert any(flags) and not all(flags)
    assert all(1 <= len(c.gold_reading.drugs) <= CONFIG.max_drugs for c in cases)


def test_note_noise_patterns_from_dergipark_appear(cases):
    texts = "\n".join(c.note_text for c in cases)
    assert re.search(r"kreatin(?!in)", texts, re.IGNORECASE)
    assert "ml/sn" in texts
    assert re.search(r"\dX\d+(,\d+)? gr", texts)
    assert re.search(r"\d\*\d+(,\d+)? gr/gün", texts)
    assert re.search(r"Rp/ \w+ \d+ \dx1", texts)
    assert re.search(r"\d+ mg \dx1", texts)


def _reading(**field) -> Reading:
    base = {
        "age": None, "sex": None, "weight_kg": None, "pregnancy": None, "allergies": [], "creatinine": None,
        "creatinine_unit": None, "egfr_stated": None, "lab": [], "culture": None, "diagnosis": [],
        "diagnosis_icd10": [], "drugs": [], "physician_specialty": None, "prescription_date": None,
    }  # fmt: skip
    return Reading(**{**base, **field})


@pytest.mark.parametrize("style", list(NoteStyle))
def test_render_note_hand_built_reading_shows_every_value(style):
    reading = _reading(
        age=68, sex="K", weight_kg=72.0, pregnancy=True, pregnancy_weeks=12,
        allergies=["penisilin"], creatinine=1.75, creatinine_unit="mg/dL", egfr_stated=31.0,
        lab=[LabResult(test="ALT", value=45.0, unit="U/L")],
        culture=[CultureResult(organism="E. coli", specimen="idrar", antibiogram=[
            AntibiogramResult(antibiotic="Amikacin", result="S", mic=None),
            AntibiogramResult(antibiotic="Ciprofloxacin", result=None, mic=0.5)])],
        diagnosis=["Tip 2 DM"], diagnosis_icd10=["E11"],
        drugs=[DrugReading(name="Glifor", dose_mg=1000.0, times_per_day=2)],
        physician_specialty="iç hastalıkları", prescription_date=date(2026, 10, 12),
    )  # fmt: skip
    text = render_note(reading, style, random.Random(3))
    for part in ("68", "72", "12", "penisilin", "1,75", "ALT", "45", "E. coli", "idrar",
                 "Amikacin", "Ciprofloxacin", "0,5", "Tip 2 DM", "Glifor", "iç hastalıkları"):  # fmt: skip
        assert part in text.replace(".", ",") or part in text, (part, text)
    assert _num_in_text(1000, text), text


def test_render_note_is_deterministic_for_same_rng_seed():
    reading = _reading(age=50, creatinine=1.2, creatinine_unit="mg/dL")
    a = render_note(reading, NoteStyle.PLAIN, random.Random(5))
    assert a == render_note(reading, NoteStyle.PLAIN, random.Random(5))


def test_render_note_empty_reading_writes_no_values():
    text = render_note(_reading(), NoteStyle.UNITLESS, random.Random(1))
    assert not re.search(r"\d", text)
