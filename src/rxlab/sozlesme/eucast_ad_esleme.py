"""EUCAST antibiyotik adı (İngilizce) ↔ ATC ↔ ilaclardb etken adı, elle tablo (Kart 1.1.i, K58)."""

import re
from typing import Literal

from pydantic import field_validator

from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.temel import Sozlesme


class AdEsleme(Sozlesme):
    """etken_yok: ilaclardb'de ürün var ama etken alanı boş (K55); urun_yok: bu ATC'li ürün yok;
    supheli: ürünlerin etken alanı ATC ile tutarsız; atc_belirsiz: ATC kararlaştırılamadı."""

    eucast_ad: str  # MicSinir.antibiyotik ile birebir
    atc: str | None
    ilaclardb_etkenler: list[str]  # bu ATC'li ürünlerde görülen ham etken değerleri
    durum: Literal["tek_etken", "etken_yok", "urun_yok", "supheli", "atc_belirsiz"]

    @field_validator("atc")
    @classmethod
    def _atc_bicimi(cls, v):
        if v is not None and not re.fullmatch(r"[A-Z]\d\d[A-Z][A-Z]\d\d", v):
            raise ValueError(f"ATC 7 karakter olmalı: {v}")
        return v


class AdEslemeTablosu(Sozlesme):
    ust: TabloUstVeri
    esleme: list[AdEsleme]
