from pathlib import Path

import pytest

from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def rule_base() -> RuleBase:
    """KÜB fikstürüyle kural tabanı (K104-2); tests/tools/conftest.py ile aynı yollar."""
    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        ROOT / "data" / "drug_identity.json",
    )
