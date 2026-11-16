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
    assert (s.total, s.schema_ok, s.fabricated, s.missing_drafts) == (2, 1, 1, 1)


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
