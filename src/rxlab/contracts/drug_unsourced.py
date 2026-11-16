"""Etkeni boş ve etken kaynağı bulunamayan ürünlerin elle işareti (K100)."""

from datetime import date
from typing import Literal

from pydantic import model_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

# not_a_drug, kub_out_of_evidence: denetim dışı (out_of_audit); unsourced: not_audited kalır, etken uydurulmaz
UnsourcedReason = Literal["not_a_drug", "kub_out_of_evidence", "unsourced"]


class UnsourcedProduct(Contract):
    barcode: int
    name: str
    reason: UnsourcedReason
    rationale: str


class DrugUnsourcedTable(Contract):
    """rules/archive/drug_unsourced_approved.json; yalnız etkeni boş ürünleri içerir."""

    meta: TableMeta
    approval_date: date
    products: list[UnsourcedProduct]

    @model_validator(mode="after")
    def _barcode_unique(self) -> "DrugUnsourcedTable":
        barcodes = [p.barcode for p in self.products]
        if len(set(barcodes)) != len(barcodes):
            raise ValueError("products içinde yinelenen barcode")
        return self
