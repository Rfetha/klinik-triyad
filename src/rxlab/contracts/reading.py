"""1. çağrının (okuma) çıktısı: notta yazanın alanlara dökülmüş hali (§3.5, K47).

Model hesap yapmaz; yazılmayan alan None kalır. Tezdeki alanlar zorunludur (değeri
None olabilir); K47 ile eklenen alanlar isteğe bağlıdır, böylece §3.5 örneği aynen geçer.
Kod İngilizce alan adıyla çalışır; modelin gördüğü JSON anahtarları Türkçedir (alias,
`model_boundary.READING_KEYS`, K113); İngilizce anahtarlı girdi de doğrulanır.
"""

from datetime import date
from typing import Annotated, Literal

from pydantic import ConfigDict, Field, StringConstraints

from rxlab.contracts.base import Contract
from rxlab.contracts.model_boundary import READING_KEYS

# Why: tek ICD-10 tanı kodu biçimi; parsers/icd.py aynı desenden derler, model json_schema ile
# bu alana kod dışı yazamaz
ICD10_CODE_PATTERN = r"([A-Z])(\d{2})(?:\.(\d{1,2}))?"
Icd10Code = Annotated[str, StringConstraints(pattern=f"^{ICD10_CODE_PATTERN}$")]


class _TurkishKeys(Contract):
    model_config = ConfigDict(
        alias_generator=lambda name: READING_KEYS[name],
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
    )


class LabResult(_TurkishKeys):
    test: str
    value: float
    unit: str | None


class AntibiogramResult(_TurkishKeys):
    antibiotic: str
    result: Literal["S", "I", "R"] | None
    mic: float | None


class CultureResult(_TurkishKeys):
    organism: str
    specimen: str | None
    antibiogram: list[AntibiogramResult]


class DrugReading(_TurkishKeys):
    name: str
    dose_mg: float | None
    times_per_day: int | None


class Reading(_TurkishKeys):
    age: int | None
    sex: Literal["K", "E"] | None
    weight_kg: float | None
    pregnancy: bool | None
    allergies: list[str] = Field(
        description="Yalnız alerjen adları (etken ya da sınıf); alerji yoksa ya da yazılmamışsa boş liste; olumsuz ifade yazılmaz (K67)."
    )
    creatinine: float | None
    creatinine_unit: Literal["mg/dL", "µmol/L"] | None
    egfr_stated: float | None
    lab: list[LabResult]
    culture: list[CultureResult] | None
    diagnosis: list[str]
    diagnosis_icd10: list[Icd10Code]
    drugs: list[DrugReading]
    physician_specialty: str | None
    prescription_date: date | None
    pregnancy_weeks: int | None = None
    renal_normal_stated: bool | None = None
