import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.invariance import RenalRanges, renal_ranges
from rxlab.tools.rule_checks import renal_findings


def _renal(rule_base, reading, renal=None):
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.ilaclar]
    return renal_findings(rule_base, resolutions, renal or renal_ranges(reading))


def test_renal_findings_t2_row_1_egfr_25_metformin_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 2)],
        yas=68,
        cinsiyet="K",
        kreatinin=2.1,
        kreatinin_birim="mg/dL",
    )
    (b,) = _renal(rule_base, o)
    assert (b.kontrol, b.eylem_kumesi, b.eksik_alanlar) == (
        CheckType.BOBREK,
        [FindingAction.KONTRENDIKASYON],
        [],
    )
    assert "KÜB" in b.kaynak or "altin.json" in b.kaynak


def test_renal_findings_t2_row_2_egfr_40_dose_2000_dose_limit(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)],
        yas=72,
        cinsiyet="E",
        kreatinin=1.8,
        kreatinin_birim="mg/dL",
    )
    assert _renal(rule_base, o)[0].eylem_kumesi == [FindingAction.DOZ_SINIRI]


def test_renal_findings_t2_row_2_same_case_dose_1000_compliant(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 1)],
        yas=72,
        cinsiyet="E",
        kreatinin=1.8,
        kreatinin_birim="mg/dL",
    )
    assert _renal(rule_base, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_renal_findings_t2_row_3_renal_normal_not_in_band_compliant_k21(
    rule_base, make_reading
):
    o = make_reading([("Glifor", 1000, 2)], bobrek_normal_yazili=True)
    assert _renal(rule_base, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_renal_findings_t2_row_4_neurontin_no_age_and_strength_always_same_decision(
    rule_base, make_reading
):
    o = make_reading(
        [("Neurontin", None, 1)], cinsiyet="E", kreatinin=0.7, kreatinin_birim="mg/dL"
    )
    (b,) = _renal(rule_base, o)
    assert b.eylem_kumesi == [FindingAction.UYGUN] and b.eksik_alanlar == []


def test_renal_findings_t2_row_5_no_weight_uncertain_set_weight_missing(
    rule_base, make_reading
):
    o = make_reading(
        [("Neurontin", 300, 3)],
        yas=76,
        cinsiyet="E",
        kreatinin=1.5,
        kreatinin_birim="mg/dL",
    )
    (b,) = _renal(
        rule_base, o
    )  # CrCl 23,7-71,1; 900 mg/gün: [15,30) 600 aşılır, [30,50) 900 aşılmaz
    assert set(b.eylem_kumesi) == {
        FindingAction.DOZ_SINIRI,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["kilo_kg"]


def test_renal_findings_t2_row_5_band_not_exceeded_that_bands_decision_k9(
    rule_base, make_reading
):
    o = make_reading(
        [("Neurontin", 300, 1)],
        yas=76,
        cinsiyet="E",
        kreatinin=1.5,
        kreatinin_birim="mg/dL",
    )
    assert _renal(rule_base, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_renal_findings_egfr_rule_no_weight_weight_not_counted_missing(
    rule_base, make_reading
):
    # metformin GFR kuralı: yaş 18-90 → eGFR hem <30 hem ≥60 olabilir; kilo eGFR'yi etkilemez
    o = make_reading(
        [("Glifor", 1000, 2)], cinsiyet="K", kreatinin=2.1, kreatinin_birim="mg/dL"
    )
    (b,) = _renal(rule_base, o)
    assert len(b.eylem_kumesi) > 1 and b.eksik_alanlar == ["yas"]


def test_renal_findings_no_sex_two_candidates_evaluated_separately(
    rule_base, make_reading
):
    # kre 1,0, yaş 50: K eGFR ~ 68 (banda girmez), E eGFR ~ 94; elle iki aday: K 25, E 80
    o = make_reading([("Glifor", 1000, 1)], yas=50)
    a = RenalRanges(
        None, ((25.0, 25.0), (80.0, 80.0)), ((25.0, 25.0), (80.0, 80.0)), ("cinsiyet",)
    )
    (b,) = _renal(rule_base, o, a)
    assert set(b.eylem_kumesi) == {FindingAction.KONTRENDIKASYON, FindingAction.UYGUN}
    assert b.eksik_alanlar == ["cinsiyet"]


def test_renal_findings_drug_without_kub_rule_missing_rule_k7(rule_base, make_reading):
    o = make_reading(
        [("Cipro", 500, 2)],
        yas=40,
        cinsiyet="E",
        kreatinin=1.0,
        kreatinin_birim="mg/dL",
    )
    assert [b.eylem_kumesi for b in _renal(rule_base, o)] == [
        [FindingAction.KURAL_EKSIK]
    ]


def test_renal_findings_bandless_rule_normal_max_exceeded_dose_limit_d8(
    rule_base, make_reading
):
    o = make_reading(
        [("Aldactone", 200, 3)],
        yas=50,
        cinsiyet="E",
        kreatinin=1.0,
        kreatinin_birim="mg/dL",
    )
    assert _renal(rule_base, o)[0].eylem_kumesi == [
        FindingAction.DOZ_SINIRI
    ]  # 600 > 400


def test_renal_findings_region_not_covered_by_band_normal_max_exceeded_dose_limit_d8(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 4)],
        yas=40,
        cinsiyet="E",
        kreatinin=0.7,
        kreatinin_birim="mg/dL",
    )
    assert _renal(rule_base, o)[0].eylem_kumesi == [
        FindingAction.DOZ_SINIRI
    ]  # eGFR >60 boşluk; 4000 > 3000


def test_renal_findings_upper_bound_exclusive_exactly_30_enters_second_band(
    rule_base, make_reading
):
    a = RenalRanges(None, ((30.0, 30.0),), ((30.0, 30.0),), ())
    assert _renal(rule_base, make_reading([("Glifor", 1000, 1)]), a)[
        0
    ].eylem_kumesi == [FindingAction.UYGUN]


@pytest.mark.parametrize("egfr", [29.9, 30.0])
def test_renal_findings_metformin_boundary_value_half_open(
    rule_base, make_reading, egfr
):
    a = RenalRanges(None, ((egfr, egfr),), ((egfr, egfr),), ())
    (b,) = _renal(rule_base, make_reading([("Glifor", 1000, 2)]), a)
    assert b.eylem_kumesi == (
        [FindingAction.KONTRENDIKASYON] if egfr < 30 else [FindingAction.DOZ_SINIRI]
    )


def test_renal_findings_normal_written_no_creatinine_crcl_rule_not_definitely_compliant_k63(
    rule_base, make_reading
):
    o = make_reading([("Neurontin", 600, 3)], bobrek_normal_yazili=True)  # 1800 mg/gün
    (b,) = _renal(rule_base, o)
    assert len(b.eylem_kumesi) > 1 and "kreatinin" in b.eksik_alanlar
