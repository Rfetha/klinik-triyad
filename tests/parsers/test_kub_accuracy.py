import json

import pytest

from rxlab.contracts.kub import KubRule
from rxlab.parsers.kub_accuracy import Group, field_accuracy, render_markdown

EMPTY = {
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
    "source": "s",
    "conflicts": [],
}


def _rule(**over) -> KubRule:
    return KubRule.model_validate({**EMPTY, **over})


def _band(lo, hi, action="CONTRAINDICATED", mx=None):
    return {"lower": lo, "upper": hi, "action": action, "max_mg_per_day": mx}


def _tally(report, doc, group):
    t = report.documents[doc][group]
    return t.matched, t.compared


def test_field_accuracy_identical_empty_rules_scalars_match_lists_not_counted():
    r = field_accuracy({"d": _rule()}, {"d": _rule()})
    assert _tally(r, "d", Group.RENAL) == (2, 2)  # measure + normal_max null/null
    assert _tally(r, "d", Group.PREGNANCY) == (1, 1)
    for g in (Group.LAB, Group.HYPERSENSITIVITY, Group.INTERACTION):
        assert _tally(r, "d", g) == (0, 0)
        assert r.totals()[g].accuracy is None


def test_field_accuracy_band_boundary_off_by_one_is_mismatch():
    gold = _rule(measure="GFR", bands=[_band(None, 30)])
    draft = _rule(measure="GFR", bands=[_band(None, 31)])
    r = field_accuracy({"d": draft}, {"d": gold})
    # measure ok, normal null/null ok, band: gold 1 + draft-extra 1 -> 0/2
    assert _tally(r, "d", Group.RENAL) == (2, 4)


def test_field_accuracy_band_order_is_irrelevant():
    a, b = _band(None, 30), _band(30, 60, "DOSE_LIMIT", 1000)
    r = field_accuracy(
        {"d": _rule(measure="GFR", bands=[b, a])},
        {"d": _rule(measure="GFR", bands=[a, b])},
    )
    assert _tally(r, "d", Group.RENAL) == (4, 4)


def test_field_accuracy_draft_missing_and_draft_extra_both_enlarge_denominator():
    gold = _rule(hypersensitivity=["a", "b"])
    draft = _rule(hypersensitivity=["b", "c"])
    r = field_accuracy({"d": draft}, {"d": gold})
    assert _tally(r, "d", Group.HYPERSENSITIVITY) == (1, 3)


def test_field_accuracy_hypersensitivity_ignores_case_and_outer_space():
    r = field_accuracy(
        {"d": _rule(hypersensitivity=[" Penisilin "])},
        {"d": _rule(hypersensitivity=["penisilin"])},
    )
    assert _tally(r, "d", Group.HYPERSENSITIVITY) == (1, 1)


def test_field_accuracy_interaction_ignores_source_text_but_not_action():
    def it(action, src):
        return {"partner": "klaritromisin", "action": action, "source": src}

    r = field_accuracy(
        {"d": _rule(interactions=[it("WARN", "x")])},
        {"d": _rule(interactions=[it("WARN", "y")])},
    )
    assert _tally(r, "d", Group.INTERACTION) == (1, 1)
    r = field_accuracy(
        {"d": _rule(interactions=[it("CONTRAINDICATED", "x")])},
        {"d": _rule(interactions=[it("WARN", "x")])},
    )
    assert _tally(r, "d", Group.INTERACTION) == (0, 2)


def test_field_accuracy_lab_rule_compares_all_fields():
    def lab(mult):
        return {
            "lower": 3,
            "upper": None,
            "action": "WARN",
            "measure": "ALT",
            "uln_multiple": mult,
        }

    r = field_accuracy({"d": _rule(lab=[lab(False)])}, {"d": _rule(lab=[lab(True)])})
    assert _tally(r, "d", Group.LAB) == (0, 2)


def test_field_accuracy_pregnancy_gold_null_draft_value_is_mismatch():
    r = field_accuracy({"d": _rule(pregnancy="WARN")}, {"d": _rule()})
    assert _tally(r, "d", Group.PREGNANCY) == (0, 1)


def test_field_accuracy_totals_pool_fields_across_documents():
    gold = {"a": _rule(pregnancy="WARN"), "b": _rule(pregnancy="WARN")}
    draft = {"a": _rule(pregnancy="WARN"), "b": _rule()}
    t = field_accuracy(draft, gold).totals()[Group.PREGNANCY]
    assert (t.matched, t.compared, t.accuracy) == (1, 2, 0.5)


def test_field_accuracy_different_document_sets_raise():
    import pytest

    with pytest.raises(ValueError, match="b"):
        field_accuracy({"a": _rule()}, {"a": _rule(), "b": _rule()})


def test_below_threshold_lists_only_groups_strictly_below_and_skips_undefined():
    gold = {"a": _rule(pregnancy="WARN"), "b": _rule(pregnancy="WARN")}
    draft = {"a": _rule(pregnancy="WARN"), "b": _rule()}
    r = field_accuracy(draft, gold)
    assert r.below_threshold(0.85) == (Group.PREGNANCY,)
    assert r.below_threshold(0.5) == ()  # eşitlik düşük değil
    assert Group.LAB not in r.below_threshold(1.0)  # payda 0: tanımsız


def test_render_markdown_has_row_per_group_and_flags_low():
    r = field_accuracy({"a": _rule()}, {"a": _rule(pregnancy="WARN")})
    md = render_markdown(r, 0.85)
    for g in Group:
        assert g.value in md
    assert "DÜŞÜK" in md


def test_load_drafts_skips_packets_notes_readme_and_keys_by_stem(tmp_path):
    from rxlab.parsers.kub_accuracy import load_drafts

    (tmp_path / "a_1.json").write_text(_rule(measure="GFR").model_dump_json())
    (tmp_path / "a_1.notes.json").write_text("{}")
    (tmp_path / "_packets.json").write_text("[]")
    (tmp_path / "README.md").write_text("x")
    assert list(load_drafts(tmp_path)) == ["a_1"]


def test_load_gold_reads_documents_key(tmp_path):
    from rxlab.parsers.kub_accuracy import load_gold

    p = tmp_path / "g.json"
    p.write_text(json.dumps({"meta": {}, "documents": {"a_1": _rule().model_dump()}}))
    assert list(load_gold(p)) == ["a_1"]


def test_main_writes_report_and_set_mismatch_raises(tmp_path):
    from rxlab.parsers.kub_accuracy import main

    gold, drafts, out = tmp_path / "g.json", tmp_path / "t", tmp_path / "r.md"
    drafts.mkdir()
    gold.write_text(json.dumps({"documents": {"a_1": _rule().model_dump()}}))
    (drafts / "a_1.json").write_text(_rule().model_dump_json())
    main(["--gold", str(gold), "--drafts", str(drafts), "--out", str(out)])
    assert "| a_1 |" in out.read_text(encoding="utf-8")
    (drafts / "b_2.json").write_text(_rule().model_dump_json())
    with pytest.raises(ValueError, match="belge kümeleri farklı"):
        main(["--gold", str(gold), "--drafts", str(drafts), "--out", str(out)])


def _it(partner, action="WARN"):
    return {"partner": partner, "action": action, "source": "s"}


def test_field_accuracy_multiset_duplicate_in_gold_only_counts_once_matched():
    gold = _rule(hypersensitivity=["a", "a"])
    r = field_accuracy({"d": _rule(hypersensitivity=["a"])}, {"d": gold})
    assert _tally(r, "d", Group.HYPERSENSITIVITY) == (1, 2)


def test_field_accuracy_normal_max_mismatch_counts_one_of_two():
    r = field_accuracy(
        {"d": _rule(normal_max_mg_per_day=100)}, {"d": _rule(normal_max_mg_per_day=200)}
    )
    assert _tally(r, "d", Group.RENAL) == (1, 2)


def test_field_accuracy_measure_value_vs_null_is_mismatch():
    r = field_accuracy({"d": _rule()}, {"d": _rule(measure="GFR")})
    assert _tally(r, "d", Group.RENAL) == (1, 2)


def test_field_accuracy_band_action_difference_is_mismatch():
    r = field_accuracy(
        {"d": _rule(measure="GFR", bands=[_band(None, 30, "WARN")])},
        {"d": _rule(measure="GFR", bands=[_band(None, 30, "CONTRAINDICATED")])},
    )
    assert _tally(r, "d", Group.RENAL) == (2, 4)


def test_field_accuracy_band_max_mg_difference_is_mismatch():
    r = field_accuracy(
        {"d": _rule(measure="GFR", bands=[_band(30, 60, "DOSE_LIMIT", 500)])},
        {"d": _rule(measure="GFR", bands=[_band(30, 60, "DOSE_LIMIT", 1000)])},
    )
    assert _tally(r, "d", Group.RENAL) == (2, 4)


def test_field_accuracy_lab_measure_difference_is_mismatch():
    def lab(m):
        return {"lower": 3, "upper": None, "action": "WARN", "measure": m}

    r = field_accuracy({"d": _rule(lab=[lab("ALT")])}, {"d": _rule(lab=[lab("AST")])})
    assert _tally(r, "d", Group.LAB) == (0, 2)


def test_field_accuracy_json_int_and_float_numbers_are_equal():
    a = KubRule.model_validate_json(json.dumps({**EMPTY, "normal_max_mg_per_day": 5}))
    b = KubRule.model_validate_json(json.dumps({**EMPTY, "normal_max_mg_per_day": 5.0}))
    assert _tally(field_accuracy({"d": a}, {"d": b}), "d", Group.RENAL) == (2, 2)


def test_field_accuracy_interaction_partner_is_exact_not_normalized():
    r = field_accuracy(
        {"d": _rule(interactions=[_it("Varfarin")])},
        {"d": _rule(interactions=[_it("varfarin")])},
    )
    assert _tally(r, "d", Group.INTERACTION) == (0, 2)


def test_render_markdown_zero_denominator_group_is_tanimsiz():
    md = render_markdown(field_accuracy({"d": _rule()}, {"d": _rule()}), 0.85)
    assert "| lab | 0 | 0 | tanımsız |  |" in md
