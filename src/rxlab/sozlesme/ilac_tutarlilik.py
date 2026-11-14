"""ilaclardb etken ↔ ATC tutarlılık denetimi çıktısı (K60)."""

from typing import Literal

from pydantic import Field

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme

Sinif = Literal["tutarli", "tutarsiz", "belirsiz", "denetim_disi", "denetlenmedi"]


class UrunSonucu(Sozlesme):
    barkod: int
    ad: str
    atc: str
    etkenler: list[str]
    who_adi: str  # ATC kodunun WHO adı
    neden: str  # hic_eslesme | kismi_eslesme | yakin_eslesme | ...
    titck_adim: str = (
        ""  # tam | onek | marka_form | marka_ikinci | marka; eşleşme yoksa boş
    )
    kanit: str = "who"  # kararı veren kaynak: "who" | "titck" | "yok"
    titck_etken: list[str] = Field(
        default_factory=list
    )  # TİTCK etkin maddeleri; eşleşme yoksa boş


AtcDurumu = Literal[
    "tek_kod",
    "cok_kod",
    "eslesen_kod_yok",
    "cok_etkenli",
    "etken_yok",
    "ilac_degil",
    "who_grup_kodu_gecerli",  # ATC WHO'da 4./5. düzeyde sonlanan geçerli koddur; tamamlanması gerekmez
]


class AtcOnerisi(Sozlesme):
    """ATC'si 7 karakter olmayan ürün için önerilen tamamlama (K64); onaysız, düzeltme tablosuna yazılmaz."""

    barkod: int
    ad: str
    atc: str  # ilaclardb'deki eksik ATC (4 ya da 5 karakter)
    etkenler: list[str]
    durum: AtcDurumu
    kodlar: dict[str, str] = Field(
        default_factory=dict
    )  # önekle başlayan ve etken adına uyan WHO kodu → WHO adı
    grup_adi: str = ""  # who_grup_kodu_gecerli ise kodun WHO grup adı


class IlacTutarlilikTablosu(Sozlesme):
    ust: TabloUstVeri
    sayim: dict[Sinif, int]
    denetlenmedi_nedenleri: dict[
        str, int
    ]  # etken_yok | atc_7_karakter_degil | who_adi_yok
    tutarsiz: list[UrunSonucu]
    belirsiz: list[UrunSonucu]
    tutarli_kanit: dict[str, int] = Field(
        default_factory=dict
    )  # who | titck:<adim> → kayıt
    denetim_disi: list[UrunSonucu] = Field(
        default_factory=list
    )  # WHO adı grup adı, TİTCK da karar veremedi
    atc_onerileri: list[AtcOnerisi] = Field(
        default_factory=list
    )  # atc_7_karakter_degil ve etkensiz ürünler için tamamlama önerisi
    kisayola_dayanan: dict[str, list[int]] = Field(
        default_factory=dict
    )  # yöntem kısayolu (WHO eşanlamı değil, K67) → tutarlı sayılan ürün barkodları
