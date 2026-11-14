import pytest

from rxlab.metin import normalize_ad, normalize_birim


@pytest.mark.parametrize(
    "ham, beklenen",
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
def test_normalize_ad_ornekler_beklenen_dondurur(ham, beklenen):
    assert normalize_ad(ham) == beklenen


@pytest.mark.parametrize("ham", ["\u00b5mol/L", "\u03bcmol/L"])
def test_normalize_birim_mikro_isaretleri_tek_bicime_iner(ham):
    assert normalize_birim(ham) == "\u00b5mol/L"


def test_normalize_birim_mikro_olmayan_birim_degismez():
    assert normalize_birim("mg/dL") == "mg/dL"
