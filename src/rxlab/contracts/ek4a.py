"""EK-4/A bedeli ödenecek ilaçlar listesi, barkodlu satırlar (Kart 1.1.c)."""

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class Ek4aRow(Contract):
    public_no: str
    barcode: int  # Güncel Barkod
    name: str  # boşlukları sadeleştirilmiş
    strength_mg: float | None  # ürün adından (K47)
    old_barcodes: list[int]
    entry_date: (
        str | None
    )  # "Listeye Giriş Tarihi" hücresi, ham (*, çoklu tarih olabilir)
    activation_date: str | None  # "Aktiflenme Tarihi" hücresi, ham
    deactivation_date: str | None  # "Pasiflenme Tarihi" hücresi, ham


class Ek4aTable(Contract):
    meta: TableMeta
    rows: list[Ek4aRow]
