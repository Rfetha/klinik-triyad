"""ilaclardb etken ↔ ATC tutarsızlıkları için onaylı elle düzeltme tablosu (K60)."""

from datetime import date

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme


class IlacDuzeltme(Sozlesme):
    """atc ve etkenler DÜZELTİLMİŞ değerlerdir."""

    barkod: int
    ad: str
    atc: str
    etkenler: list[str]
    gerekce: str


class IlacDuzeltmeTablosu(Sozlesme):
    ust: TabloUstVeri
    onay_tarihi: date  # kullanıcı onayı (K60)
    duzeltmeler: list[IlacDuzeltme]
