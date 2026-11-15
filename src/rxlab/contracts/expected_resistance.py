"""EUCAST Expected Resistant Phenotypes v1.2: 10 etken için elle tablo (Kart 1.1.i, K58, K61)."""

from datetime import date
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class ResistanceAgent(Contract):
    """ad PDF'teki yazılışla; atc WHO ile doğrulanmış önek ya da kod.

    yer: tur_satiri = türün kendi satırında "R"; tablo_basligi = tablo başlığındaki toplu cümle
    (o tablodaki bütün türler için geçerli).
    """

    ad: str
    atc: list[str]
    yer: Literal["tur_satiri", "tablo_basligi"]
    dipnot: str | None


class OrganismResistance(Contract):
    """erp_baglama: dogrudan = satır türü adıyla anar; cins_satirindan_yorum = tür cins satırına
    bağlandı, PDF türün cinse dahil olduğunu yazmıyor (K61); satir_yok = yalnız tablo başlığı.
    """

    etken: str
    erp_tablo: str
    erp_sayfa: int  # PDF sayfa numarası
    erp_satir: str | None
    erp_satir_adi: str | None
    erp_baglama: Literal["dogrudan", "cins_satirindan_yorum", "satir_yok"]
    ajanlar: list[ResistanceAgent]


class ExpectedResistanceTable(Contract):
    ust: TableMeta
    onay_tarihi: date  # kullanıcı onayı (K61)
    etkenler: list[OrganismResistance]
