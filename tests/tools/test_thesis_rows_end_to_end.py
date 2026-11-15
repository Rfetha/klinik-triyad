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
_RENAL_NORMAL = dict(yas=50, cinsiyet="E", kreatinin=0.8, kreatinin_birim="mg/dL")  # noqa: C408


def _findings(output, check):
    return [b for b in output.bulgular if b.kontrol is check]


def _old_ek4d(rule_base):
    upper = rule_base.ek4d.ust.model_copy(update={"gecerlilik_son": date(2026, 4, 16)})
    return replace(rule_base, ek4d=rule_base.ek4d.model_copy(update={"ust": upper}))


def _with_specialty_row(rule_base, specialty):
    # SENTETİK satır: gerçek tabloda metformin için saf branş koşullu satır yok
    row = Ek4eRow(
        sira=0, bolum="sentetik", no="S1", ilac="Metformin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=[specialty], rapor_gerekli=None, ek_kosul=None,
        serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    e = Ek4eTable(ust=rule_base.ek4e.ust, kod_tanimlari={}, satirlar=[row])
    return replace(rule_base, ek4e=e)


# --- T1 ---
def test_t1_type_2_dm_glifor_approve(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], tani=["Tip 2 DM"], tani_icd10=["E11"], **_RENAL_NORMAL
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _findings(c, T.EK4D)] == [[FindingAction.UYGUN]]


def test_t1_ht_glifor_regulatory_mismatch(rule_base, make_reading):
    c = run_tools(
        make_reading([("Glifor", 1000, 2)], tani_icd10=["I10"], **_RENAL_NORMAL),
        rule_base,
    )
    assert decide(c.bulgular).etiket is K.MEVZUAT_UYUMSUZ
    assert [b.eylem_kumesi for b in _findings(c, T.EK4D)] == [
        [FindingAction.MEVZUAT_UYUMSUZ]
    ]


def test_t1_no_diagnosis_glifor_ask_icd10_missing(rule_base, make_reading):
    c = run_tools(make_reading([("Glifor", 1000, 2)], **_RENAL_NORMAL), rule_base)
    k = decide(c.bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))
    assert _findings(c, T.EK4D)[0].eksik_alanlar == ["tani_icd10"]


def test_t1_heart_failure_dapagliflozin_approve(rule_base, make_reading):
    o = make_reading(
        [("Forziga", 10, 1)], tani_icd10=["I50"], recete_tarihi=date(2026, 6, 15)
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _findings(c, T.EK4D)] == [[FindingAction.UYGUN]]


def test_t1_table_2025_12_defer(rule_base, make_reading):
    o = make_reading(
        [("Forziga", 10, 1)], tani_icd10=["I50"], recete_tarihi=date(2026, 6, 15)
    )
    c = run_tools(o, _old_ek4d(rule_base))
    assert decide(c.bulgular).etiket is K.DEVRET
    assert [b.eylem_kumesi for b in _findings(c, T.KAPSAM)] == [
        [FindingAction.KAPSAM_DISI]
    ]


# --- T2 ---
def test_t2_68_y_f_cre_2_1_glifor_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], yas=68, cinsiyet="K", kreatinin=2.1,
        kreatinin_birim="mg/dL", tani_icd10=["E11"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert c.bobrek.egfr.alt == pytest.approx(25.2, abs=0.1)
    assert any(
        b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]
        for b in _findings(c, T.BOBREK)
    )


def test_t2_72_y_m_cre_1_8_glifor_adjust_dose(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], yas=72, cinsiyet="E", kreatinin=1.8,
        kreatinin_birim="mg/dL", tani_icd10=["E11"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _findings(c, T.BOBREK)] == [
        [FindingAction.DOZ_SINIRI]
    ]


def test_t2_renal_normal_glifor_k63_approve_with_icd10_else_ask(
    rule_base, make_reading
):
    written = dict(bobrek_normal_yazili=True)  # noqa: C408
    c = run_tools(
        make_reading([("Glifor", 1000, 2)], tani_icd10=["E11"], **written), rule_base
    )
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert c.bobrek.egfr.alt >= 60 and c.bobrek.crcl.alt < 60  # K63: CrCl bilinmiyor
    k = decide(
        run_tools(make_reading([("Glifor", 1000, 2)], **written), rule_base).bulgular
    )
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))


def test_t2_neurontin_cre_0_7_compliant_approve(rule_base, make_reading):
    o = make_reading(
        [("Neurontin", 300, 1)], cinsiyet="E", kreatinin=0.7,
        kreatinin_birim="mg/dL", tani_icd10=["G40"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _findings(c, T.BOBREK)] == [[FindingAction.UYGUN]]


def test_t2_76_y_m_no_weight_ask_weight_missing(rule_base, make_reading):
    # Doz 1800 mg/gün: kiloya göre CrCl bandı sınırı aşıyor ya da aşmıyor; küçük dozda kilo gerekmez
    o = make_reading(
        [("Neurontin", 600, 3)], yas=76, cinsiyet="E", kreatinin=1.5,
        kreatinin_birim="mg/dL", tani_icd10=["G40"],
    )  # fmt: skip
    k = decide(run_tools(o, rule_base).bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_t2_potassium_aldactone_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", deger=5.9, birim="mmol/L")]
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert c.lab_isaretleri[0].durum == "YUKSEK"
    assert any(
        b.eylem_kumesi == [FindingAction.KONTRENDIKASYON] for b in _findings(c, T.LAB)
    )


def test_t2_alt_3_uln_above_diclofenac_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Voltaren", 75, 2)], cinsiyet="E",
        lab=[LabResult(test="ALT", deger=200, birim="U/L")],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert any(
        b.eylem_kumesi == [FindingAction.KONTRENDIKASYON] for b in _findings(c, T.LAB)
    )


def test_t2_na_low_flag_present_no_lab_finding(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], lab=[LabResult(test="Na", deger=120, birim="mmol/L")],
        tani_icd10=["E11"], **_RENAL_NORMAL,
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert [i.durum for i in c.lab_isaretleri] == ["DUSUK"]
    assert _findings(c, T.LAB) == []
    assert decide(c.bulgular).etiket is K.ONAYLA


def _antibiogram_reading(make_reading, drug, *results):
    # Plandan sapma: karar yalnız ANTIBIYOGRAM bulgularından verilir (_karar); fikstürde
    # siprofloksasin KÜB'ü yok, BOBREK KURAL_EKSIK ve EK4D tani_icd10 eksiği sonucu bulandırır.
    # recete_tarihi: EUCAST tablosu güncel (gecerlilik_son boş, K52); geçerlilik penceresi içinde kalır
    culture = CultureResult(
        etken="E. coli", numune="idrar",
        antibiyogram=[
            AntibiogramResult(antibiyotik=a, sonuc=s, mic=None) for a, s in results
        ],
    )  # fmt: skip
    return make_reading([drug], kultur=[culture], recete_tarihi=date(2026, 11, 1))


def _decision(output):
    return decide(_findings(output, T.ANTIBIYOGRAM))


def test_t2_antibiogram_cipro_r_contraindication(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "R"),
        ("nitrofurantoin", "S"),
    )
    c = run_tools(o, rule_base)
    assert _decision(c).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _findings(c, T.ANTIBIYOGRAM)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t2_antibiogram_cipro_i_adjust_dose(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading, ("Siprofloksasin", 500, 2), ("siprofloksasin", "I")
    )
    assert _decision(run_tools(o, rule_base)).etiket is K.DOZ_DUZELT


def test_t2_antibiogram_cipro_s_nitrofurantoin_s_warn(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "S"),
        ("nitrofurantoin", "S"),
    )
    assert _decision(run_tools(o, rule_base)).etiket is K.UYAR


def test_t2_antibiogram_cipro_not_tested_ask_culture_missing(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading, ("Siprofloksasin", 500, 2), ("nitrofurantoin", "S")
    )
    k = _decision(run_tools(o, rule_base))
    assert (k.etiket, k.eksik) == (K.SOR, ("kultur",))


# --- T3 ---
def test_t3_verapamil_colchicine_adjust_dose(rule_base, make_reading):
    c = run_tools(make_reading([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)]), rule_base)
    assert decide(c.bulgular).etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _findings(c, T.ETKILESIM)] == [
        [FindingAction.DOZ_SINIRI]
    ]


def test_t3_colchicine_clarithromycin_contraindication(rule_base, make_reading):
    c = run_tools(make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _findings(c, T.ETKILESIM)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t3_conflicting_severity_contraindication_conflict_record(
    rule_base, make_reading
):
    c = run_tools(make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), rule_base)
    (conflict,) = c.celiskiler
    assert (
        FindingAction.KONTRENDIKASYON in conflict.siddetler
        and len(conflict.siddetler) >= 2
    )
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON


def test_t3_arveles_voltaren_warn(rule_base, make_reading):
    c = run_tools(make_reading([("Arveles", 25, 2), ("Voltaren", 75, 2)]), rule_base)
    assert decide(c.bulgular).etiket is K.UYAR
    assert [b.eylem_kumesi for b in _findings(c, T.MUKERRER)] == [[FindingAction.UYAR]]


def test_t3_pregnant_warfarin_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Warfmadin", 5, 1)], yas=29, cinsiyet="K", gebelik=True, gebelik_hafta=10
    )
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _findings(c, T.GEBELIK)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t3_pregnancy_not_written_ask_pregnancy_missing(rule_base, make_reading):
    c = run_tools(
        make_reading([("Warfmadin", 5, 1)], yas=32, cinsiyet="K", tani_icd10=["I48"]),
        rule_base,
    )
    k = decide(c.bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("gebelik",))
    assert _findings(c, T.GEBELIK)


def test_t3_55_y_f_approve(rule_base, make_reading):
    # K66: AF (I48) varfarin → 4.3.3 yaprağının kendi ICD'si ile EK-4/D UYGUN
    o = make_reading([("Warfmadin", 5, 1)], yas=55, cinsiyet="K", tani_icd10=["I48"])
    assert decide(run_tools(o, rule_base).bulgular).etiket is K.ONAYLA


def test_t3_55_y_f_no_pregnancy_finding(rule_base, make_reading):
    o = make_reading([("Warfmadin", 5, 1)], yas=55, cinsiyet="K", tani_icd10=["I48"])
    assert _findings(run_tools(o, rule_base), T.GEBELIK) == []


def test_t3_penicillin_largopen_contraindication(rule_base, make_reading):
    c = run_tools(
        make_reading([("Largopen", 1000, 2)], alerjiler=["penisilin"]), rule_base
    )
    assert decide(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _findings(c, T.ALERJI)] == [
        [FindingAction.KONTRENDIKASYON]
    ]


def test_t3_no_allergy_no_allergy_finding(rule_base, make_reading):
    # K67: alerji yokluğu modelde: alerji yoksa liste boş, araç olumsuz metin ayrıştırmaz
    c = run_tools(make_reading([("Largopen", 1000, 2)], alerjiler=[]), rule_base)
    assert _findings(c, T.ALERJI) == []


def test_t3_78_y_f_af_beloc_warn(rule_base, make_reading):
    o = make_reading([("Beloc", 50, 1)], yas=78, cinsiyet="K", tani=["AF", "HT", "DM"])
    c = run_tools(o, rule_base)
    assert decide(c.bulgular).etiket is K.UYAR
    assert [b.eylem_kumesi for b in _findings(c, T.SKOR)] == [[FindingAction.UYAR]]


def test_t3_af_anticoagulant_has_bled_warn(rule_base, make_reading):
    o = make_reading(
        [("Warfmadin", 5, 1), ("Ibuprofen", 400, 3)], yas=80, cinsiyet="E",
        tani=["AF", "inme"], tani_icd10=["I48", "I63"], kreatinin=0.9,
        kreatinin_birim="mg/dL", kilo_kg=70,
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert [s.ad for s in c.skorlar] == ["HAS-BLED"]
    assert decide(c.bulgular).etiket is K.UYAR


def test_t3_af_component_missing_ask(rule_base, make_reading):
    c = run_tools(
        make_reading([("Beloc", 50, 1)], cinsiyet="K", tani=["AF"]), rule_base
    )
    k = decide(c.bulgular)
    assert k.etiket is K.SOR and "yas" in k.eksik
    assert any(b.eksik_alanlar for b in _findings(c, T.SKOR))


def test_t3_ek4e_specialty_regulatory_mismatch(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], tani_icd10=["E11"], hekim_brans="Dahiliye",
        **_RENAL_NORMAL,
    )  # fmt: skip
    c = run_tools(o, _with_specialty_row(rule_base, "endokrinoloji"))
    assert decide(c.bulgular).etiket is K.MEVZUAT_UYUMSUZ
    assert [b.eylem_kumesi for b in _findings(c, T.EK4E)] == [
        [FindingAction.MEVZUAT_UYUMSUZ]
    ]


def test_t3_no_rule_defer(rule_base, make_reading):
    c = run_tools(
        make_reading([("Nexium", 40, 1)], tani_icd10=["K21"], **_RENAL_NORMAL),
        rule_base,
    )
    assert decide(c.bulgular).etiket is K.DEVRET
    assert any(
        b.eylem_kumesi == [FindingAction.KURAL_EKSIK] for b in _findings(c, T.BOBREK)
    )


# --- çok bulgulu (K42) ---
def test_multi_finding_k42_adjust_dose_determining_renal(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        yas=72, cinsiyet="E", kreatinin=1.8, kreatinin_birim="mg/dL",
        tani_icd10=["I10"],
    )  # fmt: skip
    c = run_tools(o, rule_base)
    k = decide(c.bulgular)
    assert k.etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _findings(c, T.MUKERRER)] == [[FindingAction.UYAR]]
    assert any(
        b.eylem_kumesi == [FindingAction.MEVZUAT_UYUMSUZ] for b in _findings(c, T.EK4D)
    )
    assert k.belirleyen[0].kontrol is T.BOBREK
