from rxlab.contracts.enums import FindingAction
from rxlab.tools.sweep import action_set


def test_action_set_single_result_returns_empty_missing_fields():
    item_set, missing = action_set(
        {"kilo_kg": [40, 120]}, lambda kilo_kg: FindingAction.UYGUN
    )
    assert (item_set, missing) == ([FindingAction.UYGUN], [])


def test_action_set_varying_result_returns_fields_with_candidates():
    def f(kilo_kg, yas):
        return FindingAction.UYAR if kilo_kg > 100 else FindingAction.UYGUN

    item_set, missing = action_set({"kilo_kg": [40, 120], "yas": [70]}, f)
    assert item_set == [FindingAction.UYAR, FindingAction.UYGUN] and missing == [
        "kilo_kg"
    ]


def test_action_set_order_follows_action_order_independent_of_candidate_order():
    f = lambda x: FindingAction.UYGUN if x else FindingAction.UYAR
    assert (
        action_set({"x": [True, False]}, f)[0] == action_set({"x": [False, True]}, f)[0]
    )
