"""Sınıf → etken/ATC tablosu: sınıfla verilen etkileşimler ve alerji sınıfları (K35, K43)."""

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class DrugClass(Contract):
    """etkenler: sınıfın üyesi etken adları; atc_onekleri: ATC öneki taşıyan her ilaç üyedir."""

    etkenler: list[str]
    atc_onekleri: list[str]
    kaynak: str


class DrugClassIngredientTable(Contract):
    ust: TableMeta
    siniflar: dict[
        str, DrugClass
    ]  # anahtar: sınıf adı, normalize_ad ile yazılmış ("penisilin")
