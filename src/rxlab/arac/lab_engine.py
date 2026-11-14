"""Böbrek ölçüleri (tez §3.2 T2): birim çevirme, CKD-EPI 2021, Cockcroft-Gault."""

from typing import Literal

from rxlab.metin import normalize_birim

Cinsiyet = Literal["K", "E"]
UMOL_BOLEN = 88.4  # tez §3.2: µmol/L ÷ 88,4


def kreatinin_mg_dl(deger: float, birim: str | None) -> float | None:
    """None: birimsiz değer mg/dL aralığının dışında, birim belirsiz (K68)."""
    # Why: K68: birimsiz değer 0,2-20 (iki uç dahil) ise mg/dL sayılır (P13: "kre 1,9");
    # dışındaysa sessizce çevrilmez, çağıran böbrek ölçüsünü bilinmiyor sayar. Bilinmeyen birim ValueError.
    if birim is None:
        return deger if 0.2 <= deger <= 20 else None
    normal = normalize_birim(birim)
    if normal == "µmol/L":
        return deger / UMOL_BOLEN
    if normal == "mg/dL":
        return deger
    raise ValueError(f"Bilinmeyen kreatinin birimi: {birim!r}")


def ckd_epi_2021(scr_mg_dl: float, yas: float, cinsiyet: Cinsiyet) -> float:
    """CKD-EPI 2021 (ırk katsayısız), mL/dk/1,73 m²; κ ve α pilotla aynı (lab_pilot.py)."""
    kappa, alfa = (0.7, -0.241) if cinsiyet == "K" else (0.9, -0.302)
    oran = scr_mg_dl / kappa
    katsayi = 1.012 if cinsiyet == "K" else 1.0
    return 142 * min(oran, 1) ** alfa * max(oran, 1) ** -1.2 * 0.9938**yas * katsayi


def cockcroft_gault(
    scr_mg_dl: float, yas: float, kilo_kg: float, cinsiyet: Cinsiyet
) -> float:
    """CrCl, mL/dk. Kadın için 0,85 çarpanı K59-8 (Cockcroft ve Gault 1976)."""
    crcl = (140 - yas) * kilo_kg / (72 * scr_mg_dl)
    return crcl * 0.85 if cinsiyet == "K" else crcl
