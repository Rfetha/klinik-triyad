"""ICD-10 kod kapsama: kural kodu tanı kodunu kapsıyor mu."""

import re

_KOD = re.compile(r"^([A-Z])(\d{2})(?:\.(\d{1,2}))?$")


def icd_kapsar(kural_kodu: str, tani_kodu: str) -> bool:
    """Kural 'I63' → I63.x tümü; 'I65-I66' aralık; 'I67.0' yalnız o alt kod."""
    if "-" in kural_kodu:
        bas, son = kural_kodu.split("-")
        return _ana(bas) <= _ana(tani_kodu) <= _ana(son)
    k, t = _KOD.fullmatch(kural_kodu), _KOD.fullmatch(tani_kodu)
    if k is None or t is None:
        raise ValueError(f"ICD-10 kodu değil: {kural_kodu!r}, {tani_kodu!r}")
    return k.group(1, 2) == t.group(1, 2) and (
        k.group(3) is None or k.group(3) == t.group(3)
    )


def _ana(kod: str) -> tuple[str, int]:
    m = _KOD.fullmatch(kod)
    if m is None:
        raise ValueError(f"ICD-10 kodu değil: {kod!r}")
    return (m.group(1), int(m.group(2)))
