import pytest

from rxlab.arac.tarama import eylem_kumesi, mevzuat_bulgusu_mu
from rxlab.sozlesme.arac_cikti import Bulgu
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru


def test_eylem_kumesi_tek_sonucta_eksik_alan_bos_doner():
    kume, eksik = eylem_kumesi({"kilo_kg": [40, 120]}, lambda kilo_kg: Eylem.UYGUN)
    assert (kume, eksik) == ([Eylem.UYGUN], [])


def test_eylem_kumesi_degisen_sonucta_adayli_alanlari_dondurur():
    def f(kilo_kg, yas):
        return Eylem.UYAR if kilo_kg > 100 else Eylem.UYGUN

    kume, eksik = eylem_kumesi({"kilo_kg": [40, 120], "yas": [70]}, f)
    assert kume == [Eylem.UYAR, Eylem.UYGUN] and eksik == ["kilo_kg"]


def test_eylem_kumesi_sirasi_eylem_siralidir_aday_sirasindan_bagimsiz():
    f = lambda x: Eylem.UYGUN if x else Eylem.UYAR
    assert (
        eylem_kumesi({"x": [True, False]}, f)[0]
        == eylem_kumesi({"x": [False, True]}, f)[0]
    )


def _bulgu(kontrol: KontrolTuru, eylem: Eylem = Eylem.KURAL_EKSIK) -> Bulgu:
    return Bulgu(
        kontrol=kontrol, ilaclar=["x"], kural="k", kaynak="s",
        eylem_kumesi=[eylem], eksik_alanlar=[],
    )  # fmt: skip


@pytest.mark.parametrize("kontrol", [KontrolTuru.EK4D, KontrolTuru.EK4E])
def test_mevzuat_bulgusu_mu_ek4d_ek4e_mevzuattir(kontrol):
    assert mevzuat_bulgusu_mu(_bulgu(kontrol))


@pytest.mark.parametrize(
    "kontrol",
    [k for k in KontrolTuru if k not in (KontrolTuru.EK4D, KontrolTuru.EK4E)],
)
def test_mevzuat_bulgusu_mu_diger_kontroller_klinik(kontrol):
    assert not mevzuat_bulgusu_mu(_bulgu(kontrol))
