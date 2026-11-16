"""Birleşik ilaç kimlik veri seti: ürün başına bir satır (K89).

Kaynaklar rules/archive/ altında ayrı kalır; bu tablo onlardan üretilir (parsers/drug_identity.py).
"""

from datetime import date
from typing import Literal

from pydantic import model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.drug_consistency import (
    Audit,
    ConsistencyClass,
    KubEvidence,
    KubMismatchClass,
)
from rxlab.contracts.drug_identity_raw import Product
from rxlab.contracts.table_meta import TableMeta


class ApprovedCorrection(Contract):
    """Kullanıcı onaylı etken ve ATC düzeltmesi (K60); alanlar DÜZELTİLMİŞ değerlerdir."""

    name: str  # düzeltme tablosundaki ürün adı; ilaclardb adından boşluk farkı olabilir
    ingredients: list[str]
    atc: str
    extra_atc: list[str]
    is_group_code: bool
    rationale: str
    decision_ref: str | None  # gerekçedeki ilk K numarası; yoksa None


class KubMismatchApproval(Contract):
    """Etken kümesi KÜB'den farklı çıkan ürünün elle sınıfı (K71); alıntı KÜB'ün etkin madde satırıdır."""

    mismatch_class: KubMismatchClass
    rationale: str
    kub_active_ingredient_line: str
    decision_ref: (
        str | None
    )  # gerekçedeki son K numarası ("K.. emsali" sayılmaz); yoksa None


class DrugIdentityProduct(Contract):
    barcode: int
    name: str
    name_normalized: str
    strength_mg: float | None
    raw_ingredients: list[str]  # ilaclardb; boş = etken bilinmiyor
    ingredient_source: Literal["ilaclardb", "manual_atc", "none"]
    raw_atc: str  # ilaclardb
    approved: ApprovedCorrection | None
    atc: str  # geçerli ATC: onaylı düzeltme varsa onun ATC'si, yoksa ham
    consistency_class: ConsistencyClass  # ham denetimin hükmü (sayımların kaynağı)
    reason: str
    raw_audit: Audit
    corrected_audit: Audit | None  # yalnız onaylı düzeltmesi olan üründe
    kub: KubEvidence | None  # ürünün KÜB etkin madde kanıtı; hesaplanmadıysa None
    kub_mismatch: KubMismatchApproval | None

    @model_validator(mode="after")
    def _class_same_as_raw_audit(self) -> "DrugIdentityProduct":
        if (self.consistency_class, self.reason) != (
            self.raw_audit.consistency_class,
            self.raw_audit.reason,
        ):
            raise ValueError("consistency_class/reason raw_audit ile aynı olmalı")
        if (self.approved is None) != (self.corrected_audit is None):
            raise ValueError("corrected_audit yalnız onaylı düzeltmeyle birlikte")
        if self.atc != (self.approved.atc if self.approved else self.raw_atc):
            raise ValueError("atc onaylıysa approved.atc, değilse raw_atc olmalı")
        return self

    def raw_product(self) -> Product:
        return Product(
            name=self.name, name_normalized=self.name_normalized, ingredients=self.raw_ingredients,
            ingredient_source=self.ingredient_source, atc=self.raw_atc, barcode=self.barcode,
            strength_mg=self.strength_mg,
        )  # fmt: skip


class DrugIdentityTable(Contract):
    meta: TableMeta  # rule_version_date ilaclardb sürümüdür
    source_versions: dict[str, date]  # kaynak dosya adı → rule_version_date
    approval_date: date  # onaylı düzeltme tablosunun onay tarihi
    products: list[DrugIdentityProduct]

    @model_validator(mode="after")
    def _products_filled_and_barcode_unique(self) -> "DrugIdentityTable":
        if not self.products:
            raise ValueError("products boş olamaz")
        barcodes = [u.barcode for u in self.products]
        if len(set(barcodes)) != len(barcodes):
            raise ValueError("products içinde yinelenen barcode")
        return self
