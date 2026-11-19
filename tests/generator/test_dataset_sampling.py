from collections import Counter

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel
from rxlab.generator import dataset as ds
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
