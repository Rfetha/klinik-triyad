"""EK-4/D katılım payı muafiyeti tablosu (Kart 1.1.a). Mevzuat bulgusudur, klinik yasak değil (K23)."""

from typing import Annotated

from pydantic import StringConstraints

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta

# icd_kapsar'ın kabul ettiği biçim: tek kod ya da X-Y aralığı
IcdCode = Annotated[
    str,
    StringConstraints(pattern=r"^[A-Z]\d{2}(\.\d{1,2})?(-[A-Z]\d{2}(\.\d{1,2})?)?$"),
]


class IcdRow(Contract):
    icd: IcdCode | None  # † ‡ * ve boşluk atılmış kod, ör. A17.0; kod değilse None
    icd_raw: list[str]  # icd None ise hücrenin ham metni; normalde boş
    name: str


class Node(Contract):
    """Liste paragraf ağacının bir numaralı satırı (1, 1.1, 1.1.2 ...)."""

    no: str
    name: str
    icd: list[IcdCode]  # satırdaki parantezli ICD kodları ya da aralıkları
    icd_raw: list[
        str
    ]  # kod biçiminde olmayan parantez içeriği (serbest koşul); normalde boş
    star: bool  # (*) endikasyon uyumu aranır; ICD parantezindeki * sayılmaz
    leaf: bool
    disease: str | None  # ICD taşıyan en yakın ata (ya da kendisi) numarası
    is_drug_class: bool  # ad sezgisel olarak ilaç sınıfı; 2.3'te elle doğrulanır


class Ek4dTable(Contract):
    meta: TableMeta
    rows: list[IcdRow]
    nodes: list[Node]
