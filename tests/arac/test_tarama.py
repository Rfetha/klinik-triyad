from rxlab.arac.tarama import eylem_kumesi
from rxlab.sozlesme.etiketler import Eylem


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
