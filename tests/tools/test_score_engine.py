import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.resolution import Resolution
from rxlab.tools.score_engine import score_findings


def _resolution(name, atc):
    return Resolution(read_name=name, ingredients=(name,), atc=atc, dose_low=0.0, dose_high=float("inf"),
                 dose_missing_fields=(), findings=())  # fmt: skip


BELOC = _resolution("metoprolol", "C07AB02")
VARFARIN = _resolution("varfarin", "B01AA03")
APIXABAN = _resolution("apiksaban", "B01AF02")
IBUPROFEN = _resolution("ibuprofen", "M01AE01")

# (yas, tani, beklenen CHA2DS2-VA): ESC 2024 Table 10 (rules/score_guideline.md §1.1) ile elle hesaplandı
CHA2DS2_VA = [
    (78, ["AF", "HT", "DM"], 4),  # A>=75 2 + H 1 + D 1
    (70, ["AF"], 1),  # 65-74: 1
    (60, ["AF"], 0),
    (80, ["AF", "KY"], 3),  # 2 + 1
    (66, ["AF", "HT", "DM", "KY"], 4),  # 1+1+1+1
    (50, ["AF", "inme"], 2),
    (74, ["AF", "KAH"], 2),  # 1 + V 1
    (75, ["AF"], 2),  # sınır: >=75
    (64, ["AF", "HT"], 1),  # 64 yaş basamağa girmez
    (90, ["AF", "HT", "DM", "KY", "inme", "KAH"], 8),  # 2+1+1+1+2+1
    (
        60,
        ["AF", "Tip 2 DM", "Kalp Yetmezliği"],
        2,
    ),  # normalize_name rakamı atar, "tip dm"
]


@pytest.mark.parametrize("age, diagnosis, expected", CHA2DS2_VA)
def test_cha2ds2_va_returns_hand_computed_table_10(
    make_reading, age, diagnosis, expected
):
    scores, _ = score_findings(make_reading(age=age, diagnosis=diagnosis), [BELOC])
    s = next(s for s in scores if s.name == "CHA2DS2-VA")
    assert (s.value.lower, s.value.upper) == (expected, expected)


def test_cha2ds2_va_icd_codes_counted_without_diagnosis_text(make_reading):
    o = make_reading(age=60, diagnosis_icd10=["I48.0", "I50.9", "E11", "I25.1"])
    scores, _ = score_findings(o, [BELOC])
    assert scores[0].value.upper == 3  # KY 1 + DM 1 + V 1


def test_score_78_y_af_ht_dm_beloc_no_anticoagulant_warn(make_reading):
    _, b = score_findings(
        make_reading(age=78, sex="K", diagnosis=["AF", "HT", "DM"]), [BELOC]
    )
    assert [x.action_set for x in b] == [[FindingAction.WARN]] and b[
        0
    ].check is CheckType.RISK_SCORE
    assert "OAK önerilir" in b[0].rule and "s.3342" in b[0].source


def test_score_cha2ds2_va_one_warn_and_iia_in_rationale(make_reading):
    _, b = score_findings(make_reading(age=70, diagnosis=["AF"]), [BELOC])
    assert b[0].action_set == [FindingAction.WARN] and "IIa" in b[0].rule


def test_score_cha2ds2_va_zero_produces_no_finding_score_returned_k57(make_reading):
    scores, b = score_findings(make_reading(age=60, diagnosis=["AF"]), [BELOC])
    assert b == [] and scores[0].name == "CHA2DS2-VA" and scores[0].value.upper == 0


def test_score_no_af_produces_nothing(make_reading):
    assert score_findings(make_reading(age=80, diagnosis=["HT"]), [BELOC]) == ([], [])


def test_score_af_also_recognized_by_icd(make_reading):
    scores, _ = score_findings(make_reading(age=80, diagnosis_icd10=["I48.1"]), [BELOC])
    assert scores[0].value.upper == 2


def test_score_no_age_component_range_and_uncertain_set_age_missing(make_reading):
    scores, b = score_findings(make_reading(diagnosis=["AF"]), [BELOC])
    assert (scores[0].value.lower, scores[0].value.upper) == (0, 2)
    assert set(b[0].action_set) == {FindingAction.NO_ISSUE, FindingAction.WARN} and b[
        0
    ].missing_fields == ["age"]


def test_score_has_bled_three_definite_points_with_anticoagulant_warn(make_reading):
    # E (yaş>65) 1 + S (inme) 1 + D (NSAİİ) 1 = en az 3
    _, b = score_findings(
        make_reading(age=80, diagnosis=["AF", "inme"]), [VARFARIN, IBUPROFEN]
    )
    assert b[0].action_set == [FindingAction.WARN] and "OAK" in b[0].rule
    assert "kesme" in b[0].rule and "s.409" in b[0].source  # K56: kesme önerisi yok


def test_score_has_bled_uncertain_ttr_and_alcohol_gives_missing_field_for_ask(
    make_reading,
):
    _, b = score_findings(
        make_reading(age=70, diagnosis=["AF"]), [VARFARIN]
    )  # E 1; L, alkol bilinmiyor
    assert set(b[0].action_set) == {FindingAction.NO_ISSUE, FindingAction.WARN}
    assert set(b[0].missing_fields) == {"inr_ttr", "alcohol"}


def test_score_has_bled_labile_inr_not_tried_while_on_doac(make_reading):
    # L yalnız VKA'da (Table 10 dipnot b); E 1 + S 1 + alkol belirsiz → en çok 3 (alkol)
    _, b = score_findings(make_reading(age=70, diagnosis=["AF", "inme"]), [APIXABAN])
    assert set(b[0].missing_fields) == {"alcohol"}


def test_score_has_bled_below_threshold_produces_no_finding(make_reading):
    scores, b = score_findings(
        make_reading(age=60, diagnosis=["AF"]), [APIXABAN, BELOC]
    )
    assert b == [] or b[0].missing_fields == ["alcohol"]
    assert scores[0].name == "HAS-BLED" and scores[0].value.lower == 0


def test_score_has_bled_no_hypertension_sbp_not_tried(make_reading):
    _, b = score_findings(make_reading(age=70, diagnosis=["AF", "inme"]), [VARFARIN])
    assert "systolic_bp" not in b[0].missing_fields  # E 1 + S 1 + L? + alcohol?
    _, b = score_findings(make_reading(age=70, diagnosis=["AF", "HT"]), [VARFARIN])
    assert "systolic_bp" in b[0].missing_fields


@pytest.mark.parametrize(
    "creatinine, unit, expected_lower",
    [
        (2.3, "mg/dL", 1),
        (2.2, "mg/dL", 0),
        (201, "µmol/L", 1),
        (199, "µmol/L", 0),
        (3.0, None, 1),
    ],
)
def test_score_has_bled_creatinine_200_umol_threshold(
    make_reading, creatinine, unit, expected_lower
):
    o = make_reading(
        age=40, diagnosis=["AF"], creatinine=creatinine, creatinine_unit=unit
    )
    scores, _ = score_findings(o, [APIXABAN])
    assert scores[0].value.lower == expected_lower  # 200 µmol/L = 2,262 mg/dL


def test_score_has_bled_cirrhosis_and_advanced_renal_separate_points(make_reading):
    o = make_reading(age=40, diagnosis=["AF"], diagnosis_icd10=["K74.6", "Z99.2"])
    scores, _ = score_findings(o, [APIXABAN])
    assert scores[0].value.lower == 2  # A böbrek 1 + A karaciğer 1


def test_score_has_bled_antiplatelet_and_nsai_single_point(make_reading):
    klopidogrel = _resolution("klopidogrel", "B01AC04")
    scores, _ = score_findings(
        make_reading(age=40, diagnosis=["AF"]), [APIXABAN, klopidogrel, IBUPROFEN]
    )
    assert scores[0].value.lower == 1  # Table 10 D: antiplatelet ya da NSAİİ


def test_score_has_bled_hemorrhagic_stroke_scores_from_s_and_b(make_reading):
    # ESC 2020 Table 10 S + dipnot a (B); E 1 → 3 kesin
    _, b = score_findings(
        make_reading(age=70, diagnosis_icd10=["I48", "I61"]), [VARFARIN]
    )
    assert b[0].action_set == [FindingAction.WARN] and b[0].missing_fields == []


@pytest.mark.parametrize("code", ["G45", "I74.0"])
def test_score_has_bled_tia_and_arterial_embolism_give_no_s_point(make_reading, code):
    scores, _ = score_findings(
        make_reading(age=40, diagnosis_icd10=["I48", code]), [APIXABAN]
    )
    assert scores[0].value.lower == 0
    scores, _ = score_findings(
        make_reading(age=40, diagnosis_icd10=["I48", code]), [BELOC]
    )
    assert scores[0].value.upper == 2  # CHA2DS2-VA S yine sayılır


def test_score_has_bled_unitless_creatinine_counted_mg_dl_unknown_unit_error(
    make_reading,
):
    scores, _ = score_findings(
        make_reading(age=40, diagnosis=["AF"], creatinine=2.5), [APIXABAN]
    )
    assert scores[0].value.lower == 1
    with pytest.raises(ValueError):
        o = make_reading(age=40, diagnosis=["AF"], creatinine=2.0)
        object.__setattr__(o, "creatinine_unit", "mmol/L")
        score_findings(o, [APIXABAN])


@pytest.mark.parametrize(
    "code, expected",
    [
        ("Z94.0", 1),
        ("Z94.1", 0),
        ("Z49.0", 0),
        ("Z49.1", 1),
        ("Z49.2", 1),
        ("K74.0", 0),
        ("K74.1", 0),
        ("K74.6", 1),
        ("Z99.2", 1),
        ("N18.6", 1),
        ("D69.6", 1),
        ("K70.3", 1),
    ],
)
def test_score_has_bled_icd_limited_to_table_10_text(make_reading, code, expected):
    scores, _ = score_findings(
        make_reading(age=40, diagnosis_icd10=["I48", code]), [APIXABAN]
    )
    assert scores[0].value.lower == expected


def test_score_cha2ds2_va_age_missing_lower_one_upper_two_rule_iia_and_i_c(
    make_reading,
):
    _, b = score_findings(
        make_reading(diagnosis=["AF", "HT"]), [BELOC]
    )  # 18 y → 1, 90 y → 3
    assert "IIa" in b[0].rule and "I/C" in b[0].rule


def test_score_has_bled_unitless_creatinine_unit_uncertain_component_unknown_k68(
    make_reading,
):
    o = make_reading(
        age=40, diagnosis=["AF"], creatinine=250.0, diagnosis_icd10=["K74.6", "D69.6"]
    )
    scores, findings = score_findings(o, [APIXABAN])
    assert (scores[0].value.lower, scores[0].value.upper) == (2, 4)
    assert set(findings[0].action_set) == {FindingAction.NO_ISSUE, FindingAction.WARN}
    assert "creatinine_unit" in findings[0].missing_fields


def test_score_invalid_icd_code_does_not_crash_unresolved_components_become_range_k66(
    make_reading,
):
    o = make_reading(age=60, diagnosis_icd10=["Glifor", "I48.0", "I50.9"])
    scores, findings = score_findings(o, [])
    assert (scores[0].value.lower, scores[0].value.upper) == (
        1,
        6,
    )  # KY kesin; HT, DM, inme, damar belirsiz
    assert findings[0].action_set == [
        FindingAction.WARN
    ]  # KY zaten eşiği aşar: eylem belirsiz değil


def test_score_garbled_af_code_without_anticoagulant_does_not_pass_silently_k66(
    make_reading,
):
    o = make_reading(age=70, diagnosis_icd10=["I48O"])
    scores, findings = score_findings(o, [])
    assert scores and scores[0].value.lower >= 1
    assert findings and set(findings[0].action_set) >= {FindingAction.WARN}
    assert FindingAction.NO_ISSUE in findings[0].action_set
    assert findings[0].missing_fields == ["diagnosis_icd10"]


def test_score_valid_codes_keep_components_definite_with_no_invalid(
    make_reading,
):
    o = make_reading(
        age=60, diagnosis_icd10=["I48.0", "I50.9", "E11", "I10", "I63.9", "I25.2"]
    )
    scores, findings = score_findings(o, [BELOC])
    assert scores[0].value.upper == 6  # KY HT DM 1+1+1, inme 2, damar 1, yaş 60
    assert findings[0].missing_fields == []


def test_score_lowercase_and_dotless_icd_read_via_k66(make_reading):
    o = make_reading(age=60, diagnosis_icd10=["i480", "i509", "e119"])
    scores, _ = score_findings(o, [BELOC])
    assert scores[0].value.upper == 2  # KY + DM


def test_run_checks_invalid_icd_code_does_not_crash_diagnosis_asks_k66(
    rule_base, make_reading
):
    from rxlab.tools.tool_output import run_checks

    o = make_reading([("Glifor", 1000, 2)], diagnosis_icd10=["Glifor"])
    ek4d = [b for b in run_checks(o, rule_base).findings if b.check is CheckType.EK4D]
    assert ek4d and ek4d[0].missing_fields == ["diagnosis_icd10"]
