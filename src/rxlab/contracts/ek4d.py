"""EK-4/D katılım payı muafiyeti tablosu (Kart 1.1.a). Mevzuat bulgusudur, klinik yasak değil (K23)."""

from typing import Annotated

from pydantic import StringConstraints

from rxlab.contracts.base import Sozlesme
from rxlab.contracts.table_meta import TabloUstVeri

# icd_kapsar'ın kabul ettiği biçim: tek kod ya da X-Y aralığı
IcdKodu = Annotated[
    str,
    StringConstraints(pattern=r"^[A-Z]\d{2}(\.\d{1,2})?(-[A-Z]\d{2}(\.\d{1,2})?)?$"),
]


class IcdSatiri(Sozlesme):
    icd: IcdKodu | None  # † ‡ * ve boşluk atılmış kod, ör. A17.0; kod değilse None
    icd_ham: list[str]  # icd None ise hücrenin ham metni; normalde boş
    ad: str


class Dugum(Sozlesme):
    """Liste paragraf ağacının bir numaralı satırı (1, 1.1, 1.1.2 ...)."""

    no: str
    ad: str
    icd: list[IcdKodu]  # satırdaki parantezli ICD kodları ya da aralıkları
    icd_ham: list[
        str
    ]  # kod biçiminde olmayan parantez içeriği (serbest koşul); normalde boş
    yildiz: bool  # (*) endikasyon uyumu aranır; ICD parantezindeki * sayılmaz
    yaprak: bool
    hastalik: str | None  # ICD taşıyan en yakın ata (ya da kendisi) numarası
    sinif: bool  # ad sezgisel olarak ilaç sınıfı; 2.3'te elle doğrulanır


class Ek4dTablosu(Sozlesme):
    ust: TabloUstVeri
    satirlar: list[IcdSatiri]
    dugumler: list[Dugum]
