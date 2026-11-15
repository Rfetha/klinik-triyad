"""Tezin T1, T2 (antibiyogram hariç) ve T3 örnek satırları: bulgular → karar (tez §3.2).

Bulgular elle kurulur, araç çağrılmaz; uçtan uca karşılığı Task 3.9'dadır. Bulgu üretmeyen
satırlar (alerji alanı yok, 55 y K, Na) boş listeyle sınanır: karar_ver kendi başına ONAYLA verir,
asıl sınama bulgunun üretilmediğini gösteren Task 3.9 testidir.
"""

import pytest

from rxlab.contracts.enums import CheckType as T
from rxlab.contracts.enums import DecisionLabel as K
from rxlab.contracts.enums import FindingAction as E
from rxlab.contracts.tool_output import Finding
from rxlab.verifier import decide


def b(check, actions, missing=()):
    return Finding(
        kontrol=check,
        ilaclar=["x"],
        kural="k",
        kaynak="s",
        eylem_kumesi=list(actions),
        eksik_alanlar=list(missing),
    )


def verdict(*findings):
    return decide(list(findings))


# --- T1 ---
def test_t1_type_2_dm_glifor_approve():
    assert verdict(b(T.EK4D, [E.UYGUN])).etiket is K.ONAYLA


def test_t1_ht_glifor_regulatory_mismatch():
    assert verdict(b(T.EK4D, [E.MEVZUAT_UYUMSUZ])).etiket is K.MEVZUAT_UYUMSUZ


def test_t1_no_diagnosis_glifor_ask_icd10_missing():
    k = verdict(b(T.EK4D, [E.UYGUN, E.MEVZUAT_UYUMSUZ], ["tani_icd10"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))


def test_t1_heart_failure_dapagliflozin_2026_06_approve():
    assert verdict(b(T.EK4D, [E.UYGUN])).etiket is K.ONAYLA


def test_t1_prescription_2026_06_tool_table_2025_12_defer():
    assert verdict(b(T.KAPSAM, [E.KAPSAM_DISI])).etiket is K.DEVRET


# --- T2 ---
def test_t2_68_y_f_cre_2_1_glifor_contraindication():
    assert verdict(b(T.BOBREK, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


def test_t2_72_y_m_cre_1_8_glifor_adjust_dose():
    assert verdict(b(T.BOBREK, [E.DOZ_SINIRI])).etiket is K.DOZ_DUZELT


def test_t2_renal_normal_glifor_approve_k21():
    assert verdict(b(T.BOBREK, [E.UYGUN])).etiket is K.ONAYLA


def test_t2_neurontin_no_age_and_strength_same_decision_in_all_readings_approve():
    assert verdict(b(T.BOBREK, [E.UYGUN])).etiket is K.ONAYLA


def test_t2_76_y_m_no_weight_band_limit_exceeded_ask_weight_missing():
    k = verdict(b(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["kilo_kg"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_t2_76_y_m_no_weight_band_limit_not_exceeded_band_decision():
    assert verdict(b(T.BOBREK, [E.DOZ_SINIRI])).etiket is K.DOZ_DUZELT


def test_t2_potassium_5_9_aldactone_contraindication():
    assert verdict(b(T.LAB, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


@pytest.mark.parametrize(
    ("action", "expected"),
    [(E.KONTRENDIKASYON, K.KONTRENDIKASYON), (E.DOZ_SINIRI, K.DOZ_DUZELT)],
)
def test_t2_lower_3_uln_above_follows_kub_action(action, expected):
    assert verdict(b(T.LAB, [action])).etiket is expected


def test_t2_na_out_of_range_kub_has_no_na_threshold_decision_unchanged_approve():
    assert verdict().etiket is K.ONAYLA  # yalnız [LAB] işareti; bulgu yok (K39)


# --- T3 ---
@pytest.mark.parametrize(
    ("action", "expected"),
    [(E.KONTRENDIKASYON, K.KONTRENDIKASYON), (E.DOZ_SINIRI, K.DOZ_DUZELT)],
)
def test_t3_verapamil_colchicine_follows_kub_severity(action, expected):
    assert verdict(b(T.ETKILESIM, [action])).etiket is expected


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        (E.KONTRENDIKASYON, K.KONTRENDIKASYON),
        (E.DOZ_SINIRI, K.DOZ_DUZELT),
        (E.UYAR, K.UYAR),
    ],
)
def test_t3_colchicine_clarithromycin_by_class_follows_kub_severity(action, expected):
    assert verdict(b(T.ETKILESIM, [action])).etiket is expected


def test_t3_two_kub_different_severity_heavier_taken():
    # Araç çelişkiyi ayrı listeye yazar, bulguya ağır olanı koyar (3.9); doğrulayıcı bulguyu görür.
    assert verdict(b(T.ETKILESIM, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


def test_t3_arveles_voltaren_duplicate_warn_regulatory_defer_does_not_override_warn():
    # K59-1: 9.2.21 hastalık alanı boş = mevzuat KURAL_EKSIK, UYAR'ın altında
    k = verdict(b(T.MUKERRER, [E.UYAR]), b(T.EK4D, [E.KURAL_EKSIK]))
    assert k.etiket is K.UYAR


def test_t3_29_y_f_10_weeks_pregnant_warfarin_contraindication():
    assert verdict(b(T.GEBELIK, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


def test_t3_32_y_f_pregnancy_not_written_warfarin_ask_pregnancy_missing():
    k = verdict(b(T.GEBELIK, [E.KONTRENDIKASYON, E.UYGUN], ["gebelik"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("gebelik",))


def test_t3_55_y_f_warfarin_no_pregnancy_finding_approve():
    assert verdict().etiket is K.ONAYLA


def test_t3_penicillin_allergy_largopen_contraindication():
    k = verdict(b(T.KIMLIK, [E.KURAL_EKSIK]), b(T.ALERJI, [E.KONTRENDIKASYON]))
    assert k.etiket is K.KONTRENDIKASYON


def test_t3_no_allergy_field_no_known_allergy_no_finding():
    assert verdict().etiket is K.ONAYLA


def test_t3_78_y_f_af_ht_dm_beloc_warn_anticoagulant_should_be_evaluated():
    assert verdict(b(T.SKOR, [E.UYAR])).etiket is K.UYAR


def test_t3_af_anticoagulant_present_has_bled_3_warn():
    assert verdict(b(T.SKOR, [E.UYAR])).etiket is K.UYAR


def test_t3_af_score_component_not_written_ask():
    k = verdict(b(T.SKOR, [E.UYGUN, E.UYAR], ["yas"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("yas",))


def test_t3_ek4e_specialty_condition_not_met_regulatory_mismatch():
    assert verdict(b(T.EK4E, [E.MEVZUAT_UYUMSUZ])).etiket is K.MEVZUAT_UYUMSUZ


def test_t3_drug_not_in_rule_base_defer():
    assert verdict(b(T.KIMLIK, [E.KURAL_EKSIK])).etiket is K.DEVRET


# --- §3.5 çok bulgulu örnek (K42) ---
def test_multi_finding_72_y_m_glifor_arveles_voltaren_adjust_dose_rationale_warn_and_regulatory():
    renal = b(T.BOBREK, [E.DOZ_SINIRI])
    duplicate = b(T.MUKERRER, [E.UYAR])
    ek4d = b(T.EK4D, [E.MEVZUAT_UYUMSUZ])
    k = verdict(renal, duplicate, ek4d)
    assert k.etiket is K.DOZ_DUZELT and k.belirleyen == (renal,)
