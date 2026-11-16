from rxlab.contracts.enums import FindingAction
from rxlab.tools.sweep import action_set


def test_action_set_single_result_returns_empty_missing_fields():
    item_set, missing = action_set(
        {"weight_kg": [40, 120]}, lambda weight_kg: FindingAction.NO_ISSUE
    )
    assert (item_set, missing) == ([FindingAction.NO_ISSUE], [])


def test_action_set_varying_result_returns_fields_with_candidates():
    def f(weight_kg, age):
        return FindingAction.WARN if weight_kg > 100 else FindingAction.NO_ISSUE

    item_set, missing = action_set({"weight_kg": [40, 120], "age": [70]}, f)
    assert item_set == [FindingAction.WARN, FindingAction.NO_ISSUE] and missing == [
        "weight_kg"
    ]


def test_action_set_order_follows_action_order_independent_of_candidate_order():
    f = lambda x: FindingAction.NO_ISSUE if x else FindingAction.WARN
    assert (
        action_set({"x": [True, False]}, f)[0] == action_set({"x": [False, True]}, f)[0]
    )
