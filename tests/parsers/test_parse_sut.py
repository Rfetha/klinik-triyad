import zipfile
from datetime import date

import pytest

from rxlab.parsers.parse_sut import EK4D_DOCX, icd_normalize, read

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
real_data = pytest.mark.skipif(
    not EK4D_DOCX.exists(),
    reason="sources/sut git dışı; scripts/ek4d_docx.sh ile üretilir",
)


def _docx(tmp_path, paragraphs, table_rows=()):
    p = "".join(f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>" for t in paragraphs)
    tr = "".join(
        "<w:tr>"
        + "".join(f"<w:tc><w:p><w:r><w:t>{h}</w:t></w:r></w:p></w:tc>" for h in row)
        + "</w:tr>"
        for row in table_rows
    )
    body = f"<w:body><w:tbl>{tr}</w:tbl>{p}</w:body>"
    path = tmp_path / "e.docx"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {_W}>{body}</w:document>")
    return path


def _read(tmp_path, paragraphs, rows=()):
    return read(_docx(tmp_path, paragraphs, rows), date(2026, 9, 5))


def test_read_row_without_space_after_number_becomes_node(tmp_path):
    t = _read(
        tmp_path, ["1.2.3.Levofloksasin", "4.7.10Benzatin penisilin", "1- Bu liste"]
    )
    assert [(d.no, d.ad) for d in t.dugumler] == [
        ("1.2.3", "Levofloksasin"),
        ("4.7.10", "Benzatin penisilin"),
    ]


def test_read_name_starting_with_digit_not_confused_with_number(tmp_path):
    t = _read(tmp_path, ["9.2.1. 6-Merkaptopürin", "1- Bu liste"])
    assert (t.dugumler[0].no, t.dugumler[0].ad) == ("9.2.1", "6-Merkaptopürin")


def test_read_star_in_icd_parenthesis_not_counted(tmp_path):
    t = _read(
        tmp_path,
        ["1. Ustekinumab (M07.0*, M07.3*)", "2. Nintedanib *", "1- Bu liste"],
    )
    assert [d.yildiz for d in t.dugumler] == [False, True]


def test_read_disease_and_leaf_get_icd_from_ancestor(tmp_path):
    t = _read(tmp_path, ["1. Tüberküloz (A15-A19)", "1.1. Morfozinamid", "1- Bu liste"])
    ancestor, leaf = t.dugumler
    assert (ancestor.yaprak, ancestor.hastalik, ancestor.icd) == (
        False,
        "1",
        ["A15-A19"],
    )
    assert (leaf.yaprak, leaf.hastalik) == (True, "1")


def test_read_k66_8_2_leaves_take_8_1_blood_diseases_icd_union(tmp_path):
    # K66: 8.2 "yalnızca bu hastalıkların tedavisine yönelik" = 8.1'de sayılan hastalıklar
    t = _read(
        tmp_path,
        [
            "8. Kan hastalıkları",
            "8.1. Hastalıklar",
            "8.1.1. Aplastik anemi (D60-D61)",
            "8.1.2. Talasemiler (D56) (D61)",
            "8.2. Yalnızca bu hastalıkların tedavisine yönelik kullanılan ilaçlar",
            "8.2.1. Faktörler",
            "8.2.2. Şelatörler (D50)",
            "1- Bu liste",
        ],
    )
    d = {x.no: x for x in t.dugumler}
    assert d["8.2"].icd == ["D60-D61", "D56", "D61"]
    assert d["8.2.1"].hastalik == "8.2"
    assert (d["8.2.2"].hastalik, d["8.2.2"].icd) == (
        "8.2.2",
        ["D50"],
    )  # kendi ICD'si korunur
    assert d["8.1.1"].hastalik == "8.1.1"


def test_read_k67_8_2_union_also_takes_icd_of_8_1_unnumbered_subheadings(tmp_path):
    # Ö3: "Nötropeniler (D70)" gibi numarasız 8.1 başlıkları düğüm olmaz ama 8.1 hastalığıdır
    t = _read(
        tmp_path,
        [
            "8.1. Hastalıklar",
            "8.1.1. Aplastik anemi (D61)",
            "Nötropeniler (D70)",
            "8.1.14.1.1. Elapegademase",
            "(D80- D81)",
            "8.2. Yalnızca bu hastalıkların tedavisine yönelik kullanılan ilaçlar",
            "Başka bölüm (Z99)",
            "1- Bu liste",
        ],
    )
    d = {x.no: x for x in t.dugumler}
    assert d["8.2"].icd == ["D61", "D70", "D80-D81"]


def test_read_icd_row_drops_flag_skips_empty_row(tmp_path):
    t = _read(
        tmp_path,
        ["1- Bu liste"],
        [["A17.0†", "Tüberküloz menenjit (G01*)"], ["", ""], ["M34.0", "", "Skleroz"]],
    )
    assert [(s.icd, s.ad) for s in t.satirlar] == [
        ("A17.0", "Tüberküloz menenjit (G01*)"),
        ("M34.0", "Skleroz"),
    ]


@real_data
def test_read_real_ek4d_levofloxacin_and_moxifloxacin_nodes_present():
    names = {d.ad for d in read(EK4D_DOCX, date(2026, 9, 5)).dugumler}
    assert {"Levofloksasin", "Moksifloksasin"} <= names


@real_data
def test_read_real_ek4d_numbers_unchanged():
    t = read(EK4D_DOCX, date(2026, 9, 5))
    leaves = [d for d in t.dugumler if d.yaprak]
    assert (len(t.satirlar), len(t.dugumler), len(leaves)) == (2535, 859, 708)
    assert sum(d.yildiz for d in leaves) == 234


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("C00- C97", "C00-C97"),
        ("I65 - I70", "I65-I70"),
        ("E22. 0", "E22.0"),
        ("G 12.0", "G12.0"),
        ("I72 ", "I72"),
        ("N01- N08*", "N01-N08"),
        ("M07.0*", "M07.0"),
        ("A17.0†", "A17.0"),
        ("A31 (Ek: RG-23/05/2026-33262/10-a md. Yürürlük: 04/06/2026 )", "A31"),
        ("D13.5.1", None),
        ("G30 ve alt kodlarında endikasyon uyumu aranacaktır.", None),
    ],
)
def test_icd_normalize_fixes_mechanically_none_if_not_code(raw, expected):
    assert icd_normalize(raw) == expected


def test_read_change_note_does_not_empty_name(tmp_path):
    t = _read(
        tmp_path,
        [
            "4.8.3. (Değişik: RG-28/04/2021-31468/26-b md. Yürürlük:06/05/2021) Reçineler",
            "1- Bu liste",
        ],
    )
    assert t.dugumler[0].ad == "Reçineler"


def test_read_non_code_parenthesis_stays_in_icd_raw(tmp_path):
    t = _read(tmp_path, ["1. X (G30 ve alt kodlarında)", "1- Bu liste"])
    assert (t.dugumler[0].icd, t.dugumler[0].icd_ham) == ([], ["G30 ve alt kodlarında"])


@real_data
def test_read_real_ek4d_name_not_empty_icd_codes_valid():
    t = read(EK4D_DOCX, date(2026, 9, 5))
    assert all(d.ad for d in t.dugumler)
    assert sum(len(d.icd_ham) for d in t.dugumler) == 8
    assert [s.icd_ham for s in t.satirlar if s.icd is None] == [
        ["D13.5.1"],
        ["G12.1.2"],
        ["G12.1.3"],
        ["G12.1.4"],
        ["G12.1.5"],
    ]
