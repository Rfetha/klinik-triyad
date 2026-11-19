import itertools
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
from rxlab.generator import note_generator as ng
from rxlab.generator.hard_case import HardCaseType
from rxlab.generator.note_generator import (
    GeneratorConfig,
    NoteStyle,
    generate_case,
    kub_drug_name,
    render_note,
)
from rxlab.parsers.icd import icd_covers
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.lab_engine import ckd_epi_2021, creatinine_mg_dl

SEEDS = range(300)
CONFIG = GeneratorConfig()


@pytest.fixture(scope="module")
def cases(rule_base):
    return [generate_case(s, CONFIG, rule_base) for s in SEEDS]


def _n(value: float) -> str:
    """Sayı deseni: ondalık ayraç nokta ya da virgül; tam eşleşme (sınırlı)."""
    return (
        r"(?<![\d,.])"
        + re.escape(f"{value:g}").replace(r"\.", "[.,]")
        + r"(?![\d,.]*\d)"
    )


def _assert_note_shows(reading: Reading, text: str) -> None:
    """Okumadaki her değer metinde alan bağlamıyla ve sınırlı aranır (altdizge tesadüfü yok)."""
    g, t = reading, text
    if g.age is not None:
        assert re.search(rf"(Yaş: {g.age}\b|\b{g.age}Y\b|\b{g.age} yaşında)", t), t
    if g.weight_kg is not None:
        assert re.search(rf"\b{_n(g.weight_kg)} ?kg\b", t), t
    if g.pregnancy_weeks is not None:
        assert re.search(rf"\b{g.pregnancy_weeks}\. hafta", t), t
    if g.creatinine is not None:
        assert re.search(
            rf"(kreatin(in)?|kre)[: ]+{_n(g.creatinine)}", t, re.IGNORECASE
        ), t
    if g.egfr_stated is not None:
        assert re.search(rf"gfr[: ]+{_n(g.egfr_stated)}", t, re.IGNORECASE), t
    for lab in g.lab:
        assert re.search(rf"{re.escape(lab.test)}[ |]+{_n(lab.value)}", t), (lab, t)
    for d in g.drugs:
        m = re.search(re.escape(d.name) + r"(.*?)(?:, |\n|; |\.$|$)", t)
        assert m, (d, t)
        tail = m.group(1)
        if d.dose_mg is not None:
            assert re.search(rf"{_n(d.dose_mg)}|{_n(d.dose_mg / 1000)} gr", tail), (
                d,
                t,
            )
        if d.times_per_day is not None:
            k = d.times_per_day
            assert re.search(rf"(\b{k}x1|\b{k}X|\b{k}\*|günde {k} kez)", tail), (d, t)
    for c in g.culture or []:
        assert c.organism in t
        for a in c.antibiogram:
            if a.mic is not None:
                assert re.search(rf"{re.escape(a.antibiotic)} MIC {_n(a.mic)}", t), (
                    a,
                    t,
                )
            else:
                assert re.search(rf"{re.escape(a.antibiotic)} {a.result}\b", t), (a, t)
    for x in (*g.allergies, *g.diagnosis):
        assert x in t
    if g.physician_specialty:
        assert g.physician_specialty in t
    if g.prescription_date:
        d = g.prescription_date
        assert d.strftime("%d.%m.%Y") in t or d.isoformat() in t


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


def test_gold_values_appear_in_note_with_field_context(cases):
    for c in cases:
        _assert_note_shows(c.gold_reading, c.note_text)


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
        g = c.true_reading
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
            drawn = kub_drug_name(ingredient, rule_base, resolver, rng)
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
        age=68, sex="K", weight_kg=72.0, pregnancy=True, pregnancy_weeks=29,
        allergies=["penisilin"], creatinine=1.75, creatinine_unit="mg/dL", egfr_stated=31.0,
        lab=[LabResult(test="ALT", value=47.0, unit="U/L")],
        culture=[CultureResult(organism="E. coli", specimen="idrar", antibiogram=[
            AntibiogramResult(antibiotic="Amikacin", result="S", mic=None),
            AntibiogramResult(antibiotic="Ciprofloxacin", result=None, mic=0.25)])],
        diagnosis=["Tip 2 DM"], diagnosis_icd10=["E11"],
        drugs=[DrugReading(name="Glifor", dose_mg=850.0, times_per_day=3)],
        physician_specialty="iç hastalıkları", prescription_date=date(2026, 10, 12),
    )  # fmt: skip
    text = render_note(reading, style, random.Random(3))
    _assert_note_shows(reading, text)


def test_render_note_is_deterministic_for_same_rng_seed():
    reading = _reading(age=50, creatinine=1.2, creatinine_unit="mg/dL")
    a = render_note(reading, NoteStyle.PLAIN, random.Random(5))
    assert a == render_note(reading, NoteStyle.PLAIN, random.Random(5))


def test_render_note_empty_reading_writes_no_values():
    text = render_note(_reading(), NoteStyle.UNITLESS, random.Random(1))
    assert not re.search(r"\d", text)


def test_max_drugs_above_four_generates_without_error(rule_base):
    config = GeneratorConfig(max_drugs=6)
    counts = {
        len(generate_case(s, config, rule_base).gold_reading.drugs) for s in range(80)
    }
    assert max(counts) > 4 and max(counts) <= 6


def test_normal_case_never_repeats_an_ingredient(cases, rule_base):
    resolver = IdentityResolver(rule_base)
    for c in cases:
        seen: set[str] = set()
        for d in c.gold_reading.drugs:
            ingredients = set(resolver.resolve(d).ingredients) or {d.name.casefold()}
            assert not ingredients & seen, c.note_text
            seen |= ingredients


def test_stated_egfr_agrees_with_creatinine_and_needs_age_and_sex(cases):
    checked = 0
    for c in cases:
        g = c.gold_reading
        if g.creatinine is None:
            continue
        if g.age is None or g.sex is None:
            assert g.egfr_stated is None, c.note_text
        elif g.egfr_stated is not None:
            mg_dl = creatinine_mg_dl(g.creatinine, g.creatinine_unit)
            assert g.egfr_stated == round(ckd_epi_2021(mg_dl, g.age, g.sex)), (
                c.note_text
            )
            checked += 1
    assert checked > 20


def test_specialty_fits_patient(cases):
    child = {"çocuk cerrahisi", "çocuk hastalıkları", "çocuk sağlığı ve hastalıkları"}
    seen = set()
    for c in cases:
        g = c.gold_reading
        if g.physician_specialty in child:
            assert g.age is not None and g.age < 18
        if g.physician_specialty == "kadın hastalıkları ve doğum":
            assert g.sex == "K"
        seen.add(g.physician_specialty)
    assert "kadın hastalıkları ve doğum" in seen


def test_list_items_containing_comma_use_another_separator():
    reading = _reading(
        diagnosis=["Karaciğer bozuklukları, başka yerde sınıflanmış", "KBY"],
        diagnosis_icd10=["K77", "N18"],
        culture=[CultureResult(organism="E. coli", specimen=None, antibiogram=[
            AntibiogramResult(antibiotic="Sülfametoksazol, trimetoprim", result=None, mic=1.0),
            AntibiogramResult(antibiotic="Amikacin", result="S", mic=None)])],
    )  # fmt: skip
    for style in NoteStyle:
        text = render_note(reading, style, random.Random(2))
        assert "bozuklukları, başka yerde sınıflanmış, KBY" not in text
        assert "trimetoprim MIC 1, Amikacin" not in text
        assert "KBY" in text and "Amikacin S" in text


def test_no_generated_list_is_joined_with_separator_that_appears_in_an_item(cases):
    for c in cases:
        g = c.gold_reading
        lists = [
            g.diagnosis,
            g.allergies,
            [a.antibiotic for k in g.culture or [] for a in k.antibiogram],
        ]
        for items in lists:
            for first, second in itertools.pairwise(items):
                assert (
                    f"{first}, {second}" not in c.note_text
                    or ", " not in first + second
                )


def _covering_specs(atc: str, rule_base) -> list[str]:
    nodes = {n.no: n for n in rule_base.ek4d.nodes}
    specs: list[str] = []
    for link in rule_base.ek4d_atc.links:
        leaf = nodes.get(link.no)
        if leaf is None or leaf.star or not any(atc.startswith(o) for o in link.atc):
            continue
        disease = nodes.get(leaf.disease) if leaf.disease else None
        if disease is not None:
            specs += leaf.icd or disease.icd
    return specs


def _matched_share(config, rule_base) -> float:
    resolver = IdentityResolver(rule_base)
    eligible = matched = 0
    for seed in range(150):
        g = generate_case(seed, config, rule_base).true_reading
        specs = [
            s
            for d in g.drugs
            if (a := resolver.resolve(d).atc)
            for s in _covering_specs(a, rule_base)
        ]
        if specs:
            eligible += 1
            matched += any(
                icd_covers(s, code) for s in specs for code in g.diagnosis_icd10
            )
    assert eligible > 20
    return matched / eligible


def test_diagnosis_match_share_one_picks_diagnosis_covering_drug_atc_k105(rule_base):
    full = _matched_share(GeneratorConfig(diagnosis_match_share=1.0), rule_base)
    none = _matched_share(GeneratorConfig(diagnosis_match_share=0.0), rule_base)
    assert full > 0.9 and none < 0.5


def test_matched_diagnosis_avoids_star_nodes_k48(rule_base):
    star_icd = [i for n in rule_base.ek4d.nodes if n.star for i in n.icd]
    for seed in range(100):
        g = generate_case(
            seed, GeneratorConfig(diagnosis_match_share=1.0), rule_base
        ).gold_reading
        assert not any(icd_covers(i, c) for i in star_icd for c in g.diagnosis_icd10)


def test_kub_drug_name_covers_every_fixture_ingredient_including_accented(rule_base):
    resolver = IdentityResolver(rule_base)
    rng = random.Random(4)
    missing = []
    for ingredient in sorted(rule_base.kub_ingredients()):
        drawn = [kub_drug_name(ingredient, rule_base, resolver, rng) for _ in range(10)]
        names = [d[0] for d in drawn if d]
        if not names:
            missing.append(ingredient)
        for name in names:
            got = resolver.resolve(
                DrugReading(name=name, dose_mg=None, times_per_day=None)
            )
            assert got.ingredients == (ingredient,), (name, ingredient)
    assert (
        missing == []
    )  # 14 etkenin hepsi (kolsisin = "Kolşisin" dahil) çözülen ad verir


def test_generate_case_gold_icd10_is_only_codes_written_in_note(rule_base):
    from rxlab.contracts.reading_schema import note_icd10_codes

    written = 0
    for seed in range(1000):
        case = ng.generate_case(seed, ng.GeneratorConfig(), rule_base)
        assert case.gold_reading.diagnosis_icd10 == note_icd10_codes(case.note_text)
        written += bool(case.gold_reading.diagnosis_icd10)
    assert 0 < written < 30  # K127: 1.000 notun yalnız ~14'ünde kod yazılı


def test_generate_case_true_icd10_stays_in_true_reading(rule_base):
    case = ng.generate_case(162, ng.GeneratorConfig(), rule_base)
    assert case.gold_reading.diagnosis_icd10 == ["T86"]
    assert case.true_icd10 == ["N16.5"]
    assert case.true_reading.diagnosis_icd10 == ["N16.5"]
    assert case.true_reading.model_copy(update={"diagnosis_icd10": []}) == (
        case.gold_reading.model_copy(update={"diagnosis_icd10": []})
    )


def test_label_distribution_over_1000_seeds_k137(rule_base):
    from collections import Counter

    from rxlab.generator.labeler import label_case

    counts = Counter(
        label_case(
            ng.generate_case(s, ng.GeneratorConfig(), rule_base), rule_base
        ).decision.label.name
        for s in range(1000)
    )
    # Why: K137 etiket notta yazılandan türetilir; K127 öncesi dağılım ADJUST_DOSE 46, APPROVE 236,
    # ASK 176, CONTRAINDICATED 162, DEFER 263, REGULATORY_MISMATCH 81, WARN 36 idi (46 tohum değişti)
    # Why: K165 (f8117e5) Tarka/Verapin'i verapamil + trandolapril olarak çözer; fikstürde trandolapril
    # yok, ürünler havuzdan çıktı: 76 tohumun notu değişti, önceki 46/222/211/162/258/68/33 idi.
    assert counts == {
        "ADJUST_DOSE": 45, "APPROVE": 223, "ASK": 212, "CONTRAINDICATED": 163,
        "DEFER": 261, "REGULATORY_MISMATCH": 60, "WARN": 36,
    }  # fmt: skip
