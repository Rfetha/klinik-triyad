"""Özarda 2014 Türk biyokimya referans aralıkları (Kart 1.1.g). Lab motorunun referans kaynağı."""

from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class OzardaRange(Contract):
    """Tablodaki bir parametrik RI satırı; sayfa dergi sayfasıdır (1823-1833)."""

    cinsiyet: Literal["E+K", "E", "K"]
    yas: (
        str | None
    )  # tablodaki yazılışla: "<50", "≥50", "20–29"; yaş kırılımı yoksa None
    alt: float
    ust: float
    tablo: Literal["Table 5", "Table 6"]
    sayfa: int


class OzardaTest(Contract):
    kod: str  # makaledeki kısaltma: TP, ALB, UN, CRE, ...
    birim: str
    araliklar: list[OzardaRange]
    uretici_onerisi_ham: list[str]  # Table 6 son sütunu satır satır, yorumlanmamış


class OzardaTable(Contract):
    ust: TableMeta
    testler: list[OzardaTest]
