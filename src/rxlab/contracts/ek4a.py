"""EK-4/A bedeli ödenecek ilaçlar listesi, barkodlu satırlar (Kart 1.1.c)."""

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class Ek4aRow(Contract):
    kamu_no: str
    barkod: int  # Güncel Barkod
    ad: str  # boşlukları sadeleştirilmiş
    guc_mg: float | None  # ürün adından (K47)
    eski_barkodlar: list[int]
    giris: str | None  # "Listeye Giriş Tarihi" hücresi, ham (*, çoklu tarih olabilir)
    aktiflenme: str | None  # "Aktiflenme Tarihi" hücresi, ham
    pasiflenme: str | None  # "Pasiflenme Tarihi" hücresi, ham


class Ek4aTable(Contract):
    ust: TableMeta
    satirlar: list[Ek4aRow]
