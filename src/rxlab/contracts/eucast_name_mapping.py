"""EUCAST antibiyotik adı (İngilizce) ↔ ATC ↔ ilaclardb etken adı, elle tablo (Kart 1.1.i, K58)."""

import re
from typing import Literal

from pydantic import field_validator

from rxlab.contracts.base import Contract
from rxlab.contracts.table_meta import TableMeta


class NameMapping(Contract):
    """no_ingredient: ilaclardb'de ürün var ama etken alanı boş (K55); no_product: bu ATC'li ürün yok;
    suspicious: ürünlerin etken alanı ATC ile tutarsız; atc_uncertain: ATC kararlaştırılamadı."""

    eucast_name: str  # MicBreakpoint.antibiotic ile birebir
    atc: str | None
    ilaclardb_ingredients: list[str]  # bu ATC'li ürünlerde görülen ham etken değerleri
    status: Literal[
        "single_ingredient",
        "no_ingredient",
        "no_product",
        "suspicious",
        "atc_uncertain",
    ]

    @field_validator("atc")
    @classmethod
    def _atc_format(cls, v):
        if v is not None and not re.fullmatch(r"[A-Z]\d\d[A-Z][A-Z]\d\d", v):
            raise ValueError(f"ATC 7 karakter olmalı: {v}")
        return v


class NameMappingTable(Contract):
    meta: TableMeta
    mapping: list[NameMapping]
