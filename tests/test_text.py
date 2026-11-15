import pytest

from rxlab.text import normalize_name, normalize_unit


@pytest.mark.parametrize(
    "raw, beklenen",
    [
        ("BRUFEN 400 MG 20 FILM TABLET", "brufen"),
        ("Glifor 1000 mg 100 film tablet", "glifor"),
        ("IŞIK 5 MG/ML SURUP", "isik"),
        ("GLIFOR 1000 MG", "glifor"),
        ("NEURONTIN", "neurontin"),
        ("Parasetamol, Kafein", "parasetamol kafein"),
        ("İbuprofen", "ibuprofen"),
        ("Kalsiyum Klorür", "kalsiyum klorur"),
        ("ÇAĞRI ÖĞÜT ŞİFA", "cagri ogut sifa"),
    ],
)
def test_normalize_ad_ornekler_beklenen_dondurur(raw, beklenen):
    assert normalize_name(raw) == beklenen


@pytest.mark.parametrize("raw", ["\u00b5mol/L", "\u03bcmol/L"])
def test_normalize_birim_mikro_isaretleri_tek_bicime_iner(raw):
    assert normalize_unit(raw) == "\u00b5mol/L"


def test_normalize_birim_mikro_olmayan_birim_degismez():
    assert normalize_unit("mg/dL") == "mg/dL"
