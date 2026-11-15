from rxlab.contracts.enums import FindingAction
from rxlab.tools.sweep import action_set


def test_eylem_kumesi_tek_sonucta_eksik_alan_bos_doner():
    item_set, missing = action_set({"kilo_kg": [40, 120]}, lambda kilo_kg: FindingAction.UYGUN)
    assert (item_set, missing) == ([FindingAction.UYGUN], [])


def test_eylem_kumesi_degisen_sonucta_adayli_alanlari_dondurur():
    def f(kilo_kg, yas):
        return FindingAction.UYAR if kilo_kg > 100 else FindingAction.UYGUN

    item_set, missing = action_set({"kilo_kg": [40, 120], "yas": [70]}, f)
    assert item_set == [FindingAction.UYAR, FindingAction.UYGUN] and missing == ["kilo_kg"]


def test_eylem_kumesi_sirasi_eylem_siralidir_aday_sirasindan_bagimsiz():
    f = lambda x: FindingAction.UYGUN if x else FindingAction.UYAR
    assert (
        action_set({"x": [True, False]}, f)[0]
        == action_set({"x": [False, True]}, f)[0]
    )
