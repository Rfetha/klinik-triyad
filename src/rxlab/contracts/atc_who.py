"""WHO ATC/DDD dizininden alınan 7 karakterli ATC kodu → İngilizce ad tablosu (K60)."""

from pydantic import Field

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class AtcWhoTable(Contract):
    meta: TableMeta
    names: dict[str, str]  # ATC kodu → WHO adı (küçük harf, İngilizce)
    not_found: list[str]  # WHO dizininde satırı olmayan kodlar
    group_names: dict[str, str] = Field(
        default_factory=dict
    )  # ürünlerde kullanılan, WHO'da 4./5. düzeyde sonlanan geçerli kod → grup adı
