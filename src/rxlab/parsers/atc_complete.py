"""ATC'si 7 karakter olmayan ürünler için WHO dizininden tamamlama önerisi (K64).

Öneri yalnız taslağa girer; kullanıcı onayı olmadan düzeltme tablosuna yazılmaz. Tek etkenli ürünün
etken adı (yakın yazım kanıt değil) eksik ATC önekiyle başlayan tek maddeli WHO adlarıyla karşılaştırılır.
WHO'da 5. düzeyi olmayan 4./5. düzey kodlar (A02AH, B03AC...) eksik değildir: `who_grup_kodu_gecerli`.
"""

import re

from rxlab.contracts.drug_consistency import AtcSuggestion
from rxlab.parsers.drug_consistency import (
    NON_DRUG_ATC_PREFIX,
    _single_ingredient,
    classify,
)

# Etken adı olsa da ilaç değil (V06 besin, V07AY, V04CL): ortak sabit
_NOT_DRUG = NON_DRUG_ATC_PREFIX


def _status(
    u: dict, names: dict[str, str], group_names: dict[str, str]
) -> tuple[str, dict[str, str]]:
    if u["atc"].startswith(_NOT_DRUG):
        return "ilac_degil", {}
    if u["atc"] in group_names:
        return "who_grup_kodu_gecerli", {}
    if not u["ingredients"]:
        return "etken_yok", {}
    if len(u["ingredients"]) > 1 or re.search(r"[/+;,]| ve ", u["ingredients"][0]):
        return "cok_etkenli", {}
    codes = {
        code: name
        for code, name in names.items()
        if code.startswith(u["atc"])
        and _single_ingredient(name)
        and classify(u["ingredients"], name)[0] == "tutarli"
    }
    return (
        "tek_kod" if len(codes) == 1 else "cok_kod" if codes else "eslesen_kod_yok"
    ), codes


def complete_atc(
    identity: dict, names: dict[str, str], group_names: dict[str, str] | None = None
) -> list[AtcSuggestion]:
    """`grup_adlari`: WHO'da 4./5. düzeyde sonlanan geçerli kod → grup adı (tamamlanması gerekmez)."""
    group_names = group_names or {}
    result = []
    for u in identity["products"]:
        if len(u["atc"]) == 7:
            continue
        status, codes = _status(u, names, group_names)
        result.append(
            AtcSuggestion(
                barcode=u["barcode"],
                name=u["name"],
                atc=u["atc"],
                ingredients=u["ingredients"],
                status=status,
                codes=codes,
                group_name=group_names.get(u["atc"], ""),
            )
        )
    return result
