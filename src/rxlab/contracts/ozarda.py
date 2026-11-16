"""Özarda 2014 Türk biyokimya referans aralıkları (Kart 1.1.g). Lab motorunun referans kaynağı."""

from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class OzardaRange(Contract):
    """Tablodaki bir parametrik RI satırı; sayfa dergi sayfasıdır (1823-1833)."""

    sex: Literal["E+K", "E", "K"]
    age: (
        str | None
    )  # tablodaki yazılışla: "<50", "≥50", "20–29"; yaş kırılımı yoksa None
    lower: float
    upper: float
    table: Literal["Table 5", "Table 6"]
    page: int


class OzardaTest(Contract):
    code: str  # makaledeki kısaltma: TP, ALB, UN, CRE, ...
    unit: str
    ranges: list[OzardaRange]
    manufacturer_recommendation_raw: list[
        str
    ]  # Table 6 son sütunu satır satır, yorumlanmamış


class OzardaTable(Contract):
    meta: TableMeta
    tests: list[OzardaTest]
