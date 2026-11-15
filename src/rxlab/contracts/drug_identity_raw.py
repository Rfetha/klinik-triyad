"""İlaç kimlik tablosu: ilaclardb ürünleri (Kart 1.1.d, K55)."""

from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class Product(Contract):
    ad: str
    ad_normal: str
    etkenler: list[str]  # boş = etken bilinmiyor (DEVRET kaynağı)
    etken_kaynagi: Literal["ilaclardb", "elle_atc", "yok"]
    atc: str
    barkod: int
    guc_mg: float | None  # ürün adından; tablet gücü için (K47)


class DrugIdentityRawTable(Contract):
    ust: TableMeta
    urunler: list[Product]
