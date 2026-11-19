from pathlib import Path

import pytest

from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.note_generator import (
    _AMBIGUOUS_NAME_INGREDIENTS,
    GeneratorConfig,
    generator_ingredients,
)
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def real_rule_base() -> RuleBase:
    """tests/tools/conftest.py `real_rule_base` ile aynı yollar (gerçek taban)."""
    return RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )


def test_generator_ingredients_fixture_base_equals_sorted_kub_ingredients(rule_base):
    pool = generator_ingredients(rule_base, IdentityResolver(rule_base))
    assert pool == sorted(rule_base.kub_ingredients())


def test_generator_ingredients_real_base_excludes_k170_ambiguous_names(real_rule_base):
    pool = generator_ingredients(real_rule_base, IdentityResolver(real_rule_base))
    assert not set(pool) & _AMBIGUOUS_NAME_INGREDIENTS
    assert _AMBIGUOUS_NAME_INGREDIENTS <= real_rule_base.kub_ingredients()


@pytest.mark.parametrize("hard_type", list(HardCaseType))
def test_generate_hard_case_real_base_100_seeds_raises_no_value_error(
    real_rule_base, hard_type
):
    for seed in range(100):
        generate_hard_case(seed, hard_type, GeneratorConfig(), real_rule_base)
