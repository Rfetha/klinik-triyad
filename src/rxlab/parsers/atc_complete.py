"""ATC'si 7 karakter olmayan ürünler için WHO dizininden tamamlama önerisi (K64).

Öneri yalnız taslağa girer; kullanıcı onayı olmadan düzeltme tablosuna yazılmaz. Tek etkenli ürünün
etken adı (yakın yazım kanıt değil) eksik ATC önekiyle başlayan tek maddeli WHO adlarıyla karşılaştırılır.
WHO'da 5. düzeyi olmayan 4./5. düzey kodlar (A02AH, B03AC...) eksik değildir: `who_group_code_valid`.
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
        return "not_a_drug", {}
    if u["atc"] in group_names:
        return "who_group_code_valid", {}
    if not u["ingredients"]:
        return "no_ingredient", {}
    if len(u["ingredients"]) > 1 or re.search(r"[/+;,]| ve ", u["ingredients"][0]):
        return "multi_ingredient", {}
    codes = {
        code: name
        for code, name in names.items()
        if code.startswith(u["atc"])
        and _single_ingredient(name)
        and classify(u["ingredients"], name)[0] == "consistent"
    }
    return (
        "single_code"
        if len(codes) == 1
        else "multiple_codes"
        if codes
        else "no_matching_code"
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
