import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KUB = ROOT / "rules/kub"


def _load(name):
    return json.loads((KUB / name).read_text(encoding="utf-8"))


ITEMS = _load("scope_k162.json")["items"]


def test_scope_k162_has_fifty_unique_items():
    names = [i["etken"] for i in ITEMS]
    assert len(names) == 50 and len(set(names)) == 50


def test_scope_k162_disjoint_from_k153_and_approved_base():
    taken = {i["etken"] for i in _load("scope_k153.json")["items"]}
    taken |= {
        e
        for e, v in _load("onayli/_sources.json").items()
        if v["source"] != "on_dolum_k162"
    }
    assert not taken & {i["etken"] for i in ITEMS}


def test_scope_k162_items_follow_rank_order():
    rank = {r["root"]: r["rank"] for r in _load("scope.json")["roots"]}
    ranks = [rank[i["etken"]] for i in ITEMS]
    assert ranks == sorted(ranks)


def test_scope_k162_no_textless_and_text_exists():
    textless = {r["root"] for r in _load("textless.json")["roots"]}
    for i in ITEMS:
        assert i["neden"] == "frequent" and i["etken"] not in textless
        assert not i.get("textless") and (ROOT / i["text_path"]).is_file()


def test_scope_k162_excludes_no_rule_roots_and_records_them():
    meta = _load("scope_k162.json")["meta"]
    assert {"SODYUM KLORUR", "DEKSTROZ", "CINKO"}.isdisjoint(i["etken"] for i in ITEMS)
    assert {s["etken"] for s in meta["skipped"]} == {
        "SODYUM KLORUR",
        "DEKSTROZ",
        "CINKO",
    }
