import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.invariance import RenalRanges, renal_ranges
from rxlab.tools.rule_checks import renal_findings


def _bobrek(rule_base, reading, renal=None):
    resolver = IdentityResolver(rule_base)
    resolutions = [resolver.resolve(i) for i in reading.ilaclar]
    return renal_findings(rule_base, resolutions, renal or renal_ranges(reading))


def test_bobrek_bulgulari_t2_satir_1_egfr_25_metformin_kontrendikasyon(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Glifor", 1000, 2)],
        yas=68,
        cinsiyet="K",
        kreatinin=2.1,
        kreatinin_birim="mg/dL",
    )
    (b,) = _bobrek(rule_base, o)
    assert (b.kontrol, b.eylem_kumesi, b.eksik_alanlar) == (
        CheckType.BOBREK,
        [FindingAction.KONTRENDIKASYON],
        [],
    )
    assert "KÜB" in b.kaynak or "altin.json" in b.kaynak


def test_bobrek_bulgulari_t2_satir_2_egfr_40_doz_2000_doz_siniri(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)],
        yas=72,
        cinsiyet="E",
        kreatinin=1.8,
        kreatinin_birim="mg/dL",
    )
    assert _bobrek(rule_base, o)[0].eylem_kumesi == [FindingAction.DOZ_SINIRI]


def test_bobrek_bulgulari_t2_satir_2_ayni_vaka_doz_1000_uygun(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 1)],
        yas=72,
        cinsiyet="E",
        kreatinin=1.8,
        kreatinin_birim="mg/dL",
    )
    assert _bobrek(rule_base, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_bobrek_bulgulari_t2_satir_3_bobrek_normal_banda_girmez_uygun_k21(
    rule_base, okuma_yap
):
    o = okuma_yap([("Glifor", 1000, 2)], bobrek_normal_yazili=True)
    assert _bobrek(rule_base, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_bobrek_bulgulari_t2_satir_4_neurontin_yas_ve_guc_yok_hep_ayni_karar(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Neurontin", None, 1)], cinsiyet="E", kreatinin=0.7, kreatinin_birim="mg/dL"
    )
    (b,) = _bobrek(rule_base, o)
    assert b.eylem_kumesi == [FindingAction.UYGUN] and b.eksik_alanlar == []


def test_bobrek_bulgulari_t2_satir_5_kilo_yok_belirsiz_kume_kilo_eksik(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Neurontin", 300, 3)],
        yas=76,
        cinsiyet="E",
        kreatinin=1.5,
        kreatinin_birim="mg/dL",
    )
    (b,) = _bobrek(
        rule_base, o
    )  # CrCl 23,7-71,1; 900 mg/gün: [15,30) 600 aşılır, [30,50) 900 aşılmaz
    assert set(b.eylem_kumesi) == {
        FindingAction.DOZ_SINIRI,
        FindingAction.UYGUN,
    } and b.eksik_alanlar == ["kilo_kg"]


def test_bobrek_bulgulari_t2_satir_5_bant_asilmiyorsa_o_bandin_karari_k9(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Neurontin", 300, 1)],
        yas=76,
        cinsiyet="E",
        kreatinin=1.5,
        kreatinin_birim="mg/dL",
    )
    assert _bobrek(rule_base, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_bobrek_bulgulari_egfr_kurali_kilo_yok_kilo_eksik_sayilmaz(rule_base, okuma_yap):
    # metformin GFR kuralı: yaş 18-90 → eGFR hem <30 hem ≥60 olabilir; kilo eGFR'yi etkilemez
    o = okuma_yap(
        [("Glifor", 1000, 2)], cinsiyet="K", kreatinin=2.1, kreatinin_birim="mg/dL"
    )
    (b,) = _bobrek(rule_base, o)
    assert len(b.eylem_kumesi) > 1 and b.eksik_alanlar == ["yas"]


def test_bobrek_bulgulari_cinsiyet_yok_iki_aday_ayri_degerlendirilir(rule_base, okuma_yap):
    # kre 1,0, yaş 50: K eGFR ~ 68 (banda girmez), E eGFR ~ 94; elle iki aday: K 25, E 80
    o = okuma_yap([("Glifor", 1000, 1)], yas=50)
    a = RenalRanges(
        None, ((25.0, 25.0), (80.0, 80.0)), ((25.0, 25.0), (80.0, 80.0)), ("cinsiyet",)
    )
    (b,) = _bobrek(rule_base, o, a)
    assert set(b.eylem_kumesi) == {FindingAction.KONTRENDIKASYON, FindingAction.UYGUN}
    assert b.eksik_alanlar == ["cinsiyet"]


def test_bobrek_bulgulari_kub_kurali_olmayan_ilac_kural_eksik_k7(rule_base, okuma_yap):
    o = okuma_yap(
        [("Cipro", 500, 2)],
        yas=40,
        cinsiyet="E",
        kreatinin=1.0,
        kreatinin_birim="mg/dL",
    )
    assert [b.eylem_kumesi for b in _bobrek(rule_base, o)] == [[FindingAction.KURAL_EKSIK]]


def test_bobrek_bulgulari_bantsiz_kural_normal_maks_asimi_doz_siniri_d8(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Aldactone", 200, 3)],
        yas=50,
        cinsiyet="E",
        kreatinin=1.0,
        kreatinin_birim="mg/dL",
    )
    assert _bobrek(rule_base, o)[0].eylem_kumesi == [FindingAction.DOZ_SINIRI]  # 600 > 400


def test_bobrek_bulgulari_bandin_kapsamadigi_bolge_normal_maks_asimi_doz_siniri_d8(
    rule_base, okuma_yap
):
    o = okuma_yap(
        [("Glifor", 1000, 4)],
        yas=40,
        cinsiyet="E",
        kreatinin=0.7,
        kreatinin_birim="mg/dL",
    )
    assert _bobrek(rule_base, o)[0].eylem_kumesi == [
        FindingAction.DOZ_SINIRI
    ]  # eGFR >60 boşluk; 4000 > 3000


def test_bobrek_bulgulari_ust_sinir_dahil_degil_30_tam_ikinci_banda_girer(
    rule_base, okuma_yap
):
    a = RenalRanges(None, ((30.0, 30.0),), ((30.0, 30.0),), ())
    assert _bobrek(rule_base, okuma_yap([("Glifor", 1000, 1)]), a)[0].eylem_kumesi == [
        FindingAction.UYGUN
    ]


@pytest.mark.parametrize("egfr", [29.9, 30.0])
def test_bobrek_bulgulari_metformin_sinir_degeri_yarim_acik(rule_base, okuma_yap, egfr):
    a = RenalRanges(None, ((egfr, egfr),), ((egfr, egfr),), ())
    (b,) = _bobrek(rule_base, okuma_yap([("Glifor", 1000, 2)]), a)
    assert b.eylem_kumesi == (
        [FindingAction.KONTRENDIKASYON] if egfr < 30 else [FindingAction.DOZ_SINIRI]
    )


def test_bobrek_bulgulari_normal_yazili_kreatinin_yok_crcl_kurali_kesin_uygun_degil_k63(
    rule_base, okuma_yap
):
    o = okuma_yap([("Neurontin", 600, 3)], bobrek_normal_yazili=True)  # 1800 mg/gün
    (b,) = _bobrek(rule_base, o)
    assert len(b.eylem_kumesi) > 1 and "kreatinin" in b.eksik_alanlar
