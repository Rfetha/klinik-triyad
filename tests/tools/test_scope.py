from dataclasses import replace
from datetime import date, timedelta

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.scope import kapsam_bulgulari


def test_kapsam_cocuk_hasta_kapsam_disi_k49(okuma_yap, taban_ornek):
    b = kapsam_bulgulari(okuma_yap(yas=12), taban_ornek)
    assert [(x.kontrol, x.eylem_kumesi) for x in b] == [
        (CheckType.KAPSAM, [FindingAction.KAPSAM_DISI])
    ]


def test_kapsam_yas_yok_ve_yetiskin_bulgu_uretmez(okuma_yap, taban_ornek):
    assert kapsam_bulgulari(okuma_yap(), taban_ornek) == []
    assert kapsam_bulgulari(okuma_yap(yas=18), taban_ornek) == []


def _eski_ek4d(taban):
    # taban_ornek'te hiçbir tablonun gecerlilik_son'u yok; K52 RS3 örneği (2025-12 tablosu).
    ust = taban.ek4d.ust.model_copy(update={"gecerlilik_son": date(2026, 4, 16)})
    return replace(taban, ek4d=taban.ek4d.model_copy(update={"ust": ust}))


def test_kapsam_t1_satir_5_recete_2026_06_tablo_2025_12_kapsam_disi_k52(
    okuma_yap, taban_ornek
):
    b = kapsam_bulgulari(
        okuma_yap(recete_tarihi=date(2026, 6, 15)), _eski_ek4d(taban_ornek)
    )
    assert [x.eylem_kumesi for x in b] == [[FindingAction.KAPSAM_DISI]]
    assert "ek4d" in b[0].kural


def test_kapsam_recete_gecerlilik_sonunda_ve_oncesinde_bulgu_uretmez(
    okuma_yap, taban_ornek
):
    eski = _eski_ek4d(taban_ornek)
    assert kapsam_bulgulari(okuma_yap(recete_tarihi=date(2026, 3, 1)), eski) == []
    assert kapsam_bulgulari(okuma_yap(recete_tarihi=date(2026, 4, 16)), eski) == []


def test_kapsam_recete_tarihi_yok_ve_biten_tablo_varsa_belirsiz_kume(
    okuma_yap, taban_ornek
):
    b = kapsam_bulgulari(okuma_yap(), _eski_ek4d(taban_ornek))
    assert b[0].eylem_kumesi == [FindingAction.UYGUN, FindingAction.KAPSAM_DISI]
    assert b[0].eksik_alanlar == ["recete_tarihi"]


def test_kapsam_biten_tablo_yoksa_recete_tarihi_olmadan_bulgu_uretmez(
    okuma_yap, taban_ornek
):
    assert (
        kapsam_bulgulari(okuma_yap(recete_tarihi=date(2030, 1, 1)), taban_ornek) == []
    )
    assert kapsam_bulgulari(okuma_yap(), taban_ornek) == []


def test_kapsam_recete_kural_surum_tarihinden_once_bulgu_uretmez(
    okuma_yap, taban_ornek
):
    onceki = min(u.kural_surum_tarihi for u in taban_ornek.ust_veriler()) - timedelta(
        days=1
    )
    assert kapsam_bulgulari(okuma_yap(recete_tarihi=onceki), taban_ornek) == []
    assert (
        kapsam_bulgulari(okuma_yap(recete_tarihi=onceki), _eski_ek4d(taban_ornek)) == []
    )


def test_kapsam_yas_17_kapsam_disi(okuma_yap, taban_ornek):
    b = kapsam_bulgulari(okuma_yap(yas=17), taban_ornek)
    assert [x.eylem_kumesi for x in b] == [[FindingAction.KAPSAM_DISI]]


def test_kapsam_cocuk_ve_biten_tablo_iki_bulgu_uretir(okuma_yap, taban_ornek):
    b = kapsam_bulgulari(
        okuma_yap(yas=12, recete_tarihi=date(2026, 6, 15)), _eski_ek4d(taban_ornek)
    )
    assert b[0].kaynak == "K49"
    assert {x.kaynak for x in b} == {"K49", "K52"}
