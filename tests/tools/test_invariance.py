import pytest

from rxlab.tools.invariance import renal_measurement, renal_ranges


def test_renal_ranges_full_data_gives_exact_value(make_reading):
    a = renal_ranges(
        make_reading(
            age=68, sex="K", weight_kg=70, creatinine=2.1, creatinine_unit="mg/dL"
        )
    )
    assert a.missing == ()
    assert a.egfr[0][0] == a.egfr[0][1] == pytest.approx(25.2, abs=0.1)


def test_renal_ranges_thesis_76_y_m_no_weight_crcl_24_71(make_reading):
    a = renal_ranges(
        make_reading(age=76, sex="E", creatinine=1.5, creatinine_unit="mg/dL")
    )
    assert a.missing == ("weight_kg",)
    assert a.crcl == ((pytest.approx(23.7, abs=0.1), pytest.approx(71.1, abs=0.1)),)


def test_renal_ranges_no_age_and_weight_both_missing_egfr_age_90_endpoint_87_5(
    make_reading,
):
    a = renal_ranges(make_reading(sex="E", creatinine=0.7, creatinine_unit="mg/dL"))
    assert a.missing == ("age", "weight_kg")
    assert a.egfr[0][0] == pytest.approx(87.5, abs=0.1) and a.egfr[0][1] > a.egfr[0][0]


def test_renal_ranges_no_sex_two_separate_ranges(make_reading):
    a = renal_ranges(make_reading(age=60, creatinine=1.0, creatinine_unit="mg/dL"))
    assert len(a.egfr) == 2 and "sex" in a.missing


def test_renal_ranges_renal_normal_written_egfr_60_120_k21(make_reading):
    a = renal_ranges(make_reading(renal_normal_stated=True))
    # K63: yalnız eGFR >= 60 bilinir; CrCl bilinmiyor sayılır
    assert a.egfr == ((60.0, 120.0),) and a.crcl == ((5.0, 120.0),)
    assert a.missing == ("creatinine",)


def test_renal_ranges_egfr_written_exact_crcl_measure_range(make_reading):
    a = renal_ranges(make_reading(egfr_stated=45.0))
    assert a.egfr == ((45.0, 45.0),) and a.crcl == ((5.0, 120.0),)


def test_renal_ranges_no_info_5_120_and_creatinine_missing(make_reading):
    a = renal_ranges(make_reading())
    assert a.egfr == ((5.0, 120.0),) and a.missing == ("creatinine",)


def test_renal_ranges_umol_creatinine_converted_to_mg_dl(make_reading):
    a = renal_ranges(
        make_reading(
            age=68, sex="K", weight_kg=70, creatinine=185.64, creatinine_unit="µmol/L"
        )
    )
    assert a.creatinine_mg_dl == pytest.approx((2.1, 2.1))


def test_renal_ranges_unknown_unit_value_error(make_reading):
    with pytest.raises(ValueError):
        renal_ranges(
            make_reading(age=68, sex="K", creatinine=2.1, creatinine_unit="mmol")
        )


def test_renal_measurement_union_gives_contract_object(make_reading):
    o = renal_measurement(
        renal_ranges(
            make_reading(age=76, sex="E", creatinine=1.5, creatinine_unit="mg/dL")
        )
    )
    assert (
        o.crcl.lower == pytest.approx(23.7, abs=0.1) and o.creatinine_mg_dl.lower == 1.5
    )


def test_renal_measurement_no_creatinine_creatinine_field_none(make_reading):
    assert renal_measurement(renal_ranges(make_reading())).creatinine_mg_dl is None


def test_renal_ranges_three_fields_missing_all_missing_two_sex_ranges(make_reading):
    a = renal_ranges(make_reading(creatinine=1.0, creatinine_unit="mg/dL"))
    assert a.missing == ("age", "sex", "weight_kg")
    assert len(a.egfr) == 2 and len(a.crcl) == 2


def test_renal_ranges_normal_and_written_egfr_together_written_number_prevails(
    make_reading,
):
    a = renal_ranges(make_reading(renal_normal_stated=True, egfr_stated=45.0))
    assert a.egfr == ((45.0, 45.0),)


def test_renal_ranges_k_and_e_disjoint_range_gap_between(make_reading):
    a = renal_ranges(make_reading(age=90, creatinine=1.0, creatinine_unit="mg/dL"))
    (k_lower, k_upper), (e_lower, e_upper) = a.egfr
    assert k_upper == pytest.approx(53.5, abs=0.1) and e_lower == pytest.approx(
        71.5, abs=0.1
    )
    assert k_upper < e_lower
    assert (
        renal_measurement(a).egfr.lower == k_lower
        and renal_measurement(a).egfr.upper == e_upper
    )


def test_renal_ranges_unitless_110_unit_uncertain_measure_unknown_k68(make_reading):
    a = renal_ranges(make_reading(age=60, sex="E", weight_kg=70, creatinine=110.0))
    assert a.creatinine_mg_dl is None
    assert "creatinine_unit" in a.missing


def test_renal_ranges_unitless_0_1_unit_uncertain_k68(make_reading):
    a = renal_ranges(make_reading(age=60, sex="E", weight_kg=70, creatinine=0.1))
    assert a.creatinine_mg_dl is None and "creatinine_unit" in a.missing


def test_renal_ranges_unitless_1_8_counted_as_mg_dl_k68(make_reading):
    a = renal_ranges(make_reading(age=60, sex="E", weight_kg=70, creatinine=1.8))
    assert a.creatinine_mg_dl == (1.8, 1.8) and a.missing == ()


def test_renal_ranges_unitless_20_counted_as_mg_dl_k68(make_reading):
    a = renal_ranges(make_reading(age=60, sex="E", weight_kg=70, creatinine=20.0))
    assert a.creatinine_mg_dl == (20.0, 20.0)


def test_renal_ranges_umol_110_converted_k68(make_reading):
    a = renal_ranges(
        make_reading(
            age=60, sex="E", weight_kg=70, creatinine=110.0, creatinine_unit="µmol/L"
        )
    )
    assert a.creatinine_mg_dl[0] == pytest.approx(110 / 88.4)


def test_renal_findings_unitless_110_measure_unknown_ask_k68(rule_base, make_reading):
    from rxlab.tools.identity import IdentityResolver
    from rxlab.tools.rule_checks import renal_findings

    o = make_reading(
        [("Glifor", 1000, 2)], age=68, sex="K", weight_kg=70, creatinine=110.0
    )
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in o.drugs]
    (b,) = renal_findings(rule_base, resolutions, renal_ranges(o))
    assert len(b.action_set) > 1 and "creatinine" in b.missing_fields
    assert "creatinine_unit" in b.missing_fields
