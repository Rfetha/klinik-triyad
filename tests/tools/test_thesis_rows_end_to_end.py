"""Tezin T1 (5), T2 (8), T3 (14) satırları ve çok bulgulu vaka: okuma → run_checks → karar_ver.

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
from rxlab.tools.tool_output import run_checks
from rxlab.verifier import decide

K = DecisionLabel
T = CheckType


@pytest.fixture(params=["fixture", "real"])
def rule_base(request, rule_base, real_rule_base):
    """Her tez satırı hem KÜB fikstürüyle hem onaylı gerçek tabanla koşar (9.10).

    Gerçek tabanda geçmeyen satırlar FIXTURE_SPECIFIC'te gerekçesiyle işaretlidir (strict xfail):
    beklenti tezin örnek eşiğine/varsayımına özgüdür, gevşetilmez (CLAUDE.md kural 3).
    """
    if request.param == "real":
        if reason := FIXTURE_SPECIFIC.get(request.node.originalname):
            request.applymarker(pytest.mark.xfail(strict=True, reason=reason))
        return real_rule_base
    return rule_base


FIXTURE_SPECIFIC: dict[str, str] = {
    "test_t1_heart_failure_dapagliflozin_approve": (
        "Tez: APPROVE; gerçek: ASK (eksik creatinine). Gerçek KÜB böbrek bandı (dapagliflozin GFR<25 WARN, KÜB §4.2 s.2: 'GFR < 25 mL/dak olan hastalarda dapagliflozin tedavisine başlanması önerilmez') hasta kreatinini/kilosu ister; tez satırı böbrek verisi vermez, karar ASK. Beklenti fikstürün bandsız kuralına özgü."
    ),
    "test_t2_alt_3_uln_above_diclofenac_contraindication": (
        "Tez: CONTRAINDICATED (ALT > 3 x ÜSN); gerçek diklofenak KÜB'ünde lab kuralı yok (lab=[]; ALT eşiği tezin örnek eşiği, CLAUDE.md kural 3) ve GFR bandı (KÜB §4.2 s.3 'Hafif ila orta şiddette böbrek yetmezliği ... dikkat') kreatinin ister: gerçek karar ASK."
    ),
    "test_t2_antibiogram_cipro_r_contraindication": (
        "Gerçek tabanda siprofloksasin KÜB'ü var (CrCl <30 DOSE_LIMIT 500 mg, 30-61 WARN); fikstürde yoktu. Kök etken 'siprofloksasin' artık bilindiğinden göz damlası ürünleri (S01AE03: SIPROGUT, SIPLONE, FLOXIMED) ad çözümünde tablet (J01MA02) ile aynı kökü paylaşır: IDENTITY RULE_MISSING 'ilaç adı belirsiz: ATC [J01MA02, S01AE03]', etken çözülmez, ANTIBIYOGRAM bulgusu üretilmez. Test fikstürün 'siprofloksasin KÜB yok' varsayımına özgü."
    ),
    "test_t2_antibiogram_cipro_i_adjust_dose": (
        "Gerçek tabanda siprofloksasin KÜB'ü var (CrCl <30 DOSE_LIMIT 500 mg, 30-61 WARN); fikstürde yoktu. Kök etken 'siprofloksasin' artık bilindiğinden göz damlası ürünleri (S01AE03: SIPROGUT, SIPLONE, FLOXIMED) ad çözümünde tablet (J01MA02) ile aynı kökü paylaşır: IDENTITY RULE_MISSING 'ilaç adı belirsiz: ATC [J01MA02, S01AE03]', etken çözülmez, ANTIBIYOGRAM bulgusu üretilmez. Test fikstürün 'siprofloksasin KÜB yok' varsayımına özgü."
    ),
    "test_t2_antibiogram_cipro_s_nitrofurantoin_s_warn": (
        "Gerçek tabanda siprofloksasin KÜB'ü var (CrCl <30 DOSE_LIMIT 500 mg, 30-61 WARN); fikstürde yoktu. Kök etken 'siprofloksasin' artık bilindiğinden göz damlası ürünleri (S01AE03: SIPROGUT, SIPLONE, FLOXIMED) ad çözümünde tablet (J01MA02) ile aynı kökü paylaşır: IDENTITY RULE_MISSING 'ilaç adı belirsiz: ATC [J01MA02, S01AE03]', etken çözülmez, ANTIBIYOGRAM bulgusu üretilmez. Test fikstürün 'siprofloksasin KÜB yok' varsayımına özgü."
    ),
    "test_t2_antibiogram_cipro_not_tested_ask_culture_missing": (
        "Gerçek tabanda siprofloksasin KÜB'ü var (CrCl <30 DOSE_LIMIT 500 mg, 30-61 WARN); fikstürde yoktu. Kök etken 'siprofloksasin' artık bilindiğinden göz damlası ürünleri (S01AE03: SIPROGUT, SIPLONE, FLOXIMED) ad çözümünde tablet (J01MA02) ile aynı kökü paylaşır: IDENTITY RULE_MISSING 'ilaç adı belirsiz: ATC [J01MA02, S01AE03]', etken çözülmez, ANTIBIYOGRAM bulgusu üretilmez. Test fikstürün 'siprofloksasin KÜB yok' varsayımına özgü."
    ),
    "test_t3_verapamil_colchicine_adjust_dose": (
        "Tez: ADJUST_DOSE; gerçek: ASK (creatinine, diagnosis_icd10). Verapamil-kolşisin DOSE_LIMIT etkileşimi gerçek KÜB'de de var (kolşisin KÜB §4.5 s.6). Gerçek KÜB böbrek bandı (kolşisin CrCl<10 CONTRAINDICATED, 10-51 DOSE_LIMIT 3 mg; KÜB §4.2 s.2 'kreatin klerensi 10-50 mL/dak') hasta kreatinini/kilosu ister; tez satırı böbrek verisi vermez, karar ASK. Beklenti fikstürün bandsız kuralına özgü."
    ),
    "test_t3_arveles_voltaren_warn": (
        "Tez: WARN; gerçek: ASK (eksik creatinine). Gerçek KÜB böbrek bandı (deksketoprofen CrCl<60 CONTRAINDICATED, 60-90 DOSE_LIMIT 50 mg; KÜB §4.2 s.2 'kreatinin klerensi ≤59 ml/dak kullanılmamalıdır') hasta kreatinini/kilosu ister; tez satırı böbrek verisi vermez, karar ASK. Beklenti fikstürün bandsız kuralına özgü."
    ),
    "test_multi_finding_k42_adjust_dose_determining_renal": (
        "Tez: ADJUST_DOSE; gerçek: ASK (eksik weight_kg, CrCl için kilo). Gerçek KÜB böbrek bandı (deksketoprofen CrCl bandı, KÜB §4.2 s.2) hasta kreatinini/kilosu ister; tez satırı böbrek verisi vermez, karar ASK. Beklenti fikstürün bandsız kuralına özgü."
    ),
}

# Plandan sapma: T1 notları yaş/cinsiyet/kreatinin vermez; metformin böbrek kuralı olduğundan
# araç kreatinin de ister (eksik) ve karar ASK'a döner. T1 satırları böbreği normal bir
# erişkinle kurulur (kullanıcıya soru: tez T1 notlarına böbrek bilgisi eklensin mi?).
_RENAL_NORMAL = dict(age=50, sex="E", creatinine=0.8, creatinine_unit="mg/dL")  # noqa: C408


def _findings(output, check):
    return [b for b in output.findings if b.check is check]


def _old_ek4d(rule_base):
    upper = rule_base.ek4d.meta.model_copy(update={"valid_until": date(2026, 4, 16)})
    return replace(rule_base, ek4d=rule_base.ek4d.model_copy(update={"meta": upper}))


def _with_specialty_row(rule_base, specialty):
    # SENTETİK satır: gerçek tabloda metformin için saf branş koşullu satır yok
    row = Ek4eRow(
        index=0, section="sentetik", no="S1", drug="Metformin", raw_rule="x", rule="x",
        valid=True, codes=[], specialties=[specialty], report_required=None, extra_condition=None,
        free_text=True, defer=False, structured_on=date(2026, 11, 14),
    )  # fmt: skip
    e = Ek4eTable(meta=rule_base.ek4e.meta, code_definitions={}, rows=[row])
    return replace(rule_base, ek4e=e)


# --- T1 ---
def test_t1_type_2_dm_glifor_approve(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)],
        diagnosis=["Tip 2 DM"],
        diagnosis_icd10=["E11"],
        **_RENAL_NORMAL,
    )
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.APPROVE
    assert [b.action_set for b in _findings(c, T.EK4D)] == [[FindingAction.NO_ISSUE]]


def test_t1_ht_glifor_regulatory_mismatch(rule_base, make_reading):
    c = run_checks(
        make_reading([("Glifor", 1000, 2)], diagnosis_icd10=["I10"], **_RENAL_NORMAL),
        rule_base,
    )
    assert decide(c.findings).label is K.REGULATORY_MISMATCH
    assert [b.action_set for b in _findings(c, T.EK4D)] == [
        [FindingAction.REGULATORY_MISMATCH]
    ]


def test_t1_no_diagnosis_glifor_ask_icd10_missing(rule_base, make_reading):
    c = run_checks(make_reading([("Glifor", 1000, 2)], **_RENAL_NORMAL), rule_base)
    k = decide(c.findings)
    assert (k.label, k.missing) == (K.ASK, ("diagnosis_icd10",))
    assert _findings(c, T.EK4D)[0].missing_fields == ["diagnosis_icd10"]


def test_t1_heart_failure_dapagliflozin_approve(rule_base, make_reading):
    o = make_reading(
        [("Forziga", 10, 1)],
        diagnosis_icd10=["I50"],
        prescription_date=date(2026, 6, 15),
    )
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.APPROVE
    assert [b.action_set for b in _findings(c, T.EK4D)] == [[FindingAction.NO_ISSUE]]


def test_t1_table_2025_12_defer(rule_base, make_reading):
    o = make_reading(
        [("Forziga", 10, 1)],
        diagnosis_icd10=["I50"],
        prescription_date=date(2026, 6, 15),
    )
    c = run_checks(o, _old_ek4d(rule_base))
    assert decide(c.findings).label is K.DEFER
    assert [b.action_set for b in _findings(c, T.SCOPE)] == [
        [FindingAction.OUT_OF_SCOPE]
    ]


# --- T2 ---
def test_t2_68_y_f_cre_2_1_glifor_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], age=68, sex="K", creatinine=2.1,
        creatinine_unit="mg/dL", diagnosis_icd10=["E11"],
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.CONTRAINDICATED
    assert c.renal.egfr.lower == pytest.approx(25.2, abs=0.1)
    assert any(
        b.action_set == [FindingAction.CONTRAINDICATED] for b in _findings(c, T.RENAL)
    )


def test_t2_72_y_m_cre_1_8_glifor_adjust_dose(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], age=72, sex="E", creatinine=1.8,
        creatinine_unit="mg/dL", diagnosis_icd10=["E11"],
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.ADJUST_DOSE
    assert [b.action_set for b in _findings(c, T.RENAL)] == [[FindingAction.DOSE_LIMIT]]


def test_t2_renal_normal_glifor_k63_approve_with_icd10_else_ask(
    rule_base, make_reading
):
    written = dict(renal_normal_stated=True)  # noqa: C408
    c = run_checks(
        make_reading([("Glifor", 1000, 2)], diagnosis_icd10=["E11"], **written),
        rule_base,
    )
    assert decide(c.findings).label is K.APPROVE
    assert c.renal.egfr.lower >= 60 and c.renal.crcl.lower < 60  # K63: CrCl bilinmiyor
    k = decide(
        run_checks(make_reading([("Glifor", 1000, 2)], **written), rule_base).findings
    )
    assert (k.label, k.missing) == (K.ASK, ("diagnosis_icd10",))


def test_t2_neurontin_cre_0_7_compliant_approve(rule_base, make_reading):
    o = make_reading(
        [("Neurontin", 300, 1)], sex="E", creatinine=0.7,
        creatinine_unit="mg/dL", diagnosis_icd10=["G40"],
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.APPROVE
    assert [b.action_set for b in _findings(c, T.RENAL)] == [[FindingAction.NO_ISSUE]]


def test_t2_76_y_m_no_weight_ask_weight_missing(rule_base, make_reading):
    # Doz 1800 mg/gün: kiloya göre CrCl bandı sınırı aşıyor ya da aşmıyor; küçük dozda kilo gerekmez
    o = make_reading(
        [("Neurontin", 600, 3)], age=76, sex="E", creatinine=1.5,
        creatinine_unit="mg/dL", diagnosis_icd10=["G40"],
    )  # fmt: skip
    k = decide(run_checks(o, rule_base).findings)
    assert (k.label, k.missing) == (K.ASK, ("weight_kg",))


def test_t2_potassium_aldactone_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Aldactone", 25, 1)], lab=[LabResult(test="K", value=5.9, unit="mmol/L")]
    )
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.CONTRAINDICATED
    assert c.lab_flags[0].status == "HIGH"
    assert any(
        b.action_set == [FindingAction.CONTRAINDICATED] for b in _findings(c, T.LAB)
    )


def test_t2_alt_3_uln_above_diclofenac_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Voltaren", 75, 2)], sex="E",
        lab=[LabResult(test="ALT", value=200, unit="U/L")],
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.CONTRAINDICATED
    assert any(
        b.action_set == [FindingAction.CONTRAINDICATED] for b in _findings(c, T.LAB)
    )


def test_t2_na_low_flag_present_no_lab_finding(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], lab=[LabResult(test="Na", value=120, unit="mmol/L")],
        diagnosis_icd10=["E11"], **_RENAL_NORMAL,
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert [i.status for i in c.lab_flags] == ["LOW"]
    assert _findings(c, T.LAB) == []
    assert decide(c.findings).label is K.APPROVE


def _antibiogram_reading(make_reading, drug, *results):
    # Plandan sapma: karar yalnız ANTIBIOGRAM bulgularından verilir (_karar); fikstürde
    # siprofloksasin KÜB'ü yok, RENAL RULE_MISSING ve EK4D tani_icd10 eksiği sonucu bulandırır.
    # recete_tarihi: EUCAST tablosu güncel (gecerlilik_son boş, K52); geçerlilik penceresi içinde kalır
    culture = CultureResult(
        organism="E. coli", specimen="idrar",
        antibiogram=[
            AntibiogramResult(antibiotic=a, result=s, mic=None) for a, s in results
        ],
    )  # fmt: skip
    return make_reading([drug], culture=[culture], prescription_date=date(2026, 11, 1))


def _decision(output):
    return decide(_findings(output, T.ANTIBIOGRAM))


def test_t2_antibiogram_cipro_r_contraindication(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "R"),
        ("nitrofurantoin", "S"),
    )
    c = run_checks(o, rule_base)
    assert _decision(c).label is K.CONTRAINDICATED
    assert [b.action_set for b in _findings(c, T.ANTIBIOGRAM)] == [
        [FindingAction.CONTRAINDICATED]
    ]


def test_t2_antibiogram_cipro_i_adjust_dose(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading, ("Siprofloksasin", 500, 2), ("siprofloksasin", "I")
    )
    assert _decision(run_checks(o, rule_base)).label is K.ADJUST_DOSE


def test_t2_antibiogram_cipro_s_nitrofurantoin_s_warn(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "S"),
        ("nitrofurantoin", "S"),
    )
    assert _decision(run_checks(o, rule_base)).label is K.WARN


def test_t2_antibiogram_cipro_not_tested_ask_culture_missing(rule_base, make_reading):
    o = _antibiogram_reading(
        make_reading, ("Siprofloksasin", 500, 2), ("nitrofurantoin", "S")
    )
    k = _decision(run_checks(o, rule_base))
    assert (k.label, k.missing) == (K.ASK, ("culture",))


# --- T3 ---
def test_t3_verapamil_colchicine_adjust_dose(rule_base, make_reading):
    c = run_checks(make_reading([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)]), rule_base)
    assert decide(c.findings).label is K.ADJUST_DOSE
    assert [b.action_set for b in _findings(c, T.INTERACTION)] == [
        [FindingAction.DOSE_LIMIT]
    ]


def test_t3_colchicine_clarithromycin_contraindication(rule_base, make_reading):
    c = run_checks(make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), rule_base)
    assert decide(c.findings).label is K.CONTRAINDICATED
    assert [b.action_set for b in _findings(c, T.INTERACTION)] == [
        [FindingAction.CONTRAINDICATED]
    ]


def test_t3_conflicting_severity_contraindication_conflict_record(
    rule_base, make_reading
):
    c = run_checks(make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), rule_base)
    (conflict,) = c.conflicts
    assert (
        FindingAction.CONTRAINDICATED in conflict.severities
        and len(conflict.severities) >= 2
    )
    assert decide(c.findings).label is K.CONTRAINDICATED


def test_t3_arveles_voltaren_warn(rule_base, make_reading):
    c = run_checks(make_reading([("Arveles", 25, 2), ("Voltaren", 75, 2)]), rule_base)
    assert decide(c.findings).label is K.WARN
    assert [b.action_set for b in _findings(c, T.DUPLICATE_THERAPY)] == [
        [FindingAction.WARN]
    ]


def test_t3_pregnant_warfarin_contraindication(rule_base, make_reading):
    o = make_reading(
        [("Warfmadin", 5, 1)], age=29, sex="K", pregnancy=True, pregnancy_weeks=10
    )
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.CONTRAINDICATED
    assert [b.action_set for b in _findings(c, T.PREGNANCY)] == [
        [FindingAction.CONTRAINDICATED]
    ]


def test_t3_pregnancy_not_written_ask_pregnancy_missing(rule_base, make_reading):
    c = run_checks(
        make_reading([("Warfmadin", 5, 1)], age=32, sex="K", diagnosis_icd10=["I48"]),
        rule_base,
    )
    k = decide(c.findings)
    assert (k.label, k.missing) == (K.ASK, ("pregnancy",))
    assert _findings(c, T.PREGNANCY)


def test_t3_55_y_f_approve(rule_base, make_reading):
    # K66: AF (I48) varfarin → 4.3.3 yaprağının kendi ICD'si ile EK-4/D NO_ISSUE
    o = make_reading([("Warfmadin", 5, 1)], age=55, sex="K", diagnosis_icd10=["I48"])
    assert decide(run_checks(o, rule_base).findings).label is K.APPROVE


def test_t3_55_y_f_no_pregnancy_finding(rule_base, make_reading):
    o = make_reading([("Warfmadin", 5, 1)], age=55, sex="K", diagnosis_icd10=["I48"])
    assert _findings(run_checks(o, rule_base), T.PREGNANCY) == []


def test_t3_penicillin_largopen_contraindication(rule_base, make_reading):
    c = run_checks(
        make_reading([("Largopen", 1000, 2)], allergies=["penisilin"]), rule_base
    )
    assert decide(c.findings).label is K.CONTRAINDICATED
    assert [b.action_set for b in _findings(c, T.ALLERGY)] == [
        [FindingAction.CONTRAINDICATED]
    ]


def test_t3_no_allergy_no_allergy_finding(rule_base, make_reading):
    # K67: alerji yokluğu modelde: alerji yoksa liste boş, araç olumsuz metin ayrıştırmaz
    c = run_checks(make_reading([("Largopen", 1000, 2)], allergies=[]), rule_base)
    assert _findings(c, T.ALLERGY) == []


def test_t3_78_y_f_af_beloc_warn(rule_base, make_reading):
    o = make_reading([("Beloc", 50, 1)], age=78, sex="K", diagnosis=["AF", "HT", "DM"])
    c = run_checks(o, rule_base)
    assert decide(c.findings).label is K.WARN
    assert [b.action_set for b in _findings(c, T.RISK_SCORE)] == [[FindingAction.WARN]]


def test_t3_af_anticoagulant_has_bled_warn(rule_base, make_reading):
    o = make_reading(
        [("Warfmadin", 5, 1), ("Ibuprofen", 400, 3)], age=80, sex="E",
        diagnosis=["AF", "inme"], diagnosis_icd10=["I48", "I63"], creatinine=0.9,
        creatinine_unit="mg/dL", weight_kg=70,
    )  # fmt: skip
    c = run_checks(o, rule_base)
    assert [s.name for s in c.scores] == ["HAS-BLED"]
    assert decide(c.findings).label is K.WARN


def test_t3_af_component_missing_ask(rule_base, make_reading):
    c = run_checks(
        make_reading([("Beloc", 50, 1)], sex="K", diagnosis=["AF"]), rule_base
    )
    k = decide(c.findings)
    assert k.label is K.ASK and "age" in k.missing
    assert any(b.missing_fields for b in _findings(c, T.RISK_SCORE))


def test_t3_ek4e_specialty_regulatory_mismatch(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], diagnosis_icd10=["E11"], physician_specialty="Dahiliye",
        **_RENAL_NORMAL,
    )  # fmt: skip
    c = run_checks(o, _with_specialty_row(rule_base, "endokrinoloji"))
    assert decide(c.findings).label is K.REGULATORY_MISMATCH
    assert [b.action_set for b in _findings(c, T.EK4E)] == [
        [FindingAction.REGULATORY_MISMATCH]
    ]


def test_t3_no_rule_defer(rule_base, make_reading):
    c = run_checks(
        make_reading([("Nexium", 40, 1)], diagnosis_icd10=["K21"], **_RENAL_NORMAL),
        rule_base,
    )
    assert decide(c.findings).label is K.DEFER
    assert any(
        b.action_set == [FindingAction.RULE_MISSING] for b in _findings(c, T.RENAL)
    )


# --- çok bulgulu (K42) ---
def test_multi_finding_k42_adjust_dose_determining_renal(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        age=72, sex="E", creatinine=1.8, creatinine_unit="mg/dL",
        diagnosis_icd10=["I10"],
    )  # fmt: skip
    c = run_checks(o, rule_base)
    k = decide(c.findings)
    assert k.label is K.ADJUST_DOSE
    assert [b.action_set for b in _findings(c, T.DUPLICATE_THERAPY)] == [
        [FindingAction.WARN]
    ]
    assert any(
        b.action_set == [FindingAction.REGULATORY_MISMATCH]
        for b in _findings(c, T.EK4D)
    )
    assert k.determining_findings[0].check is T.RENAL
