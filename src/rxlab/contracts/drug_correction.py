"""ilaclardb etken ↔ ATC tutarsızlıkları için onaylı elle düzeltme tablosu (K60)."""

from datetime import date

from pydantic import Field

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class DrugCorrection(Contract):
    """atc ve etkenler DÜZELTİLMİŞ değerlerdir.

    ek_atc: ürünün atc'ye ek taşıdığı kodlar (K74: IM etofenamat M01AG + M02AA06).
    grup_kodu: atc 4-5 karakterlik WHO grup kodudur, tam kod yoktur; kabul edilmiştir (K74).
    """

    barcode: int
    name: str
    atc: str
    extra_atc: list[str] = Field(default_factory=list)
    is_group_code: bool = False
    ingredients: list[str]
    rationale: str


class DrugCorrectionTable(Contract):
    meta: TableMeta
    approval_date: date  # kullanıcı onayı (K60)
    corrections: list[DrugCorrection]
