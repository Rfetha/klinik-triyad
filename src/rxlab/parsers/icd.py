"""ICD-10 kod kapsama: kural kodu tanı kodunu kapsıyor mu."""

import re

from rxlab.contracts.reading import ICD10_CODE_PATTERN

_CODE = re.compile(f"^{ICD10_CODE_PATTERN}$")


def icd_covers(rule_code: str, diagnosis_code: str) -> bool:
    """Kural 'I63' → I63.x tümü; 'I65-I66' aralık; 'I25.2-I25.5' alt kod düzeyinde; 'I67.0' yalnız o alt kod."""
    if "-" in rule_code:
        start, last = rule_code.split("-")
        return (
            _order(start, upper=False)
            <= _order(diagnosis_code, upper=False)
            <= _order(last, upper=True)
        )
    k, t = _CODE.fullmatch(rule_code), _CODE.fullmatch(diagnosis_code)
    if k is None or t is None:
        raise ValueError(f"ICD-10 kodu değil: {rule_code!r}, {diagnosis_code!r}")
    return k.group(1, 2) == t.group(1, 2) and (
        k.group(3) is None or k.group(3) == t.group(3)
    )


def _order(code: str, *, upper: bool) -> tuple[str, int, int]:
    """(harf, ana, alt) sıra anahtarı; alt kodsuz aralık ucu bütün alt kodları kapsar (üst uç 99, alt uç 0)."""
    m = _CODE.fullmatch(code)
    if m is None:
        raise ValueError(f"ICD-10 kodu değil: {code!r}")
    lower = m.group(3)
    return (m.group(1), int(m.group(2)), int(lower) if lower else (99 if upper else 0))
