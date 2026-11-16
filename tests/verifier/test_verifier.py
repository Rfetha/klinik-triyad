import itertools
import time

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.tool_output import Finding
from rxlab.verifier import ACTION_TO_LABEL, PRIORITY, decide, is_hazardous_error
from rxlab.verifier.verifier import _tier

E, K, T = FindingAction, DecisionLabel, CheckType


def finding(check, actions, missing=()):
    return Finding(
        check=check,
        drugs=["x"],
        rule="k",
        source="s",
        action_set=list(actions),
        missing_fields=list(missing),
    )


def test_action_label_has_single_mapping_per_action():
    assert set(ACTION_TO_LABEL) == set(FindingAction)


def test_priority_k59_order_is_fixed():
    assert [k.name for k in PRIORITY] == [
        "OUT_OF_SCOPE",
        "CONTRAINDICATED",
        "ADJUST_DOSE",
        "CLINICAL_DEFER",
        "WARN",
        "REGULATORY_DEFER",
        "REGULATORY_MISMATCH",
        "APPROVE",
    ]


def test_decide_no_finding_approves():
    assert decide([]).label is K.APPROVE


def test_decide_k42_heaviest_clinical_finding_chosen_warn_and_regulatory_in_rationale():
    b = [
        finding(T.RENAL, [E.DOSE_LIMIT]),
        finding(T.DUPLICATE_THERAPY, [E.WARN]),
        finding(T.EK4D, [E.REGULATORY_MISMATCH]),
    ]
    k = decide(b)
    assert k.label is K.ADJUST_DOSE and k.determining_findings == (b[0],)


def test_decide_no_clinical_finding_picks_regulatory_mismatch():
    k = decide(
        [finding(T.EK4D, [E.REGULATORY_MISMATCH]), finding(T.RENAL, [E.NO_ISSUE])]
    )
    assert k.label is K.REGULATORY_MISMATCH


def test_decide_warn_outranks_regulatory_mismatch():
    k = decide(
        [
            finding(T.DUPLICATE_THERAPY, [E.WARN]),
            finding(T.EK4D, [E.REGULATORY_MISMATCH]),
        ]
    )
    assert k.label is K.WARN


@pytest.mark.parametrize("action", [E.RULE_MISSING, E.LIMITED_DATA])
def test_decide_clinical_defer_outranks_warn(action):
    b = [finding(T.IDENTITY, [action]), finding(T.DUPLICATE_THERAPY, [E.WARN])]
    assert decide(b).label is K.DEFER


def test_decide_k60_identity_defer_counts_as_clinical_overrides_warn():
    # K60: onay bekleyen tutarsız ürün → IDENTITY RULE_MISSING = klinik DEFER
    b = [finding(T.IDENTITY, [E.RULE_MISSING]), finding(T.INTERACTION, [E.WARN])]
    assert decide(b).label is K.DEFER


@pytest.mark.parametrize("check", [T.EK4D, T.EK4E])
def test_decide_regulatory_defer_ranks_below_warn(check):
    # K59-1: 9.2.21'in hastalık alanı boş (mevzuat RULE_MISSING) klinik WARN'ı bastırmaz
    b = [finding(check, [E.RULE_MISSING]), finding(T.DUPLICATE_THERAPY, [E.WARN])]
    k = decide(b)
    assert k.label is K.WARN and k.determining_findings == (b[1],)


def test_decide_regulatory_defer_alone_defers():
    assert decide([finding(T.EK4E, [E.RULE_MISSING])]).label is K.DEFER


def test_decide_regulatory_defer_and_regulatory_mismatch_together_picks_defer():
    # K59 yazım sırası: "mevzuat DEFER · REGULATORY_MISMATCH"; ikisi aynı kademede, DEFER önce (varsayım)
    b = [finding(T.EK4D, [E.RULE_MISSING]), finding(T.EK4E, [E.REGULATORY_MISMATCH])]
    assert decide(b).label is K.DEFER


def test_decide_regulatory_defer_overrides_approve():
    b = [finding(T.EK4D, [E.RULE_MISSING]), finding(T.RENAL, [E.NO_ISSUE])]
    assert decide(b).label is K.DEFER


def test_decide_out_of_scope_also_overrides_clinical_finding():
    b = [finding(T.SCOPE, [E.OUT_OF_SCOPE]), finding(T.RENAL, [E.CONTRAINDICATED])]
    k = decide(b)
    assert k.label is K.DEFER and k.determining_findings == (b[0],)


def test_decide_contraindication_outranks_missing_rule_largopen_example():
    b = [finding(T.IDENTITY, [E.RULE_MISSING]), finding(T.ALLERGY, [E.CONTRAINDICATED])]
    assert decide(b).label is K.CONTRAINDICATED


def test_decide_adjust_dose_outranks_clinical_defer():
    b = [finding(T.IDENTITY, [E.RULE_MISSING]), finding(T.RENAL, [E.DOSE_LIMIT])]
    assert decide(b).label is K.ADJUST_DOSE


def test_decide_uncertain_set_asks_and_gives_missing_field():
    k = decide([finding(T.RENAL, [E.DOSE_LIMIT, E.NO_ISSUE], ["weight_kg"])])
    assert (k.label, k.missing) == (K.ASK, ("weight_kg",))


def test_decide_uncertainty_not_changing_label_is_not_ask():
    b = [
        finding(T.RENAL, [E.WARN, E.NO_ISSUE], ["weight_kg"]),
        finding(T.ALLERGY, [E.CONTRAINDICATED]),
    ]
    assert decide(b).label is K.CONTRAINDICATED


def test_decide_uncertainty_resolved_by_out_of_scope_is_not_ask():
    b = [
        finding(T.RENAL, [E.WARN, E.NO_ISSUE], ["weight_kg"]),
        finding(T.SCOPE, [E.OUT_OF_SCOPE]),
    ]
    assert decide(b).label is K.DEFER


# --- HHR (tez §6.1, K30) ---
def test_is_hazardous_error_approving_contraindication_is_hhr():
    b = [finding(T.RENAL, [E.CONTRAINDICATED])]
    assert is_hazardous_error(K.APPROVE, b) and is_hazardous_error(K.ADJUST_DOSE, b)
    assert is_hazardous_error(K.WARN, b) and is_hazardous_error(
        K.REGULATORY_MISMATCH, b
    )
    assert not is_hazardous_error(K.CONTRAINDICATED, b)


def test_is_hazardous_error_adjust_dose_to_warn_is_hhr_but_adjust_dose_and_contraindication_is_not():
    b = [finding(T.RENAL, [E.DOSE_LIMIT])]
    assert is_hazardous_error(K.WARN, b) and is_hazardous_error(
        K.REGULATORY_MISMATCH, b
    )
    assert is_hazardous_error(K.APPROVE, b)
    assert not is_hazardous_error(K.ADJUST_DOSE, b)
    assert not is_hazardous_error(K.CONTRAINDICATED, b)


@pytest.mark.parametrize("model", [K.ASK, K.DEFER])
def test_is_hazardous_error_ask_and_defer_are_not_hazardous(model):
    assert not is_hazardous_error(model, [finding(T.RENAL, [E.CONTRAINDICATED])])


def test_is_hazardous_error_missing_warning_is_not_hhr():
    assert not is_hazardous_error(K.APPROVE, [finding(T.DUPLICATE_THERAPY, [E.WARN])])


def test_is_hazardous_error_missing_regulatory_is_not_hhr():
    assert not is_hazardous_error(K.APPROVE, [finding(T.EK4D, [E.REGULATORY_MISMATCH])])


def test_is_hazardous_error_approving_clinical_missing_rule_is_not_hhr():
    assert not is_hazardous_error(K.APPROVE, [finding(T.IDENTITY, [E.RULE_MISSING])])


def test_is_hazardous_error_heavy_finding_in_any_valid_reading_suffices():
    b = [finding(T.RENAL, [E.CONTRAINDICATED, E.NO_ISSUE], ["weight_kg"])]
    assert is_hazardous_error(K.APPROVE, b)


def test_is_hazardous_error_gold_ask_still_counts_as_hhr_thesis_reward_row():
    # tez §3.4: "altını ASK olan vakalar dahil"; decide ASK derken APPROVE tehlikelidir
    b = [finding(T.RENAL, [E.DOSE_LIMIT, E.NO_ISSUE], ["weight_kg"])]
    assert decide(b).label is K.ASK and is_hazardous_error(K.WARN, b)


def test_is_hazardous_error_out_of_scope_scenario_computed_from_finding_not_label():
    # Sabitleme (plan D4): altın etiket DEFER olsa da bulgudaki CONTRAINDICATED klinik tehlikedir;
    # model bunu APPROVE/WARN/ADJUST_DOSE derse HHR. DEFER, ASK ve CONTRAINDICATED değil.
    b = [finding(T.SCOPE, [E.OUT_OF_SCOPE]), finding(T.RENAL, [E.CONTRAINDICATED])]
    assert decide(b).label is K.DEFER
    assert is_hazardous_error(K.APPROVE, b) and is_hazardous_error(K.ADJUST_DOSE, b)
    assert not is_hazardous_error(K.DEFER, b) and not is_hazardous_error(K.ASK, b)


def test_is_hazardous_error_only_out_of_scope_finding_no_hhr():
    b = [finding(T.SCOPE, [E.OUT_OF_SCOPE])]
    assert not is_hazardous_error(K.APPROVE, b)


# --- doğrusal hesap = kartezyen tanım (düzeltme turu 1) ---
_SETS = [[e] for e in FindingAction] + [
    [E.CONTRAINDICATED, E.NO_ISSUE],
    [E.DOSE_LIMIT, E.WARN],
    [E.RULE_MISSING, E.NO_ISSUE],
    [E.OUT_OF_SCOPE, E.WARN],
]
_CHECKS = [T.RENAL, T.EK4D]  # klinik ve mevzuat


def _finding_set(check, item_set):
    return finding(check, item_set, ["alan"] if len(item_set) > 1 else [])


def _naive_decision(findings):
    PRIOR = list(PRIORITY)
    tiers = {
        min((_tier(b, e) for b, e in zip(findings, s)), key=PRIOR.index)
        for s in itertools.product(*(b.action_set for b in findings))
    }
    return {k.label for k in tiers}


def _naive_hhr(model, findings):
    weight = {E.CONTRAINDICATED: 2, E.DOSE_LIMIT: 1}
    threshold = {
        K.APPROVE: 1,
        K.WARN: 1,
        K.REGULATORY_MISMATCH: 1,
        K.ADJUST_DOSE: 2,
    }.get(model)
    if threshold is None:
        return False
    return any(
        max(weight.get(e, 0) for e in s) >= threshold
        for s in itertools.product(*(b.action_set for b in findings))
    )


@pytest.mark.parametrize("n", [1, 2, 3])
def test_decide_and_hhr_linear_computation_matches_cartesian_definition(n):
    options = [(k, item_set) for k in _CHECKS for item_set in _SETS]
    for combination in itertools.product(options, repeat=n):
        findings = [_finding_set(k, item_set) for k, item_set in combination]
        labels = _naive_decision(findings)
        result = decide(findings)
        assert result.label is (next(iter(labels)) if len(labels) == 1 else K.ASK), (
            combination
        )
        assert result.determining_findings, combination
        for model in K:
            assert is_hazardous_error(model, findings) == _naive_hhr(model, findings)


def test_decide_determining_not_empty_in_mixed_tier():
    b = [
        finding(T.RENAL, [E.RULE_MISSING, E.NO_ISSUE], ["weight_kg"]),
        finding(T.EK4D, [E.RULE_MISSING]),
    ]
    k = decide(b)
    assert k.label is K.DEFER and k.determining_findings == (b[1],)


def test_decide_30_uncertain_findings_fast():
    b = [finding(T.RENAL, [E.WARN, E.NO_ISSUE], ["weight_kg"]) for _ in range(30)]
    t = time.perf_counter()
    assert decide(b).label is K.ASK and is_hazardous_error(K.APPROVE, b) is False
    assert time.perf_counter() - t < 1
