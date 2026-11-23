"""SFT v2 (K194): dosya sft_ilk, doğrulama ve test kümeleriyle ve GRPO aralığıyla ayrık, kotası tam."""

import json
from collections import Counter

from rxlab.generator.composition import DATA
from rxlab.generator.dataset import (
    GRPO_SEEDS,
    SFT_SEEDS,
    SFT_V2_SEEDS,
    label_quotas,
)

V2 = "sft/v2/sft_v2_1200.jsonl"
OTHERS = (
    "sft/v1/sft_ilk.jsonl",
    "dogrulama/v1/dogrulama_400.jsonl",
    "test/v1/test_id_2500.jsonl",
    "test/v1/test_ood_2500.jsonl",
)


def _load(name: str) -> list[dict]:
    return [json.loads(x) for x in (DATA / name).read_text("utf-8").splitlines()]


def test_sft_v2_has_1200_rows_with_v2_split_and_version():
    rows = _load(V2)
    assert len(rows) == 1200
    assert {(r["split"], r["dataset_version"]) for r in rows} == {("sft", "sft-v2")}


def test_sft_v2_seeds_start_after_sft_ilk_and_stay_in_sft_range():
    ilk_max = max(r["seed"] for r in _load("sft/v1/sft_ilk.jsonl"))
    seeds = [r["seed"] for r in _load(V2)]
    assert SFT_V2_SEEDS.start == ilk_max + 1 == 3011
    assert all(s in SFT_V2_SEEDS and s in SFT_SEEDS and s >= 3011 for s in seeds)
    assert not any(s in GRPO_SEEDS for s in seeds)


def test_sft_v2_seed_and_note_sets_are_disjoint_from_other_files():
    v2 = _load(V2)
    for name in OTHERS:
        other = _load(name)
        assert not {r["seed"] for r in v2} & {r["seed"] for r in other}, name
        assert not {r["note_text"] for r in v2} & {r["note_text"] for r in other}, name


def test_sft_v2_label_counts_follow_equal_quota():
    counts = Counter(r["decision_label"] for r in _load(V2))
    expected = {label.value: n for label, n in label_quotas(1200).items()}
    assert dict(counts) == expected


def test_sft_v2_seed_case_type_pairs_are_unique():
    pairs = [(r["seed"], r["case_type"]) for r in _load(V2)]
    assert len(pairs) == len(set(pairs))


DOGRULAMA_V2 = "dogrulama/v2/dogrulama_400_v2.jsonl"


def test_seed_ranges_of_sft_v2_dogrulama_v2_grpo_and_tests_are_pairwise_disjoint():
    from rxlab.generator.dataset import (
        DOGRULAMA_SEEDS,
        TEST_ID_SEEDS,
        TEST_OOD_SEEDS,
    )

    ranges = [SFT_V2_SEEDS, DOGRULAMA_SEEDS, GRPO_SEEDS, TEST_ID_SEEDS, TEST_OOD_SEEDS]
    for i, a in enumerate(ranges):
        for b in ranges[i + 1 :]:
            assert not (a.start < b.stop and b.start < a.stop), (a, b)


def test_dogrulama_v2_has_400_rows_in_dogrulama_range_with_equal_quota():
    from rxlab.generator.dataset import DOGRULAMA_SEEDS

    rows = _load(DOGRULAMA_V2)
    assert len(rows) == 400
    assert {(r["split"], r["dataset_version"]) for r in rows} == {
        ("dogrulama", "dogrulama-v2")
    }
    assert all(r["seed"] in DOGRULAMA_SEEDS for r in rows)
    counts = Counter(r["decision_label"] for r in rows)
    assert dict(counts) == {k.value: n for k, n in label_quotas(400).items()}
    pairs = [(r["seed"], r["case_type"]) for r in rows]
    assert len(pairs) == len(set(pairs))


def test_dogrulama_v2_notes_disjoint_from_sft_v2():
    notes = {r["note_text"] for r in _load(DOGRULAMA_V2)}
    assert not notes & {r["note_text"] for r in _load(V2)}
