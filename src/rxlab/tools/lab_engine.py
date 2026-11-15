"""Böbrek ölçüleri (tez §3.2 T2): birim çevirme, CKD-EPI 2021, Cockcroft-Gault."""

from typing import Literal

from rxlab.text import normalize_unit

Sex = Literal["K", "E"]
UMOL_DIVISOR = 88.4  # tez §3.2: µmol/L ÷ 88,4


def creatinine_mg_dl(value: float, unit: str | None) -> float | None:
    """None: birimsiz değer mg/dL aralığının dışında, birim belirsiz (K68)."""
    # Why: K68: birimsiz değer 0,2-20 (iki uç dahil) ise mg/dL sayılır (P13: "kre 1,9");
    # dışındaysa sessizce çevrilmez, çağıran böbrek ölçüsünü bilinmiyor sayar. Bilinmeyen birim ValueError.
    if unit is None:
        return value if 0.2 <= value <= 20 else None
    normal = normalize_unit(unit)
    if normal == "µmol/L":
        return value / UMOL_DIVISOR
    if normal == "mg/dL":
        return value
    raise ValueError(f"Bilinmeyen kreatinin birimi: {unit!r}")


def ckd_epi_2021(scr_mg_dl: float, age: float, sex: Sex) -> float:
    """CKD-EPI 2021 (ırk katsayısız), mL/dk/1,73 m²; κ ve α pilotla aynı (lab_pilot.py)."""
    kappa, alpha = (0.7, -0.241) if sex == "K" else (0.9, -0.302)
    ratio = scr_mg_dl / kappa
    coefficient = 1.012 if sex == "K" else 1.0
    return (
        142 * min(ratio, 1) ** alpha * max(ratio, 1) ** -1.2 * 0.9938**age * coefficient
    )


def cockcroft_gault(scr_mg_dl: float, age: float, weight_kg: float, sex: Sex) -> float:
    """CrCl, mL/dk. Kadın için 0,85 çarpanı K59-8 (Cockcroft ve Gault 1976)."""
    crcl = (140 - age) * weight_kg / (72 * scr_mg_dl)
    return crcl * 0.85 if sex == "K" else crcl
