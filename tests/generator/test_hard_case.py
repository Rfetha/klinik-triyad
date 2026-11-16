from bisect import bisect_right
from functools import partial
from itertools import combinations

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction, RenalMeasure
from rxlab.contracts.reading import Reading
from rxlab.contracts.validate import errors
from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.note_generator import GeneratorConfig, ek4d_atc_icd_specs
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.invariance import renal_ranges
from rxlab.tools.lab_engine import ckd_epi_2021, creatinine_mg_dl
from rxlab.tools.sweep import PREGNANCY_AGE_RANGE
from rxlab.tools.tool_output import run_checks
from rxlab.verifier.verifier import decide

SEEDS = range(40)
CONFIG = GeneratorConfig()


@pytest.fixture(scope="module")
def cases(rule_base):
    return {
        k: [generate_hard_case(s, k, CONFIG, rule_base) for s in SEEDS]
        for k in HardCaseType
    }


def _ingredients(case, rule_base) -> list[str]:
    resolver = IdentityResolver(rule_base)
    return [i for d in case.gold_reading.drugs for i in resolver.resolve(d).ingredients]


def _findings(case, rule_base, check: CheckType):
    return [
        f for f in run_checks(case.gold_reading, rule_base).findings if f.check is check
    ]


def _bands(rule_base, ingredient):
    return rule_base.kub_rule(ingredient).bands


@pytest.mark.parametrize("kind", list(HardCaseType))
def test_generate_hard_case_every_kind_sets_type_and_valid_reading(
    kind, cases, rule_base
):
    for case in cases[kind]:
        assert case.hard_case_type is kind
        assert case.note_text
        dumped = case.gold_reading.model_dump(mode="json")
        assert Reading.model_validate(dumped) == case.gold_reading
        assert errors("reading", dumped) == []


@pytest.mark.parametrize("kind", list(HardCaseType))
def test_generate_hard_case_same_seed_and_kind_gives_same_case(kind, cases, rule_base):
    for seed in (0, 7, 23):
        assert generate_hard_case(seed, kind, CONFIG, rule_base) == cases[kind][seed]


def test_generate_hard_case_different_seeds_give_different_cases(cases):
    for kind in HardCaseType:
        assert len({c.note_text for c in cases[kind]}) > len(SEEDS) // 2


def test_polypharmacy_has_more_drugs_than_max_drugs_without_duplicates(
    cases, rule_base
):
    for case in cases[HardCaseType.POLYPHARMACY]:
        ingredients = _ingredients(case, rule_base)
        assert len(case.gold_reading.drugs) > CONFIG.max_drugs
        assert len(ingredients) == len(set(ingredients))
    wide = GeneratorConfig(max_drugs=6)
    case = generate_hard_case(1, HardCaseType.POLYPHARMACY, wide, rule_base)
    assert len(case.gold_reading.drugs) > 6


def test_egfr_near_threshold_computed_egfr_within_3_of_band_threshold(cases, rule_base):
    for case in cases[HardCaseType.EGFR_NEAR_THRESHOLD]:
        r = case.gold_reading
        egfr = ckd_epi_2021(
            creatinine_mg_dl(r.creatinine, r.creatinine_unit), r.age, r.sex
        )
        thresholds = [
            s
            for i in _ingredients(case, rule_base)
            if rule_base.kub_rule(i).measure is RenalMeasure.GFR
            for b in _bands(rule_base, i)
            for s in (b.lower, b.upper)
            if s is not None
        ]
        assert thresholds
        assert min(abs(egfr - t) for t in thresholds) <= 3, (egfr, thresholds)
        assert r.egfr_stated is None


def test_unitless_value_has_renal_drug_and_unitless_creatinine(cases, rule_base):
    for case in cases[HardCaseType.UNITLESS_VALUE]:
        r = case.gold_reading
        assert r.creatinine is not None and r.creatinine_unit is None
        assert creatinine_mg_dl(r.creatinine, None) is not None  # K68 aralığında
        assert any(_bands(rule_base, i) for i in _ingredients(case, rule_base))
        assert "mg/dL" not in case.note_text and "µmol" not in case.note_text
        assert run_checks(r, rule_base).renal.creatinine_mg_dl is not None


def test_measure_mismatch_covers_both_variants(cases, rule_base):
    only_egfr = written_differs = 0
    for case in cases[HardCaseType.MEASURE_MISMATCH]:
        r = case.gold_reading
        measures = {
            rule_base.kub_rule(i).measure
            for i in _ingredients(case, rule_base)
            if _bands(rule_base, i)
        }
        assert r.egfr_stated is not None
        if r.creatinine is None:
            only_egfr += 1
            assert RenalMeasure.CRCL in measures
            assert (
                run_checks(r, rule_base).renal.crcl.lower
                < run_checks(r, rule_base).renal.crcl.upper
            )
        else:
            written_differs += 1
            computed = ckd_epi_2021(
                creatinine_mg_dl(r.creatinine, r.creatinine_unit), r.age, r.sex
            )
            thresholds = sorted(
                s
                for i in _ingredients(case, rule_base)
                for b in _bands(rule_base, i)
                for s in (b.lower, b.upper)
                if s is not None
            )
            region = partial(bisect_right, thresholds)
            assert region(computed) != region(r.egfr_stated)
            assert renal_ranges(r).egfr == (
                (computed, computed),
            )  # K9: hesaplanan esas
    assert only_egfr and written_differs


def test_missing_weight_has_crcl_drug_creatinine_and_no_weight(cases, rule_base):
    for case in cases[HardCaseType.MISSING_WEIGHT]:
        r = case.gold_reading
        assert r.weight_kg is None and r.creatinine is not None
        assert any(
            rule_base.kub_rule(i).measure is RenalMeasure.CRCL
            for i in _ingredients(case, rule_base)
        )
        assert any(
            "weight_kg" in f.missing_fields
            for f in _findings(case, rule_base, CheckType.RENAL)
        )
        decision = decide(run_checks(r, rule_base).findings)
        assert decision.label is DecisionLabel.ASK and "weight_kg" in decision.missing


def test_interacting_pair_has_two_ingredients_with_a_kub_interaction(cases, rule_base):
    for case in cases[HardCaseType.INTERACTING_PAIR]:
        pairs = {
            frozenset((a, i.partner))
            for a in rule_base.kub_ingredients()
            for i in rule_base.kub_rule(a).interactions
        }
        ingredients = _ingredients(case, rule_base)
        assert any(frozenset(p) in pairs for p in combinations(ingredients, 2))
        assert _findings(case, rule_base, CheckType.INTERACTION)
        assert decide(run_checks(case.gold_reading, rule_base).findings).label in (
            DecisionLabel.ADJUST_DOSE,
            DecisionLabel.CONTRAINDICATED,
        )


def test_lab_near_threshold_value_is_adjacent_to_threshold_and_tool_agrees(
    cases, rule_base
):
    seen: set[FindingAction] = set()
    for case in cases[HardCaseType.LAB_NEAR_THRESHOLD]:
        r = case.gold_reading
        (lab,) = r.lab
        (ingredient,) = [
            i for i in _ingredients(case, rule_base) if rule_base.kub_rule(i).lab
        ]
        rule = next(
            k for k in rule_base.kub_rule(ingredient).lab if k.measure == lab.test
        )
        test = next(t for t in rule_base.ozarda.tests if t.code == lab.test)
        ageless = [a for a in test.ranges if a.age is None]
        own = [a for a in ageless if a.sex == r.sex]
        uln = (own or [a for a in ageless if a.sex == "E+K"])[0].upper
        threshold = rule.lower * uln
        step = 1 if uln >= 30 else 0.1 if uln >= 3 else 0.01  # yazım çözünürlüğü
        assert abs(lab.value - threshold) <= step * (1 + 1e-6), (lab.value, threshold)
        (finding,) = [
            f
            for f in _findings(case, rule_base, CheckType.LAB)
            if f.drugs == [ingredient]
        ]
        assert len(finding.action_set) == 1
        action = finding.action_set[0]
        assert action is (
            FindingAction.CONTRAINDICATED
            if lab.value >= threshold - 1e-9
            else FindingAction.NO_ISSUE
        )
        seen.add(action)
    assert seen == {FindingAction.CONTRAINDICATED, FindingAction.NO_ISSUE}


def test_pregnancy_unstated_woman_in_tool_age_range_with_pregnancy_rule(
    cases, rule_base
):
    for case in cases[HardCaseType.PREGNANCY_UNSTATED]:
        r = case.gold_reading
        assert r.sex == "K" and r.pregnancy is None and r.pregnancy_weeks is None
        assert PREGNANCY_AGE_RANGE[0] <= r.age <= PREGNANCY_AGE_RANGE[1]
        assert any(
            rule_base.kub_rule(i).pregnancy for i in _ingredients(case, rule_base)
        )
        (finding,) = _findings(case, rule_base, CheckType.PREGNANCY)
        assert FindingAction.NO_ISSUE in finding.action_set
        assert finding.missing_fields == ["pregnancy"]
        assert decide(run_checks(r, rule_base).findings).label is DecisionLabel.ASK


def test_intermediate_susceptibility_antibiogram_gives_dose_limit_and_adjust_dose(
    cases, rule_base
):
    for case in cases[HardCaseType.INTERMEDIATE_SUSCEPTIBILITY]:
        r = case.gold_reading
        assert any(a.result == "I" for k in r.culture for a in k.antibiogram)
        findings = _findings(case, rule_base, CheckType.ANTIBIOGRAM)
        assert [f.action_set for f in findings] == [[FindingAction.DOSE_LIMIT]]
        assert (
            decide(run_checks(r, rule_base).findings).label is DecisionLabel.ADJUST_DOSE
        )


@pytest.mark.parametrize("kind", list(HardCaseType))
def test_hard_case_full_diagnosis_match_share_gives_no_t1_mismatch_for_linked_drugs(
    kind, rule_base
):
    config = GeneratorConfig(diagnosis_match_share=1.0)
    for seed in range(15):
        case = generate_hard_case(seed, kind, config, rule_base)
        resolver = IdentityResolver(rule_base)
        linked_drugs = sum(
            bool(a and ek4d_atc_icd_specs(a, rule_base))
            for a in (resolver.resolve(d).atc for d in case.gold_reading.drugs)
        )
        if not linked_drugs:
            continue
        mismatches = [
            f
            for f in _findings(case, rule_base, CheckType.EK4D)
            if FindingAction.REGULATORY_MISMATCH in f.action_set
        ]
        # K105 bir ilaca tanı uydurur (taban üretici gibi): en az bir bağlı ilaç uyumsuz değildir
        assert len(mismatches) < linked_drugs, (seed, mismatches)
        if len(case.gold_reading.drugs) == 1:
            assert not mismatches, (seed, mismatches)
