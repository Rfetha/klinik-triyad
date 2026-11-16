"""Sözleşmedeki kapalı değer kümeleri (SOZLUK.md: eylem, karar etiketi)."""

from enum import StrEnum


class FindingAction(StrEnum):
    """Kuralın söylediği ya da aracın bir kontrolde vardığı sonuç (ASCII, §3.2 KÜB şeması)."""

    CONTRAINDICATED = "CONTRAINDICATED"
    DOSE_LIMIT = "DOSE_LIMIT"
    WARN = "WARN"
    NO_ISSUE = "NO_ISSUE"
    LIMITED_DATA = "LIMITED_DATA"
    REGULATORY_MISMATCH = "REGULATORY_MISMATCH"
    RULE_MISSING = "RULE_MISSING"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class DecisionLabel(StrEnum):
    """Kararın [DECISION] satırındaki yedi değer (§3.5)."""

    APPROVE = "APPROVE"
    WARN = "WARN"
    ADJUST_DOSE = "ADJUST_DOSE"
    CONTRAINDICATED = "CONTRAINDICATED"
    REGULATORY_MISMATCH = "REGULATORY_MISMATCH"
    ASK = "ASK"
    DEFER = "DEFER"


class CheckType(StrEnum):
    IDENTITY = "IDENTITY"
    RENAL = "RENAL"
    LAB = "LAB"
    INTERACTION = "INTERACTION"
    DUPLICATE_THERAPY = "DUPLICATE_THERAPY"
    PREGNANCY = "PREGNANCY"
    ALLERGY = "ALLERGY"
    EK4D = "EK4D"
    EK4E = "EK4E"
    RISK_SCORE = "RISK_SCORE"
    ANTIBIOGRAM = "ANTIBIOGRAM"
    SCOPE = "SCOPE"


class RenalMeasure(StrEnum):
    """KÜB'ün böbrek kademesinde istediği ölçü (K9)."""

    GFR = "GFR"
    CRCL = "CrCl"
    SCR = "SCr"
