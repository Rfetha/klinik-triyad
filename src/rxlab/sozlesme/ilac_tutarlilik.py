"""ilaclardb etken ↔ ATC tutarlılık denetimi çıktısı (K60)."""

from typing import Literal

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme

Sinif = Literal["tutarli", "tutarsiz", "belirsiz", "denetlenmedi"]


class UrunSonucu(Sozlesme):
    barkod: int
    ad: str
    atc: str
    etkenler: list[str]
    who_adi: str  # ATC kodunun WHO adı
    neden: str  # "hic_eslesme" | "kismi_eslesme" | "yakin_eslesme"


class IlacTutarlilikTablosu(Sozlesme):
    ust: TabloUstVeri
    sayim: dict[Sinif, int]
    denetlenmedi_nedenleri: dict[
        str, int
    ]  # etken_yok | atc_7_karakter_degil | who_adi_yok
    tutarsiz: list[UrunSonucu]
    belirsiz: list[UrunSonucu]
