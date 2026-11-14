"""WHO ATC/DDD dizininden alınan 7 karakterli ATC kodu → İngilizce ad tablosu (K60)."""

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme


class AtcWhoTablosu(Sozlesme):
    ust: TabloUstVeri
    adlar: dict[str, str]  # ATC kodu → WHO adı (küçük harf, İngilizce)
    bulunamayan: list[str]  # WHO dizininde satırı olmayan kodlar
