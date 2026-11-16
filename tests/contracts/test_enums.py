from rxlab.contracts.enums import DecisionLabel, FindingAction


def test_decision_label_carries_thesis_seven_values_in_order():
    assert [e.value for e in DecisionLabel] == [
        "APPROVE",
        "WARN",
        "ADJUST_DOSE",
        "CONTRAINDICATED",
        "REGULATORY_MISMATCH",
        "ASK",
        "DEFER",
    ]


def test_action_values_are_ascii_and_match_kub_schema():
    assert all(e.value.isascii() for e in FindingAction)
    assert {"CONTRAINDICATED", "DOSE_LIMIT", "WARN"} <= {e.value for e in FindingAction}
