"""EUCAST Expected Resistant Phenotypes v1.2: 10 etken için elle tablo (Kart 1.1.i, K58, K61)."""

from datetime import date
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class ResistanceAgent(Contract):
    """ad PDF'teki yazılışla; atc WHO ile doğrulanmış önek ya da kod.

    location: tur_satiri = türün kendi satırında "R"; tablo_basligi = tablo başlığındaki toplu cümle
    (o tablodaki bütün türler için geçerli).
    """

    name: str
    atc: list[str]
    location: Literal["tur_satiri", "tablo_basligi"]
    footnote: str | None


class OrganismResistance(Contract):
    """erp_binding: dogrudan = satır türü adıyla anar; cins_satirindan_yorum = tür cins satırına
    bağlandı, PDF türün cinse dahil olduğunu yazmıyor (K61); satir_yok = yalnız tablo başlığı.
    """

    organism: str
    erp_table: str
    erp_page: int  # PDF sayfa numarası
    erp_row: str | None
    erp_row_name: str | None
    erp_binding: Literal["dogrudan", "cins_satirindan_yorum", "satir_yok"]
    agents: list[ResistanceAgent]


class ExpectedResistanceTable(Contract):
    meta: TableMeta
    approval_date: date  # kullanıcı onayı (K61)
    organisms: list[OrganismResistance]
