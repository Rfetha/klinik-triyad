from rxlab.arac.kimlik import KimlikCozucu
from rxlab.arac.kural_engine import lab_bulgulari, lab_isaretleri
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru
from rxlab.sozlesme.okuma import LabSonucu


def _lab(taban, okuma):
    cozucu = KimlikCozucu(taban)
    cozumler = [cozucu.coz(i) for i in okuma.ilaclar]
    return lab_isaretleri(taban, okuma), lab_bulgulari(taban, okuma, cozumler)


def test_lab_t2_satir_6_potasyum_5_9_aldactone_isaret_ve_kontrendikasyon(
    taban, okuma_yap
):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabSonucu(test="K", deger=5.9, birim="mmol/L")]
    )
    isaretler, bulgular = _lab(taban, o)
    assert [(i.test, i.durum, i.ust_sinir) for i in isaretler] == [("K", "YUKSEK", 4.9)]
    assert [(b.kontrol, b.eylem_kumesi) for b in bulgular] == [
        (KontrolTuru.LAB, [Eylem.KONTRENDIKASYON])
    ]


def test_lab_t2_satir_7_alt_3_usn_ustu_diklofenak_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabSonucu(test="ALT", deger=200, birim="U/L")],
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [
        Eylem.KONTRENDIKASYON
    ]  # ÜSN(E) 57, 3×57=171


def test_lab_t2_satir_7_alt_esik_altinda_uygun(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabSonucu(test="ALT", deger=100, birim="U/L")],
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [Eylem.UYGUN]


def test_lab_alt_usn_sinir_degeri_dahil_tam_3_kat_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabSonucu(test="ALT", deger=171, birim="U/L")],
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [Eylem.KONTRENDIKASYON]


def test_lab_alt_cinsiyet_yok_belirsiz_kume_cinsiyet_eksik(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabSonucu(test="ALT", deger=100, birim="U/L")]
    )
    b = _lab(taban, o)[1][0]  # K ÜSN 28 → 3,57; E ÜSN 57 → 1,75
    assert set(b.eylem_kumesi) == {
        Eylem.KONTRENDIKASYON,
        Eylem.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_t2_satir_8_na_dusuk_kubde_na_esigi_yok_yalniz_isaret_k39(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 1)], lab=[LabSonucu(test="Na", deger=128, birim="mmol/L")]
    )
    isaretler, bulgular = _lab(taban, o)
    assert [(i.test, i.durum) for i in isaretler] == [
        ("Na", "DUSUK")
    ] and bulgular == []


def test_lab_isaretleri_birimsiz_ve_meq_degerler_kabul_edilir(taban, okuma_yap):
    o = okuma_yap(
        lab=[
            LabSonucu(test="POTASYUM", deger=5.4, birim="mEq/L"),
            LabSonucu(test="K", deger=3.0, birim=None),
        ]
    )
    assert [i.durum for i in lab_isaretleri(taban, o)] == ["YUKSEK", "DUSUK"]


def test_lab_isaretleri_ozardada_olmayan_test_isaret_uretmez(taban, okuma_yap):
    assert (
        lab_isaretleri(
            taban, okuma_yap(lab=[LabSonucu(test="CRP", deger=50, birim="mg/L")])
        )
        == []
    )


def test_lab_isaretleri_mikro_isareti_iki_yazim_ayni_birim_r3(taban, okuma_yap):
    # Özarda CRE birimi μ (U+03BC); Okuma µ (U+00B5)
    assert "μ" in next(t.birim for t in taban.ozarda.testler if t.kod == "CRE")
    o = okuma_yap(cinsiyet="K", lab=[LabSonucu(test="Kre", deger=120, birim="µmol/L")])
    (i,) = lab_isaretleri(taban, o)
    assert (i.test, i.durum, i.deger, i.birim) == ("CRE", "YUKSEK", 120, "µmol/L")


def test_lab_isaretleri_mg_dl_kreatinin_umol_e_cevrilir(taban, okuma_yap):
    o = okuma_yap(
        cinsiyet="K", lab=[LabSonucu(test="Kreatinin", deger=2.0, birim="mg/dL")]
    )
    (i,) = lab_isaretleri(taban, o)
    assert i.deger == 2.0 * 88.4 and i.durum == "YUKSEK"


def test_lab_bulgulari_cevrilemeyen_birim_lab_kural_eksik(taban, okuma_yap):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabSonucu(test="K", deger=5.9, birim="mg/dL")]
    )
    isaretler, bulgular = _lab(taban, o)
    assert isaretler == []
    assert [(b.kontrol, b.eylem_kumesi) for b in bulgular] == [
        (KontrolTuru.LAB, [Eylem.KURAL_EKSIK])
    ]


def test_lab_isaretleri_cinsiyet_yok_iki_satir_birlesim_disinda_isaret(
    taban, okuma_yap
):
    # ALT: E 9-57, K 7-28; 40 K için yüksek, E için normal → birleşimde normal
    o = okuma_yap(lab=[LabSonucu(test="ALT", deger=40, birim="U/L")])
    assert lab_isaretleri(taban, o) == []
