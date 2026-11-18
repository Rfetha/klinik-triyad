import json
from pathlib import Path

import pytest

from rxlab.parsers.kub_approved import build, build_all, select_sources

RULE = {
    "active_ingredient": "x", "kub_date": None, "measure": None, "bands": [],
    "normal_max_mg_per_day": None, "indication": None, "condition": None, "lab": [],
    "pregnancy": None, "hypersensitivity": [], "interactions": [], "source": "s",
    "conflicts": [], "field_sources": {},
}  # fmt: skip


def _w(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _fixture(tmp_path, root_docs, packets, golds):
    scope = _w(tmp_path / "scope.json", {"items": [{"etken": e} for e in root_docs]})
    primary = _w(
        tmp_path / "primary.json",
        {"roots": [{"root": e, "doc_id": d} for e, d in root_docs.items()]},
    )
    od = tmp_path / "od"
    _w(od / "_packets.json", [{"document_id": p} for p in packets])
    for p in packets:
        _w(od / f"{p}.json", {**RULE, "active_ingredient": p.split("_")[0]})
    gold = _w(
        tmp_path / "gold.json",
        {
            "documents": {
                g: {**RULE, "active_ingredient": g.split("_")[0]} for g in golds
            }
        },
    )
    return scope, primary, od, gold


def test_build_picks_on_dolum_then_gold_and_validates(tmp_path):
    scope, primary, od, gold = _fixture(
        tmp_path, {"AAA": "h1", "BBB": "h2"}, ["aaa_h1"], ["bbb_h2"]
    )
    out = tmp_path / "out"
    index, diffs = build(out, scope, primary, od, gold)
    assert index == {
        "AAA": {"source": "on_dolum", "document_id": "aaa_h1"},
        "BBB": {"source": "gold", "document_id": "bbb_h2"},
    }
    assert diffs == {}
    assert sorted(p.name for p in out.iterdir()) == [
        "_sources.json",
        "aaa.json",
        "bbb.json",
    ]


def test_build_reports_active_ingredient_diff(tmp_path):
    scope, primary, od, gold = _fixture(tmp_path, {"AAA": "h1"}, ["zzz_h1"], [])
    out = tmp_path / "out"
    _, diffs = build(out, scope, primary, od, gold)
    assert diffs == {"AAA": "zzz"}
    assert json.loads((out / "aaa.json").read_text())["active_ingredient"] == "AAA"


def test_select_sources_doc_id_override_beats_primary(tmp_path):
    scope, primary, od, gold = _fixture(
        tmp_path, {"AAA": "h1", "BBB": "h2"}, ["aaa_h1", "aaa_h9"], []
    )
    data = json.loads(scope.read_text())
    data["items"][0]["doc_id_override"] = "h9"  # primary h1'i ezer
    data["items"][1]["etken"] = "AAA2"
    data["items"][1]["doc_id_override"] = "h1"
    primary_data = json.loads(primary.read_text())
    primary_data["roots"][1]["root"] = "AAA2"
    primary_data["roots"][1]["doc_id"] = "zz"  # override yoksa bulunamazdı
    chosen = select_sources(data, primary_data, od, json.loads(gold.read_text()))
    assert chosen == {"AAA": ("on_dolum", "aaa_h9"), "AAA2": ("on_dolum", "aaa_h1")}


def test_select_sources_missing_raises(tmp_path):
    scope, primary, od, gold = _fixture(
        tmp_path, {"AAA": "h1", "BBB": "h2"}, ["aaa_h1"], []
    )
    with pytest.raises(ValueError, match="BBB"):
        select_sources(
            json.loads(scope.read_text()),
            json.loads(primary.read_text()),
            od,
            json.loads(gold.read_text()),
        )


def test_build_invalid_rule_raises(tmp_path):
    scope, primary, od, gold = _fixture(tmp_path, {"AAA": "h1"}, ["aaa_h1"], [])
    _w(od / "aaa_h1.json", {"active_ingredient": "aaa"})
    with pytest.raises(ValueError):
        build(tmp_path / "out", scope, primary, od, gold)


def test_build_real_data_fifty_files_17_gold_33_on_dolum(tmp_path):
    index, _ = build(tmp_path / "out")
    kinds = [v["source"] for v in index.values()]
    assert (len(index), kinds.count("gold"), kinds.count("on_dolum")) == (50, 17, 33)


def test_merge_committed_kub_json_matches_approved_dir():
    from rxlab.contracts.kub import KubTable
    from rxlab.parsers.kub_approved import KUB_FILE, merge

    committed = KubTable.model_validate_json(KUB_FILE.read_bytes())
    assert committed == merge()
    assert len(committed.rules) == 296


def test_build_all_real_data_distinct_etken_k166abcd_sources(tmp_path):
    index, _ = build_all(tmp_path / "out")
    kinds = [v["source"] for v in index.values()]
    assert len(index) == 296
    assert (
        kinds.count("gold"),
        kinds.count("on_dolum"),
        kinds.count("on_dolum_k162"),
        kinds.count("on_dolum_k166a"),
        kinds.count("on_dolum_k166b"),
        kinds.count("on_dolum_k166c"),
        kinds.count("on_dolum_k166d"),
    ) == (17, 33, 50, 50, 49, 50, 47)
    assert len(list((tmp_path / "out").glob("[!_]*.json"))) == 296  # kopya etken yok
