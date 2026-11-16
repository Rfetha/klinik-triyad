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

# Why (K125): llama-server şemayı dilbilgisine çevirir; sınırsız liste ham modelde bitmeyen
# döngüye girer (tohum 6: tani_icd10 "N10.00.00..."). Dilbilgisi sınırı SESSİZCE keser (sınır
# üstü öğe düşer, HHR riski): bu yüzden yalnız döngü görülen ICD listesi dardır (6 kod, öğe 12
# karakter; EK-4/D aralık yazımı "Z95.5-Z95.9" 11), diğerleri geniş. Tezde sayı yok; `diagnosis`
# K125'te adı geçmez, ICD listesiyle eşit tutuldu. Sınıra tam ulaşan liste kesilmiş sayılır
# (`lists_at_limit`; read_note TruncatedOutput yükseltir).
MAX_DIAGNOSES, MAX_ALLERGIES, MAX_DRUGS, MAX_LAB = 6, 12, 20, 30
MAX_CULTURES, MAX_ANTIBIOGRAM, MAX_ICD10_LENGTH = 10, 30, 12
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


def lists_at_limit(reading: Reading) -> list[str]:
    """Sınırına tam ulaşan listelerin alan adları; boş değilse dilbilgisi çıktıyı kesmiş olabilir."""
    top = {
        "allergies": (reading.allergies, MAX_ALLERGIES),
        "lab": (reading.lab, MAX_LAB),
        "culture": (reading.culture or [], MAX_CULTURES),
        "diagnosis": (reading.diagnosis, MAX_DIAGNOSES),
        "diagnosis_icd10": (reading.diagnosis_icd10, MAX_DIAGNOSES),
        "drugs": (reading.drugs, MAX_DRUGS),
    }
    full = [name for name, (items, limit) in top.items() if len(items) == limit]
    if any(len(c.antibiogram) == MAX_ANTIBIOGRAM for c in reading.culture or []):
        full.append("antibiogram")
    return full
