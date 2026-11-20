import pytest

from rxlab.training.grpo_vram import (
    MAX_COMPLETION,
    decision_reward,
    select_longest_fitting,
)


def test_select_longest_fitting_picks_longest_that_fit_and_counts_unfit():
    cands = [(s, 100 * s) for s in range(1, 21)]  # 100..2000 token
    seeds, unfit = select_longest_fitting(cands, 2048, k=3)
    # sınır 2048-768=1280: 1300..2000 sığmaz (8 aday); en uzun sığan 1200,1100,1000
    assert seeds == [12, 11, 10]
    assert unfit == 8


def test_select_longest_fitting_too_few_raises():
    with pytest.raises(ValueError):
        select_longest_fitting([(1, 100), (2, 5000)], 2048, k=2)


def test_decision_reward_matches_gold_and_scores_format_error_zero():
    ok = "düşünce</think>\n[AKSIYON: ONAYLA]\n[GEREKÇE: x]"
    wrong = "düşünce</think>\n[AKSIYON: SOR]\n[GEREKÇE: x]\n[EKSİK: y]"
    assert decision_reward([ok, wrong, "bozuk"], ["APPROVE"] * 3) == [1.0, 0.0, 0.0]
    assert MAX_COMPLETION == 768
