from rxlab.parsers.kub_sampling import ELLE_SINIF, wilson


def test_wilson_bes_yuzde_rapordaki_araligi_verir():
    alt, ust = wilson(5, 100)
    assert (round(alt, 4), round(ust, 4)) == (0.0215, 0.1118)


def test_elle_sinif_on_sekiz_kub_farkli_urunu_kapsar():
    assert len(ELLE_SINIF) == 18
