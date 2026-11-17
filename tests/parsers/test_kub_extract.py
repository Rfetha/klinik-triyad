import json

from rxlab.parsers import kub_extract as x
from rxlab.parsers.kub_extract import ProblemKind as K

TEXT = "<<<SAYFA 2>>>\nGFR 30 mL/dk altında\nkontrendikedir.\n"
BASE = {
    "active_ingredient": "x",
    "kub_date": None,
    "measure": None,
    "bands": [],
    "normal_max_mg_per_day": None,
    "indication": None,
    "condition": None,
    "lab": [],
    "pregnancy": None,
    "hypersensitivity": [],
    "interactions": [],
    "source": "",
    "conflicts": [],
}
GOOD = BASE | {
    "measure": "GFR",
    "bands": [{"lower": None, "upper": 30, "action": "CONTRAINDICATED"}],
    "field_sources": {
        "measure": {"section": "4.2", "page": 2, "quote": "GFR 30"},
        "bands[0]": {
            "section": "4.2",
            "page": 2,
            "quote": "GFR 30 mL/dk altında kontrendikedir.",
        },
    },
}


def _run(tmp_path, draft):
    t = tmp_path / "t.txt"
    t.write_text(TEXT, encoding="utf-8")
    d = tmp_path / "d.json"
    if draft is not None:
        d.write_text(json.dumps(draft), encoding="utf-8")
    return [p.kind for p in x.validate_draft(d, t, "x")]


def test_validate_draft_valid_passes(tmp_path):
    assert _run(tmp_path, GOOD) == []


def test_validate_draft_missing_file(tmp_path):
    assert _run(tmp_path, None) == [K.MISSING_DRAFT]


def test_validate_draft_schema_violation(tmp_path):
    assert _run(tmp_path, GOOD | {"pregnancy": "APPROVE"}) == [K.SCHEMA_INVALID]


def test_validate_draft_not_json(tmp_path):
    t = tmp_path / "t.txt"
    t.write_text(TEXT, encoding="utf-8")
    d = tmp_path / "d.json"
    d.write_text("{", encoding="utf-8")
    assert [p.kind for p in x.validate_draft(d, t, "x")] == [K.SCHEMA_INVALID]


def test_validate_draft_filled_field_without_source(tmp_path):
    assert _run(tmp_path, BASE | {"pregnancy": "WARN"}) == [K.MISSING_SOURCE]


def test_validate_draft_quote_not_in_text_is_fabricated(tmp_path):
    bad = GOOD | {
        "field_sources": GOOD["field_sources"]
        | {"measure": {"section": "4.2", "page": 2, "quote": "uydurma"}}
    }
    assert _run(tmp_path, bad) == [K.QUOTE_NOT_FOUND]


def test_validate_draft_wrong_ingredient(tmp_path):
    assert _run(tmp_path, GOOD | {"active_ingredient": "y"}) == [K.WRONG_INGREDIENT]


def test_summarize_counts_fabricated_and_schema(tmp_path):
    t = tmp_path / "t.txt"
    t.write_text(TEXT, encoding="utf-8")
    bad = GOOD | {
        "field_sources": {
            "measure": {"section": "4.2", "page": 2, "quote": "uydurma"},
            "bands[0]": GOOD["field_sources"]["bands[0]"],
        }
    }
    (tmp_path / "a.json").write_text(json.dumps(bad), encoding="utf-8")
    pk = [
        x.Packet("a", "x", t, tmp_path / "a.json", tmp_path / "a.notes.json"),
        x.Packet("b", "x", t, tmp_path / "b.json", tmp_path / "b.notes.json"),
    ]
    s = x.summarize(pk)
    assert (s.total, s.schema_ok, s.unfound_quotes, s.missing_drafts) == (2, 1, 1, 1)


def test_validate_notes_malformed(tmp_path):
    n = tmp_path / "n.json"
    n.write_text(json.dumps([{"field": "bands[0]"}]), encoding="utf-8")
    assert [p.kind for p in x.validate_notes(n)] == [K.NOTES_INVALID]
    n.write_text(
        json.dumps([{"field": "bands[0]", "rule_no": 3, "note": "belirsiz"}]),
        encoding="utf-8",
    )
    assert x.validate_notes(n) == []


def test_validate_cost_records(tmp_path):
    ids = {"a"}
    ok = {
        "records": [
            {"document_id": "a", "agent": "ajan-1", "duration_s": 12.5, "tokens": 1000}
        ]
    }
    assert x.validate_cost(ok, ids) == []
    bad = {"records": [{"document_id": "zzz", "agent": "", "duration_s": -1}]}
    assert len(x.validate_cost(bad, ids)) == 3


def test_packets_real_selection_matches_25():
    sel = json.loads((x.ROOT / "data/gold/selection.json").read_text(encoding="utf-8"))
    pk = x.packets(sel)
    expected = [
        d["document_id"] for k in ("p18_documents", "random_documents") for d in sel[k]
    ]
    assert [p.document_id for p in pk] == expected and len(pk) == 25
    assert all(p.text_path.exists() for p in pk)
    assert all(p.output_path.parent.name == "taslak" for p in pk)


def _lab_draft(code):
    lab = {
        "lower": 3,
        "upper": None,
        "action": "WARN",
        "measure": code,
        "uln_multiple": True,
    }
    q = {"section": "4.3", "page": 2, "quote": "GFR 30"}
    return BASE | {"lab": [lab], "field_sources": {"lab[0]": q}}


def test_validate_draft_lab_measure_ozarda_code_passes(tmp_path):
    assert _run(tmp_path, _lab_draft("ALT")) == []


def test_validate_draft_lab_measure_not_ozarda_code(tmp_path):
    assert _run(tmp_path, _lab_draft("SGPT")) == [K.LAB_MEASURE_UNKNOWN]


def test_summarize_single_document_filter(tmp_path):
    t = tmp_path / "t.txt"
    t.write_text(TEXT, encoding="utf-8")
    pk = [
        x.Packet(i, "x", t, tmp_path / f"{i}.json", tmp_path / f"{i}.notes.json")
        for i in "ab"
    ]
    s = x.summarize([p for p in pk if p.document_id == "a"])
    assert (s.total, s.missing_drafts) == (1, 1)
    assert x.select_packets(pk, "b")[0].document_id == "b"
    assert x.select_packets(pk, None) == pk


def test_select_packets_unknown_document_raises():
    import pytest

    with pytest.raises(ValueError):
        x.select_packets([], "zzz")


def test_validate_notes_rule_no_out_of_range(tmp_path):
    n = tmp_path / "n.json"
    n.write_text(
        json.dumps([{"field": "bands", "rule_no": 14, "note": "x"}]), encoding="utf-8"
    )
    assert [p.kind for p in x.validate_notes(n)] == [K.NOTES_INVALID]


def test_validate_cost_malformed_roots():
    assert x.validate_cost([], {"a"}) != []
    assert x.validate_cost({}, {"a"}) != []
    assert (
        x.validate_cost(
            {"records": [{"document_id": "a", "agent": "g", "duration_s": True}]}, {"a"}
        )
        != []
    )


def test_scope_packets_k153_33_documents_esas_belge():
    import pytest

    scope = json.loads((x.ROOT / "rules/kub/scope_k153.json").read_text("utf-8"))
    primary = json.loads(x.PRIMARY.read_text("utf-8"))
    try:
        pks = x.scope_packets(scope, primary, x.ROOT / "rules/kub/on_dolum")
    except ValueError:
        pytest.skip("sources/ metinleri yok")
    assert len(pks) == 33
    ids = {p.document_id for p in pks}
    assert len(ids) == 33
    esas = {r["root"]: r["doc_id"] for r in primary["roots"]}
    esas0 = esas["TAMSULOSIN"]
    assert any(i.endswith(esas0) for i in ids)
    # altın belgesi esasla aynı 17 etken yok
    assert not any(esas["EMICIZUMAB"] in i for i in ids)
    assert any(esas["TAMSULOSIN"] in i for i in ids)


def test_validate_with_packets_file_counts_missing_drafts(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(x, "ROOT", tmp_path)
    (tmp_path / "t.txt").write_text(TEXT, encoding="utf-8")
    pf = tmp_path / "_packets.json"
    pf.write_text(
        json.dumps(
            [
                {
                    "document_id": "a_1",
                    "active_ingredient": "a",
                    "text_path": "t.txt",
                    "output_path": "a_1.json",
                    "notes_path": "a_1.notes.json",
                }
            ]
        ),
        encoding="utf-8",
    )
    assert x.main(["validate", "--packets", str(pf)]) == 1
    assert "eksik taslak 1" in capsys.readouterr().out
