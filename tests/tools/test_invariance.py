import pytest

from rxlab.tools.invariance import renal_measurement, renal_ranges


def test_renal_ranges_full_data_gives_exact_value(make_reading):
    a = renal_ranges(
        make_reading(
            yas=68, cinsiyet="K", kilo_kg=70, kreatinin=2.1, kreatinin_birim="mg/dL"
        )
    )
    assert a.eksik == ()
    assert a.egfr[0][0] == a.egfr[0][1] == pytest.approx(25.2, abs=0.1)


def test_renal_ranges_thesis_76_y_m_no_weight_crcl_24_71(make_reading):
    a = renal_ranges(
        make_reading(yas=76, cinsiyet="E", kreatinin=1.5, kreatinin_birim="mg/dL")
    )
    assert a.eksik == ("kilo_kg",)
    assert a.crcl == ((pytest.approx(23.7, abs=0.1), pytest.approx(71.1, abs=0.1)),)


def test_renal_ranges_no_age_and_weight_both_missing_egfr_age_90_endpoint_87_5(
    make_reading,
):
    a = renal_ranges(make_reading(cinsiyet="E", kreatinin=0.7, kreatinin_birim="mg/dL"))
    assert a.eksik == ("yas", "kilo_kg")
    assert a.egfr[0][0] == pytest.approx(87.5, abs=0.1) and a.egfr[0][1] > a.egfr[0][0]


def test_renal_ranges_no_sex_two_separate_ranges(make_reading):
    a = renal_ranges(make_reading(yas=60, kreatinin=1.0, kreatinin_birim="mg/dL"))
    assert len(a.egfr) == 2 and "cinsiyet" in a.eksik


def test_renal_ranges_renal_normal_written_egfr_60_120_k21(make_reading):
    a = renal_ranges(make_reading(bobrek_normal_yazili=True))
    # K63: yalnız eGFR >= 60 bilinir; CrCl bilinmiyor sayılır
    assert a.egfr == ((60.0, 120.0),) and a.crcl == ((5.0, 120.0),)
    assert a.eksik == ("kreatinin",)


def test_renal_ranges_egfr_written_exact_crcl_measure_range(make_reading):
    a = renal_ranges(make_reading(egfr_yazili=45.0))
    assert a.egfr == ((45.0, 45.0),) and a.crcl == ((5.0, 120.0),)


def test_renal_ranges_no_info_5_120_and_creatinine_missing(make_reading):
    a = renal_ranges(make_reading())
    assert a.egfr == ((5.0, 120.0),) and a.eksik == ("kreatinin",)


def test_renal_ranges_umol_creatinine_converted_to_mg_dl(make_reading):
    a = renal_ranges(
        make_reading(
            yas=68, cinsiyet="K", kilo_kg=70, kreatinin=185.64, kreatinin_birim="µmol/L"
        )
    )
    assert a.kreatinin_mg_dl == pytest.approx((2.1, 2.1))


def test_renal_ranges_unknown_unit_value_error(make_reading):
    with pytest.raises(ValueError):
        renal_ranges(
            make_reading(yas=68, cinsiyet="K", kreatinin=2.1, kreatinin_birim="mmol")
        )


def test_renal_measurement_union_gives_contract_object(make_reading):
    o = renal_measurement(
        renal_ranges(
            make_reading(yas=76, cinsiyet="E", kreatinin=1.5, kreatinin_birim="mg/dL")
        )
    )
    assert o.crcl.alt == pytest.approx(23.7, abs=0.1) and o.kreatinin_mg_dl.alt == 1.5


def test_renal_measurement_no_creatinine_creatinine_field_none(make_reading):
    assert renal_measurement(renal_ranges(make_reading())).kreatinin_mg_dl is None


def test_renal_ranges_three_fields_missing_all_missing_two_sex_ranges(make_reading):
    a = renal_ranges(make_reading(kreatinin=1.0, kreatinin_birim="mg/dL"))
    assert a.eksik == ("yas", "cinsiyet", "kilo_kg")
    assert len(a.egfr) == 2 and len(a.crcl) == 2


def test_renal_ranges_normal_and_written_egfr_together_written_number_prevails(
    make_reading,
):
    a = renal_ranges(make_reading(bobrek_normal_yazili=True, egfr_yazili=45.0))
    assert a.egfr == ((45.0, 45.0),)


def test_renal_ranges_k_and_e_disjoint_range_gap_between(make_reading):
    a = renal_ranges(make_reading(yas=90, kreatinin=1.0, kreatinin_birim="mg/dL"))
    (k_lower, k_upper), (e_lower, e_upper) = a.egfr
    assert k_upper == pytest.approx(53.5, abs=0.1) and e_lower == pytest.approx(
        71.5, abs=0.1
    )
    assert k_upper < e_lower
    assert (
        renal_measurement(a).egfr.alt == k_lower
        and renal_measurement(a).egfr.ust == e_upper
    )


def test_renal_ranges_unitless_110_unit_uncertain_measure_unknown_k68(make_reading):
    a = renal_ranges(make_reading(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=110.0))
    assert a.kreatinin_mg_dl is None
    assert "kreatinin_birim" in a.eksik


def test_renal_ranges_unitless_0_1_unit_uncertain_k68(make_reading):
    a = renal_ranges(make_reading(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=0.1))
    assert a.kreatinin_mg_dl is None and "kreatinin_birim" in a.eksik


def test_renal_ranges_unitless_1_8_counted_as_mg_dl_k68(make_reading):
    a = renal_ranges(make_reading(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=1.8))
    assert a.kreatinin_mg_dl == (1.8, 1.8) and a.eksik == ()


def test_renal_ranges_unitless_20_counted_as_mg_dl_k68(make_reading):
    a = renal_ranges(make_reading(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=20.0))
    assert a.kreatinin_mg_dl == (20.0, 20.0)


def test_renal_ranges_umol_110_converted_k68(make_reading):
    a = renal_ranges(
        make_reading(
            yas=60, cinsiyet="E", kilo_kg=70, kreatinin=110.0, kreatinin_birim="µmol/L"
        )
    )
    assert a.kreatinin_mg_dl[0] == pytest.approx(110 / 88.4)


def test_renal_findings_unitless_110_measure_unknown_ask_k68(rule_base, make_reading):
    from rxlab.tools.identity import IdentityResolver
    from rxlab.tools.rule_checks import renal_findings

    o = make_reading(
        [("Glifor", 1000, 2)], yas=68, cinsiyet="K", kilo_kg=70, kreatinin=110.0
    )
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in o.ilaclar]
    (b,) = renal_findings(rule_base, resolutions, renal_ranges(o))
    assert len(b.eylem_kumesi) > 1 and "kreatinin" in b.eksik_alanlar
    assert "kreatinin_birim" in b.eksik_alanlar
