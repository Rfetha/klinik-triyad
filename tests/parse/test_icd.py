import pytest

from rxlab.parse.icd import icd_kapsar


@pytest.mark.parametrize(
    ("kural", "tani", "beklenen"),
    [
        ("I63", "I63.4", True),
        ("I63", "I64", False),
        ("I67.0", "I67.0", True),
        ("I67.0", "I67.1", False),
        ("I67.0", "I67", False),
        ("I65-I66", "I66.9", True),
        ("I65-I66", "I67", False),
    ],
)
def test_icd_kapsar_kural_kodu_tani_kodunu_kapsar_mi(kural, tani, beklenen):
    assert icd_kapsar(kural, tani) is beklenen


def test_icd_kapsar_kucuk_harfli_kod_valueerror():
    with pytest.raises(ValueError):
        icd_kapsar("A15", "a15")
