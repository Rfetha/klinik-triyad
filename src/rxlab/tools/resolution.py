"""Bir reçete satırının kimlik ve doz çözümü; kural motorlarının ortak girdisi."""

from dataclasses import dataclass
from math import inf

from rxlab.contracts.tool_output import DrugIdentity, Finding, Range


@dataclass(frozen=True)
class Resolution:
    read_name: str
    ingredients: tuple[str, ...]  # normalize_name edilmiş, KÜB'deki ad; boş = etken yok
    atc: str | None
    dose_low: float  # günlük mg; bilinmiyorsa 0.0
    dose_high: float  # günlük mg; bilinmiyorsa inf
    dose_missing_fields: tuple[str, ...]  # "doz_mg" ve/ya da "kez_gun"
    findings: tuple[Finding, ...]  # IDENTITY bulguları

    @property
    def identity(self) -> DrugIdentity:
        finite = self.dose_high != inf
        return DrugIdentity(
            read_name=self.read_name,
            active_ingredient=" + ".join(self.ingredients) or None,
            atc=self.atc,
            daily_dose_mg=Range(lower=self.dose_low, upper=self.dose_high)
            if finite
            else None,
        )

    @property
    def name(self) -> str:
        return " + ".join(self.ingredients) or self.read_name
