"""EK-4/D ilaç yapraklarının ilaclardb ATC bağları (Kart 1.1.e, 1.1.f)."""

from datetime import date
from typing import Literal

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme

AtcYontemi = Literal["tam", "onek6", "sinif_otomatik", "sinif_elle"]


class AtcBagi(Sozlesme):
    """Etken yaprağında atc tam ATC kodlarıdır; sınıf yaprağında ATC öneklerdir."""

    no: str
    ad: str
    atc: list[str]
    yontem: AtcYontemi


class Ek4dAtcTablosu(Sozlesme):
    ust: TabloUstVeri
    baglar: list[AtcBagi]


class Eslesmeyen(Sozlesme):
    no: str
    ad: str
    neden: Literal["etken_bulunamadi", "sinif_eslemesi_yok"]


class Ek4dEslesmeyenTablosu(Sozlesme):
    ust: TabloUstVeri
    eslesmeyenler: list[Eslesmeyen]


class SinifSatiri(Sozlesme):
    ad: str
    atc_onekleri: list[str]  # boş = gerekçelendirilemedi
    gerekce: str


class SinifEslemeTaslagi(Sozlesme):
    """Elle sınıf eşlemesi; onay_tarihi None iken taslaktır, kullanıcı onayı bekler."""

    ust: TabloUstVeri
    onay_tarihi: date | None
    satirlar: dict[str, SinifSatiri]  # EK-4/D düğüm no → satır
