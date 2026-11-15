"""EK-4/D ilaç yapraklarının ilaclardb ATC bağları (Kart 1.1.e, 1.1.f)."""

from datetime import date
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

AtcMethod = Literal["tam", "onek6", "elle"]


class AtcLink(Contract):
    """atc: tam/onek6 yönteminde tam ATC kodları; elle yönteminde ATC önekleri (kod da olabilir)."""

    no: str
    ad: str
    atc: list[str]
    yontem: AtcMethod


class Ek4dAtcTable(Contract):
    ust: TableMeta
    baglar: list[AtcLink]


class Unmatched(Contract):
    no: str
    ad: str
    neden: str  # otomatik eşleşme olmadı ve taslak satırı boş: taslaktaki gerekçe


class Ek4dUnmatchedTable(Contract):
    ust: TableMeta
    eslesmeyenler: list[Unmatched]


class DrugClassRow(Contract):
    """Otomatik eşleşmeyen (ya da otomatiği geçersiz kılınan) bir EK-4/D yaprağının elle eşlemesi."""

    ad: str
    tur: Literal[
        "sinif", "etken"
    ]  # sezgisel sinif bayrağına güvenilmez; elle belirlenir
    atc_onekleri: list[str]  # boş = gerekçelendirilemedi
    gerekce: str


class DrugClassMappingDraft(Contract):
    """Elle sınıf eşlemesi; onay_tarihi None iken taslaktır, kullanıcı onayı bekler."""

    ust: TableMeta
    onay_tarihi: date | None
    satirlar: dict[str, DrugClassRow]  # EK-4/D düğüm no → satır
