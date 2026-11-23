import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.invariance import RenalRanges, renal_ranges
from rxlab.tools.rule_checks import renal_findings


def _renal(rule_base, reading, renal=None):
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.drugs]
    return renal_findings(rule_base, resolutions, renal or renal_ranges(reading))


def test_renal_findings_t2_row_1_egfr_25_metformin_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 2)],
        age=68,
        sex="K",
        creatinine=2.1,
        creatinine_unit="mg/dL",
    )
    (b,) = _renal(rule_base, o)
    assert (b.check, b.action_set, b.missing_fields) == (
        CheckType.RENAL,
        [FindingAction.CONTRAINDICATED],
        [],
    )
    assert "KÜB" in b.source or "altin.json" in b.source


def test_renal_findings_t2_row_2_egfr_40_dose_2000_dose_limit(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)],
        age=72,
        sex="E",
        creatinine=1.8,
        creatinine_unit="mg/dL",
    )
    assert _renal(rule_base, o)[0].action_set == [FindingAction.DOSE_LIMIT]


def test_renal_findings_t2_row_2_same_case_dose_1000_compliant(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 1)],
        age=72,
        sex="E",
        creatinine=1.8,
        creatinine_unit="mg/dL",
    )
    assert _renal(rule_base, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_renal_findings_t2_row_3_renal_normal_not_in_band_compliant_k21(
    rule_base, make_reading
):
    o = make_reading([("Glifor", 1000, 2)], renal_normal_stated=True)
    assert _renal(rule_base, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_renal_findings_t2_row_4_neurontin_no_age_and_strength_always_same_decision(
    rule_base, make_reading
):
    o = make_reading(
        [("Neurontin", None, 1)], sex="E", creatinine=0.7, creatinine_unit="mg/dL"
    )
    (b,) = _renal(rule_base, o)
    assert b.action_set == [FindingAction.NO_ISSUE] and b.missing_fields == []


def test_renal_findings_t2_row_5_no_weight_uncertain_set_weight_missing(
    rule_base, make_reading
):
    o = make_reading(
        [("Neurontin", 300, 3)],
        age=76,
        sex="E",
        creatinine=1.5,
        creatinine_unit="mg/dL",
    )
    (b,) = _renal(
        rule_base, o
    )  # CrCl 23,7-71,1; 900 mg/gün: [15,30) 600 aşılır, [30,50) 900 aşılmaz
    assert set(b.action_set) == {
        FindingAction.DOSE_LIMIT,
        FindingAction.NO_ISSUE,
    } and b.missing_fields == ["weight_kg"]


def test_renal_findings_t2_row_5_band_not_exceeded_that_bands_decision_k9(
    rule_base, make_reading
):
    o = make_reading(
        [("Neurontin", 300, 1)],
        age=76,
        sex="E",
        creatinine=1.5,
        creatinine_unit="mg/dL",
    )
    assert _renal(rule_base, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_renal_findings_egfr_rule_no_weight_weight_not_counted_missing(
    rule_base, make_reading
):
    # metformin GFR kuralı: yaş 18-90 → eGFR hem <30 hem ≥60 olabilir; kilo eGFR'yi etkilemez
    o = make_reading(
        [("Glifor", 1000, 2)], sex="K", creatinine=2.1, creatinine_unit="mg/dL"
    )
    (b,) = _renal(rule_base, o)
    assert len(b.action_set) > 1 and b.missing_fields == ["age"]


def test_renal_findings_no_sex_two_candidates_evaluated_separately(
    rule_base, make_reading
):
    # kre 1,0, yaş 50: K eGFR ~ 68 (banda girmez), E eGFR ~ 94; elle iki aday: K 25, E 80
    o = make_reading([("Glifor", 1000, 1)], age=50)
    a = RenalRanges(
        None, ((25.0, 25.0), (80.0, 80.0)), ((25.0, 25.0), (80.0, 80.0)), ("sex",)
    )
    (b,) = _renal(rule_base, o, a)
    assert set(b.action_set) == {FindingAction.CONTRAINDICATED, FindingAction.NO_ISSUE}
    assert b.missing_fields == ["sex"]


def test_renal_findings_drug_without_kub_rule_missing_rule_k7(rule_base, make_reading):
    o = make_reading(
        [("Cipro", 500, 2)],
        age=40,
        sex="E",
        creatinine=1.0,
        creatinine_unit="mg/dL",
    )
    assert [b.action_set for b in _renal(rule_base, o)] == [
        [FindingAction.RULE_MISSING]
    ]


def test_renal_findings_bandless_rule_normal_max_exceeded_dose_limit_d8(
    rule_base, make_reading
):
    o = make_reading(
        [("Aldactone", 200, 3)],
        age=50,
        sex="E",
        creatinine=1.0,
        creatinine_unit="mg/dL",
    )
    assert _renal(rule_base, o)[0].action_set == [FindingAction.DOSE_LIMIT]  # 600 > 400


def test_renal_findings_region_not_covered_by_band_normal_max_exceeded_dose_limit_d8(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 4)],
        age=40,
        sex="E",
        creatinine=0.7,
        creatinine_unit="mg/dL",
    )
    assert _renal(rule_base, o)[0].action_set == [
        FindingAction.DOSE_LIMIT
    ]  # eGFR >60 boşluk; 4000 > 3000


def test_renal_findings_upper_bound_exclusive_exactly_30_enters_second_band(
    rule_base, make_reading
):
    a = RenalRanges(None, ((30.0, 30.0),), ((30.0, 30.0),), ())
    assert _renal(rule_base, make_reading([("Glifor", 1000, 1)]), a)[0].action_set == [
        FindingAction.NO_ISSUE
    ]


@pytest.mark.parametrize("egfr", [29.9, 30.0])
def test_renal_findings_metformin_boundary_value_half_open(
    rule_base, make_reading, egfr
):
    a = RenalRanges(None, ((egfr, egfr),), ((egfr, egfr),), ())
    (b,) = _renal(rule_base, make_reading([("Glifor", 1000, 2)]), a)
    assert b.action_set == (
        [FindingAction.CONTRAINDICATED] if egfr < 30 else [FindingAction.DOSE_LIMIT]
    )


def test_renal_findings_normal_written_no_creatinine_crcl_rule_not_definitely_compliant_k63(
    rule_base, make_reading
):
    o = make_reading([("Neurontin", 600, 3)], renal_normal_stated=True)  # 1800 mg/gün
    (b,) = _renal(rule_base, o)
    assert len(b.action_set) > 1 and "creatinine" in b.missing_fields


def _band(lower, upper, action, max_mg=None):
    from rxlab.contracts.kub import Band

    return Band(lower=lower, upper=upper, action=action, max_mg_per_day=max_mg)


def test_point_action_warn_band_and_dose_above_normal_max_is_dose_limit_k59_10():
    from rxlab.tools.rule_checks import _point_action

    bands = [_band(None, 26, FindingAction.WARN)]
    assert _point_action(bands, 15, 40, 30) is FindingAction.DOSE_LIMIT
    assert _point_action(bands, 15, 40, 15) is FindingAction.NO_ISSUE
    clean = [_band(26, None, FindingAction.NO_ISSUE)]
    assert _point_action(clean, 15, 40, 30) is FindingAction.DOSE_LIMIT


def test_point_action_dose_limit_band_respected_but_normal_max_still_applies():
    from rxlab.tools.rule_checks import _point_action

    bands = [_band(30, 60, FindingAction.DOSE_LIMIT, 1000)]
    assert _point_action(bands, 500, 40, 800) is FindingAction.DOSE_LIMIT
    assert _point_action(bands, 500, 40, 400) is FindingAction.NO_ISSUE
    assert _point_action(bands, 2000, 40, 900) is FindingAction.NO_ISSUE


def test_point_action_contraindicated_band_stays_heavier_than_normal_max_overshoot():
    from rxlab.tools.rule_checks import _point_action

    bands = [_band(None, 30, FindingAction.CONTRAINDICATED)]
    assert _point_action(bands, 15, 20, 30) is FindingAction.CONTRAINDICATED
