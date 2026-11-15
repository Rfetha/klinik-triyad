"""Aracın çıktısı: değerler ve bulgular; karar yok (K26, §3.5)."""

from typing import Literal

from pydantic import Field, model_validator

from rxlab.sozlesme.etiketler import Eylem, KontrolTuru
from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme


class Aralik(Sozlesme):
    """Kapalı aralık [alt, ust]; kesin değerde alt == ust (değişmezlik b)."""

    alt: float
    ust: float

    @model_validator(mode="after")
    def _sirali(self):
        if self.alt > self.ust:
            raise ValueError("aralıkta alt <= ust olmalı")
        return self

    @classmethod
    def kesin(cls, deger: float) -> "Aralik":
        return cls(alt=deger, ust=deger)


class IlacKimligi(Sozlesme):
    """etken None ise kimlik çözülemedi (KIMLIK bulgusu ayrıca döner)."""

    okunan_ad: str
    etken: str | None
    atc: str | None
    gunluk_doz_mg: Aralik | None


class BobrekOlcusu(Sozlesme):
    """egfr mL/dk/1,73 m² (CKD-EPI 2021), crcl mL/dk (Cockcroft-Gault)."""

    kreatinin_mg_dl: Aralik | None
    egfr: Aralik | None
    crcl: Aralik | None


class LabIsareti(Sozlesme):
    """Özarda 2014 referans aralığı dışındaki lab değeri (K39)."""

    test: str
    deger: float
    birim: str
    durum: Literal["DUSUK", "YUKSEK"]
    alt_sinir: float
    ust_sinir: float


class SkorSonucu(Sozlesme):
    ad: str
    deger: Aralik


class Bulgu(Sozlesme):
    """Tek bir kontrolün sonucu. eksik_alanlar, eylem kümesi birden çok elemanlıysa doludur."""

    kontrol: KontrolTuru
    ilaclar: list[str]
    kural: str
    kaynak: str
    eylem_kumesi: list[Eylem] = Field(min_length=1)
    eksik_alanlar: list[str]
    deger: str | None = None

    @model_validator(mode="after")
    def _tutarli(self):
        if len(set(self.eylem_kumesi)) != len(self.eylem_kumesi):
            raise ValueError("eylem_kumesi tekrar içeremez")
        if (len(self.eylem_kumesi) > 1) != bool(self.eksik_alanlar):
            raise ValueError(
                "eksik_alanlar yalnız ve ancak eylem kümesi belirsizse dolu olur"
            )
        return self


class Celiski(Sozlesme):
    """Aynı ilaç çiftine iki KÜB'ün farklı şiddet vermesi; Bulgu'da ağır olan alınır (§3.2, K8)."""

    ilaclar: list[str] = Field(min_length=2, max_length=2)
    siddetler: list[Eylem]
    kaynaklar: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def _celisir(self):
        if len(set(self.siddetler)) < 2:
            raise ValueError("çelişki en az iki farklı şiddet taşımalı")
        return self


class EucastYorumu(Sozlesme):
    """Reçetedeki antibiyotiğin kültürdeki etkene karşı EUCAST yorumu (§3.5, K40).

    kaynak: kultur = kültürde yazılı S/I/R; mic = MIC EUCAST sınırıyla çevrildi;
    beklenen_direnc = doğal direnç (R sayılır); test_edilmedi = kültürde yok (kategori None).
    """

    etken: str
    antibiyotik: str
    kategori: Literal["S", "I", "R"] | None
    kaynak: Literal["kultur", "mic", "beklenen_direnc", "test_edilmedi"]
    mic: float | None
    s_en_fazla: float | None
    r_den_buyuk: float | None
    daha_dar_duyarli: list[str]


class AracCiktisi(Sozlesme):
    ilaclar: list[IlacKimligi]
    bobrek: BobrekOlcusu
    lab_isaretleri: list[LabIsareti]
    skorlar: list[SkorSonucu]
    bulgular: list[Bulgu]
    celiskiler: list[Celiski]
    # Why: varsayılan boş; kültürsüz okumalarda alan yok, mevcut örnek ve şema bozulmaz
    eucast_yorumlari: list[EucastYorumu] = Field(default_factory=list)
    kural_surumleri: list[TabloUstVeri]


# Why: SUT EK-4/D (muafiyet) ve EK-4/E (yetki) mevzuattır, klinik değildir (CLAUDE.md kural 4,
# K23); KURAL_EKSIK bu kontrollerden geliyorsa mevzuat DEVRET'i olur. Tek tanım burada;
# doğrulayıcı araca bağlanmadan buradan alır (K26).
MEVZUAT_KONTROLLERI = frozenset({KontrolTuru.EK4D, KontrolTuru.EK4E})


def mevzuat_bulgusu_mu(bulgu: Bulgu) -> bool:
    return bulgu.kontrol in MEVZUAT_KONTROLLERI
