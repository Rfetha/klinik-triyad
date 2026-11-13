"""Etkene göre antibiyotik spektrum sırası, elle kurulur (Kart 1.1.j, K40)."""

from pydantic import model_validator

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme


class EtkenSpektrumu(Sozlesme):
    """sira: dardan genişe etken madde adları (normalize_ad biçimi). Listede olmayan ilaç karşılaştırılmaz."""

    etken: str
    sira: list[str]
    kaynak: str

    @model_validator(mode="after")
    def _tekrarsiz(self):
        if len(set(self.sira)) != len(self.sira):
            raise ValueError(f"{self.etken}: sira'da tekrar var")
        return self


class SpektrumTablosu(Sozlesme):
    ust: TabloUstVeri
    etkenler: list[EtkenSpektrumu]

    def daha_dar(self, etken: str, ilac: str) -> list[str]:
        """`ilac`tan daha dar spektrumlu, sıralamada bilinen ilaçlar (dar → geniş)."""
        for e in self.etkenler:
            if e.etken == etken and ilac in e.sira:
                return e.sira[: e.sira.index(ilac)]
        return []
