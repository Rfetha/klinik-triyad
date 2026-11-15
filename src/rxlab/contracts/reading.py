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
    deger: float
    birim: str | None


class AntibiogramResult(Contract):
    antibiyotik: str
    sonuc: Literal["S", "I", "R"] | None
    mic: float | None


class CultureResult(Contract):
    etken: str
    numune: str | None
    antibiyogram: list[AntibiogramResult]


class DrugReading(Contract):
    ad: str
    doz_mg: float | None
    kez_gun: int | None


class Reading(Contract):
    yas: int | None
    cinsiyet: Literal["K", "E"] | None
    kilo_kg: float | None
    gebelik: bool | None
    alerjiler: list[str] = Field(
        description="Yalnız alerjen adları (etken ya da sınıf); alerji yoksa ya da yazılmamışsa boş liste; olumsuz ifade yazılmaz (K67)."
    )
    kreatinin: float | None
    kreatinin_birim: Literal["mg/dL", "µmol/L"] | None
    egfr_yazili: float | None
    lab: list[LabResult]
    kultur: list[CultureResult] | None
    tani: list[str]
    tani_icd10: list[str]
    ilaclar: list[DrugReading]
    hekim_brans: str | None
    recete_tarihi: date | None
    gebelik_hafta: int | None = None
    bobrek_normal_yazili: bool | None = None
