from dataclasses import replace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.ozarda import OzardaRange, OzardaTest
from rxlab.contracts.reading import LabResult
from rxlab.tools.identity import KimlikCozucu
from rxlab.tools.rule_checks import lab_bulgulari, lab_isaretleri


def _lab(taban, okuma):
    cozucu = KimlikCozucu(taban)
    cozumler = [cozucu.coz(i) for i in okuma.ilaclar]
    return lab_isaretleri(taban, okuma), lab_bulgulari(taban, okuma, cozumler)


def test_lab_t2_satir_6_potasyum_5_9_aldactone_isaret_ve_kontrendikasyon(
    taban, okuma_yap
):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=5.9, birim="mmol/L")]
    )
    isaretler, bulgular = _lab(taban, o)
    assert [(i.test, i.durum, i.ust_sinir) for i in isaretler] == [("K", "YUKSEK", 4.9)]
    assert [(b.kontrol, b.eylem_kumesi) for b in bulgular] == [
        (CheckType.LAB, [FindingAction.KONTRENDIKASYON])
    ]


def test_lab_t2_satir_7_alt_3_usn_ustu_diklofenak_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=200, birim="U/L")],
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [
        FindingAction.KONTRENDIKASYON
    ]  # ÜSN(E) 57, 3×57=171


def test_lab_t2_satir_7_alt_esik_altinda_uygun(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=100, birim="U/L")],
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [FindingAction.UYGUN]


def test_lab_alt_usn_sinir_degeri_dahil_tam_3_kat_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=171, birim="U/L")],
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_lab_alt_cinsiyet_yok_belirsiz_kume_cinsiyet_eksik(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=100, birim="U/L")]
    )
    b = _lab(taban, o)[1][0]  # K ÜSN 28 → 3,57; E ÜSN 57 → 1,75
    assert set(b.eylem_kumesi) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_t2_satir_8_na_dusuk_kubde_na_esigi_yok_yalniz_isaret_k39(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 1)], lab=[LabResult(test="Na", deger=128, birim="mmol/L")]
    )
    isaretler, bulgular = _lab(taban, o)
    assert [(i.test, i.durum) for i in isaretler] == [
        ("Na", "DUSUK")
    ] and bulgular == []


def test_lab_isaretleri_birimsiz_ve_meq_degerler_kabul_edilir(taban, okuma_yap):
    o = okuma_yap(
        lab=[
            LabResult(test="POTASYUM", deger=5.4, birim="mEq/L"),
            LabResult(test="K", deger=3.0, birim=None),
        ]
    )
    assert [i.durum for i in lab_isaretleri(taban, o)] == ["YUKSEK", "DUSUK"]


def test_lab_isaretleri_ozardada_olmayan_test_isaret_uretmez(taban, okuma_yap):
    assert (
        lab_isaretleri(
            taban, okuma_yap(lab=[LabResult(test="CRP", deger=50, birim="mg/L")])
        )
        == []
    )


def test_lab_isaretleri_mikro_isareti_iki_yazim_ayni_birim_r3(taban, okuma_yap):
    # Özarda CRE birimi μ (U+03BC); Reading µ (U+00B5)
    assert "μ" in next(t.birim for t in taban.ozarda.testler if t.kod == "CRE")
    o = okuma_yap(cinsiyet="K", lab=[LabResult(test="Kre", deger=120, birim="µmol/L")])
    (i,) = lab_isaretleri(taban, o)
    assert (i.test, i.durum, i.deger, i.birim) == ("CRE", "YUKSEK", 120, "µmol/L")


def test_lab_isaretleri_mg_dl_kreatinin_umol_e_cevrilir(taban, okuma_yap):
    o = okuma_yap(
        cinsiyet="K", lab=[LabResult(test="Kreatinin", deger=2.0, birim="mg/dL")]
    )
    (i,) = lab_isaretleri(taban, o)
    assert i.deger == 2.0 * 88.4 and i.durum == "YUKSEK"


def test_lab_isaretleri_cinsiyet_yok_iki_satir_birlesim_disinda_isaret(
    taban, okuma_yap
):
    # ALT: E 9-57, K 7-28; 40 K için yüksek, E için normal → birleşimde normal
    o = okuma_yap(lab=[LabResult(test="ALT", deger=40, birim="U/L")])
    assert lab_isaretleri(taban, o) == []


# K69: IU/L artık çevrilebilir (≡ U/L); çevrilemeyen birim örneği nkat/L
def test_lab_bulgulari_cevrilemeyen_birim_kurali_olmayan_ilac_bulgu_yok(
    taban, okuma_yap
):
    o = okuma_yap(
        [("Glifor", 1000, 1)], lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]
    )
    assert _lab(taban, o)[1] == []


def test_lab_bulgulari_cevrilemeyen_birim_ilacsiz_okuma_bulgu_yok(taban, okuma_yap):
    assert (
        _lab(taban, okuma_yap(lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]))[1]
        == []
    )


def test_lab_bulgulari_cevrilemeyen_birim_kurali_olan_ilac_lab_kural_eksik(
    taban, okuma_yap
):
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]
    )
    isaretler, bulgular = _lab(taban, o)
    assert isaretler == []
    assert [(b.kontrol, b.ilaclar, b.eylem_kumesi) for b in bulgular] == [
        (CheckType.LAB, ["diklofenak"], [FindingAction.KURAL_EKSIK])
    ]


def _ayrik_cinsiyet_tablosu(taban):
    ayrik = OzardaTest(
        kod="ALT", birim="U/L", uretici_onerisi_ham=[],
        araliklar=[
            OzardaRange(cinsiyet="E", yas=None, alt=10, ust=20, tablo="Table 6", sayfa=1),
            OzardaRange(cinsiyet="K", yas=None, alt=30, ust=40, tablo="Table 6", sayfa=1),
        ],
    )  # fmt: skip
    return replace(taban, ozarda=taban.ozarda.model_copy(update={"testler": [ayrik]}))


def test_lab_isaretleri_cinsiyet_yok_ayrik_araliklarin_boslugu_isaretlenir(
    taban, okuma_yap
):
    t = _ayrik_cinsiyet_tablosu(taban)
    (i,) = lab_isaretleri(
        t, okuma_yap(lab=[LabResult(test="ALT", deger=25, birim="U/L")])
    )
    assert (i.test, i.deger) == ("ALT", 25)


def test_lab_isaretleri_cinsiyet_yok_iki_aralikdan_birinin_icinde_isaret_yok(
    taban, okuma_yap
):
    t = _ayrik_cinsiyet_tablosu(taban)
    assert (
        lab_isaretleri(t, okuma_yap(lab=[LabResult(test="ALT", deger=35, birim="U/L")]))
        == []
    )


def test_lab_bulgulari_cinsiyet_yok_ayrik_araliklar_ayri_denenir(taban, okuma_yap):
    t = _ayrik_cinsiyet_tablosu(taban)
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=90, birim="U/L")]
    )
    b = _lab(t, o)[1][0]  # E ÜSN 20 → 4,5 ≥ 3; K ÜSN 40 → 2,25
    assert set(b.eylem_kumesi) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_bulgulari_potasyum_usn_e_esit_kontrendikasyon_o7(taban, okuma_yap):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=4.9, birim="mmol/L")]
    )
    assert _lab(taban, o)[1][0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_lab_k69_iu_l_ile_u_l_ayni_birim_alt_karsilastirilir(taban, okuma_yap):
    # K69: enzim aktivitesinde IU/L ≡ U/L; birim farkı yüzünden KURAL_EKSIK çıkmaz
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=85, birim="IU/L")],
    )
    isaretler, bulgular = _lab(taban, o)
    assert [i.durum for i in isaretler] == ["YUKSEK"]  # ÜSN(E) 57
    assert bulgular[0].eylem_kumesi == [FindingAction.UYGUN]  # 85 < 3×57


@pytest.mark.parametrize(
    ("deger", "durum"), [(1.9, "YUKSEK"), (0.19, None), (110, None)]
)
def test_lab_k68_birimsiz_kre_mg_dl_sayilir_aralik_disi_cevrilmez(
    taban, okuma_yap, deger, durum
):
    o = okuma_yap(cinsiyet="K", lab=[LabResult(test="kre", deger=deger, birim=None)])
    assert [i.durum for i in lab_isaretleri(taban, o)] == ([durum] if durum else [])
