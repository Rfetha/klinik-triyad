import pytest

from rxlab.parsers.icd import icd_covers


@pytest.mark.parametrize(
    ("rule", "diagnosis", "expected"),
    [
        ("I63", "I63.4", True),
        ("I63", "I64", False),
        ("I67.0", "I67.0", True),
        ("I67.0", "I67.1", False),
        ("I67.0", "I67", False),
        ("I65-I66", "I66.9", True),
        ("I65-I66", "I67", False),
        ("I65-I66", "I65", True),
        ("I65-I66", "I65.0", True),
        ("I25.2-I25.5", "I25.1", False),
        ("I25.2-I25.5", "I25.2", True),
        ("I25.2-I25.5", "I25.5", True),
        ("I25.2-I25.5", "I25.6", False),
        ("I25.2-I25.5", "I25", False),
        ("Z95.1-Z95.9", "Z95.0", False),
        ("Z95.1-Z95.9", "Z95.9", True),
        ("D69.3-D69.6", "D69.2", False),
        ("D69.3-D69.6", "D69.6", True),
        ("D69.3-D69.6", "D69.7", False),
        ("C88.1-C88.2", "C88.0", False),
        ("C88.1-C88.2", "C88.3", False),
        ("C88.1-C88.2", "C88.2", True),
        ("I20-I25", "I25.9", True),
        ("I20-I25", "I26.0", False),
    ],
)
def test_icd_covers_rule_code_covers_diagnosis_code(rule, diagnosis, expected):
    assert icd_covers(rule, diagnosis) is expected


def test_icd_covers_lowercase_code_valueerror():
    with pytest.raises(ValueError):
        icd_covers("A15", "a15")
