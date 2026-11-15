import json
from pathlib import Path

import pytest

from rxlab.tools.lab_engine import ckd_epi_2021, cockcroft_gault, creatinine_mg_dl

# Why: fikstür pilots/pilot/p13_secilen.json'dan salt kopya (tez P13); pilot eGFR'yi
# yuvarlanmış kre_mg ile hesaplar, bu yüzden test aynı girdiyi kullanır.
P13 = json.loads(
    (Path(__file__).resolve().parents[1] / "fixtures" / "p13.json").read_text(
        encoding="utf-8"
    )
)


def test_creatinine_mg_dl_umol_88_4_equals_one_mg_dl():
    assert creatinine_mg_dl(88.4, "µmol/L") == pytest.approx(1.0)


def test_creatinine_mg_dl_micro_with_greek_mu_also_converted():
    assert creatinine_mg_dl(88.4, "μmol/L") == pytest.approx(1.0)


def test_creatinine_mg_dl_unitless_value_assumed_mg_dl():
    assert creatinine_mg_dl(1.9, None) == 1.9


@pytest.mark.parametrize("value", [0.2, 1.8, 20.0])
def test_creatinine_mg_dl_unitless_between_0_2_and_20_inclusive_counted_mg_dl_k68(
    value,
):
    assert creatinine_mg_dl(value, None) == value


@pytest.mark.parametrize("value", [0.1, 110.0])
def test_creatinine_mg_dl_unitless_out_of_range_unit_uncertain_none_k68(value):
    assert creatinine_mg_dl(value, None) is None


def test_creatinine_mg_dl_umol_unit_110_converted_k68():
    assert creatinine_mg_dl(110.0, "µmol/L") == pytest.approx(110 / 88.4)


def test_ckd_epi_2021_thesis_t2_68_y_female_cre_2_1_25_19():
    assert ckd_epi_2021(2.1, 68, "K") == pytest.approx(25.19, abs=0.01)


def test_ckd_epi_2021_thesis_t2_72_y_male_cre_1_8_39_50():
    assert ckd_epi_2021(1.8, 72, "E") == pytest.approx(39.50, abs=0.01)


def test_ckd_epi_2021_male_low_creatinine_age_90_above_60():
    assert ckd_epi_2021(0.7, 90, "E") == pytest.approx(87.5, abs=0.1)


def test_cockcroft_gault_thesis_76_y_male_weight_40_and_120_limits():
    assert cockcroft_gault(1.5, 76, 40, "E") == pytest.approx(23.7, abs=0.1)
    assert cockcroft_gault(1.5, 76, 120, "E") == pytest.approx(71.1, abs=0.1)


def test_cockcroft_gault_female_is_085_times_male():
    e = cockcroft_gault(1.0, 60, 70, "E")
    assert cockcroft_gault(1.0, 60, 70, "K") == pytest.approx(0.85 * e)


@pytest.mark.parametrize(
    "case", P13, ids=lambda v: f"{v['yas']}{v['cinsiyet']}-{v['kre_v']}"
)
def test_p13_case_gives_same_egfr_as_pilot(case):
    mg = creatinine_mg_dl(case["kre_v"], case["kre_b"])
    assert mg == pytest.approx(case["kre_mg"], abs=0.01)
    assert (
        round(ckd_epi_2021(case["kre_mg"], case["yas"], case["cinsiyet"]), 1)
        == case["egfr_hesap"]
    )


@pytest.mark.parametrize("unit", ["mmol/L", "umol/L", "mg/dl"])
def test_creatinine_mg_dl_unknown_unit_raises_value_error(unit):
    with pytest.raises(ValueError, match=unit):
        creatinine_mg_dl(1.0, unit)
