"""1. çağrının (okuma) çıktısı: notta yazanın alanlara dökülmüş hali (§3.5, K47).

Model hesap yapmaz; yazılmayan alan None kalır. Tezdeki alanlar zorunludur (değeri
None olabilir); K47 ile eklenen alanlar isteğe bağlıdır, böylece §3.5 örneği aynen geçer.
Kod İngilizce alan adıyla çalışır; modelin gördüğü JSON anahtarları Türkçedir (alias,
`model_boundary.READING_KEYS`, K113); İngilizce anahtarlı girdi de doğrulanır.
"""

from datetime import date
from typing import Annotated, Literal

from pydantic import ConfigDict, Field

from rxlab.contracts.base import Contract
from rxlab.contracts.model_boundary import READING_KEYS

# Why: llama-server şemayı dilbilgisine çevirir; sınırsız liste/metin ham modelde bitmeyen
# döngüye girer (tohum 6: tani_icd10 "N10.00.00..."). Sınır = 5.000 tohumluk üretici ölçümünün
# en büyüğü x2 (alerji 2, lab 4, tanı 3, ICD 3, ilaç 4, kültür 2, antibiyogram 4); tezde sayısal
# sınır yok. ICD öğesi: üretici kodu en çok 5 karakter, EK-4/D aralık yazımı "Z95.5-Z95.9" 11.
MAX_ALLERGIES, MAX_LAB, MAX_DIAGNOSES, MAX_DRUGS = 4, 8, 6, 8
MAX_CULTURES, MAX_ANTIBIOGRAM, MAX_ICD10_LENGTH = 4, 8, 12
Icd10Code = Annotated[str, Field(max_length=MAX_ICD10_LENGTH)]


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
    antibiogram: list[AntibiogramResult] = Field(max_length=MAX_ANTIBIOGRAM)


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
        max_length=MAX_ALLERGIES,
        description="Yalnız alerjen adları (etken ya da sınıf); alerji yoksa ya da yazılmamışsa boş liste; olumsuz ifade yazılmaz (K67).",
    )
    creatinine: float | None
    creatinine_unit: Literal["mg/dL", "µmol/L"] | None
    egfr_stated: float | None
    lab: list[LabResult] = Field(max_length=MAX_LAB)
    culture: list[CultureResult] | None = Field(max_length=MAX_CULTURES)
    diagnosis: list[str] = Field(max_length=MAX_DIAGNOSES)
    diagnosis_icd10: list[Icd10Code] = Field(max_length=MAX_DIAGNOSES)
    drugs: list[DrugReading] = Field(max_length=MAX_DRUGS)
    physician_specialty: str | None
    prescription_date: date | None
    pregnancy_weeks: int | None = None
    renal_normal_stated: bool | None = None
