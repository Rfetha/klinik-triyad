"""Bir reçete satırının kimlik ve doz çözümü; kural motorlarının ortak girdisi."""

from dataclasses import dataclass
from math import inf

from rxlab.contracts.tool_output import DrugIdentity, Finding, Range


@dataclass(frozen=True)
class Resolution:
    okunan_ad: str
    etkenler: tuple[str, ...]  # normalize_name edilmiş, KÜB'deki ad; boş = etken yok
    atc: str | None
    doz_alt: float  # günlük mg; bilinmiyorsa 0.0
    doz_ust: float  # günlük mg; bilinmiyorsa inf
    doz_eksik: tuple[str, ...]  # "doz_mg" ve/ya da "kez_gun"
    bulgular: tuple[Finding, ...]  # KIMLIK bulguları

    @property
    def kimlik(self) -> DrugIdentity:
        finite = self.doz_ust != inf
        return DrugIdentity(
            okunan_ad=self.okunan_ad,
            etken=" + ".join(self.etkenler) or None,
            atc=self.atc,
            gunluk_doz_mg=Range(alt=self.doz_alt, ust=self.doz_ust) if finite else None,
        )

    @property
    def ad(self) -> str:
        return " + ".join(self.etkenler) or self.okunan_ad
