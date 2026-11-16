"""Model sınırı: modelin gördüğü ve yazdığı Türkçe adlar ile kodun İngilizce adları (K106, K113).

Türkçe ↔ İngilizce eşlemenin TEK yeri burasıdır (`docs/thesis/mapping.md` ile aynı). Araç,
doğrulayıcı ve HHR İngilizce enum'larla çalışır; çeviri yalnız model sınırında yapılır.
Bu modül yalnız `enums`'a bağlıdır (`reading.py` bunu içe aktarır).
"""

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction

# Okuma alanı → modelin gördüğü JSON anahtarı (tez §3.5, K47). Listede olmayan ad aynen kalır.
READING_KEYS: dict[str, str] = {
    "age": "yas",
    "sex": "cinsiyet",
    "weight_kg": "kilo_kg",
    "pregnancy": "gebelik",
    "allergies": "alerjiler",
    "creatinine": "kreatinin",
    "creatinine_unit": "kreatinin_birim",
    "egfr_stated": "egfr_yazili",
    "lab": "lab",
    "culture": "kultur",
    "diagnosis": "tani",
    "diagnosis_icd10": "tani_icd10",
    "drugs": "ilaclar",
    "physician_specialty": "hekim_brans",
    "prescription_date": "recete_tarihi",
    "pregnancy_weeks": "gebelik_hafta",
    "renal_normal_stated": "bobrek_normal_yazili",
    # LabResult
    "test": "test",
    "value": "deger",
    "unit": "birim",
    # CultureResult, AntibiogramResult
    "organism": "etken",
    "specimen": "numune",
    "antibiogram": "antibiyogram",
    "antibiotic": "antibiyotik",
    "result": "sonuc",
    "mic": "mic",
    # DrugReading
    "name": "ad",
    "dose_mg": "doz_mg",
    "times_per_day": "kez_gun",
}

# 2. çağrı: karar etiketi (tezdeki yazım)
DECISION_LABEL_TR: dict[DecisionLabel, str] = {
    DecisionLabel.APPROVE: "ONAYLA",
    DecisionLabel.WARN: "UYAR",
    DecisionLabel.ADJUST_DOSE: "DOZ_DÜZELT",
    DecisionLabel.CONTRAINDICATED: "KONTRENDİKASYON",
    DecisionLabel.REGULATORY_MISMATCH: "MEVZUAT_UYUMSUZ",
    DecisionLabel.ASK: "SOR",
    DecisionLabel.DEFER: "DEVRET",
}
DECISION_LABEL_FROM_TR: dict[str, DecisionLabel] = {
    tr: label for label, tr in DECISION_LABEL_TR.items()
}

# 2. çağrı: çıktı satır adları, tez §3.5 sırasıyla
LINE_ACTION = "AKSIYON"
LINE_RATIONALE = "GEREKÇE"
LINE_LAB = "LAB"
LINE_MISSING = "EKSİK"
LINE_ORDER = (LINE_ACTION, LINE_RATIONALE, LINE_LAB, LINE_MISSING)

# [EKSİK] içeriği: araçların missing_fields'ında geçen ad → Türkçe. Tezde geçenler: kilo,
# gebelik durumu, ICD-10 kodu (K28); kalanı tezde belirtilmemiş, önerilen adlardır.
MISSING_FIELD_TR: dict[str, str] = {
    "weight_kg": "kilo",
    "pregnancy": "gebelik durumu",
    "diagnosis_icd10": "ICD-10 kodu",
    "age": "yaş",
    "sex": "cinsiyet",
    "creatinine": "kreatinin",
    "creatinine_unit": "kreatinin birimi",
    "dose_mg": "doz",
    "times_per_day": "günlük kullanım sayısı",
    "physician_specialty": "hekim branşı",
    "prescription_date": "reçete tarihi",
    "culture": "kültür",
    "indication": "endikasyon",
    "systolic_bp": "sistolik kan basıncı",
    "inr_ttr": "INR/TTR",
    "alcohol": "alkol kullanımı",
}

# [LAB] durumu (LabFlag.status)
LAB_STATUS_TR: dict[str, str] = {"HIGH": "yüksek", "LOW": "düşük"}

# Kontrol türü ve eylemin metindeki adı; enum adı modele girmez. Eylemin klinik/mevzuat etiketi
# olanlar karar etiketiyle aynı yazılır (gerekçede "(UYAR)" gibi).
CHECK_TR: dict[CheckType, str] = {
    CheckType.IDENTITY: "ilaç kimliği",
    CheckType.RENAL: "böbrek",
    CheckType.LAB: "lab",
    CheckType.INTERACTION: "etkileşim",
    CheckType.DUPLICATE_THERAPY: "mükerrer tedavi",
    CheckType.PREGNANCY: "gebelik",
    CheckType.ALLERGY: "alerji",
    CheckType.EK4D: "EK-4/D",
    CheckType.EK4E: "EK-4/E",
    CheckType.RISK_SCORE: "risk skoru",
    CheckType.ANTIBIOGRAM: "antibiyogram",
    CheckType.SCOPE: "kapsam",
}
ACTION_TR: dict[FindingAction, str] = {
    FindingAction.CONTRAINDICATED: DECISION_LABEL_TR[DecisionLabel.CONTRAINDICATED],
    FindingAction.DOSE_LIMIT: DECISION_LABEL_TR[DecisionLabel.ADJUST_DOSE],
    FindingAction.WARN: DECISION_LABEL_TR[DecisionLabel.WARN],
    FindingAction.REGULATORY_MISMATCH: DECISION_LABEL_TR[
        DecisionLabel.REGULATORY_MISMATCH
    ],
    FindingAction.NO_ISSUE: "sorun yok",
    FindingAction.LIMITED_DATA: "veri sınırlı",
    FindingAction.RULE_MISSING: "kural yok",
    FindingAction.OUT_OF_SCOPE: "kapsam dışı",
}
