from collections import Counter

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel
from rxlab.generator import dataset as ds
from rxlab.generator.feasibility import problem_kinds
from rxlab.generator.labeler import label_case
from rxlab.generator.note_generator import GeneratorConfig, generate_case

L = DecisionLabel
_QUOTA = {L.CONTRAINDICATED: 4, L.APPROVE: 2, L.ASK: 2, L.DEFER: 2}


def _normal(rule_base):
    config = GeneratorConfig()
    return ds.Subset(
        "normal",
        10,
        lambda seed, _open: [
            ds.Member("normal", generate_case(seed, config, rule_base), None)
        ],
    )


def _sample(rule_base, quota=_QUOTA, minimums=None, seeds=range(120)):
    return ds.sample_quota(
        seeds, [_normal(rule_base)], quota, minimums or {}, rule_base
    )


def test_label_quotas_remainder_goes_to_first_labels_in_k37_order():
    q600, q400 = ds.label_quotas(600), ds.label_quotas(400)
    assert [q600[x] for x in ds.LABEL_ORDER] == [86] * 5 + [85] * 2
    assert [q400[x] for x in ds.LABEL_ORDER] == [58] + [57] * 6
    assert sum(ds.label_quotas(2500).values()) == 2500


def test_sample_quota_label_counts_equal_quota(rule_base):
    out, stats = _sample(rule_base)
    assert Counter(s.labeled.decision.label for s in out) == Counter(_QUOTA)
    assert stats.accepted == len(out) == 10
    assert stats.scanned >= 8 and stats.rejected[ds.REJECT_LABEL_FULL] > 0


def test_sample_quota_finding_minimum_is_met_even_when_rare(rule_base):
    minimums = {CheckType.ALLERGY: 3}
    out, _ = _sample(rule_base, minimums=minimums)
    assert sum(CheckType.ALLERGY in s.kinds for s in out) >= 3
    assert len(out) == 10


def test_sample_quota_seed_range_ends_early_raises_naming_missing_quota(rule_base):
    with pytest.raises(ValueError, match="eksik"):
        _sample(rule_base, seeds=range(3))


def test_sample_quota_unreachable_minimum_raises(rule_base):
    with pytest.raises(ValueError, match="bulgu LAB"):
        _sample(rule_base, minimums={CheckType.LAB: 1}, seeds=range(30))


def test_sample_quota_production_value_error_skips_seed_and_is_counted(rule_base):
    def make(seed, _open):
        if seed % 2:
            raise ValueError(f"etken{seed}: çözülen ürün adı bulunamadı")
        return [
            ds.Member("normal", generate_case(seed, GeneratorConfig(), rule_base), None)
        ]

    out, stats = ds.sample_quota(
        range(200), [ds.Subset("n", 10, make)], _QUOTA, {}, rule_base
    )
    assert len(out) == 10 and all(s.seed % 2 == 0 for s in out)
    assert stats.rejected[f"{ds.REJECT_PRODUCTION}: çözülen ürün adı bulunamadı"] > 0


def test_sample_quota_same_input_is_deterministic(rule_base):
    a, sa = _sample(rule_base)
    b, sb = _sample(rule_base)
    assert [(s.seed, s.member.case.note_text) for s in a] == [
        (s.seed, s.member.case.note_text) for s in b
    ]
    assert sa.rejected == sb.rejected and sa.scanned == sb.scanned


def test_sample_quota_note_texts_are_unique(rule_base):
    out, _ = _sample(rule_base)
    notes = [s.member.case.note_text for s in out]
    assert len(set(notes)) == len(notes)


def _label_cases(rule_base, label, n=40):
    """Fikstür tabanda `label` etiketli ilk n vaka (sentetik alt küme girdisi)."""
    found = []
    for seed in range(400):
        case = generate_case(seed, GeneratorConfig(), rule_base)
        if label_case(case, rule_base).decision.label is label:
            found.append(case)
            if len(found) == n:
                break
    return found


def test_sample_quota_no_acceptance_for_too_long_raises(rule_base, monkeypatch):
    monkeypatch.setattr(ds, "MAX_BARREN_SEEDS", 10)
    ask = _label_cases(rule_base, L.ASK)
    only_ask = ds.Subset(
        "ask", 10, lambda seed, _o: [ds.Member("hard:X", ask[seed % len(ask)], None)]
    )
    with pytest.raises(ValueError, match="art arda kabulsüz"):
        ds.sample_quota(range(1000), [only_ask], {L.APPROVE: 1}, {}, rule_base)


@pytest.fixture(scope="module")
def pool(rule_base):
    """Fikstür tabanda ilk 150 tohumun (vaka, etiketli vaka) çiftleri."""
    cases = [generate_case(s, GeneratorConfig(), rule_base) for s in range(150)]
    return [(c, label_case(c, rule_base)) for c in cases]


def _from_pool(name, pool, pred, target, fills=None, priority=0):
    """Havuzdan `pred`i sağlayan vakaları tohuma göre döndüren sentetik alt küme."""
    chosen = [c for c, lc in pool if pred(lc)]
    return ds.Subset(
        name,
        target,
        lambda seed, _o: [ds.Member(name, chosen[seed % len(chosen)], None)],
        fills,
        priority,
    )


def test_sample_quota_targeted_subset_stuck_on_full_label_fails_fast_with_value_error(
    rule_base, pool, monkeypatch
):
    # K176 kilitlenmesi: kota APPROVE'da açık, zor alt küme yalnız ASK üretir (hedef odadan büyük)
    monkeypatch.setattr(ds, "MAX_BARREN_SEEDS", 30)
    only_ask = _from_pool("ask", pool, lambda lc: lc.decision.label is L.ASK, 5)
    approve = _from_pool("all", pool, lambda lc: True, None)
    with pytest.raises(ValueError, match="art arda kabulsüz"):
        ds.sample_quota(
            range(150), [only_ask, approve], {L.ASK: 2, L.APPROVE: 2}, {}, rule_base
        )


def test_sample_quota_phases_run_targets_before_remainder(rule_base, pool):
    only_ask = _from_pool("ask", pool, lambda lc: lc.decision.label is L.ASK, 2)
    rest = _from_pool("rest", pool, lambda lc: True, None)
    quota = {L.ASK: 3, L.APPROVE: 2, L.DEFER: 2}
    out, _ = ds.sample_quota(range(150), [rest, only_ask], quota, {}, rule_base)
    assert [s.subset for s in out[:2]] == ["ask", "ask"]
    assert sum(s.subset == "ask" for s in out) == 2 and len(out) == 7
    assert Counter(s.labeled.decision.label for s in out) == Counter(quota)


def test_sample_quota_minimum_phase_runs_first_and_fills_subset_has_priority(
    rule_base, pool
):
    allergy = _from_pool(
        "allergy",
        pool,
        lambda lc: CheckType.ALLERGY in problem_kinds(lc),
        0,
        CheckType.ALLERGY,
    )
    only_ask = _from_pool("ask", pool, lambda lc: lc.decision.label is L.ASK, 2)
    rest = _from_pool("rest", pool, lambda lc: True, None)
    out, _ = ds.sample_quota(
        range(150),
        [rest, only_ask, allergy],
        _QUOTA,
        {CheckType.ALLERGY: 2},
        rule_base,
    )
    assert out[0].subset == "allergy" and CheckType.ALLERGY in out[0].kinds


def test_sample_quota_progress_line_is_reported_every_interval(
    rule_base, pool, monkeypatch
):
    monkeypatch.setattr(ds, "PROGRESS_EVERY", 5)
    lines = []
    rest = _from_pool("rest", pool, lambda lc: True, None)
    ds.sample_quota(range(150), [rest], _QUOTA, {}, rule_base, lines.append)
    assert lines and lines[0].startswith("taranan 5,")


def test_sample_quota_no_variant_error_is_counted_as_production_reject(
    rule_base, pool, monkeypatch
):
    # K177: varyantsız kaynak make'te "ek yazım üretilemedi" ValueError'ı; ayrı red nedeni
    monkeypatch.setattr(ds, "MAX_BARREN_SEEDS", 25)
    rest = _from_pool("rest", pool, lambda lc: True, None)

    def fails(seed, _open):
        raise ValueError("ek yazım üretilemedi")

    variant = ds.Subset("variant", 5, fails)
    with pytest.raises(ValueError, match="üretim: ek yazım üretilemedi"):
        ds.sample_quota(range(150), [variant, rest], _QUOTA, {}, rule_base)


def test_sample_quota_remainder_phase_terminates_when_targets_are_met(rule_base, pool):
    only_ask = _from_pool("ask", pool, lambda lc: lc.decision.label is L.ASK, 1)
    rest = _from_pool("rest", pool, lambda lc: True, None)
    out, stats = ds.sample_quota(range(150), [only_ask, rest], _QUOTA, {}, rule_base)
    assert len(out) == sum(_QUOTA.values()) and stats.accepted == len(out)
    assert out[-1].subset == "rest"


def test_sample_quota_target_stuck_on_full_label_is_trimmed_and_reported(
    rule_base, pool, monkeypatch
):
    monkeypatch.setattr(ds, "TRIM_AFTER_LABEL_FULL", 5)
    only_ask = _from_pool("ask", pool, lambda lc: lc.decision.label is L.ASK, 5)
    rest = _from_pool("rest", pool, lambda lc: True, None)
    quota = {L.ASK: 2, L.APPROVE: 2, L.DEFER: 2}
    out, stats = ds.sample_quota(range(150), [only_ask, rest], quota, {}, rule_base)
    assert len(out) == 6
    assert stats.subsets["ask"] == {"target": 5, "taken": 2, "trimmed_at": 2}
    assert stats.subsets["rest"]["trimmed_at"] is None


def test_sample_quota_hard_subsets_fill_before_variant_tier(rule_base, pool):
    hard = _from_pool("hard", pool, lambda lc: lc.decision.label is L.APPROVE, 2)
    late = _from_pool(
        "late", pool, lambda lc: lc.decision.label is L.DEFER, 2, priority=1
    )
    rest = _from_pool("rest", pool, lambda lc: True, None)
    quota = {L.APPROVE: 3, L.DEFER: 3}
    out, _ = ds.sample_quota(range(150), [late, hard, rest], quota, {}, rule_base)
    assert [s.subset for s in out[:4]] == ["hard", "hard", "late", "late"]
