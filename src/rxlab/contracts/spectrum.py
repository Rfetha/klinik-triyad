"""Etkene göre antibiyotik spektrum sırası, elle kurulur (Kart 1.1.j, K40)."""

from pydantic import model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class OrganismSpectrum(Contract):
    """order: dardan genişe etken madde adları (normalize_ad biçimi). Listede olmayan ilaç karşılaştırılmaz."""

    organism: str
    order: list[str]
    source: str

    @model_validator(mode="after")
    def _no_duplicates(self):
        if len(set(self.order)) != len(self.order):
            raise ValueError(f"{self.organism}: order'da tekrar var")
        return self


class SpectrumTable(Contract):
    meta: TableMeta
    organisms: list[OrganismSpectrum]

    def narrower(self, organism: str, drug: str) -> list[str]:
        """`drug`tan daha dar spektrumlu, sıralamada bilinen ilaçlar (dar → geniş)."""
        for e in self.organisms:
            if e.organism == organism and drug in e.order:
                return e.order[: e.order.index(drug)]
        return []
