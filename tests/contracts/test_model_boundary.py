"""Model sınırı (K106, K113): Türkçe ↔ İngilizce eşleme tablolarının tamlığı."""

from rxlab.contracts import model_boundary as mb
from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.reading import (
    AntibiogramResult,
    CultureResult,
    DrugReading,
    LabResult,
    Reading,
)

MODELS = (Reading, LabResult, CultureResult, AntibiogramResult, DrugReading)


def test_reading_keys_cover_every_model_field_with_thesis_names():
    fields = {name for model in MODELS for name in model.model_fields}
    assert set(mb.READING_KEYS) == fields
    assert mb.READING_KEYS["age"] == "yas"
    assert mb.READING_KEYS["culture"] == "kultur"
    assert mb.READING_KEYS["times_per_day"] == "kez_gun"
    assert mb.READING_KEYS["renal_normal_stated"] == "bobrek_normal_yazili"
    assert len(set(mb.READING_KEYS.values())) == len(set(mb.READING_KEYS))


def test_decision_labels_roundtrip_all_seven_with_thesis_spelling():
    assert set(mb.DECISION_LABEL_TR) == set(DecisionLabel)
    assert sorted(mb.DECISION_LABEL_TR.values()) == sorted(
        ["ONAYLA", "UYAR", "DOZ_DÜZELT", "KONTRENDİKASYON", "MEVZUAT_UYUMSUZ", "SOR", "DEVRET"]
    )  # fmt: skip
    for label, tr in mb.DECISION_LABEL_TR.items():
        assert mb.DECISION_LABEL_FROM_TR[tr] is label


def test_line_names_follow_thesis_order():
    assert mb.LINE_ORDER == ("AKSIYON", "GEREKÇE", "LAB", "EKSİK")


def test_check_and_action_names_cover_enums_and_hide_enum_values():
    assert set(mb.CHECK_TR) == set(CheckType)
    assert set(mb.ACTION_TR) == set(FindingAction)
    assert mb.CHECK_TR[CheckType.RENAL] == "böbrek"
    assert mb.ACTION_TR[FindingAction.RULE_MISSING] == "kural yok"
    assert mb.ACTION_TR[FindingAction.NO_ISSUE] == "sorun yok"
    values = {e.value for e in CheckType} | {e.value for e in FindingAction}
    assert not values & (set(mb.CHECK_TR.values()) | set(mb.ACTION_TR.values()))


def test_lab_status_names():
    assert mb.LAB_STATUS_TR == {"HIGH": "yüksek", "LOW": "düşük"}


def test_missing_field_table_has_thesis_names():
    assert mb.MISSING_FIELD_TR["weight_kg"] == "kilo"
    assert mb.MISSING_FIELD_TR["pregnancy"] == "gebelik durumu"
    assert mb.MISSING_FIELD_TR["diagnosis_icd10"] == "ICD-10 kodu"
