"""Tezin T1 (5), T2 (8), T3 (14) satırları ve çok bulgulu vaka: okuma → run_tools → karar_ver.

Ad farkları (tez → test): Coumadin → Warfmadin, Verapamil → Isoptin (Ö2: kimlik tablosunda
yok / ATC belirsiz); Kolşisin → Kolsin. T3 etkileşim şiddetleri fikstürde örnek amaçlıdır
(tests/fixtures/kub/README.md); satırlar fikstür şiddetini sınar, klinik doğruluğu değil.
"""

from dataclasses import replace
from datetime import date

import pytest

from rxlab.contracts.ek4e import Ek4eRow, Ek4eTable
from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.reading import AntibiogramResult, CultureResult, LabResult
from rxlab.tools.tool_output import run_tools
from rxlab.verifier import decide

K = DecisionLabel
T = CheckType


# Plandan sapma: T1 notları yaş/cinsiyet/kreatinin vermez; metformin böbrek kuralı olduğundan
# araç kreatinin de ister (eksik) ve karar SOR'a döner. T1 satırları böbreği normal bir
# erişkinle kurulur (kullanıcıya soru: tez T1 notlarına böbrek bilgisi eklensin mi?).
_BOBREK_NORMAL = dict(yas=50, cinsiyet="E", kreatinin=0.8, kreatinin_birim="mg/dL")  # noqa: C408


def _bulgular(output, check):
    return [b for b in output.bulgular if b.kontrol is check]


def _eski_ek4d(rule_base):
    upper = rule_base.ek4d.ust.model_copy(update={"gecerlilik_son": date(2026, 4, 16)})
    return replace(rule_base, ek4d=rule_base.ek4d.model_copy(update={"ust": upper}))


def _brans_satirli(rule_base, specialty):
    # SENTETİK satır: gerçek tabloda metformin için saf branş koşullu satır yok
    row = Ek4eRow(
        sira=0, bolum="sentetik", no="S1", ilac="Metformin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=[specialty], rapor_gerekli=None, ek_kosul=None,
        serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    e = Ek4eTable(ust=rule_base.ek4e.ust, kod_tanimlari={}, satirlar=[row])
    return replace(rule_base, ek4e=e)


# --- T1 ---
def test_t1_tip_2_dm_glifor_onayla(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], tani=["Tip 2 DM"], tani_icd10=["E11"], **_BOBREK_NORMAL
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4D)] == [[FindingAction.UYGUN]]


def test_t1_ht_glifor_mevzuat_uyumsuz(rule_base, okuma_yap):
    c = run_tools(
        okuma_yap([("Glifor", 1000, 2)], tani_icd10=["I10"], **_BOBREK_NORMAL), rule_base
    )
    assert decide(c.bulgular).etiket is K.MEVZUAT_UYUMSUZ
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4D)] == [[FindingAction.MEVZUAT_UYUMSUZ]]


def test_t1_tani_yok_glifor_sor_icd10_eksik(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Glifor", 1000, 2)], **_BOBREK_NORMAL), rule_base)
    k = decide(c.bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))
    assert _bulgular(c, T.EK4D)[0].eksik_alanlar == ["tani_icd10"]


def test_t1_kalp_yetmezligi_dapagliflozin_onayla(rule_base, okuma_yap):
    o = okuma_yap(
        [("Forziga", 10, 1)], tani_icd10=["I50"], recete_tarihi=date(2026, 6, 15)
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4D)] == [[FindingAction.UYGUN]]


def test_t1_tablo_2025_12_devret(rule_base, okuma_yap):
    o = okuma_yap(
        [("Forziga", 10, 1)], tani_icd10=["I50"], recete_tarihi=date(2026, 6, 15)
    )
    c = run_tools(o, _eski_ek4d(rule_base))
    assert decide(c.bulgular).etiket is K.DEVRET
    assert [b.eylem_kumesi for b in _bulgular(c, T.KAPSAM)] == [[FindingAction.KAPSAM_DISI]]


# --- T2 ---
def test_t2_68_y_k_kre_2_1_glifor_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], yas=68, cinsiyet="K", kreatinin=2.1,
        kreatinin_birim="mg/dL", tani_icd10=["E11"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert c.bobrek.egfr.alt == pytest.approx(25.2, abs=0.1)
    assert any(
        b.eylem_kumesi == [FindingAction.KONTRENDIKASYON] for b in _bulgular(c, T.BOBREK)
    )


def test_t2_72_y_e_kre_1_8_glifor_doz_duzelt(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], yas=72, cinsiyet="E", kreatinin=1.8,
        kreatinin_birim="mg/dL", tani_icd10=["E11"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _bulgular(c, T.BOBREK)] == [[FindingAction.DOZ_SINIRI]]


def test_t2_bobrek_normal_glifor_k63_icd10_ile_onayla_yoksa_sor(rule_base, okuma_yap):
    written = dict(bobrek_normal_yazili=True)  # noqa: C408
    c = run_tools(okuma_yap([("Glifor", 1000, 2)], tani_icd10=["E11"], **written), rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert c.bobrek.egfr.alt >= 60 and c.bobrek.crcl.alt < 60  # K63: CrCl bilinmiyor
    k = decide(run_tools(okuma_yap([("Glifor", 1000, 2)], **written), rule_base).bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))


def test_t2_neurontin_kre_0_7_uygun_onayla(rule_base, okuma_yap):
    o = okuma_yap(
        [("Neurontin", 300, 1)], cinsiyet="E", kreatinin=0.7,
        kreatinin_birim="mg/dL", tani_icd10=["G40"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _bulgular(c, T.BOBREK)] == [[FindingAction.UYGUN]]


def test_t2_76_y_e_kilo_yok_sor_kilo_eksik(rule_base, okuma_yap):
    # Doz 1800 mg/gün: kiloya göre CrCl bandı sınırı aşıyor ya da aşmıyor; küçük dozda kilo gerekmez
    o = okuma_yap(
        [("Neurontin", 600, 3)], yas=76, cinsiyet="E", kreatinin=1.5,
        kreatinin_birim="mg/dL", tani_icd10=["G40"],
    )  # fmt: skip
    k = decide(run_tools(o, rule_base).bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_t2_potasyum_aldactone_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=5.9, birim="mmol/L")]
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert c.lab_isaretleri[0].durum == "YUKSEK"
    assert any(b.eylem_kumesi == [FindingAction.KONTRENDIKASYON] for b in _bulgular(c, T.LAB))


def test_t2_alt_3_usn_ustu_diklofenak_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)], cinsiyet="E",
        lab=[LabResult(test="ALT", deger=200, birim="U/L")],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert any(b.eylem_kumesi == [FindingAction.KONTRENDIKASYON] for b in _bulgular(c, T.LAB))


def test_t2_na_dusuk_isaret_var_lab_bulgusu_yok(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], lab=[LabResult(test="Na", deger=120, birim="mmol/L")],
        tani_icd10=["E11"], **_BOBREK_NORMAL,
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert [i.durum for i in c.lab_isaretleri] == ["DUSUK"]
    assert _bulgular(c, T.LAB) == []
    assert decide(c.bulgular).etiket is K.ONAYLA


def _antibiyogram_okuma(okuma_yap, drug, *results):
    # Plandan sapma: karar yalnız ANTIBIYOGRAM bulgularından verilir (_karar); fikstürde
    # siprofloksasin KÜB'ü yok, BOBREK KURAL_EKSIK ve EK4D tani_icd10 eksiği sonucu bulandırır.
    # recete_tarihi: EUCAST tablosu güncel (gecerlilik_son boş, K52); geçerlilik penceresi içinde kalır
    culture = CultureResult(
        etken="E. coli", numune="idrar",
        antibiyogram=[
            AntibiogramResult(antibiyotik=a, sonuc=s, mic=None) for a, s in results
        ],
    )  # fmt: skip
    return okuma_yap([drug], kultur=[culture], recete_tarihi=date(2026, 11, 1))


def _karar(output):
    return decide(_bulgular(output, T.ANTIBIYOGRAM))


def test_t2_antibiyogram_cipro_r_kontrendikasyon(rule_base, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "R"),
        ("nitrofurantoin", "S"),
    )
    c = run_tools(o, rule_base)
    assert _karar(c).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.ANTIBIYOGRAM)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t2_antibiyogram_cipro_i_doz_duzelt(rule_base, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap, ("Siprofloksasin", 500, 2), ("siprofloksasin", "I")
    )
    assert _karar(run_tools(o, rule_base)).etiket is K.DOZ_DUZELT


def test_t2_antibiyogram_cipro_s_nitrofurantoin_s_uyar(rule_base, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "S"),
        ("nitrofurantoin", "S"),
    )
    assert _karar(run_tools(o, rule_base)).etiket is K.UYAR


def test_t2_antibiyogram_cipro_test_edilmemis_sor_kultur_eksik(rule_base, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap, ("Siprofloksasin", 500, 2), ("nitrofurantoin", "S")
    )
    k = _karar(run_tools(o, rule_base))
    assert (k.etiket, k.eksik) == (K.SOR, ("kultur",))


# --- T3 ---
def test_t3_verapamil_kolsisin_doz_duzelt(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)]), rule_base)
    assert decide(c.bulgular).etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _bulgular(c, T.ETKILESIM)] == [[FindingAction.DOZ_SINIRI]]


def test_t3_kolsisin_klaritromisin_kontrendikasyon(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.ETKILESIM)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t3_celisen_siddet_kontrendikasyon_celiski_kaydi(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), rule_base)
    (conflict,) = c.celiskiler
    assert FindingAction.KONTRENDIKASYON in conflict.siddetler and len(conflict.siddetler) >= 2
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON


def test_t3_arveles_voltaren_uyar(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Arveles", 25, 2), ("Voltaren", 75, 2)]), rule_base)
    assert decide(c.bulgular).etiket is K.UYAR
    assert [b.eylem_kumesi for b in _bulgular(c, T.MUKERRER)] == [[FindingAction.UYAR]]


def test_t3_gebe_varfarin_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1)], yas=29, cinsiyet="K", gebelik=True, gebelik_hafta=10
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.GEBELIK)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t3_gebelik_yazilmamis_sor_gebelik_eksik(rule_base, okuma_yap):
    c = run_tools(
        okuma_yap([("Warfmadin", 5, 1)], yas=32, cinsiyet="K", tani_icd10=["I48"]),
        rule_base,
    )
    k = decide(c.bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("gebelik",))
    assert _bulgular(c, T.GEBELIK)


def test_t3_55_y_k_onayla(rule_base, okuma_yap):
    # K66: AF (I48) varfarin → 4.3.3 yaprağının kendi ICD'si ile EK-4/D UYGUN
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K", tani_icd10=["I48"])
    assert decide(run_tools(o, rule_base).bulgular).etiket is K.ONAYLA


def test_t3_55_y_k_gebelik_bulgusu_yok(rule_base, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K", tani_icd10=["I48"])
    assert _bulgular(run_tools(o, rule_base), T.GEBELIK) == []


def test_t3_penisilin_largopen_kontrendikasyon(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Largopen", 1000, 2)], alerjiler=["penisilin"]), rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.ALERJI)] == [[FindingAction.KONTRENDIKASYON]]


def test_t3_alerji_yok_alerji_bulgusu_yok(rule_base, okuma_yap):
    # K67: alerji yokluğu modelde: alerji yoksa liste boş, araç olumsuz metin ayrıştırmaz
    c = run_tools(okuma_yap([("Largopen", 1000, 2)], alerjiler=[]), rule_base)
    assert _bulgular(c, T.ALERJI) == []


def test_t3_78_y_k_af_beloc_uyar(rule_base, okuma_yap):
    o = okuma_yap([("Beloc", 50, 1)], yas=78, cinsiyet="K", tani=["AF", "HT", "DM"])
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.UYAR
    assert [b.eylem_kumesi for b in _bulgular(c, T.SKOR)] == [[FindingAction.UYAR]]


def test_t3_af_antikoagulan_has_bled_uyar(rule_base, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1), ("Ibuprofen", 400, 3)], yas=80, cinsiyet="E",
        tani=["AF", "inme"], tani_icd10=["I48", "I63"], kreatinin=0.9,
        kreatinin_birim="mg/dL", kilo_kg=70,
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert [s.ad for s in c.skorlar] == ["HAS-BLED"]
    assert decide(c.bulgular).etiket is K.UYAR


def test_t3_af_bilesen_eksik_sor(rule_base, okuma_yap):
    c = run_tools(okuma_yap([("Beloc", 50, 1)], cinsiyet="K", tani=["AF"]), rule_base)
    k = decide(c.bulgular)
    assert k.etiket is K.SOR and "yas" in k.eksik
    assert any(b.eksik_alanlar for b in _bulgular(c, T.SKOR))


def test_t3_ek4e_brans_mevzuat_uyumsuz(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], tani_icd10=["E11"], hekim_brans="Dahiliye",
        **_BOBREK_NORMAL,
    )  # fmt: skip
    c = run_tools(o, _brans_satirli(rule_base, "endokrinoloji"))
    assert decide(c.bulgular).etiket is K.MEVZUAT_UYUMSUZ
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4E)] == [[FindingAction.MEVZUAT_UYUMSUZ]]


def test_t3_kural_yok_devret(rule_base, okuma_yap):
    c = run_tools(
        okuma_yap([("Nexium", 40, 1)], tani_icd10=["K21"], **_BOBREK_NORMAL), rule_base
    )
    assert decide(c.bulgular).etiket is K.DEVRET
    assert any(b.eylem_kumesi == [FindingAction.KURAL_EKSIK] for b in _bulgular(c, T.BOBREK))


# --- çok bulgulu (K42) ---
def test_cok_bulgulu_k42_doz_duzelt_belirleyen_bobrek(rule_base, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        yas=72, cinsiyet="E", kreatinin=1.8, kreatinin_birim="mg/dL",
        tani_icd10=["I10"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    k = decide(c.bulgular)
    assert k.etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _bulgular(c, T.MUKERRER)] == [[FindingAction.UYAR]]
    assert any(b.eylem_kumesi == [FindingAction.MEVZUAT_UYUMSUZ] for b in _bulgular(c, T.EK4D))
    assert k.belirleyen[0].kontrol is T.BOBREK
