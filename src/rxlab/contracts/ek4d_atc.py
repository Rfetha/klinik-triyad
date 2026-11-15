"""EK-4/D ilaç yapraklarının ilaclardb ATC bağları (Kart 1.1.e, 1.1.f)."""

from datetime import date
from typing import Literal

from rxlab.contracts.base import Sozlesme
from rxlab.contracts.table_meta import TabloUstVeri

AtcYontemi = Literal["tam", "onek6", "elle"]


class AtcBagi(Sozlesme):
    """atc: tam/onek6 yönteminde tam ATC kodları; elle yönteminde ATC önekleri (kod da olabilir)."""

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
    neden: str  # otomatik eşleşme olmadı ve taslak satırı boş: taslaktaki gerekçe


class Ek4dEslesmeyenTablosu(Sozlesme):
    ust: TabloUstVeri
    eslesmeyenler: list[Eslesmeyen]


class SinifSatiri(Sozlesme):
    """Otomatik eşleşmeyen (ya da otomatiği geçersiz kılınan) bir EK-4/D yaprağının elle eşlemesi."""

    ad: str
    tur: Literal[
        "sinif", "etken"
    ]  # sezgisel sinif bayrağına güvenilmez; elle belirlenir
    atc_onekleri: list[str]  # boş = gerekçelendirilemedi
    gerekce: str


class SinifEslemeTaslagi(Sozlesme):
    """Elle sınıf eşlemesi; onay_tarihi None iken taslaktır, kullanıcı onayı bekler."""

    ust: TabloUstVeri
    onay_tarihi: date | None
    satirlar: dict[str, SinifSatiri]  # EK-4/D düğüm no → satır
