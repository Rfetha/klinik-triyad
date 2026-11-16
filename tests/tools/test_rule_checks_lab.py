from dataclasses import replace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.ozarda import OzardaRange, OzardaTest
from rxlab.contracts.reading import LabResult
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_checks import lab_findings, lab_flags


def _lab(rule_base, reading):
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.drugs]
    return lab_flags(rule_base, reading), lab_findings(rule_base, reading, resolutions)


def test_lab_t2_row_6_potassium_5_9_aldactone_flag_and_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", value=5.9, unit="mmol/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert [(i.test, i.status, i.upper_limit) for i in flags] == [("K", "YUKSEK", 4.9)]
    assert [(b.check, b.action_set) for b in findings] == [
        (CheckType.LAB, [FindingAction.KONTRENDIKASYON])
    ]


def test_lab_t2_row_7_alt_3_uln_above_diclofenac_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Voltaren", 75, 2)],
        sex="E",
        lab=[LabResult(test="ALT", value=200, unit="U/L")],
    )
    assert _lab(rule_base, o)[1][0].action_set == [
        FindingAction.KONTRENDIKASYON
    ]  # ÜSN(E) 57, 3×57=171


def test_lab_t2_row_7_alt_below_threshold_compliant(rule_base, make_reading):
    o = make_reading(
        [("Voltaren", 75, 2)],
        sex="E",
        lab=[LabResult(test="ALT", value=100, unit="U/L")],
    )
    assert _lab(rule_base, o)[1][0].action_set == [FindingAction.UYGUN]


def test_lab_alt_uln_boundary_inclusive_exactly_3x_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Voltaren", 75, 2)],
        sex="E",
        lab=[LabResult(test="ALT", value=171, unit="U/L")],
    )
    assert _lab(rule_base, o)[1][0].action_set == [FindingAction.KONTRENDIKASYON]


def test_lab_alt_no_sex_uncertain_set_sex_missing(rule_base, make_reading):
    o = make_reading(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", value=100, unit="U/L")]
    )
    b = _lab(rule_base, o)[1][0]  # K ÜSN 28 → 3,57; E ÜSN 57 → 1,75
    assert set(b.action_set) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.missing_fields == ["sex"]


def test_lab_t2_row_8_na_low_kub_has_no_na_threshold_flag_only_k39(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="Na", value=128, unit="mmol/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert [(i.test, i.status) for i in flags] == [("Na", "DUSUK")] and findings == []


def test_lab_flags_unitless_and_meq_values_accepted(rule_base, make_reading):
    o = make_reading(
        lab=[
            LabResult(test="POTASYUM", value=5.4, unit="mEq/L"),
            LabResult(test="K", value=3.0, unit=None),
        ]
    )
    assert [i.status for i in lab_flags(rule_base, o)] == ["YUKSEK", "DUSUK"]


def test_lab_flags_test_absent_from_ozarda_produces_no_flag(rule_base, make_reading):
    assert (
        lab_flags(
            rule_base, make_reading(lab=[LabResult(test="CRP", value=50, unit="mg/L")])
        )
        == []
    )


def test_lab_flags_micro_sign_two_spellings_same_unit_r3(rule_base, make_reading):
    # Özarda CRE birimi μ (U+03BC); Reading µ (U+00B5)
    assert "μ" in next(t.unit for t in rule_base.ozarda.tests if t.code == "CRE")
    o = make_reading(sex="K", lab=[LabResult(test="Kre", value=120, unit="µmol/L")])
    (i,) = lab_flags(rule_base, o)
    assert (i.test, i.status, i.value, i.unit) == ("CRE", "YUKSEK", 120, "µmol/L")


def test_lab_flags_mg_dl_creatinine_converted_to_umol(rule_base, make_reading):
    o = make_reading(
        sex="K", lab=[LabResult(test="Kreatinin", value=2.0, unit="mg/dL")]
    )
    (i,) = lab_flags(rule_base, o)
    assert i.value == 2.0 * 88.4 and i.status == "YUKSEK"


def test_lab_flags_no_sex_two_rows_flag_outside_union(rule_base, make_reading):
    # ALT: E 9-57, K 7-28; 40 K için yüksek, E için normal → birleşimde normal
    o = make_reading(lab=[LabResult(test="ALT", value=40, unit="U/L")])
    assert lab_flags(rule_base, o) == []


# K69: IU/L artık çevrilebilir (≡ U/L); çevrilemeyen birim örneği nkat/L
def test_lab_findings_unconvertible_unit_drug_without_rule_no_finding(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="ALT", value=40, unit="nkat/L")]
    )
    assert _lab(rule_base, o)[1] == []


def test_lab_findings_unconvertible_unit_reading_without_drug_no_finding(
    rule_base, make_reading
):
    assert (
        _lab(
            rule_base,
            make_reading(lab=[LabResult(test="ALT", value=40, unit="nkat/L")]),
        )[1]
        == []
    )


def test_lab_findings_unconvertible_unit_drug_with_rule_lab_missing_rule(
    rule_base, make_reading
):
    o = make_reading(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", value=40, unit="nkat/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert flags == []
    assert [(b.check, b.drugs, b.action_set) for b in findings] == [
        (CheckType.LAB, ["diklofenak"], [FindingAction.KURAL_EKSIK])
    ]


def _disjoint_sex_table(rule_base):
    disjoint = OzardaTest(
        code="ALT", unit="U/L", manufacturer_recommendation_raw=[],
        ranges=[
            OzardaRange(sex="E", age=None, lower=10, upper=20, table="Table 6", page=1),
            OzardaRange(sex="K", age=None, lower=30, upper=40, table="Table 6", page=1),
        ],
    )  # fmt: skip
    return replace(
        rule_base, ozarda=rule_base.ozarda.model_copy(update={"tests": [disjoint]})
    )


def test_lab_flags_no_sex_gap_between_disjoint_ranges_flagged(rule_base, make_reading):
    t = _disjoint_sex_table(rule_base)
    (i,) = lab_flags(t, make_reading(lab=[LabResult(test="ALT", value=25, unit="U/L")]))
    assert (i.test, i.value) == ("ALT", 25)


def test_lab_flags_no_sex_inside_one_of_two_ranges_no_flag(rule_base, make_reading):
    t = _disjoint_sex_table(rule_base)
    assert (
        lab_flags(t, make_reading(lab=[LabResult(test="ALT", value=35, unit="U/L")]))
        == []
    )


def test_lab_findings_no_sex_disjoint_ranges_tried_separately(rule_base, make_reading):
    t = _disjoint_sex_table(rule_base)
    o = make_reading(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", value=90, unit="U/L")]
    )
    b = _lab(t, o)[1][0]  # E ÜSN 20 → 4,5 ≥ 3; K ÜSN 40 → 2,25
    assert set(b.action_set) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.missing_fields == ["sex"]


def test_lab_findings_potassium_equal_to_uln_contraindication_o7(
    rule_base, make_reading
):
    o = make_reading(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", value=4.9, unit="mmol/L")]
    )
    assert _lab(rule_base, o)[1][0].action_set == [FindingAction.KONTRENDIKASYON]


def test_lab_k69_iu_l_and_u_l_same_unit_alt_compared(rule_base, make_reading):
    # K69: enzim aktivitesinde IU/L ≡ U/L; birim farkı yüzünden KURAL_EKSIK çıkmaz
    o = make_reading(
        [("Voltaren", 75, 2)],
        sex="E",
        lab=[LabResult(test="ALT", value=85, unit="IU/L")],
    )
    flags, findings = _lab(rule_base, o)
    assert [i.status for i in flags] == ["YUKSEK"]  # ÜSN(E) 57
    assert findings[0].action_set == [FindingAction.UYGUN]  # 85 < 3×57


@pytest.mark.parametrize(
    ("value", "status"), [(1.9, "YUKSEK"), (0.19, None), (110, None)]
)
def test_lab_k68_unitless_cre_counted_mg_dl_out_of_range_not_converted(
    rule_base, make_reading, value, status
):
    o = make_reading(sex="K", lab=[LabResult(test="kre", value=value, unit=None)])
    assert [i.status for i in lab_flags(rule_base, o)] == ([status] if status else [])
