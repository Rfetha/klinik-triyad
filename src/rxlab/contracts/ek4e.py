"""EK-4/E reçete yetkisi tablosu (Kart 1.1.b). Mevzuat bulgusudur, klinik yasak değil (K23)."""

from datetime import date

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class Ek4eRow(Contract):
    sira: int  # docx tablo satır sırası (0 tabanlı)
    bolum: str  # üst başlıklar, " / " ile
    no: str  # değişiklik notu atılmış madde numarası
    ilac: str  # değişiklik notu atılmış ilaç adı
    ham_kural: str  # kural hücresinin metni, yalnız boşluklar sadeleştirilmiş
    kural: str  # ham_kural'dan üstü çizili metin ve değişiklik notları atılmış hâl
    gecerli: bool  # False: üstü çizili (değişmiş/mülga) ya da kural boş
    kodlar: list[str]  # KY, UH-P, EHU, EHU**, A-72, K-AB, APAT
    branslar: list[str]  # serbest metinden okunan hekim branşları
    rapor_gerekli: bool | None  # None: metin söylemiyor
    ek_kosul: str | None  # koda eklenen koşul (endikasyon, doz, madde atfı)
    serbest_metin: bool  # kural hücresi yalnız kod (+ parantezli koşul) değil
    devret: bool  # yapılandırılamadı: karar anında DEVRET
    yapilandirildi: date | None  # kullanıcı onay tarihi; onaydan önce None


class Ek4eManualRule(Contract):
    """Serbest metinli bir satırın elle yapılandırması (rules/ek4e_manual.json)."""

    ilac: str  # kaydın yazıldığı satırın ilaç adı; sıra kaymasına karşı koruma
    kodlar: list[str]
    branslar: list[str]
    rapor_gerekli: bool | None
    ek_kosul: str | None
    devret: bool


class Ek4eManual(Contract):
    yapilandirildi: date | None  # kullanıcı onay tarihi; onaydan önce None
    kurallar: dict[int, Ek4eManualRule]  # anahtar: Ek4eRow.sira


class Ek4eTable(Contract):
    ust: TableMeta
    kod_tanimlari: dict[str, str]  # AÇIKLAMALAR'dan alıntı
    satirlar: list[Ek4eRow]
