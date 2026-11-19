import hashlib
import itertools
import json

import pytest

from rxlab.contracts.enums import DecisionLabel
from rxlab.generator import dataset as ds
from rxlab.generator.hard_case import HardCaseType
from rxlab.generator.labeler import label_case
from rxlab.generator.note_generator import (
    GeneratorConfig,
    NoteStyle,
    generate_case,
)
from rxlab.generator.perturbation import _style_of

_NO_TABLE = GeneratorConfig(excluded_styles=frozenset({NoteStyle.TABLE}))


def _small_spec(name="sft", seeds=ds.SFT_SEEDS):
    # 14 vaka: etiket başına 2; normal + bir zor tür
    return ds.SplitSpec(
        name,
        range(seeds.start, seeds.start + 200),
        14,
        (
            ds.SubsetSpec("normal", ds.SubsetKind.NORMAL, 10, _NO_TABLE),
            ds.SubsetSpec(
                "hard:POLYPHARMACY",
                ds.SubsetKind.HARD,
                4,
                _NO_TABLE,
                HardCaseType.POLYPHARMACY,
            ),
        ),
    )


@pytest.fixture(scope="module")
def small_result(rule_base):
    return ds.build_split(_small_spec(), rule_base)


def test_seed_ranges_all_pairs_are_disjoint():
    for (a, ra), (b, rb) in itertools.combinations(ds.SEED_RANGES.items(), 2):
        assert ra.stop <= rb.start or rb.stop <= ra.start, (a, b)


def test_build_split_same_call_twice_gives_same_sha256(rule_base, small_result):
    again = ds.build_split(_small_spec(), rule_base)
    first, second = (ds.jsonl_bytes(r.records) for r in (small_result, again))
    assert hashlib.sha256(first).digest() == hashlib.sha256(second).digest()
    assert first.endswith(b"\n") and b"\r" not in first


def test_build_split_label_counts_follow_quota(small_result):
    labels = [r["decision_label"] for r in small_result.records]
    assert len(labels) == 14
    assert {labels.count(x) for x in {l.value for l in DecisionLabel}} == {2}


def test_build_split_records_have_documented_fields_and_valid_reading(small_result):
    r = small_result.records[0]
    assert set(r) == {
        "split", "dataset_version", "seed", "case_type", "source_seed", "style",
        "note_text", "gold_reading", "decision_label", "problem_kinds",
        "reading_target", "decision_target",
    }  # fmt: skip
    assert r["split"] == "sft" and r["dataset_version"] == ds.DATASET_VERSION
    assert json.loads(r["reading_target"]) == r["gold_reading"]
    assert all(x["style"] != "TABLE" for x in small_result.records)


def test_build_split_jsonl_lines_are_sorted_key_json(small_result):
    line = ds.jsonl_bytes(small_result.records).decode().splitlines()[0]
    assert list(json.loads(line)) == sorted(json.loads(line))


def test_check_gates_excluded_style_written_raises(rule_base):
    seed = next(
        s
        for s in range(300)
        if _style_of(generate_case(s, GeneratorConfig(), rule_base).note_text)
        is NoteStyle.TABLE
    )
    case = generate_case(seed, GeneratorConfig(), rule_base)
    sampled = ds.Sampled(
        seed,
        "normal",
        ds.Member("normal", case, None),
        label_case(case, rule_base),
        frozenset(),
    )
    with pytest.raises(ValueError, match="dışlanan stil"):
        ds._check_gates(_small_spec(), [sampled])


def test_check_gates_variant_label_differs_from_source_raises(rule_base):
    labeled = {}
    for s in range(120):
        case = generate_case(s, _NO_TABLE, rule_base)
        lc = label_case(case, rule_base)
        labeled.setdefault(lc.decision.label, (s, case, lc))
        if len(labeled) == 2:
            break
    (sa, ca, la), (_sb, cb, lb) = labeled.values()
    src = ds.Sampled(
        sa, "normal", ds.Member("variant_source", ca, None), la, frozenset()
    )
    bad = ds.Sampled(sa, "normal", ds.Member("variant:TYPO", cb, sa), lb, frozenset())
    with pytest.raises(ValueError, match="farklı karar etiketi"):
        ds._check_gates(_small_spec(), [src, bad])


def test_make_variants_group_keeps_source_decision_and_tags_types(rule_base):
    spec = ds.SubsetSpec("variant", ds.SubsetKind.VARIANT, 5, _NO_TABLE)
    make = ds._subset_maker(spec, rule_base)
    members = next(
        m for m in (make(s, frozenset(DecisionLabel)) for s in range(40)) if len(m) > 2
    )
    assert members[0].case_type == "variant_source"
    labels = {label_case(m.case, rule_base).decision.label for m in members}
    assert len(labels) == 1
    assert all(m.case_type.startswith("variant:") for m in members[1:])
    assert len({m.case.note_text for m in members}) == len(members)


def test_split_specs_sizes_and_excluded_styles_follow_k173():
    for name in ("sft", "dogrulama", "test_id"):
        spec = ds.SPLITS[name]
        assert all(NoteStyle.TABLE in s.config.excluded_styles for s in spec.subsets)
    ood = ds.SPLITS["test_ood"]
    assert ood.subsets[0].config.excluded_styles == {
        NoteStyle.PLAIN,
        NoteStyle.UNITLESS,
    }
    for spec in ds.SPLITS.values():
        non_fill = sum(s.target for s in spec.subsets)
        assert non_fill == spec.size or spec.name == "test_id"


def test_write_split_existing_file_is_refused_and_no_tmp_left(small_result, tmp_path):
    out = tmp_path / "x.jsonl"
    ds.write_split(small_result, out)
    assert (tmp_path / "x.manifest.json").exists()
    assert not list(tmp_path.glob("*.tmp"))
    before = out.read_bytes()
    with pytest.raises(FileExistsError):
        ds.write_split(small_result, out)
    assert out.read_bytes() == before
