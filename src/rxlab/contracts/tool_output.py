"""Aracın çıktısı: değerler ve bulgular; karar yok (K26, §3.5)."""

from typing import Literal

from pydantic import Field, model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.table_meta import TableMeta


class Range(Contract):
    """Kapalı aralık [lower, upper]; kesin değerde lower == upper (değişmezlik b)."""

    lower: float
    upper: float

    @model_validator(mode="after")
    def _ordered(self):
        if self.lower > self.upper:
            raise ValueError("aralıkta lower <= upper olmalı")
        return self

    @classmethod
    def exact(cls, value: float) -> "Range":
        return cls(lower=value, upper=value)


class DrugIdentity(Contract):
    """active_ingredient None ise kimlik çözülemedi (IDENTITY bulgusu ayrıca döner)."""

    read_name: str
    active_ingredient: str | None
    atc: str | None
    daily_dose_mg: Range | None


class RenalMeasurement(Contract):
    """egfr mL/dk/1,73 m² (CKD-EPI 2021), crcl mL/dk (Cockcroft-Gault)."""

    creatinine_mg_dl: Range | None
    egfr: Range | None
    crcl: Range | None


class LabFlag(Contract):
    """Özarda 2014 referans aralığı dışındaki lab değeri (K39)."""

    test: str
    value: float
    unit: str
    status: Literal["LOW", "HIGH"]
    lower_limit: float
    upper_limit: float


class ScoreResult(Contract):
    name: str
    value: Range


class Finding(Contract):
    """Tek bir kontrolün sonucu. missing_fields, eylem kümesi birden çok elemanlıysa doludur."""

    check: CheckType
    drugs: list[str]
    rule: str
    source: str
    action_set: list[FindingAction] = Field(min_length=1)
    missing_fields: list[str]
    value: str | None = None

    @model_validator(mode="after")
    def _consistent(self):
        if len(set(self.action_set)) != len(self.action_set):
            raise ValueError("action_set tekrar içeremez")
        if (len(self.action_set) > 1) != bool(self.missing_fields):
            raise ValueError(
                "missing_fields yalnız ve ancak eylem kümesi belirsizse dolu olur"
            )
        return self


class Conflict(Contract):
    """Aynı ilaç çiftine iki KÜB'ün farklı şiddet vermesi; Bulgu'da ağır olan alınır (§3.2, K8)."""

    drugs: list[str] = Field(min_length=2, max_length=2)
    severities: list[FindingAction]
    sources: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def _conflicting(self):
        if len(set(self.severities)) < 2:
            raise ValueError("çelişki en az iki farklı şiddet taşımalı")
        return self


class EucastInterpretation(Contract):
    """Reçetedeki antibiyotiğin kültürdeki etkene karşı EUCAST yorumu (§3.5, K40).

    source: culture = kültürde yazılı S/I/R; mic = MIC EUCAST sınırıyla çevrildi;
    expected_resistance = doğal direnç (R sayılır); not_tested = kültürde yok (kategori None).
    """

    organism: str
    antibiotic: str
    category: Literal["S", "I", "R"] | None
    source: Literal["culture", "mic", "expected_resistance", "not_tested"]
    mic: float | None
    s_max: float | None
    r_above: float | None
    narrower_susceptible: list[str]


class ToolOutput(Contract):
    drugs: list[DrugIdentity]
    renal: RenalMeasurement
    lab_flags: list[LabFlag]
    scores: list[ScoreResult]
    findings: list[Finding]
    conflicts: list[Conflict]
    # Why: varsayılan boş; kültürsüz okumalarda alan yok, mevcut örnek ve şema bozulmaz
    eucast_interpretations: list[EucastInterpretation] = Field(default_factory=list)
    rule_versions: list[TableMeta]


# Why: SUT EK-4/D (muafiyet) ve EK-4/E (yetki) mevzuattır, klinik değildir (CLAUDE.md kural 4,
# K23); RULE_MISSING bu kontrollerden geliyorsa mevzuat DEFER'i olur. Tek tanım burada;
# doğrulayıcı araca bağlanmadan buradan alır (K26).
REGULATORY_CHECKS = frozenset({CheckType.EK4D, CheckType.EK4E})


def is_regulatory_finding(finding: Finding) -> bool:
    return finding.check in REGULATORY_CHECKS
