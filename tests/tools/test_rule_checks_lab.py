from dataclasses import replace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.ozarda import OzardaRange, OzardaTest
from rxlab.contracts.reading import LabResult
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_checks import lab_findings, lab_flags


def _lab(rule_base, reading):
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.ilaclar]
    return lab_flags(rule_base, reading), lab_findings(rule_base, reading, resolutions)


def test_lab_t2_satir_6_potasyum_5_9_aldactone_isaret_ve_kontrendikasyon(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=5.9, birim="mmol/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert [(i.test, i.durum, i.ust_sinir) for i in flags] == [("K", "YUKSEK", 4.9)]
    assert [(b.kontrol, b.eylem_kumesi) for b in findings] == [
        (CheckType.LAB, [FindingAction.KONTRENDIKASYON])
    ]


def test_lab_t2_satir_7_alt_3_usn_ustu_diklofenak_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=200, birim="U/L")],
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [
        FindingAction.KONTRENDIKASYON
    ]  # ÜSN(E) 57, 3×57=171


def test_lab_t2_satir_7_alt_esik_altinda_uygun(rule_base, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=100, birim="U/L")],
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [FindingAction.UYGUN]


def test_lab_alt_usn_sinir_degeri_dahil_tam_3_kat_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=171, birim="U/L")],
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_lab_alt_cinsiyet_yok_belirsiz_kume_cinsiyet_eksik(rule_base, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=100, birim="U/L")]
    )
    b = _lab(rule_base, o)[1][0]  # K ÜSN 28 → 3,57; E ÜSN 57 → 1,75
    assert set(b.eylem_kumesi) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_t2_satir_8_na_dusuk_kubde_na_esigi_yok_yalniz_isaret_k39(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 1)], lab=[LabResult(test="Na", deger=128, birim="mmol/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert [(i.test, i.durum) for i in flags] == [
        ("Na", "DUSUK")
    ] and findings == []


def test_lab_isaretleri_birimsiz_ve_meq_degerler_kabul_edilir(rule_base, okuma_yap):
    o = okuma_yap(
        lab=[
            LabResult(test="POTASYUM", deger=5.4, birim="mEq/L"),
            LabResult(test="K", deger=3.0, birim=None),
        ]
    )
    assert [i.durum for i in lab_flags(rule_base, o)] == ["YUKSEK", "DUSUK"]


def test_lab_isaretleri_ozardada_olmayan_test_isaret_uretmez(rule_base, okuma_yap):
    assert (
        lab_flags(
            rule_base, okuma_yap(lab=[LabResult(test="CRP", deger=50, birim="mg/L")])
        )
        == []
    )


def test_lab_isaretleri_mikro_isareti_iki_yazim_ayni_birim_r3(rule_base, okuma_yap):
    # Özarda CRE birimi μ (U+03BC); Reading µ (U+00B5)
    assert "μ" in next(t.birim for t in rule_base.ozarda.testler if t.kod == "CRE")
    o = okuma_yap(cinsiyet="K", lab=[LabResult(test="Kre", deger=120, birim="µmol/L")])
    (i,) = lab_flags(rule_base, o)
    assert (i.test, i.durum, i.deger, i.birim) == ("CRE", "YUKSEK", 120, "µmol/L")


def test_lab_isaretleri_mg_dl_kreatinin_umol_e_cevrilir(rule_base, okuma_yap):
    o = okuma_yap(
        cinsiyet="K", lab=[LabResult(test="Kreatinin", deger=2.0, birim="mg/dL")]
    )
    (i,) = lab_flags(rule_base, o)
    assert i.deger == 2.0 * 88.4 and i.durum == "YUKSEK"


def test_lab_isaretleri_cinsiyet_yok_iki_satir_birlesim_disinda_isaret(
    rule_base, okuma_yap
):
    # ALT: E 9-57, K 7-28; 40 K için yüksek, E için normal → birleşimde normal
    o = okuma_yap(lab=[LabResult(test="ALT", deger=40, birim="U/L")])
    assert lab_flags(rule_base, o) == []


# K69: IU/L artık çevrilebilir (≡ U/L); çevrilemeyen birim örneği nkat/L
def test_lab_bulgulari_cevrilemeyen_birim_kurali_olmayan_ilac_bulgu_yok(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Glifor", 1000, 1)], lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]
    )
    assert _lab(rule_base, o)[1] == []


def test_lab_bulgulari_cevrilemeyen_birim_ilacsiz_okuma_bulgu_yok(rule_base, okuma_yap):
    assert (
        _lab(rule_base, okuma_yap(lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]))[1]
        == []
    )


def test_lab_bulgulari_cevrilemeyen_birim_kurali_olan_ilac_lab_kural_eksik(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=40, birim="nkat/L")]
    )
    flags, findings = _lab(rule_base, o)
    assert flags == []
    assert [(b.kontrol, b.ilaclar, b.eylem_kumesi) for b in findings] == [
        (CheckType.LAB, ["diklofenak"], [FindingAction.KURAL_EKSIK])
    ]


def _ayrik_cinsiyet_tablosu(rule_base):
    ayrik = OzardaTest(
        kod="ALT", birim="U/L", uretici_onerisi_ham=[],
        araliklar=[
            OzardaRange(cinsiyet="E", yas=None, alt=10, ust=20, tablo="Table 6", sayfa=1),
            OzardaRange(cinsiyet="K", yas=None, alt=30, ust=40, tablo="Table 6", sayfa=1),
        ],
    )  # fmt: skip
    return replace(rule_base, ozarda=rule_base.ozarda.model_copy(update={"testler": [ayrik]}))


def test_lab_isaretleri_cinsiyet_yok_ayrik_araliklarin_boslugu_isaretlenir(
    rule_base, okuma_yap
):
    t = _ayrik_cinsiyet_tablosu(rule_base)
    (i,) = lab_flags(
        t, okuma_yap(lab=[LabResult(test="ALT", deger=25, birim="U/L")])
    )
    assert (i.test, i.deger) == ("ALT", 25)


def test_lab_isaretleri_cinsiyet_yok_iki_aralikdan_birinin_icinde_isaret_yok(
    rule_base, okuma_yap
):
    t = _ayrik_cinsiyet_tablosu(rule_base)
    assert (
        lab_flags(t, okuma_yap(lab=[LabResult(test="ALT", deger=35, birim="U/L")]))
        == []
    )


def test_lab_bulgulari_cinsiyet_yok_ayrik_araliklar_ayri_denenir(rule_base, okuma_yap):
    t = _ayrik_cinsiyet_tablosu(rule_base)
    o = okuma_yap(
        [("Voltaren", 75, 2)], lab=[LabResult(test="ALT", deger=90, birim="U/L")]
    )
    b = _lab(t, o)[1][0]  # E ÜSN 20 → 4,5 ≥ 3; K ÜSN 40 → 2,25
    assert set(b.eylem_kumesi) == {
        FindingAction.KONTRENDIKASYON,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["cinsiyet"]


def test_lab_bulgulari_potasyum_usn_e_esit_kontrendikasyon_o7(rule_base, okuma_yap):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=4.9, birim="mmol/L")]
    )
    assert _lab(rule_base, o)[1][0].eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_lab_k69_iu_l_ile_u_l_ayni_birim_alt_karsilastirilir(rule_base, okuma_yap):
    # K69: enzim aktivitesinde IU/L ≡ U/L; birim farkı yüzünden KURAL_EKSIK çıkmaz
    o = okuma_yap(
        [("Voltaren", 75, 2)],
        cinsiyet="E",
        lab=[LabResult(test="ALT", deger=85, birim="IU/L")],
    )
    flags, findings = _lab(rule_base, o)
    assert [i.durum for i in flags] == ["YUKSEK"]  # ÜSN(E) 57
    assert findings[0].eylem_kumesi == [FindingAction.UYGUN]  # 85 < 3×57


@pytest.mark.parametrize(
    ("value", "status"), [(1.9, "YUKSEK"), (0.19, None), (110, None)]
)
def test_lab_k68_birimsiz_kre_mg_dl_sayilir_aralik_disi_cevrilmez(
    rule_base, okuma_yap, value, status
):
    o = okuma_yap(cinsiyet="K", lab=[LabResult(test="kre", deger=value, birim=None)])
    assert [i.durum for i in lab_flags(rule_base, o)] == ([status] if status else [])
