"""EK-4/D katılım payı muafiyeti tablosu (Kart 1.1.a). Mevzuat bulgusudur, klinik yasak değil (K23)."""

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme


class IcdSatiri(Sozlesme):
    icd: str  # † ‡ * işaretleri atılmış kod, ör. A17.0
    ad: str


class Dugum(Sozlesme):
    """Liste paragraf ağacının bir numaralı satırı (1, 1.1, 1.1.2 ...)."""

    no: str
    ad: str
    icd: list[str]  # satırdaki parantezli ICD kodları ya da aralıkları
    yildiz: bool  # (*) endikasyon uyumu aranır; ICD parantezindeki * sayılmaz
    yaprak: bool
    hastalik: str | None  # ICD taşıyan en yakın ata (ya da kendisi) numarası
    sinif: bool  # ad sezgisel olarak ilaç sınıfı; 2.3'te elle doğrulanır


class Ek4dTablosu(Sozlesme):
    ust: TabloUstVeri
    satirlar: list[IcdSatiri]
    dugumler: list[Dugum]
