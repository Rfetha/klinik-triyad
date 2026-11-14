import pytest

from rxlab.arac.degismezlik import bobrek_araliklari, bobrek_olcusu


def test_bobrek_araliklari_tam_veri_kesin_deger_verir(okuma_yap):
    a = bobrek_araliklari(
        okuma_yap(
            yas=68, cinsiyet="K", kilo_kg=70, kreatinin=2.1, kreatinin_birim="mg/dL"
        )
    )
    assert a.eksik == ()
    assert a.egfr[0][0] == a.egfr[0][1] == pytest.approx(25.2, abs=0.1)


def test_bobrek_araliklari_tez_76_y_e_kilo_yok_crcl_24_71(okuma_yap):
    a = bobrek_araliklari(
        okuma_yap(yas=76, cinsiyet="E", kreatinin=1.5, kreatinin_birim="mg/dL")
    )
    assert a.eksik == ("kilo_kg",)
    assert a.crcl == ((pytest.approx(23.7, abs=0.1), pytest.approx(71.1, abs=0.1)),)


def test_bobrek_araliklari_yas_ve_kilo_yok_eksik_ikisi_egfr_yas_90_ucu_87_5(okuma_yap):
    a = bobrek_araliklari(
        okuma_yap(cinsiyet="E", kreatinin=0.7, kreatinin_birim="mg/dL")
    )
    assert a.eksik == ("yas", "kilo_kg")
    assert a.egfr[0][0] == pytest.approx(87.5, abs=0.1) and a.egfr[0][1] > a.egfr[0][0]


def test_bobrek_araliklari_cinsiyet_yok_iki_ayri_aralik(okuma_yap):
    a = bobrek_araliklari(okuma_yap(yas=60, kreatinin=1.0, kreatinin_birim="mg/dL"))
    assert len(a.egfr) == 2 and "cinsiyet" in a.eksik


def test_bobrek_araliklari_bobrek_normal_yazili_egfr_60_120_k21(okuma_yap):
    a = bobrek_araliklari(okuma_yap(bobrek_normal_yazili=True))
    # K63: yalnız eGFR >= 60 bilinir; CrCl bilinmiyor sayılır
    assert a.egfr == ((60.0, 120.0),) and a.crcl == ((5.0, 120.0),)
    assert a.eksik == ("kreatinin",)


def test_bobrek_araliklari_egfr_yazili_kesin_crcl_olcu_araligi(okuma_yap):
    a = bobrek_araliklari(okuma_yap(egfr_yazili=45.0))
    assert a.egfr == ((45.0, 45.0),) and a.crcl == ((5.0, 120.0),)


def test_bobrek_araliklari_hicbir_bilgi_yoksa_5_120_ve_kreatinin_eksik(okuma_yap):
    a = bobrek_araliklari(okuma_yap())
    assert a.egfr == ((5.0, 120.0),) and a.eksik == ("kreatinin",)


def test_bobrek_araliklari_umol_kreatinin_mg_dl_cevrilir(okuma_yap):
    a = bobrek_araliklari(
        okuma_yap(
            yas=68, cinsiyet="K", kilo_kg=70, kreatinin=185.64, kreatinin_birim="µmol/L"
        )
    )
    assert a.kreatinin_mg_dl == pytest.approx((2.1, 2.1))


def test_bobrek_araliklari_bilinmeyen_birim_value_error(okuma_yap):
    with pytest.raises(ValueError):
        bobrek_araliklari(
            okuma_yap(yas=68, cinsiyet="K", kreatinin=2.1, kreatinin_birim="mmol")
        )


def test_bobrek_olcusu_birlesim_sozlesme_nesnesi_verir(okuma_yap):
    o = bobrek_olcusu(
        bobrek_araliklari(
            okuma_yap(yas=76, cinsiyet="E", kreatinin=1.5, kreatinin_birim="mg/dL")
        )
    )
    assert o.crcl.alt == pytest.approx(23.7, abs=0.1) and o.kreatinin_mg_dl.alt == 1.5


def test_bobrek_olcusu_kreatinin_yok_kreatinin_alani_none(okuma_yap):
    assert bobrek_olcusu(bobrek_araliklari(okuma_yap())).kreatinin_mg_dl is None


def test_bobrek_araliklari_uc_alan_yok_hepsi_eksik_iki_cinsiyet_aralik(okuma_yap):
    a = bobrek_araliklari(okuma_yap(kreatinin=1.0, kreatinin_birim="mg/dL"))
    assert a.eksik == ("yas", "cinsiyet", "kilo_kg")
    assert len(a.egfr) == 2 and len(a.crcl) == 2


def test_bobrek_araliklari_normal_ve_egfr_yazili_birlikte_yazili_sayi_esas(okuma_yap):
    a = bobrek_araliklari(okuma_yap(bobrek_normal_yazili=True, egfr_yazili=45.0))
    assert a.egfr == ((45.0, 45.0),)


def test_bobrek_araliklari_k_ve_e_kopuk_aralik_arada_bosluk(okuma_yap):
    a = bobrek_araliklari(okuma_yap(yas=90, kreatinin=1.0, kreatinin_birim="mg/dL"))
    (k_alt, k_ust), (e_alt, e_ust) = a.egfr
    assert k_ust == pytest.approx(53.5, abs=0.1) and e_alt == pytest.approx(
        71.5, abs=0.1
    )
    assert k_ust < e_alt
    assert bobrek_olcusu(a).egfr.alt == k_alt and bobrek_olcusu(a).egfr.ust == e_ust


def test_bobrek_araliklari_birimsiz_110_birim_belirsiz_olcu_bilinmiyor_k68(okuma_yap):
    a = bobrek_araliklari(okuma_yap(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=110.0))
    assert a.kreatinin_mg_dl is None
    assert "kreatinin_birim" in a.eksik


def test_bobrek_araliklari_birimsiz_0_1_birim_belirsiz_k68(okuma_yap):
    a = bobrek_araliklari(okuma_yap(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=0.1))
    assert a.kreatinin_mg_dl is None and "kreatinin_birim" in a.eksik


def test_bobrek_araliklari_birimsiz_1_8_mg_dl_sayilir_k68(okuma_yap):
    a = bobrek_araliklari(okuma_yap(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=1.8))
    assert a.kreatinin_mg_dl == (1.8, 1.8) and a.eksik == ()


def test_bobrek_araliklari_birimsiz_20_mg_dl_sayilir_k68(okuma_yap):
    a = bobrek_araliklari(okuma_yap(yas=60, cinsiyet="E", kilo_kg=70, kreatinin=20.0))
    assert a.kreatinin_mg_dl == (20.0, 20.0)


def test_bobrek_araliklari_umol_110_cevrilir_k68(okuma_yap):
    a = bobrek_araliklari(
        okuma_yap(
            yas=60, cinsiyet="E", kilo_kg=70, kreatinin=110.0, kreatinin_birim="µmol/L"
        )
    )
    assert a.kreatinin_mg_dl[0] == pytest.approx(110 / 88.4)


def test_bobrek_bulgulari_birimsiz_110_olcu_bilinmiyor_sor_k68(taban, okuma_yap):
    from rxlab.arac.kimlik import KimlikCozucu
    from rxlab.arac.kural_engine import bobrek_bulgulari

    o = okuma_yap(
        [("Glifor", 1000, 2)], yas=68, cinsiyet="K", kilo_kg=70, kreatinin=110.0
    )
    cozucu = KimlikCozucu(taban)
    cozumler = [cozucu.coz(i) for i in o.ilaclar]
    (b,) = bobrek_bulgulari(taban, cozumler, bobrek_araliklari(o))
    # kural_engine "kreatinin_birim" adını eksik listesine taşımaz (_BOBREK_ILGILI_EKSIK); "kreatinin" taşır
    assert len(b.eylem_kumesi) > 1 and "kreatinin" in b.eksik_alanlar
