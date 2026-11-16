import io
import json
import zipfile
from datetime import date

import pytest

from rxlab.parsers.parse_sut import ROOT, SUT_ZIP, ek4a_rows, read_ek4a

_NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
real_data = pytest.mark.skipif(
    not SUT_ZIP.exists(), reason="sources/sut git dışı (sources/README.md)"
)


def _xlsx(rows: list[dict[str, str]]) -> bytes:
    texts: list[str] = []
    xml_rows = []
    for no, row in enumerate(rows, 1):
        cells = []
        for column, value in row.items():
            texts.append(value)
            cells.append(f'<c r="{column}{no}" t="s"><v>{len(texts) - 1}</v></c>')
        xml_rows.append(f'<row r="{no}">{"".join(cells)}</row>')
    page = f"<worksheet {_NS}><sheetData>{''.join(xml_rows)}</sheetData></worksheet>"
    ss = "".join(f"<si><t>{m}</t></si>" for m in texts)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("xl/sharedStrings.xml", f"<sst {_NS}>{ss}</sst>")
        z.writestr("xl/worksheets/sheet1.xml", page)
    return buffer.getvalue()


def test_ek4a_rows_takes_only_barcoded_rows_gives_raw_count():
    xlsx = _xlsx(
        [
            {"A": "BEDELİ ÖDENECEK İLAÇLAR LİSTESİ (EK-4/A)"},
            {"A": "Kamu No", "B": "Güncel Barkod", "C": "İlaç Adı"},
            {
                "A": "A1",
                "B": "8699543030029",
                "C": "BETANORM MR 30 MG\n60 TB",
                "D": "111 222",
                "G": "39584",
            },
            {"C": "ZZZ MAJISTRAL ILAC"},
            {"A": "RG-02/10/2026- 33388/ 6 md. Yürürlük:"},
        ]
    )
    rows, raw = ek4a_rows(xlsx)
    assert raw == 5
    (s,) = rows
    assert (s.public_no, s.barcode, s.name, s.strength_mg) == (
        "A1",
        8699543030029,
        "BETANORM MR 30 MG 60 TB",
        30.0,
    )
    assert (s.old_barcodes, s.entry_date, s.activation_date) == (
        [111, 222],
        "39584",
        None,
    )


@real_data
def test_read_ek4a_real_numbers_and_ilaclardb_match_same_as_pilot():
    t = read_ek4a(SUT_ZIP, date(2026, 10, 2))
    assert len(t.rows) == 8183
    assert len({s.barcode for s in t.rows}) == 8183
    identity = json.loads(
        (ROOT / "rules" / "archive" / "drug_ilaclardb_raw.json").read_text(
            encoding="utf-8"
        )
    )
    recorded = {u["barcode"] for u in identity["products"]}
    assert sum(s.barcode in recorded for s in t.rows) == 6515


@real_data
def test_read_ek4a_rule_same_as_ek4a_json():
    t = read_ek4a(SUT_ZIP, date(2026, 10, 2))
    record = json.loads((ROOT / "rules" / "ek4a.json").read_text(encoding="utf-8"))
    assert t.model_dump(mode="json") == record
