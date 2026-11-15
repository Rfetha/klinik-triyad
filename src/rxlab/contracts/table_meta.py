"""Her kural tablosunun ortak üst verisi (Kart 1.5, K31, K52)."""

from datetime import date

from rxlab.contracts.base import Contract


class TableMeta(Contract):
    """kural_surum_tarihi geçerliliğin başlangıcıdır; güncel tabloda gecerlilik_son None (K52)."""

    tablo: str
    kaynak: str
    kural_surum_tarihi: date
    gecerlilik_son: date | None

    def is_valid_on(self, prescription_date: date) -> bool:
        return self.gecerlilik_son is None or prescription_date <= self.gecerlilik_son
