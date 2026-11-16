"""EK-4/E reçete yetkisi tablosu (Kart 1.1.b). Mevzuat bulgusudur, klinik yasak değil (K23)."""

from datetime import date

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class Ek4eRow(Contract):
    index: int  # docx tablo satır sırası (0 tabanlı)
    section: str  # üst başlıklar, " / " ile
    no: str  # değişiklik notu atılmış madde numarası
    drug: str  # değişiklik notu atılmış ilaç adı
    raw_rule: str  # kural hücresinin metni, yalnız boşluklar sadeleştirilmiş
    rule: str  # raw_rule'dan üstü çizili metin ve değişiklik notları atılmış hâl
    valid: bool  # False: üstü çizili (değişmiş/mülga) ya da kural boş
    codes: list[str]  # KY, UH-P, EHU, EHU**, A-72, K-AB, APAT
    specialties: list[str]  # serbest metinden okunan hekim branşları
    report_required: bool | None  # None: metin söylemiyor
    extra_condition: str | None  # koda eklenen koşul (endikasyon, doz, madde atfı)
    free_text: bool  # kural hücresi yalnız kod (+ parantezli koşul) değil
    defer: bool  # yapılandırılamadı: karar anında DEVRET
    structured_on: date | None  # kullanıcı onay tarihi; onaydan önce None


class Ek4eManualRule(Contract):
    """Serbest metinli bir satırın elle yapılandırması (rules/ek4e_manual.json)."""

    drug: str  # kaydın yazıldığı satırın ilaç adı; sıra kaymasına karşı koruma
    codes: list[str]
    specialties: list[str]
    report_required: bool | None
    extra_condition: str | None
    defer: bool


class Ek4eManual(Contract):
    structured_on: date | None  # kullanıcı onay tarihi; onaydan önce None
    rules: dict[int, Ek4eManualRule]  # anahtar: Ek4eRow.sira


class Ek4eTable(Contract):
    meta: TableMeta
    code_definitions: dict[str, str]  # AÇIKLAMALAR'dan alıntı
    rows: list[Ek4eRow]
