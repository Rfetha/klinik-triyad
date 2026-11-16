import json
import zipfile
from collections import Counter
from datetime import date
from xml.etree import ElementTree

import pytest

from rxlab.contracts.ek4e import Ek4eManual, Ek4eManualRule
from rxlab.parsers.parse_sut import (
    ROOT,
    SUT_ZIP,
    _zip_member,
    ek4e_rows,
    read_ek4e,
)

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
real_data = pytest.mark.skipif(
    not SUT_ZIP.exists(), reason="sources/sut git dışı (sources/README.md)"
)
MANUAL_EMPTY = Ek4eManual(structured_on=None, rules={})


def _run_scenario(text, struck=False):
    rpr = "<w:rPr><w:strike/></w:rPr>" if struck else ""
    return f"<w:r>{rpr}<w:t>{text}</w:t></w:r>"


def _cell(*runs):
    return f"<w:tc><w:p>{''.join(runs)}</w:p></w:tc>"


def _body(*body_items):
    return ElementTree.fromstring(f"<w:body {_W}>{''.join(body_items)}</w:body>")


def _table(*rows):
    return "<w:tbl>" + "".join(f"<w:tr>{''.join(s)}</w:tr>" for s in rows) + "</w:tbl>"


def _flat(no, drug, rule):
    return [
        _cell(_run_scenario(no)),
        _cell(_run_scenario(drug)),
        _cell(_run_scenario(rule)),
    ]


def test_ek4e_rows_code_row_splits_codes_and_parenthesized_condition():
    body = _body(
        _table(
            ["<w:tc><w:p><w:r><w:t>1-BETALAKTAM</w:t></w:r></w:p></w:tc>"],
            ["<w:tc><w:p><w:r><w:t>A) Penisilinler</w:t></w:r></w:p></w:tc>"],
            _flat("7", "Mezlosilin", "UH-P, A 72"),
            _flat("4", "Ertapenem", "EHU (1x1 dozda)"),
        )
    )
    a, b = ek4e_rows(body, MANUAL_EMPTY)
    assert (a.section, a.no, a.drug) == (
        "1-BETALAKTAM / A) Penisilinler",
        "7",
        "Mezlosilin",
    )
    assert (a.codes, a.extra_condition, a.free_text) == (["UH-P", "A-72"], None, False)
    assert (b.codes, b.extra_condition) == (["EHU"], "1x1 dozda")


def test_ek4e_rows_struck_through_row_becomes_invalid():
    body = _body(
        _table(
            [
                _cell(_run_scenario("6", True)),
                _cell(_run_scenario("Kolistin", True)),
                _cell(_run_scenario("KY", True)),
            ],
            _flat("6", "Kolistin", "EHU"),
        )
    )
    old, new = ek4e_rows(body, MANUAL_EMPTY)
    assert (old.valid, old.codes, old.raw_rule) == (False, [], "KY")
    assert (new.valid, new.codes) == (True, ["EHU"])


def test_ek4e_rows_partially_struck_cell_drops_struck_text_and_change_note():
    rule = _cell(
        _run_scenario("UH-P, ", True),
        _run_scenario("(Mülga: RG-25/08/2022-31934/59-a md. Yürürlük:03/09/2022) A 72"),
    )
    body = _body(
        _table([_cell(_run_scenario("8")), _cell(_run_scenario("Seftriakson")), rule])
    )
    (row,) = ek4e_rows(body, MANUAL_EMPTY)
    assert (row.rule, row.codes, row.valid) == ("A 72", ["A-72"], True)
    assert "Mülga" in row.raw_rule


def test_ek4e_rows_free_text_without_manual_record_raises_error():
    body = _body(_table(_flat("1", "X", "Madde 4.2.23 esaslarına göre")))
    with pytest.raises(ValueError, match="satır 0"):
        ek4e_rows(body, MANUAL_EMPTY)


def test_ek4e_rows_free_text_takes_manual_fields_and_approval_date():
    body = _body(_table(_flat("1", "X", "Göz hastalıkları uzman hekimi reçete eder.")))
    manual = Ek4eManual(
        structured_on=date(2026, 11, 20),
        rules={
            0: Ek4eManualRule(
                drug="X",
                codes=[],
                specialties=["göz hastalıkları"],
                report_required=None,
                extra_condition=None,
                defer=False,
            )
        },
    )
    (row,) = ek4e_rows(body, manual)
    assert (row.free_text, row.specialties, row.structured_on) == (
        True,
        ["göz hastalıkları"],
        date(2026, 11, 20),
    )


def test_zip_member_sha256_mismatch_raises_error(tmp_path):
    path = tmp_path / "s.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("a.txt", "x")
    with pytest.raises(ValueError, match="sha256"):
        _zip_member(path, "a.txt", "0" * 64)


@real_data
def test_read_ek4e_real_numbers_explained_by_pilot():
    manual = Ek4eManual.model_validate_json(
        (ROOT / "rules" / "ek4e_manual.json").read_text(encoding="utf-8")
    )
    t = read_ek4e(SUT_ZIP, manual, date(2026, 9, 5))
    valid = [s for s in t.rows if s.valid]
    assert (len(t.rows), len(valid)) == (
        273,
        233,
    )  # pilot 274 = + 'A) Antistafilokokal' başlığı
    assert sum(s.free_text for s in valid) == 78
    raw = Counter(s.raw_rule for s in t.rows)
    assert (raw["KY"], raw["UH-P"], raw["EHU"], raw["UH-P, A 72"]) == (78, 36, 29, 15)
    assert (Counter(k for s in valid for k in s.codes)["KY"]) == 79
    assert set(t.code_definitions) == {"KY", "UH-P", "EHU", "A-72", "APAT", "K-AB"}


@real_data
def test_read_ek4e_rule_same_as_ek4e_json():
    manual = Ek4eManual.model_validate_json(
        (ROOT / "rules" / "ek4e_manual.json").read_text(encoding="utf-8")
    )
    t = read_ek4e(SUT_ZIP, manual, date(2026, 9, 5))
    record = json.loads((ROOT / "rules" / "ek4e.json").read_text(encoding="utf-8"))
    assert t.model_dump(mode="json") == record


def _manual_x(drug, order=0):
    return Ek4eManual(
        structured_on=None,
        rules={
            order: Ek4eManualRule(
                drug=drug,
                codes=[],
                specialties=[],
                report_required=None,
                extra_condition=None,
                defer=True,
            )
        },
    )


def test_ek4e_rows_manual_record_written_for_other_drug_raises_error():
    body = _body(_table(_flat("1", "X", "Madde 4.2.23 esaslarına göre")))
    with pytest.raises(ValueError, match="satır 0.*'Y'"):
        ek4e_rows(body, _manual_x("Y"))


def test_ek4e_rows_manual_record_without_free_text_row_raises_error():
    body = _body(_table(_flat("1", "X", "KY")))
    with pytest.raises(ValueError, match=r"yetim|olmayan elle kayıtlar: \[0\]"):
        ek4e_rows(body, _manual_x("X"))
