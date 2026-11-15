from rxlab.parsers.kub_sampling import MANUAL_CLASS, wilson


def test_wilson_bes_yuzde_rapordaki_araligi_verir():
    lower, upper = wilson(5, 100)
    assert (round(lower, 4), round(upper, 4)) == (0.0215, 0.1118)


def test_elle_sinif_on_sekiz_kub_farkli_urunu_kapsar():
    assert len(MANUAL_CLASS) == 18
