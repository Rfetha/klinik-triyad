import pytest

from rxlab.text import normalize_name, normalize_unit


@pytest.mark.parametrize(
    "raw, expected",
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
def test_normalize_name_examples_return_expected(raw, expected):
    assert normalize_name(raw) == expected


@pytest.mark.parametrize("raw", ["\u00b5mol/L", "\u03bcmol/L"])
def test_normalize_unit_micro_signs_reduce_to_one_form(raw):
    assert normalize_unit(raw) == "\u00b5mol/L"


def test_normalize_unit_non_micro_unit_unchanged():
    assert normalize_unit("mg/dL") == "mg/dL"
