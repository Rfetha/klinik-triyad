from rxlab.contracts.enums import FindingAction
from rxlab.tools.sweep import eylem_kumesi


def test_eylem_kumesi_tek_sonucta_eksik_alan_bos_doner():
    kume, eksik = eylem_kumesi({"kilo_kg": [40, 120]}, lambda kilo_kg: FindingAction.UYGUN)
    assert (kume, eksik) == ([FindingAction.UYGUN], [])


def test_eylem_kumesi_degisen_sonucta_adayli_alanlari_dondurur():
    def f(kilo_kg, yas):
        return FindingAction.UYAR if kilo_kg > 100 else FindingAction.UYGUN

    kume, eksik = eylem_kumesi({"kilo_kg": [40, 120], "yas": [70]}, f)
    assert kume == [FindingAction.UYAR, FindingAction.UYGUN] and eksik == ["kilo_kg"]


def test_eylem_kumesi_sirasi_eylem_siralidir_aday_sirasindan_bagimsiz():
    f = lambda x: FindingAction.UYGUN if x else FindingAction.UYAR
    assert (
        eylem_kumesi({"x": [True, False]}, f)[0]
        == eylem_kumesi({"x": [False, True]}, f)[0]
    )
