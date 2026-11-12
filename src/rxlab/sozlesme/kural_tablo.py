"""Her kural tablosunun ortak üst verisi (Kart 1.5, K31, K52)."""

from datetime import date

from rxlab.sozlesme.temel import Sozlesme


class TabloUstVeri(Sozlesme):
    """kural_surum_tarihi geçerliliğin başlangıcıdır; güncel tabloda gecerlilik_son None (K52)."""

    tablo: str
    kaynak: str
    kural_surum_tarihi: date
    gecerlilik_son: date | None

    def gecerli_mi(self, recete_tarihi: date) -> bool:
        return self.gecerlilik_son is None or recete_tarihi <= self.gecerlilik_son
