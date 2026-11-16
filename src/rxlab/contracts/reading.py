"""1. çağrının (okuma) çıktısı: notta yazanın alanlara dökülmüş hali (§3.5, K47).

Model hesap yapmaz; yazılmayan alan None kalır. Tezdeki alanlar zorunludur (değeri
None olabilir); K47 ile eklenen alanlar isteğe bağlıdır, böylece §3.5 örneği aynen geçer.
"""

from datetime import date
from typing import Literal

from pydantic import Field

from rxlab.contracts.base import Contract


class LabResult(Contract):
    test: str
    value: float
    unit: str | None


class AntibiogramResult(Contract):
    antibiotic: str
    result: Literal["S", "I", "R"] | None
    mic: float | None


class CultureResult(Contract):
    organism: str
    specimen: str | None
    antibiogram: list[AntibiogramResult]


class DrugReading(Contract):
    name: str
    dose_mg: float | None
    times_per_day: int | None


class Reading(Contract):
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
    diagnosis_icd10: list[str]
    drugs: list[DrugReading]
    physician_specialty: str | None
    prescription_date: date | None
    pregnancy_weeks: int | None = None
    renal_normal_stated: bool | None = None
