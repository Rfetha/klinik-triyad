"""Etkene göre antibiyotik spektrum sırası, elle kurulur (Kart 1.1.j, K40)."""

from pydantic import model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class OrganismSpectrum(Contract):
    """sira: dardan genişe etken madde adları (normalize_ad biçimi). Listede olmayan ilaç karşılaştırılmaz."""

    etken: str
    sira: list[str]
    kaynak: str

    @model_validator(mode="after")
    def _no_duplicates(self):
        if len(set(self.sira)) != len(self.sira):
            raise ValueError(f"{self.etken}: sira'da tekrar var")
        return self


class SpectrumTable(Contract):
    ust: TableMeta
    etkenler: list[OrganismSpectrum]

    def narrower(self, organism: str, drug: str) -> list[str]:
        """`ilac`tan daha dar spektrumlu, sıralamada bilinen ilaçlar (dar → geniş)."""
        for e in self.etkenler:
            if e.etken == organism and drug in e.sira:
                return e.sira[: e.sira.index(drug)]
        return []
