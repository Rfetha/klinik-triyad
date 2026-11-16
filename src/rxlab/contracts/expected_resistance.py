"""EUCAST Expected Resistant Phenotypes v1.2: 10 etken için elle tablo (Kart 1.1.i, K58, K61)."""

from datetime import date
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class ResistanceAgent(Contract):
    """ad PDF'teki yazılışla; atc WHO ile doğrulanmış önek ya da kod.

    location: species_row = türün kendi satırında "R"; table_heading = tablo başlığındaki toplu cümle
    (o tablodaki bütün türler için geçerli).
    """

    name: str
    atc: list[str]
    location: Literal["species_row", "table_heading"]
    footnote: str | None


class OrganismResistance(Contract):
    """erp_binding: direct = satır türü adıyla anar; genus_row_inference = tür cins satırına
    bağlandı, PDF türün cinse dahil olduğunu yazmıyor (K61); no_row = yalnız tablo başlığı.
    """

    organism: str
    erp_table: str
    erp_page: int  # PDF sayfa numarası
    erp_row: str | None
    erp_row_name: str | None
    erp_binding: Literal["direct", "genus_row_inference", "no_row"]
    agents: list[ResistanceAgent]


class ExpectedResistanceTable(Contract):
    meta: TableMeta
    approval_date: date  # kullanıcı onayı (K61)
    organisms: list[OrganismResistance]
