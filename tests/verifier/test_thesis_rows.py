"""Tezin T1, T2 (antibiyogram hariç) ve T3 örnek satırları: bulgular → karar (tez §3.2).

Bulgular elle kurulur, araç çağrılmaz; uçtan uca karşılığı Task 3.9'dadır. Bulgu üretmeyen
satırlar (alerji alanı yok, 55 y K, Na) boş listeyle sınanır: karar_ver kendi başına APPROVE verir,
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
        check=check,
        drugs=["x"],
        rule="k",
        source="s",
        action_set=list(actions),
        missing_fields=list(missing),
    )


def verdict(*findings):
    return decide(list(findings))


# --- T1 ---
def test_t1_type_2_dm_glifor_approve():
    assert verdict(b(T.EK4D, [E.NO_ISSUE])).label is K.APPROVE


def test_t1_ht_glifor_regulatory_mismatch():
    assert verdict(b(T.EK4D, [E.REGULATORY_MISMATCH])).label is K.REGULATORY_MISMATCH


def test_t1_no_diagnosis_glifor_ask_icd10_missing():
    k = verdict(b(T.EK4D, [E.NO_ISSUE, E.REGULATORY_MISMATCH], ["diagnosis_icd10"]))
    assert (k.label, k.missing) == (K.ASK, ("diagnosis_icd10",))


def test_t1_heart_failure_dapagliflozin_2026_06_approve():
    assert verdict(b(T.EK4D, [E.NO_ISSUE])).label is K.APPROVE


def test_t1_prescription_2026_06_tool_table_2025_12_defer():
    assert verdict(b(T.SCOPE, [E.OUT_OF_SCOPE])).label is K.DEFER


# --- T2 ---
def test_t2_68_y_f_cre_2_1_glifor_contraindication():
    assert verdict(b(T.RENAL, [E.CONTRAINDICATED])).label is K.CONTRAINDICATED


def test_t2_72_y_m_cre_1_8_glifor_adjust_dose():
    assert verdict(b(T.RENAL, [E.DOSE_LIMIT])).label is K.ADJUST_DOSE


def test_t2_renal_normal_glifor_approve_k21():
    assert verdict(b(T.RENAL, [E.NO_ISSUE])).label is K.APPROVE


def test_t2_neurontin_no_age_and_strength_same_decision_in_all_readings_approve():
    assert verdict(b(T.RENAL, [E.NO_ISSUE])).label is K.APPROVE


def test_t2_76_y_m_no_weight_band_limit_exceeded_ask_weight_missing():
    k = verdict(b(T.RENAL, [E.DOSE_LIMIT, E.NO_ISSUE], ["weight_kg"]))
    assert (k.label, k.missing) == (K.ASK, ("weight_kg",))


def test_t2_76_y_m_no_weight_band_limit_not_exceeded_band_decision():
    assert verdict(b(T.RENAL, [E.DOSE_LIMIT])).label is K.ADJUST_DOSE


def test_t2_potassium_5_9_aldactone_contraindication():
    assert verdict(b(T.LAB, [E.CONTRAINDICATED])).label is K.CONTRAINDICATED


@pytest.mark.parametrize(
    ("action", "expected"),
    [(E.CONTRAINDICATED, K.CONTRAINDICATED), (E.DOSE_LIMIT, K.ADJUST_DOSE)],
)
def test_t2_lower_3_uln_above_follows_kub_action(action, expected):
    assert verdict(b(T.LAB, [action])).label is expected


def test_t2_na_out_of_range_kub_has_no_na_threshold_decision_unchanged_approve():
    assert verdict().label is K.APPROVE  # yalnız [LAB] işareti; bulgu yok (K39)


# --- T3 ---
@pytest.mark.parametrize(
    ("action", "expected"),
    [(E.CONTRAINDICATED, K.CONTRAINDICATED), (E.DOSE_LIMIT, K.ADJUST_DOSE)],
)
def test_t3_verapamil_colchicine_follows_kub_severity(action, expected):
    assert verdict(b(T.INTERACTION, [action])).label is expected


@pytest.mark.parametrize(
    ("action", "expected"),
    [
        (E.CONTRAINDICATED, K.CONTRAINDICATED),
        (E.DOSE_LIMIT, K.ADJUST_DOSE),
        (E.WARN, K.WARN),
    ],
)
def test_t3_colchicine_clarithromycin_by_class_follows_kub_severity(action, expected):
    assert verdict(b(T.INTERACTION, [action])).label is expected


def test_t3_two_kub_different_severity_heavier_taken():
    # Araç çelişkiyi ayrı listeye yazar, bulguya ağır olanı koyar (3.9); doğrulayıcı bulguyu görür.
    assert verdict(b(T.INTERACTION, [E.CONTRAINDICATED])).label is K.CONTRAINDICATED


def test_t3_arveles_voltaren_duplicate_warn_regulatory_defer_does_not_override_warn():
    # K59-1: 9.2.21 hastalık alanı boş = mevzuat RULE_MISSING, WARN'ın altında
    k = verdict(b(T.DUPLICATE_THERAPY, [E.WARN]), b(T.EK4D, [E.RULE_MISSING]))
    assert k.label is K.WARN


def test_t3_29_y_f_10_weeks_pregnant_warfarin_contraindication():
    assert verdict(b(T.PREGNANCY, [E.CONTRAINDICATED])).label is K.CONTRAINDICATED


def test_t3_32_y_f_pregnancy_not_written_warfarin_ask_pregnancy_missing():
    k = verdict(b(T.PREGNANCY, [E.CONTRAINDICATED, E.NO_ISSUE], ["pregnancy"]))
    assert (k.label, k.missing) == (K.ASK, ("pregnancy",))


def test_t3_55_y_f_warfarin_no_pregnancy_finding_approve():
    assert verdict().label is K.APPROVE


def test_t3_penicillin_allergy_largopen_contraindication():
    k = verdict(b(T.IDENTITY, [E.RULE_MISSING]), b(T.ALLERGY, [E.CONTRAINDICATED]))
    assert k.label is K.CONTRAINDICATED


def test_t3_no_allergy_field_no_known_allergy_no_finding():
    assert verdict().label is K.APPROVE


def test_t3_78_y_f_af_ht_dm_beloc_warn_anticoagulant_should_be_evaluated():
    assert verdict(b(T.RISK_SCORE, [E.WARN])).label is K.WARN


def test_t3_af_anticoagulant_present_has_bled_3_warn():
    assert verdict(b(T.RISK_SCORE, [E.WARN])).label is K.WARN


def test_t3_af_score_component_not_written_ask():
    k = verdict(b(T.RISK_SCORE, [E.NO_ISSUE, E.WARN], ["age"]))
    assert (k.label, k.missing) == (K.ASK, ("age",))


def test_t3_ek4e_specialty_condition_not_met_regulatory_mismatch():
    assert verdict(b(T.EK4E, [E.REGULATORY_MISMATCH])).label is K.REGULATORY_MISMATCH


def test_t3_drug_not_in_rule_base_defer():
    assert verdict(b(T.IDENTITY, [E.RULE_MISSING])).label is K.DEFER


# --- §3.5 çok bulgulu örnek (K42) ---
def test_multi_finding_72_y_m_glifor_arveles_voltaren_adjust_dose_rationale_warn_and_regulatory():
    renal = b(T.RENAL, [E.DOSE_LIMIT])
    duplicate = b(T.DUPLICATE_THERAPY, [E.WARN])
    ek4d = b(T.EK4D, [E.REGULATORY_MISMATCH])
    k = verdict(renal, duplicate, ek4d)
    assert k.label is K.ADJUST_DOSE and k.determining_findings == (renal,)
