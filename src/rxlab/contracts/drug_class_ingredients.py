"""Sınıf → etken/ATC tablosu: sınıfla verilen etkileşimler ve alerji sınıfları (K35, K43)."""

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class DrugClass(Contract):
    """ingredients: sınıfın üyesi etken adları; atc_prefixes: ATC öneki taşıyan her ilaç üyedir."""

    ingredients: list[str]
    atc_prefixes: list[str]
    source: str


class DrugClassIngredientTable(Contract):
    meta: TableMeta
    drug_classes: dict[
        str, DrugClass
    ]  # anahtar: sınıf adı, normalize_ad ile yazılmış ("penisilin")
