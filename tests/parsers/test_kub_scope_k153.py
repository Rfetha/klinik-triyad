import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCOPE = json.loads((ROOT / "rules/kub/scope_k153.json").read_text(encoding="utf-8"))
ITEMS = SCOPE["items"]
GOLD = json.loads((ROOT / "data/gold/human_gold_25.json").read_text(encoding="utf-8"))
REASONS = {"gold", "thesis_row", "hhr_test", "frequency"}


def _doc_ids(item):
    return item.get("document_ids") or [item["document_id"]]


def test_scope_k153_etken_unique():
    names = [i["etken"] for i in ITEMS]
    assert len(names) == len(set(names))


def test_scope_k153_reasons_known():
    assert {i["neden"] for i in ITEMS} <= REASONS


def test_scope_k153_gold_documents_all_present():
    gold_ids = {k.rsplit("_", 1)[1] for k in GOLD["documents"]}
    listed = {d for i in ITEMS if i["neden"] == "gold" for d in _doc_ids(i)}
    assert listed == gold_ids


def test_scope_k153_each_item_has_text_or_textless_marker():
    for i in ITEMS:
        if i.get("textless"):
            assert "text_path" not in i
        else:
            paths = i.get("text_paths") or [i["text_path"]]
            assert len(paths) == len(_doc_ids(i)), i["etken"]
