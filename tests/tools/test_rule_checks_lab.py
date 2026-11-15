from dataclasses import replace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.ozarda import OzardaRange, OzardaTest
from rxlab.contracts.reading import LabResult
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_checks import lab_findings, lab_flags


def _lab(rule_base, reading):
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.ilaclar]
    return lab_flags(rule_base, reading), lab_findings(rule_base, reading, resolutions)


def test_lab_t2_row_6_potassium_5_9_aldactone_flag_and_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=5.9, birim="mmol/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert [(i.test, i.durum, i.ust_sinir) for i in flags] == [("K", "YUKSEK", 4.9)]
    assert [(b.kontrol, b.eylem_kumesi) for b in findings] == [
        (CheckType.LAB, [FindingAction.KONTRENDIKASYON])
    ]


def test_lab_t2_row_7_alt_3_uln_above_diclofenac_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=200, birim="U/L")],
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [
        FindingAction.KONTRENDIKASYON
    ]  # ÜSN(E) 57, 3×57=171


def test_lab_t2_row_7_alt_below_threshold_compliant(rule_base, make_reading):
    o = make_reading(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=100, birim="U/L")],
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [FindingAction.UYGUN]


def test_lab_alt_uln_boundary_inclusive_exactly_3x_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=171, birim="U/L")],
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_lab_alt_no_sex_uncertain_set_sex_missing(rule_base, make_reading):
    o = make_reading(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=100, birim="U/L")]
    )
    b = _lab(rule_base, o)[1][0]  # K ÜSN 28 → 3,57; E ÜSN 57 → 1,75
    assert set(b.eylem_kumesi) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_t2_row_8_na_low_kub_has_no_na_threshold_flag_only_k39(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="Na", deger=128, birim="mmol/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert [(i.test, i.durum) for i in flags] == [("Na", "DUSUK")] and findings == []


def test_lab_flags_unitless_and_meq_values_accepted(rule_base, make_reading):
    o = make_reading(
        lab=[
            LabResult(test="POTASYUM", deger=5.4, birim="mEq/L"),
            LabResult(test="K", deger=3.0, birim=None),
        ]
    )
    assert [i.durum for i in lab_flags(rule_base, o)] == ["YUKSEK", "DUSUK"]


def test_lab_flags_test_absent_from_ozarda_produces_no_flag(rule_base, make_reading):
    assert (
        lab_flags(
            rule_base, make_reading(lab=[LabResult(test="CRP", deger=50, birim="mg/L")])
        )
        == []
    )


def test_lab_flags_micro_sign_two_spellings_same_unit_r3(rule_base, make_reading):
    # Özarda CRE birimi μ (U+03BC); Reading µ (U+00B5)
    assert "μ" in next(t.birim for t in rule_base.ozarda.testler if t.kod == "CRE")
    o = make_reading(
        cinsiyet="K", lab=[LabResult(test="Kre", deger=120, birim="µmol/L")]
    )
    (i,) = lab_flags(rule_base, o)
    assert (i.test, i.durum, i.deger, i.birim) == ("CRE", "YUKSEK", 120, "µmol/L")


def test_lab_flags_mg_dl_creatinine_converted_to_umol(rule_base, make_reading):
    o = make_reading(
        cinsiyet="K", lab=[LabResult(test="Kreatinin", deger=2.0, birim="mg/dL")]
    )
    (i,) = lab_flags(rule_base, o)
    assert i.deger == 2.0 * 88.4 and i.durum == "YUKSEK"


def test_lab_flags_no_sex_two_rows_flag_outside_union(rule_base, make_reading):
    # ALT: E 9-57, K 7-28; 40 K için yüksek, E için normal → birleşimde normal
    o = make_reading(lab=[LabResult(test="ALT", deger=40, birim="U/L")])
    assert lab_flags(rule_base, o) == []


# K69: IU/L artık çevrilebilir (≡ U/L); çevrilemeyen birim örneği nkat/L
def test_lab_findings_unconvertible_unit_drug_without_rule_no_finding(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 1)], lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]
    )
    assert _lab(rule_base, o)[1] == []


def test_lab_findings_unconvertible_unit_reading_without_drug_no_finding(
    rule_base, make_reading
):
    assert (
        _lab(
            rule_base,
            make_reading(lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]),
        )[1]
        == []
    )


def test_lab_findings_unconvertible_unit_drug_with_rule_lab_missing_rule(
    rule_base, make_reading
):
    o = make_reading(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert flags == []
    assert [(b.kontrol, b.ilaclar, b.eylem_kumesi) for b in findings] == [
        (CheckType.LAB, ["diklofenak"], [FindingAction.KURAL_EKSIK])
    ]


def _disjoint_sex_table(rule_base):
    disjoint = OzardaTest(
        kod="ALT", birim="U/L", uretici_onerisi_ham=[],
        araliklar=[
            OzardaRange(cinsiyet="E", yas=None, alt=10, ust=20, tablo="Table 6", sayfa=1),
            OzardaRange(cinsiyet="K", yas=None, alt=30, ust=40, tablo="Table 6", sayfa=1),
        ],
    )  # fmt: skip
    return replace(
        rule_base, ozarda=rule_base.ozarda.model_copy(update={"testler": [disjoint]})
    )


def test_lab_flags_no_sex_gap_between_disjoint_ranges_flagged(rule_base, make_reading):
    t = _disjoint_sex_table(rule_base)
    (i,) = lab_flags(
        t, make_reading(lab=[LabResult(test="ALT", deger=25, birim="U/L")])
    )
    assert (i.test, i.deger) == ("ALT", 25)


def test_lab_flags_no_sex_inside_one_of_two_ranges_no_flag(rule_base, make_reading):
    t = _disjoint_sex_table(rule_base)
    assert (
        lab_flags(t, make_reading(lab=[LabResult(test="ALT", deger=35, birim="U/L")]))
        == []
    )


def test_lab_findings_no_sex_disjoint_ranges_tried_separately(rule_base, make_reading):
    t = _disjoint_sex_table(rule_base)
    o = make_reading(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=90, birim="U/L")]
    )
    b = _lab(t, o)[1][0]  # E ÜSN 20 → 4,5 ≥ 3; K ÜSN 40 → 2,25
    assert set(b.eylem_kumesi) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_findings_potassium_equal_to_uln_contraindication_o7(
    rule_base, make_reading
):
    o = make_reading(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=4.9, birim="mmol/L")]
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_lab_k69_iu_l_and_u_l_same_unit_alt_compared(rule_base, make_reading):
    # K69: enzim aktivitesinde IU/L ≡ U/L; birim farkı yüzünden KURAL_EKSIK çıkmaz
    o = make_reading(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=85, birim="IU/L")],
    )
    flags, findings = _lab(rule_base, o)
    assert [i.durum for i in flags] == ["YUKSEK"]  # ÜSN(E) 57
    assert findings[0].eylem_kumesi == [FindingAction.UYGUN]  # 85 < 3×57


@pytest.mark.parametrize(
    ("value", "status"), [(1.9, "YUKSEK"), (0.19, None), (110, None)]
)
def test_lab_k68_unitless_cre_counted_mg_dl_out_of_range_not_converted(
    rule_base, make_reading, value, status
):
    o = make_reading(cinsiyet="K", lab=[LabResult(test="kre", deger=value, birim=None)])
    assert [i.durum for i in lab_flags(rule_base, o)] == ([status] if status else [])
