import json
from pathlib import Path

from rxlab.parsers.kub_scope_batch import DUPLICATE_SALT_ROOTS, NO_RULE_ROOTS, build

ROOT = Path(__file__).resolve().parents[2]
KUB = ROOT / "rules/kub"
APPROVED = frozenset(json.loads((KUB / "onayli/_sources.json").read_text("utf-8")))
RANK = {
    r["root"]: r for r in json.loads((KUB / "scope.json").read_text("utf-8"))["roots"]
}


def test_build_returns_target_unique_items():
    names = [i["etken"] for i in build("t", 50, APPROVED)["items"]]
    assert len(names) == 50 and len(set(names)) == 50


def test_build_excludes_given_roots_and_chains_batches():
    a = {i["etken"] for i in build("a", 50, APPROVED)["items"]}
    b = {i["etken"] for i in build("b", 50, APPROVED | a)["items"]}
    assert not (a | b) & APPROVED and not a & b


def test_build_follows_rank_and_fills_only_after_frequent_list():
    items = build("t", 200, APPROVED)["items"]
    ranks = [RANK[i["etken"]]["rank"] for i in items]
    reasons = [i["neden"] for i in items]
    assert ranks == sorted(ranks)
    assert set(reasons) == {"frequent", "rank_fill"}
    first_fill = reasons.index("rank_fill")
    assert set(reasons[:first_fill]) == {"frequent"}
    assert set(reasons[first_fill:]) == {"rank_fill"}
    remaining = [
        r
        for r in RANK.values()
        if r["in_frequent_list"] and not r["invalid_root"] and r["root"] not in APPROVED
    ]
    taken = {i["etken"] for i in items}
    skipped = {s["etken"] for s in build("t", 200, APPROVED)["meta"]["skipped"]}
    assert all(r["root"] in taken | skipped for r in remaining)


def test_build_records_skips_with_reason_and_rank():
    skipped = build("t", 50, APPROVED)["meta"]["skipped"]
    by = {s["etken"]: s for s in skipped}
    assert {"SODYUM KLORUR", "DEKSTROZ", "CINKO"} <= by.keys()
    assert all(s["neden"] and isinstance(s["rank"], int) for s in skipped)
    names = {i["etken"] for i in build("t", 50, APPROVED)["items"]}
    assert not names & by.keys()
    assert NO_RULE_ROOTS >= {"SODYUM KLORUR", "DEKSTROZ", "CINKO"}


def test_build_skips_combination_roots():
    meta = build("t", 200, APPROVED)["meta"]
    by = {s["etken"]: s["neden"] for s in meta["skipped"]}
    assert by.get("AMPISILIN- SULBAKTAM") == "combination"


def test_build_is_deterministic_and_has_text():
    first = build("t", 50, APPROVED)
    assert first == build("t", 50, APPROVED)
    for i in first["items"]:
        assert not i.get("textless") and (ROOT / i["text_path"]).is_file()


def test_build_skips_duplicate_salt_roots():
    meta = build("t", 200, APPROVED)["meta"]
    by = {s["etken"]: s["neden"] for s in meta["skipped"]}
    assert all(by.get(r) == "duplicate_salt" for r in DUPLICATE_SALT_ROOTS)
