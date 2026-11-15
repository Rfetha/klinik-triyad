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

    barkod: int
    ad: str
    atc: str
    ek_atc: list[str] = Field(default_factory=list)
    grup_kodu: bool = False
    etkenler: list[str]
    gerekce: str


class DrugCorrectionTable(Contract):
    ust: TableMeta
    onay_tarihi: date  # kullanıcı onayı (K60)
    duzeltmeler: list[DrugCorrection]
