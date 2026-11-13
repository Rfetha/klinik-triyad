import pytest

from rxlab.metin import normalize_ad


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
