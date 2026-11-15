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


def test_kreatinin_mg_dl_umol_88_4_bir_mg_dl_eder():
    assert creatinine_mg_dl(88.4, "µmol/L") == pytest.approx(1.0)


def test_kreatinin_mg_dl_mikro_yunanca_mu_ile_de_cevrilir():
    assert creatinine_mg_dl(88.4, "μmol/L") == pytest.approx(1.0)


def test_kreatinin_mg_dl_birimsiz_deger_mg_dl_varsayilir():
    assert creatinine_mg_dl(1.9, None) == 1.9


@pytest.mark.parametrize("value", [0.2, 1.8, 20.0])
def test_kreatinin_mg_dl_birimsiz_0_2_ile_20_arasi_dahil_mg_dl_sayilir_k68(value):
    assert creatinine_mg_dl(value, None) == value


@pytest.mark.parametrize("value", [0.1, 110.0])
def test_kreatinin_mg_dl_birimsiz_aralik_disi_birim_belirsiz_none_k68(value):
    assert creatinine_mg_dl(value, None) is None


def test_kreatinin_mg_dl_umol_birimli_110_cevrilir_k68():
    assert creatinine_mg_dl(110.0, "µmol/L") == pytest.approx(110 / 88.4)


def test_ckd_epi_2021_tez_t2_68_y_kadin_kre_2_1_25_19():
    assert ckd_epi_2021(2.1, 68, "K") == pytest.approx(25.19, abs=0.01)


def test_ckd_epi_2021_tez_t2_72_y_erkek_kre_1_8_39_50():
    assert ckd_epi_2021(1.8, 72, "E") == pytest.approx(39.50, abs=0.01)


def test_ckd_epi_2021_erkek_dusuk_kreatinin_yas_90_60_ustu():
    assert ckd_epi_2021(0.7, 90, "E") == pytest.approx(87.5, abs=0.1)


def test_cockcroft_gault_tez_76_y_erkek_kilo_40_ve_120_siniri():
    assert cockcroft_gault(1.5, 76, 40, "E") == pytest.approx(23.7, abs=0.1)
    assert cockcroft_gault(1.5, 76, 120, "E") == pytest.approx(71.1, abs=0.1)


def test_cockcroft_gault_kadin_erkegin_085_katidir():
    e = cockcroft_gault(1.0, 60, 70, "E")
    assert cockcroft_gault(1.0, 60, 70, "K") == pytest.approx(0.85 * e)


@pytest.mark.parametrize(
    "vaka", P13, ids=lambda v: f"{v['yas']}{v['cinsiyet']}-{v['kre_v']}"
)
def test_p13_vakasi_pilotla_ayni_egfr_verir(vaka):
    mg = creatinine_mg_dl(vaka["kre_v"], vaka["kre_b"])
    assert mg == pytest.approx(vaka["kre_mg"], abs=0.01)
    assert (
        round(ckd_epi_2021(vaka["kre_mg"], vaka["yas"], vaka["cinsiyet"]), 1)
        == vaka["egfr_hesap"]
    )


@pytest.mark.parametrize("unit", ["mmol/L", "umol/L", "mg/dl"])
def test_kreatinin_mg_dl_bilinmeyen_birim_value_error_verir(unit):
    with pytest.raises(ValueError, match=unit):
        creatinine_mg_dl(1.0, unit)
