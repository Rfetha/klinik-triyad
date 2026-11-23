"""Faz 10 ayrıklık durağı (10.11): dört küme dosyası da var olmalı; eksik = FAIL (atlama yok)."""

import itertools
import json

from rxlab.generator.composition import DATA
from rxlab.generator.dataset import SEED_RANGES

SPLIT_FILES = {
    "sft": "sft/v1/sft_ilk.jsonl",
    "dogrulama": "dogrulama/v1/dogrulama_400.jsonl",
    "test_id": "test/v1/test_id_2500.jsonl",
    "test_ood": "test/v1/test_ood_2500.jsonl",
}


def load_splits(names=None) -> dict[str, list[dict]]:
    """`names` verilmezse dört dosya da beklenir; eksik dosya FileNotFoundError (kırmızı)."""
    return {
        n: [
            json.loads(x)
            for x in (DATA / SPLIT_FILES[n]).read_text("utf-8").splitlines()
        ]
        for n in (names or SPLIT_FILES)
    }


def overlap_table(splits: dict[str, list[dict]]) -> dict[tuple[str, str], int]:
    notes = {n: {r["note_text"] for r in rows} for n, rows in splits.items()}
    return {
        (a, b): len(notes[a] & notes[b]) for a, b in itertools.combinations(notes, 2)
    }


def inner_duplicates(splits) -> dict[str, int]:
    return {
        n: len(rows) - len({r["note_text"] for r in rows}) for n, rows in splits.items()
    }


def orphan_variants(splits) -> dict[str, int]:
    out = {}
    for n, rows in splits.items():
        sources = {r["seed"] for r in rows if r["case_type"] == "variant_source"}
        out[n] = sum(
            r["case_type"].startswith("variant:") and r["source_seed"] not in sources
            for r in rows
        )
    return out


def seeds_out_of_range(splits) -> dict[str, int]:
    return {
        n: sum(r["seed"] not in SEED_RANGES[n] for r in rows)
        for n, rows in splits.items()
    }


def _rec(seed, note, case_type="normal", source_seed=None):
    return {
        "seed": seed,
        "note_text": note,
        "case_type": case_type,
        "source_seed": source_seed,
    }


def test_helpers_catch_overlap_duplicates_orphans_and_bad_seeds():
    splits = {
        "sft": [_rec(1, "a"), _rec(2, "a"), _rec(3, "v", "variant:FORMAT", 9)],
        "test_id": [_rec(3_000_001, "a"), _rec(5, "z")],
    }
    assert overlap_table(splits) == {("sft", "test_id"): 1}
    assert inner_duplicates(splits) == {"sft": 1, "test_id": 0}
    assert orphan_variants(splits) == {"sft": 1, "test_id": 0}
    assert seeds_out_of_range(splits) == {"sft": 0, "test_id": 1}


def test_seed_ranges_are_pairwise_disjoint():
    for (a, ra), (b, rb) in itertools.combinations(SEED_RANGES.items(), 2):
        assert not (ra.start < rb.stop and rb.start < ra.stop), f"{a} ve {b} çakışıyor"


def test_split_files_all_exist():
    missing = [f for f in SPLIT_FILES.values() if not (DATA / f).exists()]
    assert not missing, f"eksik küme dosyaları: {missing}"


def test_splits_notes_disjoint_and_unique_and_variants_closed(capsys):
    splits = load_splits()
    table = overlap_table(splits)
    with capsys.disabled():
        print("\nKüme çifti | tekil not kesişimi")
        for (a, b), n in table.items():
            print(f"{a} x {b} | {n}")
    assert not any(table.values()), table
    assert not any(inner_duplicates(splits).values()), inner_duplicates(splits)
    assert not any(orphan_variants(splits).values()), orphan_variants(splits)
    assert not any(seeds_out_of_range(splits).values()), seeds_out_of_range(splits)
