import json
from pathlib import Path

import pytest

from rxlab.parsers import kub_scope as s


def _root(root, count, doc="d"):
    return {"root": root, "product_count": count, "doc_id": f"{doc}-{root}"}


def _combo(name, count):
    return {"combination": name, "product_count": count, "doc_id": f"c-{name}"}


def _scope(roots, atc=None, combos=()):
    hedef = {"root": roots, "combination": list(combos)}
    return s.build_scope(hedef, atc or {})


def _row(scope, root):
    return next(r for r in scope["roots"] if r["root"] == root)


def test_build_scope_orders_by_count_desc_then_name():
    sc = _scope([_root("B", 5), _root("C", 9), _root("A", 5)])
    assert [r["root"] for r in sc["roots"]] == ["C", "A", "B"]
    assert [r["rank"] for r in sc["roots"]] == [1, 2, 3]


@pytest.mark.parametrize("count, expected", [(11, False), (12, True), (13, True)])
def test_build_scope_threshold_is_twelve(count, expected):
    sc = _scope([_root("X", count)])
    assert _row(sc, "X")["in_frequent_list"] is expected


@pytest.mark.parametrize("prefix", s.BIOLOGIC_ATC_PREFIXES)
def test_build_scope_excludes_each_biologic_prefix_but_keeps_rank(prefix):
    sc = _scope(
        [_root("BIO", 20), _root("SMALL", 15)],
        {"BIO": {prefix + "01": "t"}, "SMALL": {"N02BE01": "t"}},
    )
    bio = _row(sc, "BIO")
    assert (bio["in_frequent_list"], bio["excluded_biologic"], bio["rank"]) == (
        False,
        prefix,
        1,
    )
    assert _row(sc, "SMALL")["in_frequent_list"] is True
    assert sc["frequent_before_exclusion"] == 2 and sc["frequent_count"] == 1
    assert [e["root"] for e in sc["excluded_biologic"]] == ["BIO"]


def test_build_scope_root_without_atc_stays_in_list_with_reason():
    sc = _scope([_root("NOATC", 14)])
    row = _row(sc, "NOATC")
    assert row["atc"] is None and row["atc_missing_reason"]
    assert row["in_frequent_list"] is True
    assert sc["atc_null_count"] == 1


def test_build_scope_conflicting_atc_is_reported_and_not_excluded():
    sc = _scope([_root("MIX", 14)], {"MIX": {"L04AB01": "a", "N02BE01": "b"}})
    row = _row(sc, "MIX")
    assert row["atc"] == ["L04AB01", "N02BE01"]
    assert row["excluded_biologic"] is None and row["in_frequent_list"] is True
    assert [c["root"] for c in sc["atc_conflicts"]] == ["MIX"]


def test_build_scope_combination_has_own_rank_and_never_in_frequent_list():
    sc = _scope([_root("A", 3)], combos=[_combo("X+Y", 50), _combo("P+Q", 60)])
    assert [c["combination"] for c in sc["combinations"]] == ["P+Q", "X+Y"]
    assert [c["combination_rank"] for c in sc["combinations"]] == [1, 2]
    assert sc["frequent_count"] == 0
    assert all("in_frequent_list" not in c for c in sc["combinations"])


def _cand(doc, date, text=True, root="A"):
    return {
        "doc_id": doc,
        "product": f"P-{doc}",
        "firm": "F",
        "kub_date": date,
        "text_file": f"{doc}.txt",
    }


def _sample(frequent_roots, candidates, txt_names, size=2):
    roots = [_root(r, 20) for r in frequent_roots]
    return s.select_sample(_scope(roots), candidates, set(txt_names), size=size)


def test_select_sample_is_deterministic_and_sorted_before_sampling():
    names = [f"R{i:02d}" for i in range(10)]
    cands = {n: [_cand(f"{n}-1", "2024-01-01")] for n in names}
    txt = {f"{n}-1.txt" for n in names}
    a = _sample(names, cands, txt, size=4)
    b = _sample(list(reversed(names)), cands, txt, size=4)
    assert a == b and len(a) == 4
    assert all(r["class"] is None and r["quote"] is None for r in a)


def test_select_sample_picks_newest_text_kub_ties_by_smallest_doc_id():
    cands = {
        "A": [
            _cand("z", "2025-01-01"),
            _cand("b", "2025-01-01"),
            _cand("o", "2020-01-01"),
        ]
    }
    row = _sample(["A"], cands, {"z.txt", "b.txt", "o.txt"}, size=1)[0]
    assert row["doc_id"] == "b"


def test_select_sample_falls_back_when_target_has_no_text():
    sc = {"roots": [{"root": "A", "doc_id": "tgt", "in_frequent_list": True}]}
    cands = {"A": [_cand("tgt", "2026-01-01"), _cand("alt", "2019-01-01")]}
    row = s.select_sample(sc, cands, {"alt.txt"}, size=1)[0]
    assert (row["doc_id"], row["target_has_text"]) == ("alt", False)


def test_select_sample_without_any_text_raises_naming_root():
    with pytest.raises(ValueError, match="A"):
        _sample(["A"], {"A": [_cand("x", "2020-01-01")]}, set(), size=1)


REAL = Path(__file__).resolve().parents[2] / "sources" / "kub" / "hedef.json"


@pytest.mark.skipif(
    not REAL.exists(), reason="sources/kub/hedef.json yok (sources/ git dışı)"
)
def test_real_scope_covers_2772_and_counts():
    sc = json.loads(
        (REAL.parents[2] / "rules" / "kub" / "scope.json").read_text("utf-8")
    )
    assert len(sc["roots"]) + len(sc["combinations"]) == s.SCOPE_TOTAL == 2772
    assert sc["frequent_before_exclusion"] == 272
    print(sc["frequent_count"], sc["atc_null_count"])
