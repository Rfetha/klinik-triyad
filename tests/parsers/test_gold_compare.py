import pytest

from rxlab.contracts.kub import KubRule
from rxlab.parsers.gold_compare import compare, main, render_markdown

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


def _band(lo, hi, action, mx=None):
    return {"lower": lo, "upper": hi, "action": action, "max_mg_per_day": mx}


def _gold(**over) -> KubRule:
    return KubRule.model_validate({**EMPTY, **over})


GOLD_FULL = _gold(
    measure="GFR",
    normal_max_mg_per_day=3000,
    bands=[
        _band(None, 30, "CONTRAINDICATED"),
        _band(30, 45, "DOSE_LIMIT", 1000),
        _band(45, 60, "DOSE_LIMIT", 2000),
    ],
)
P18_FULL = {
    "tur": "i-E",
    "kontr": 30,
    "azalt": 60,
    "azalt_maks": [2000, 1000],
    "normal": 3000.0,
    "birim": "GFR",
}


def _outcomes(rows):
    return {r.field: r.outcome for r in rows}


def test_compare_identical_values_all_equal():
    rows = compare({"d": GOLD_FULL}, {"d": P18_FULL}, ["d"])
    assert {r.outcome for r in rows if r.field != "tur"} == {"eşit"}


def test_compare_int_vs_float_is_equal():
    rows = compare({"d": GOLD_FULL}, {"d": P18_FULL}, ["d"])
    assert _outcomes(rows)["normal"] == "eşit"


def test_compare_different_value_is_different():
    rows = compare({"d": GOLD_FULL}, {"d": {**P18_FULL, "kontr": 15}}, ["d"])
    assert _outcomes(rows)["kontr"] == "farklı"


def test_compare_both_missing_is_both_empty():
    rows = compare(
        {"d": _gold()},
        {
            "d": {
                **P18_FULL,
                "kontr": None,
                "azalt": None,
                "azalt_maks": [],
                "normal": None,
                "birim": None,
            }
        },
        ["d"],
    )
    assert {r.outcome for r in rows if r.field != "tur"} == {"ikisi de boş"}


def test_compare_one_side_missing_is_different():
    rows = compare({"d": _gold()}, {"d": P18_FULL}, ["d"])
    assert _outcomes(rows)["kontr"] == "farklı"


def test_compare_unmappable_type_is_not_comparable():
    rows = compare({"d": GOLD_FULL}, {"d": {**P18_FULL, "kontr": "30 mL/dk"}}, ["d"])
    assert _outcomes(rows)["kontr"] == "karşılaştırılamaz"


def test_compare_tur_is_context_only():
    rows = compare({"d": GOLD_FULL}, {"d": P18_FULL}, ["d"])
    tur = next(r for r in rows if r.field == "tur")
    assert tur.p18 == "i-E" and tur.outcome == "bağlam"


def test_render_markdown_has_banner_row_and_counts():
    md = render_markdown(compare({"d": GOLD_FULL}, {"d": P18_FULL}, ["d"]))
    assert "bu tablo doğruluk değil, uyum bilgisidir" in md
    assert "| d |" in md
    assert "kontr: eşit 1, farklı 0, yön farkı 0" in md


def test_main_real_files_writes_25_rows(tmp_path):
    out = tmp_path / "c.md"
    main([f"--out={out}"])
    text = out.read_text(encoding="utf-8")
    assert (
        sum(
            1
            for ln in text.splitlines()
            if ln.startswith("| ") and "_" in ln.split("|")[1]
        )
        == 25
    )


def test_compare_upward_contraindication_is_not_comparable_with_note():
    g = _gold(measure="SCr", bands=[_band(4, None, "CONTRAINDICATED")])
    rows = compare({"d": g}, {"d": {**P18_FULL, "kontr": None}}, ["d"])
    kontr = next(r for r in rows if r.field == "kontr")
    assert kontr.outcome == "karşılaştırılamaz" and "yukarı yönlü" in kontr.note
    assert "yukarı yönlü" in render_markdown(rows)


def test_compare_two_open_lower_contraindications_raises():
    g = _gold(
        measure="GFR",
        bands=[_band(None, 30, "CONTRAINDICATED"), _band(None, 20, "CONTRAINDICATED")],
    )
    with pytest.raises(ValueError):
        compare({"d": g}, {"d": P18_FULL}, ["d"])


def test_compare_warn_band_feeds_azalt_when_no_dose_limit():
    g = _gold(measure="GFR", bands=[_band(30, 50, "WARN"), _band(50, 80, "NO_ISSUE")])
    rows = compare({"d": g}, {"d": {**P18_FULL, "azalt": 50}}, ["d"])
    assert _outcomes(rows)["azalt"] == "eşit"


def test_compare_dose_limit_beats_warn_for_azalt():
    g = _gold(
        measure="GFR",
        bands=[_band(30, 90, "WARN"), _band(30, 60, "DOSE_LIMIT", 1000)],
    )
    rows = compare({"d": g}, {"d": {**P18_FULL, "azalt": 60}}, ["d"])
    assert _outcomes(rows)["azalt"] == "eşit"


def test_compare_gold_exactly_one_above_is_direction_difference():
    rows = compare(
        {"d": GOLD_FULL}, {"d": {**P18_FULL, "kontr": 29, "azalt": 59}}, ["d"]
    )
    assert _outcomes(rows)["kontr"] == "yön farkı"
    assert _outcomes(rows)["azalt"] == "yön farkı"
    assert "yön farkı 1" in render_markdown(rows)


def test_compare_gold_two_above_is_plain_difference():
    rows = compare({"d": GOLD_FULL}, {"d": {**P18_FULL, "kontr": 28}}, ["d"])
    assert _outcomes(rows)["kontr"] == "farklı"


def test_compare_missing_p18_id_raises_clear_error():
    with pytest.raises(KeyError, match="d: P18 okumasında yok"):
        compare({"d": GOLD_FULL}, {}, ["d"])
