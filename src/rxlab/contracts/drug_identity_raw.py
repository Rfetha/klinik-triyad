"""İlaç kimlik tablosu: ilaclardb ürünleri (Kart 1.1.d, K55)."""

from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class Product(Contract):
    name: str
    name_normalized: str
    ingredients: list[str]  # boş = etken bilinmiyor (DEFER kaynağı)
    ingredient_source: Literal["ilaclardb", "manual_atc", "none"]
    atc: str
    barcode: int
    strength_mg: float | None  # ürün adından; tablet gücü için (K47)


class DrugIdentityRawTable(Contract):
    meta: TableMeta
    products: list[Product]
