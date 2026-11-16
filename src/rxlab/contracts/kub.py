"""KÜB kural şeması (§3.2 "KÜB şeması", K38, K48)."""

from datetime import date
from typing import Literal

from pydantic import Field, field_validator, model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.enums import FindingAction, RenalMeasure
from rxlab.contracts.table_meta import TableMeta

BandAction = Literal[
    FindingAction.CONTRAINDICATED,
    FindingAction.DOSE_LIMIT,
    FindingAction.WARN,
    FindingAction.NO_ISSUE,
    FindingAction.LIMITED_DATA,
]


class Band(Contract):
    """Yarı açık ölçü aralığı [lower, upper) ve o aralıktaki eylem; None sınırsız demektir."""

    lower: float | None
    upper: float | None
    action: BandAction
    max_mg_per_day: float | None = None

    @model_validator(mode="after")
    def _consistent(self):
        if (
            self.lower is not None
            and self.upper is not None
            and self.lower >= self.upper
        ):
            raise ValueError("bantta lower < upper olmalı")
        if (self.action == FindingAction.DOSE_LIMIT) != (
            self.max_mg_per_day is not None
        ):
            raise ValueError(
                "max_mg_per_day yalnız DOSE_LIMIT bandında ve orada zorunlu"
            )
        return self


class LabRule(Band):
    """KÜB'deki sayısal lab koşulu (K38); uln_multiple ise sınırlar ÜSN katıdır (ör. ALT > 3 × ÜSN)."""

    measure: str
    uln_multiple: bool = False


class InteractionRule(Contract):
    """partner: etken madde ya da sınıf adı; sınıf, sınıf → etken tablosuyla açılır (K35)."""

    partner: str
    action: Literal[
        FindingAction.CONTRAINDICATED, FindingAction.DOSE_LIMIT, FindingAction.WARN
    ]
    source: str


class FieldSource(Contract):
    """Bir alanın KÜB'deki kanıtı: bölüm, (varsa) sayfa ve metinden birebir alıntı (K122)."""

    section: str
    page: int | None
    quote: str = Field(min_length=1)

    @field_validator("quote")
    @classmethod
    def _quote_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("quote yalnız boşluktan oluşamaz")
        return v


# Why: belge üst verisi ve türetilmiş alanlar KÜB alıntısıyla desteklenmez (K122).
EVIDENCE_EXEMPT_FIELDS = frozenset(
    {"active_ingredient", "kub_date", "source", "conflicts", "field_sources"}
)


class KubRule(Contract):
    active_ingredient: str
    kub_date: date | None
    measure: RenalMeasure | None
    bands: list[Band]
    normal_max_mg_per_day: float | None
    indication: list[str] | None
    condition: str | None
    lab: list[LabRule]
    pregnancy: Literal[FindingAction.CONTRAINDICATED, FindingAction.WARN] | None
    hypersensitivity: list[str]
    interactions: list[InteractionRule]
    source: str
    conflicts: list[str]
    # Anahtar: alan adı ya da liste öğesi için "bands[0]"; kanıt denetimi parsers/kub_evidence_check.py.
    field_sources: dict[str, FieldSource] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _measure_required(self):
        if self.bands and self.measure is None:
            raise ValueError("böbrek bandı olan kuralda measure zorunlu")
        return self


class KubTable(Contract):
    """Bir KÜB kural dosyası: üst veri + etken başına bir kural (en güncel KÜB esas, K8)."""

    meta: TableMeta
    rules: list[KubRule]

    @model_validator(mode="after")
    def _ingredient_unique(self):
        ingredients = [k.active_ingredient for k in self.rules]
        if len(set(ingredients)) != len(ingredients):
            raise ValueError("her etken madde tabloda bir kez yer alır (K8)")
        return self
