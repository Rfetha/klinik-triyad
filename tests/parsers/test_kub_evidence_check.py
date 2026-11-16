from rxlab.contracts.kub import KubRule
from rxlab.parsers import kub_evidence_check as c
from rxlab.parsers.kub_evidence_check import EvidenceErrorKind as K

TEXT = (
    "<<<SAYFA 1>>>\nBaşlık sayfası\n"
    "<<<SAYFA 2>>>\nGFR 30 mL/dk altında\nkontrendikedir. Gebelikte\nkullanılmamalıdır.\n"
)


def _rule(**over) -> KubRule:
    base = {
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
    return KubRule.model_validate(base | over)


def _band():
    return {"lower": None, "upper": 30, "action": "CONTRAINDICATED"}


def _src(quote, page=None):
    return {"section": "4.2", "page": page, "quote": quote}


def _kinds(rule):
    return [e.kind for e in c.check_evidence(rule, TEXT)]


def test_check_evidence_line_break_quote_passes():
    r = _rule(
        bands=[_band()],
        measure="GFR",
        field_sources={
            "measure": _src("GFR 30"),
            "bands[0]": _src("GFR 30 mL/dk altında kontrendikedir.", 2),
        },
    )
    assert c.check_evidence(r, TEXT) == []


def test_check_evidence_empty_rule_passes():
    assert _kinds(_rule()) == []


def test_check_evidence_missing_source_for_filled_field():
    assert _kinds(_rule(pregnancy="WARN")) == [K.MISSING_SOURCE]


def test_check_evidence_missing_source_per_list_item_and_exempt_fields():
    r = _rule(
        bands=[_band()],
        measure="GFR",
        hypersensitivity=["a"],
        field_sources={"measure": _src("GFR 30")},
    )
    errs = c.check_evidence(r, TEXT)
    assert {e.field for e in errs} == {"bands[0]", "hypersensitivity[0]"}


def test_check_evidence_unknown_field_and_out_of_range_index():
    r = _rule(
        bands=[_band()],
        measure="GFR",
        field_sources={
            "measure": _src("GFR 30"),
            "bands[0]": _src("GFR 30"),
            "bands[3]": _src("GFR 30"),
            "foo": _src("GFR 30"),
            "active_ingredient": _src("GFR 30"),
        },
    )
    errs = c.check_evidence(r, TEXT)
    assert [(e.kind, e.field) for e in errs] == [
        (K.UNKNOWN_FIELD, "bands[3]"),
        (K.UNKNOWN_FIELD, "foo"),
        (K.UNKNOWN_FIELD, "active_ingredient"),
    ]


def test_check_evidence_one_letter_difference_fails():
    r = _rule(
        pregnancy="WARN",
        field_sources={"pregnancy": _src("Gebelikte kullanilmamalıdır.")},
    )
    assert _kinds(r) == [K.QUOTE_NOT_FOUND]


def test_check_evidence_case_sensitive():
    r = _rule(pregnancy="WARN", field_sources={"pregnancy": _src("gebelikte")})
    assert _kinds(r) == [K.QUOTE_NOT_FOUND]


def test_check_evidence_wrong_page_fails_right_page_passes():
    quote = "Başlık sayfası"

    def r(p):
        return _rule(pregnancy="WARN", field_sources={"pregnancy": _src(quote, p)})

    assert _kinds(r(1)) == []
    assert _kinds(r(2)) == [K.QUOTE_WRONG_PAGE]


def test_check_evidence_cli_exit_codes(tmp_path, capsys):
    txt = tmp_path / "k.txt"
    txt.write_text(TEXT, encoding="utf-8")
    ok = tmp_path / "ok.json"
    ok.write_text(
        _rule(
            pregnancy="WARN", field_sources={"pregnancy": _src("Gebelikte")}
        ).model_dump_json()
    )
    bad = tmp_path / "bad.json"
    bad.write_text(_rule(pregnancy="WARN").model_dump_json())
    assert c.main([str(ok), str(txt)]) == 0
    assert c.main([str(bad), str(txt)]) == 1
    assert "pregnancy" in capsys.readouterr().out


def test_check_evidence_whitespace_only_quote_fails():
    from rxlab.contracts.kub import FieldSource

    blank = FieldSource.model_construct(section="4.2", page=None, quote=" \n\t")
    r = _rule(pregnancy="WARN")
    object.__setattr__(r, "field_sources", {"pregnancy": blank})
    assert _kinds(r) == [K.QUOTE_NOT_FOUND]


def test_check_evidence_empty_indication_list_needs_no_evidence():
    assert _kinds(_rule(indication=[])) == []
    assert _kinds(_rule(indication=["x"])) == [K.MISSING_SOURCE]


def test_check_evidence_quote_with_page_marker_fails():
    r = _rule(
        pregnancy="WARN",
        field_sources={"pregnancy": _src("Başlık sayfası <<<SAYFA 2>>> GFR 30")},
    )
    assert _kinds(r) == [K.QUOTE_NOT_FOUND]


def test_check_evidence_cli_bad_arguments_exit_2(capsys):
    assert c.main([]) == 2
    assert c.main(["yok.json", "yok.txt"]) == 2
    assert "Kullanım" in capsys.readouterr().err
