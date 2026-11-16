import json

import pytest

from rxlab.parsers import gold_selection as g


def _selection():
    return g.build_selection()


def _ids(group):
    return [d["document_id"] for d in group]


def test_gold_selection_p18_names_are_expected_five():
    s = _selection()
    assert [d["active_ingredient"] for d in s["p18_documents"]] == list(
        g.P18_INGREDIENTS
    )
    assert _ids(s["p18_documents"]) == [
        "emicizumab_830aed8ccb5963e4",
        "risdiplam_98cba75cdc1f03a6",
        "etanersept_f0b73df9eea482ff",
        "pembrolizumab_5575e1b5a8d1c258",
        "tamsulosin_d71eacfe08e5078b",
    ]


def test_gold_selection_uyum_has_four_type_diffs_and_only_tamsulosin_field_diff():
    uyum = json.loads(g.UYUM.read_text(encoding="utf-8"))
    assert sum(a != b for a, b in uyum["tur_ciftleri"]) == 4
    assert [f[0].split("_")[0] for f in uyum["farklar"]] == ["tamsulosin"]


def test_gold_selection_groups_partition_52_documents_without_overlap():
    s = _selection()
    p, r, d = (
        _ids(s[k])
        for k in ("p18_documents", "random_documents", "development_documents")
    )
    assert (len(p), len(r), len(d)) == (5, 20, 27)
    assert len(set(p + r + d)) == 52
    assert set(p + r + d) == set(json.loads(g.OKUMA.read_text(encoding="utf-8")))


def test_gold_selection_same_seed_gives_same_random_list_without_p18():
    assert _ids(_selection()["random_documents"]) == _ids(
        _selection()["random_documents"]
    )
    assert not set(_ids(_selection()["random_documents"])) & set(
        g.p18_document_ids(list(json.loads(g.OKUMA.read_text(encoding="utf-8"))))
    )


def test_gold_selection_every_text_path_exists():
    s = _selection()
    for group in ("p18_documents", "random_documents", "development_documents"):
        for d in s[group]:
            assert (g.ROOT / d["text_path"]).is_file()


def test_gold_selection_template_keys_equal_25_selected_documents_in_order():
    s = _selection()
    t = g.build_template(s)
    assert list(t["documents"]) == _ids(s["p18_documents"]) + _ids(
        s["random_documents"]
    )


def test_gold_selection_template_has_only_ingredient_filled():
    t = g.build_template(_selection())
    assert len(t["documents"]) == 25
    for rule in t["documents"].values():
        assert rule["active_ingredient"]
        assert all(
            v in (None, "", [], {}) for k, v in rule.items() if k != "active_ingredient"
        )


def test_gold_selection_committed_files_equal_cli_output(tmp_path, monkeypatch):
    monkeypatch.setattr(g, "OUT_DIR", tmp_path)
    monkeypatch.setattr(g, "SELECTION_PATH", tmp_path / "selection.json")
    monkeypatch.setattr(g, "TEMPLATE_PATH", tmp_path / "t.json")
    g.main()
    assert (tmp_path / "selection.json").read_text(encoding="utf-8") == g.ROOT.joinpath(
        "data/gold/selection.json"
    ).read_text(encoding="utf-8")
    assert (tmp_path / "t.json").read_text(encoding="utf-8") == g.ROOT.joinpath(
        "data/gold/human_gold_25.template.json"
    ).read_text(encoding="utf-8")


def _filled():
    s = _selection()
    t = g.build_template(s)
    example = json.loads(
        (g.ROOT / "schemas/examples/kub.metformin.json").read_text(encoding="utf-8")
    )
    t["meta"] = example["meta"]
    first = next(iter(t["documents"]))
    t["documents"] = {first: example["rules"][0]}
    return s, t, first


def test_gold_selection_validate_empty_template_raises():
    s = _selection()
    with pytest.raises(ValueError):
        g.validate_filled(g.build_template(s), s)


def test_gold_selection_validate_filled_single_document_passes_with_matching_keys():
    _, t, first = _filled()
    s = {"p18_documents": [{"document_id": first}], "random_documents": []}
    g.validate_filled(t, s)


def test_gold_selection_validate_wrong_key_raises():
    _, t, _ = _filled()
    s = {"p18_documents": [{"document_id": "baska_0000"}], "random_documents": []}
    with pytest.raises(ValueError, match="anahtar"):
        g.validate_filled(t, s)


def test_gold_selection_validate_invalid_rule_names_document():
    s, t, first = _filled()
    t["documents"][first]["measure"] = None  # bands dolu, measure yok
    s = {"p18_documents": [{"document_id": first}], "random_documents": []}
    with pytest.raises(ValueError, match=first):
        g.validate_filled(t, s)


def test_gold_selection_template_has_empty_field_sources():
    t = g.build_template(_selection())
    assert all(r["field_sources"] == {} for r in t["documents"].values())
