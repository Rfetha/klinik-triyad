"""EK-4/D ilaç yapraklarının ilaclardb ATC bağları (Kart 1.1.e, 1.1.f)."""

from datetime import date
from typing import Literal

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

AtcMethod = Literal["exact", "prefix6", "manual"]


class AtcLink(Contract):
    """atc: exact/prefix6 yönteminde tam ATC kodları; manual yönteminde ATC önekleri (kod da olabilir)."""

    no: str
    name: str
    atc: list[str]
    method: AtcMethod


class Ek4dAtcTable(Contract):
    meta: TableMeta
    links: list[AtcLink]


class Unmatched(Contract):
    no: str
    name: str
    reason: str  # otomatik eşleşme olmadı ve taslak satırı boş: taslaktaki gerekçe


class Ek4dUnmatchedTable(Contract):
    meta: TableMeta
    unmatched: list[Unmatched]


class DrugClassRow(Contract):
    """Otomatik eşleşmeyen (ya da otomatiği geçersiz kılınan) bir EK-4/D yaprağının elle eşlemesi."""

    name: str
    kind: Literal[
        "drug_class", "ingredient"
    ]  # sezgisel sinif bayrağına güvenilmez; elle belirlenir
    atc_prefixes: list[str]  # boş = gerekçelendirilemedi
    rationale: str


class DrugClassMappingDraft(Contract):
    """Elle sınıf eşlemesi; approval_date None iken taslaktır, kullanıcı onayı bekler."""

    meta: TableMeta
    approval_date: date | None
    rows: dict[str, DrugClassRow]  # EK-4/D düğüm no → satır
