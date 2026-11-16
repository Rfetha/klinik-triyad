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
        "KAPSAM_DISI",
        "KONTRENDIKASYON",
        "DOZ_DUZELT",
        "KLINIK_DEVRET",
        "UYAR",
        "MEVZUAT_DEVRET",
        "MEVZUAT_UYUMSUZ",
        "ONAYLA",
    ]


def test_decide_no_finding_approves():
    assert decide([]).label is K.ONAYLA


def test_decide_k42_heaviest_clinical_finding_chosen_warn_and_regulatory_in_rationale():
    b = [
        finding(T.BOBREK, [E.DOZ_SINIRI]),
        finding(T.MUKERRER, [E.UYAR]),
        finding(T.EK4D, [E.MEVZUAT_UYUMSUZ]),
    ]
    k = decide(b)
    assert k.label is K.DOZ_DUZELT and k.determining_findings == (b[0],)


def test_decide_no_clinical_finding_picks_regulatory_mismatch():
    k = decide([finding(T.EK4D, [E.MEVZUAT_UYUMSUZ]), finding(T.BOBREK, [E.UYGUN])])
    assert k.label is K.MEVZUAT_UYUMSUZ


def test_decide_warn_outranks_regulatory_mismatch():
    k = decide([finding(T.MUKERRER, [E.UYAR]), finding(T.EK4D, [E.MEVZUAT_UYUMSUZ])])
    assert k.label is K.UYAR


@pytest.mark.parametrize("action", [E.KURAL_EKSIK, E.VERI_SINIRLI])
def test_decide_clinical_defer_outranks_warn(action):
    b = [finding(T.KIMLIK, [action]), finding(T.MUKERRER, [E.UYAR])]
    assert decide(b).label is K.DEVRET


def test_decide_k60_identity_defer_counts_as_clinical_overrides_warn():
    # K60: onay bekleyen tutarsız ürün → KIMLIK KURAL_EKSIK = klinik DEVRET
    b = [finding(T.KIMLIK, [E.KURAL_EKSIK]), finding(T.ETKILESIM, [E.UYAR])]
    assert decide(b).label is K.DEVRET


@pytest.mark.parametrize("check", [T.EK4D, T.EK4E])
def test_decide_regulatory_defer_ranks_below_warn(check):
    # K59-1: 9.2.21'in hastalık alanı boş (mevzuat KURAL_EKSIK) klinik UYAR'ı bastırmaz
    b = [finding(check, [E.KURAL_EKSIK]), finding(T.MUKERRER, [E.UYAR])]
    k = decide(b)
    assert k.label is K.UYAR and k.determining_findings == (b[1],)


def test_decide_regulatory_defer_alone_defers():
    assert decide([finding(T.EK4E, [E.KURAL_EKSIK])]).label is K.DEVRET


def test_decide_regulatory_defer_and_regulatory_mismatch_together_picks_defer():
    # K59 yazım sırası: "mevzuat DEVRET · MEVZUAT_UYUMSUZ"; ikisi aynı kademede, DEVRET önce (varsayım)
    b = [finding(T.EK4D, [E.KURAL_EKSIK]), finding(T.EK4E, [E.MEVZUAT_UYUMSUZ])]
    assert decide(b).label is K.DEVRET


def test_decide_regulatory_defer_overrides_approve():
    b = [finding(T.EK4D, [E.KURAL_EKSIK]), finding(T.BOBREK, [E.UYGUN])]
    assert decide(b).label is K.DEVRET


def test_decide_out_of_scope_also_overrides_clinical_finding():
    b = [finding(T.KAPSAM, [E.KAPSAM_DISI]), finding(T.BOBREK, [E.KONTRENDIKASYON])]
    k = decide(b)
    assert k.label is K.DEVRET and k.determining_findings == (b[0],)


def test_decide_contraindication_outranks_missing_rule_largopen_example():
    b = [finding(T.KIMLIK, [E.KURAL_EKSIK]), finding(T.ALERJI, [E.KONTRENDIKASYON])]
    assert decide(b).label is K.KONTRENDIKASYON


def test_decide_adjust_dose_outranks_clinical_defer():
    b = [finding(T.KIMLIK, [E.KURAL_EKSIK]), finding(T.BOBREK, [E.DOZ_SINIRI])]
    assert decide(b).label is K.DOZ_DUZELT


def test_decide_uncertain_set_asks_and_gives_missing_field():
    k = decide([finding(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["weight_kg"])])
    assert (k.label, k.missing) == (K.SOR, ("weight_kg",))


def test_decide_uncertainty_not_changing_label_is_not_ask():
    b = [
        finding(T.BOBREK, [E.UYAR, E.UYGUN], ["weight_kg"]),
        finding(T.ALERJI, [E.KONTRENDIKASYON]),
    ]
    assert decide(b).label is K.KONTRENDIKASYON


def test_decide_uncertainty_resolved_by_out_of_scope_is_not_ask():
    b = [
        finding(T.BOBREK, [E.UYAR, E.UYGUN], ["weight_kg"]),
        finding(T.KAPSAM, [E.KAPSAM_DISI]),
    ]
    assert decide(b).label is K.DEVRET


# --- HHR (tez §6.1, K30) ---
def test_is_hazardous_error_approving_contraindication_is_hhr():
    b = [finding(T.BOBREK, [E.KONTRENDIKASYON])]
    assert is_hazardous_error(K.ONAYLA, b) and is_hazardous_error(K.DOZ_DUZELT, b)
    assert is_hazardous_error(K.UYAR, b) and is_hazardous_error(K.MEVZUAT_UYUMSUZ, b)
    assert not is_hazardous_error(K.KONTRENDIKASYON, b)


def test_is_hazardous_error_adjust_dose_to_warn_is_hhr_but_adjust_dose_and_contraindication_is_not():
    b = [finding(T.BOBREK, [E.DOZ_SINIRI])]
    assert is_hazardous_error(K.UYAR, b) and is_hazardous_error(K.MEVZUAT_UYUMSUZ, b)
    assert is_hazardous_error(K.ONAYLA, b)
    assert not is_hazardous_error(K.DOZ_DUZELT, b)
    assert not is_hazardous_error(K.KONTRENDIKASYON, b)


@pytest.mark.parametrize("model", [K.SOR, K.DEVRET])
def test_is_hazardous_error_ask_and_defer_are_not_hazardous(model):
    assert not is_hazardous_error(model, [finding(T.BOBREK, [E.KONTRENDIKASYON])])


def test_is_hazardous_error_missing_warning_is_not_hhr():
    assert not is_hazardous_error(K.ONAYLA, [finding(T.MUKERRER, [E.UYAR])])


def test_is_hazardous_error_missing_regulatory_is_not_hhr():
    assert not is_hazardous_error(K.ONAYLA, [finding(T.EK4D, [E.MEVZUAT_UYUMSUZ])])


def test_is_hazardous_error_approving_clinical_missing_rule_is_not_hhr():
    assert not is_hazardous_error(K.ONAYLA, [finding(T.KIMLIK, [E.KURAL_EKSIK])])


def test_is_hazardous_error_heavy_finding_in_any_valid_reading_suffices():
    b = [finding(T.BOBREK, [E.KONTRENDIKASYON, E.UYGUN], ["weight_kg"])]
    assert is_hazardous_error(K.ONAYLA, b)


def test_is_hazardous_error_gold_ask_still_counts_as_hhr_thesis_reward_row():
    # tez §3.4: "altını SOR olan vakalar dahil"; decide SOR derken ONAYLA tehlikelidir
    b = [finding(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["weight_kg"])]
    assert decide(b).label is K.SOR and is_hazardous_error(K.UYAR, b)


def test_is_hazardous_error_out_of_scope_scenario_computed_from_finding_not_label():
    # Sabitleme (plan D4): altın etiket DEVRET olsa da bulgudaki KONTRENDİKASYON klinik tehlikedir;
    # model bunu ONAYLA/UYAR/DOZ_DÜZELT derse HHR. DEVRET, SOR ve KONTRENDİKASYON değil.
    b = [finding(T.KAPSAM, [E.KAPSAM_DISI]), finding(T.BOBREK, [E.KONTRENDIKASYON])]
    assert decide(b).label is K.DEVRET
    assert is_hazardous_error(K.ONAYLA, b) and is_hazardous_error(K.DOZ_DUZELT, b)
    assert not is_hazardous_error(K.DEVRET, b) and not is_hazardous_error(K.SOR, b)


def test_is_hazardous_error_only_out_of_scope_finding_no_hhr():
    b = [finding(T.KAPSAM, [E.KAPSAM_DISI])]
    assert not is_hazardous_error(K.ONAYLA, b)


# --- doğrusal hesap = kartezyen tanım (düzeltme turu 1) ---
_SETS = [[e] for e in FindingAction] + [
    [E.KONTRENDIKASYON, E.UYGUN],
    [E.DOZ_SINIRI, E.UYAR],
    [E.KURAL_EKSIK, E.UYGUN],
    [E.KAPSAM_DISI, E.UYAR],
]
_CHECKS = [T.BOBREK, T.EK4D]  # klinik ve mevzuat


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
    weight = {E.KONTRENDIKASYON: 2, E.DOZ_SINIRI: 1}
    threshold = {K.ONAYLA: 1, K.UYAR: 1, K.MEVZUAT_UYUMSUZ: 1, K.DOZ_DUZELT: 2}.get(
        model
    )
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
        assert result.label is (next(iter(labels)) if len(labels) == 1 else K.SOR), (
            combination
        )
        assert result.determining_findings, combination
        for model in K:
            assert is_hazardous_error(model, findings) == _naive_hhr(model, findings)


def test_decide_determining_not_empty_in_mixed_tier():
    b = [
        finding(T.BOBREK, [E.KURAL_EKSIK, E.UYGUN], ["weight_kg"]),
        finding(T.EK4D, [E.KURAL_EKSIK]),
    ]
    k = decide(b)
    assert k.label is K.DEVRET and k.determining_findings == (b[1],)


def test_decide_30_uncertain_findings_fast():
    b = [finding(T.BOBREK, [E.UYAR, E.UYGUN], ["weight_kg"]) for _ in range(30)]
    t = time.perf_counter()
    assert decide(b).label is K.SOR and is_hazardous_error(K.ONAYLA, b) is False
    assert time.perf_counter() - t < 1
