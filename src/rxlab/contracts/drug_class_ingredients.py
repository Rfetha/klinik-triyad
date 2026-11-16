"""Sınıf → etken/ATC tablosu: sınıfla verilen etkileşimler ve alerji sınıfları (K35, K43)."""

from pydantic import Field

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class DrugClass(Contract):
    """ingredients: sınıfın üyesi etken adları; atc_prefixes: ATC öneki taşıyan her ilaç üyedir.

    aliases: kanonik anahtara inen çekimli yazımlar ("... inhibitorlerinin"); normalize_class_key
    biçiminde, tablo genelinde tekil (K138).
    """

    ingredients: list[str]
    atc_prefixes: list[str]
    source: str
    aliases: list[str] = Field(default_factory=list)


class DrugClassIngredientTable(Contract):
    meta: TableMeta
    drug_classes: dict[
        str, DrugClass
    ]  # anahtar: sınıf adı, normalize_class_key ile yazılmış, rakam korunur ("guclu cyp3a4 inhibitorleri")
