"""KÜB kural şeması (§3.2 "KÜB şeması", K38, K48)."""

from datetime import date
from typing import Literal

from pydantic import model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.enums import FindingAction, RenalMeasure
from rxlab.contracts.table_meta import TableMeta

BandAction = Literal[
    FindingAction.KONTRENDIKASYON,
    FindingAction.DOZ_SINIRI,
    FindingAction.UYAR,
    FindingAction.UYGUN,
    FindingAction.VERI_SINIRLI,
]


class Band(Contract):
    """Yarı açık ölçü aralığı [alt, ust) ve o aralıktaki eylem; None sınırsız demektir."""

    alt: float | None
    ust: float | None
    eylem: BandAction
    maks_mg_gun: float | None = None

    @model_validator(mode="after")
    def _consistent(self):
        if self.alt is not None and self.ust is not None and self.alt >= self.ust:
            raise ValueError("bantta alt < ust olmalı")
        if (self.eylem == FindingAction.DOZ_SINIRI) != (self.maks_mg_gun is not None):
            raise ValueError("maks_mg_gun yalnız DOZ_SINIRI bandında ve orada zorunlu")
        return self


class LabRule(Band):
    """KÜB'deki sayısal lab koşulu (K38); usn_kati ise sınırlar ÜSN katıdır (ör. ALT > 3 × ÜSN)."""

    olcu: str
    usn_kati: bool = False


class InteractionRule(Contract):
    """ile: etken madde ya da sınıf adı; sınıf, sınıf → etken tablosuyla açılır (K35)."""

    ile: str
    eylem: Literal[
        FindingAction.KONTRENDIKASYON, FindingAction.DOZ_SINIRI, FindingAction.UYAR
    ]
    kaynak: str


class KubRule(Contract):
    etken: str
    kub_tarih: date | None
    olcu: RenalMeasure | None
    bantlar: list[Band]
    normal_maks_mg_gun: float | None
    endikasyon: list[str] | None
    kosul: str | None
    lab: list[LabRule]
    gebelik: Literal[FindingAction.KONTRENDIKASYON, FindingAction.UYAR] | None
    asiri_duyarlilik: list[str]
    etkilesim: list[InteractionRule]
    kaynak: str
    cakisma: list[str]

    @model_validator(mode="after")
    def _measure_required(self):
        if self.bantlar and self.olcu is None:
            raise ValueError("böbrek bandı olan kuralda olcu zorunlu")
        return self


class KubTable(Contract):
    """Bir KÜB kural dosyası: üst veri + etken başına bir kural (en güncel KÜB esas, K8)."""

    ust: TableMeta
    kurallar: list[KubRule]

    @model_validator(mode="after")
    def _ingredient_unique(self):
        ingredients = [k.etken for k in self.kurallar]
        if len(set(ingredients)) != len(ingredients):
            raise ValueError("her etken madde tabloda bir kez yer alır (K8)")
        return self
