"""KÜB kural şeması (§3.2 "KÜB şeması", K38, K48)."""

from datetime import date
from typing import Literal

from pydantic import model_validator

from rxlab.sozlesme.etiketler import Eylem, Olcu
from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme

BantEylemi = Literal[
    Eylem.KONTRENDIKASYON, Eylem.DOZ_SINIRI, Eylem.UYAR, Eylem.UYGUN, Eylem.VERI_SINIRLI
]


class Bant(Sozlesme):
    """Yarı açık ölçü aralığı [alt, ust) ve o aralıktaki eylem; None sınırsız demektir."""

    alt: float | None
    ust: float | None
    eylem: BantEylemi
    maks_mg_gun: float | None = None

    @model_validator(mode="after")
    def _tutarli(self):
        if self.alt is not None and self.ust is not None and self.alt >= self.ust:
            raise ValueError("bantta alt < ust olmalı")
        if (self.eylem == Eylem.DOZ_SINIRI) != (self.maks_mg_gun is not None):
            raise ValueError("maks_mg_gun yalnız DOZ_SINIRI bandında ve orada zorunlu")
        return self


class LabKurali(Bant):
    """KÜB'deki sayısal lab koşulu (K38); usn_kati ise sınırlar ÜSN katıdır (ör. ALT > 3 × ÜSN)."""

    olcu: str
    usn_kati: bool = False


class EtkilesimKurali(Sozlesme):
    """ile: etken madde ya da sınıf adı; sınıf, sınıf → etken tablosuyla açılır (K35)."""

    ile: str
    eylem: Literal[Eylem.KONTRENDIKASYON, Eylem.DOZ_SINIRI, Eylem.UYAR]
    kaynak: str


class KubKurali(Sozlesme):
    etken: str
    kub_tarih: date | None
    olcu: Olcu | None
    bantlar: list[Bant]
    normal_maks_mg_gun: float | None
    endikasyon: list[str] | None
    kosul: str | None
    lab: list[LabKurali]
    gebelik: Literal[Eylem.KONTRENDIKASYON, Eylem.UYAR] | None
    asiri_duyarlilik: list[str]
    etkilesim: list[EtkilesimKurali]
    kaynak: str
    cakisma: list[str]

    @model_validator(mode="after")
    def _olcu_gerekli(self):
        if self.bantlar and self.olcu is None:
            raise ValueError("böbrek bandı olan kuralda olcu zorunlu")
        return self


class KubTablosu(Sozlesme):
    """Bir KÜB kural dosyası: üst veri + etken başına bir kural (en güncel KÜB esas, K8)."""

    ust: TabloUstVeri
    kurallar: list[KubKurali]

    @model_validator(mode="after")
    def _etken_tekil(self):
        etkenler = [k.etken for k in self.kurallar]
        if len(set(etkenler)) != len(etkenler):
            raise ValueError("her etken madde tabloda bir kez yer alır (K8)")
        return self
