from dataclasses import replace
from datetime import date

import pytest

from rxlab.arac import kural_engine as ke
from rxlab.arac.kimlik import KimlikCozucu
from rxlab.metin import normalize_ad
from rxlab.sozlesme.ek4e import Ek4eSatiri, Ek4eTablosu
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru


def _c(taban, okuma):
    cozucu = KimlikCozucu(taban)
    return [cozucu.coz(i) for i in okuma.ilaclar]


def test_mukerrer_t3_arveles_voltaren_m01a_uyar_k50(taban, okuma_yap):
    o = okuma_yap([("Arveles", 25, 2), ("Voltaren", 75, 2)])
    (b,) = ke.mukerrer_bulgulari(_c(taban, o))
    assert (b.kontrol, b.eylem_kumesi) == (KontrolTuru.MUKERRER, [Eylem.UYAR])


def test_mukerrer_farkli_sinif_bulgu_uretmez(taban, okuma_yap):
    assert (
        ke.mukerrer_bulgulari(
            _c(taban, okuma_yap([("Glifor", 1000, 2), ("Arveles", 25, 2)]))
        )
        == []
    )


def test_etkilesim_t3_verapamil_kolsisin_kub_siddeti_dogrudan_etken(taban, okuma_yap):
    o = okuma_yap([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)])
    (b,) = ke.etkilesim_bulgulari(taban, _c(taban, o))
    assert b.eylem_kumesi == [Eylem.DOZ_SINIRI] and "örnek amaçlı" in b.kaynak
    assert ke.etkilesim_celiskileri(taban, _c(taban, o)) == []


def test_etkilesim_t3_kolsisin_klaritromisin_sinif_ve_celiski_agir_olan_alinir(
    taban, okuma_yap
):
    o = okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    c = _c(taban, o)
    (b,) = ke.etkilesim_bulgulari(taban, c)
    (celiski,) = ke.etkilesim_celiskileri(taban, c)
    assert b.eylem_kumesi == [Eylem.KONTRENDIKASYON]
    assert set(celiski.siddetler) == {Eylem.KONTRENDIKASYON, Eylem.UYAR}
    assert len(celiski.ilaclar) == 2 and len(celiski.kaynaklar) == 2


def test_etkilesim_sinif_anahtari_normalize_ad_ile_uretilir_ve_aranir(taban):
    assert "guclu cyp a inhibitorleri" in taban.sinif_etken.siniflar
    assert normalize_ad("güçlü CYP3A inhibitörleri") == "guclu cyp a inhibitorleri"


def test_gebelik_t3_29_y_k_gebe_varfarin_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1)], yas=29, cinsiyet="K", gebelik=True, gebelik_hafta=10
    )
    (b,) = ke.gebelik_bulgulari(taban, o, _c(taban, o))
    assert b.eylem_kumesi == [Eylem.KONTRENDIKASYON]


def test_gebelik_t3_32_y_k_yazilmamis_belirsiz_kume_gebelik_eksik_k43(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=32, cinsiyet="K")
    (b,) = ke.gebelik_bulgulari(taban, o, _c(taban, o))
    assert set(b.eylem_kumesi) == {Eylem.KONTRENDIKASYON, Eylem.UYGUN}
    assert b.eksik_alanlar == ["gebelik"]


def test_gebelik_t3_55_y_k_aralik_disi_denenmez(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K")
    assert ke.gebelik_bulgulari(taban, o, _c(taban, o)) == []


def test_gebelik_cinsiyet_yok_denenmez(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=30)
    assert ke.gebelik_bulgulari(taban, o, _c(taban, o)) == []


def test_alerji_t3_penisilin_largopen_atc_sinifi_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=["Penisilin"])
    (b,) = ke.alerji_bulgulari(taban, o, _c(taban, o))
    assert (b.kontrol, b.eylem_kumesi) == (KontrolTuru.ALERJI, [Eylem.KONTRENDIKASYON])


def test_alerji_alani_bos_bulgu_yok(taban, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[])
    assert ke.alerji_bulgulari(taban, o, _c(taban, o)) == []


def test_alerji_ilgisiz_ilac_bulgu_yok(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], alerjiler=["Penisilin"])
    assert ke.alerji_bulgulari(taban, o, _c(taban, o)) == []


def _tek_satirli_ek4e(taban, **alan):
    """SENTETİK satır: gerçek tabloda saf branş koşullu, etken adıyla birebir eşleşen satır yok."""
    taban_alan = dict(  # noqa: C408
        sira=0, bolum="sentetik", no="S1", ilac="Tamsulosin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=["üroloji"], rapor_gerekli=None, ek_kosul=None,
        serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    satir = Ek4eSatiri(**{**taban_alan, **alan})
    e = Ek4eTablosu(ust=taban.ek4e.ust, kod_tanimlari={}, satirlar=[satir])
    return replace(taban, ek4e=e)


def _ek4e(t, o):
    return ke.ek4e_bulgulari(t, o, _c(t, o))


def test_ek4e_brans_saglanmiyor_mevzuat_uyumsuz_sentetik_satir(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban)
    o = okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Dahiliye")
    (b,) = _ek4e(t, o)
    assert (b.kontrol, b.eylem_kumesi) == (KontrolTuru.EK4E, [Eylem.MEVZUAT_UYUMSUZ])


def test_ek4e_brans_uyuyor_uygun_sentetik_satir(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban)
    o = okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Üroloji")
    assert _ek4e(t, o)[0].eylem_kumesi == [Eylem.UYGUN]


def test_ek4e_brans_yazilmamis_belirsiz_hekim_brans_eksik_sentetik_satir(
    taban, okuma_yap
):
    t = _tek_satirli_ek4e(taban)
    (b,) = _ek4e(t, okuma_yap([("Flomax", 0.4, 1)]))
    assert set(b.eylem_kumesi) == {Eylem.UYGUN, Eylem.MEVZUAT_UYUMSUZ}
    assert b.eksik_alanlar == ["hekim_brans"]


def test_ek4e_ky_kodu_uygun_sentetik_satir(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban, kodlar=["KY"], branslar=[])
    assert _ek4e(t, okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Dahiliye"))[
        0
    ].eylem_kumesi == [Eylem.UYGUN]


@pytest.mark.parametrize(
    "alan",
    [
        {"kodlar": ["UH-P"]},
        {"rapor_gerekli": True},
        {"ek_kosul": "x"},
        {"devret": True},
    ],
)
def test_ek4e_faz3_disi_kosullar_kural_eksik_sentetik_satir(taban, okuma_yap, alan):
    t = _tek_satirli_ek4e(taban, **alan)
    assert _ek4e(t, okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Üroloji"))[
        0
    ].eylem_kumesi == [Eylem.KURAL_EKSIK]


def test_ek4e_satiri_olmayan_etken_bulgu_uretmez(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban)
    assert _ek4e(t, okuma_yap([("Glifor", 1000, 2)])) == []
