import zipfile
from datetime import date

import pytest

from rxlab.parse.parse_sut import EK4D_DOCX, oku

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
gercek_veri = pytest.mark.skipif(
    not EK4D_DOCX.exists(),
    reason="kaynak/sut git dışı; betikler/ek4d_docx.sh ile üretilir",
)


def _docx(tmp_path, paragraflar, tablo_satirlari=()):
    p = "".join(f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>" for t in paragraflar)
    tr = "".join(
        "<w:tr>"
        + "".join(f"<w:tc><w:p><w:r><w:t>{h}</w:t></w:r></w:p></w:tc>" for h in satir)
        + "</w:tr>"
        for satir in tablo_satirlari
    )
    govde = f"<w:body><w:tbl>{tr}</w:tbl>{p}</w:body>"
    yol = tmp_path / "e.docx"
    with zipfile.ZipFile(yol, "w") as z:
        z.writestr("word/document.xml", f"<w:document {_W}>{govde}</w:document>")
    return yol


def _oku(tmp_path, paragraflar, satirlar=()):
    return oku(_docx(tmp_path, paragraflar, satirlar), date(2026, 9, 5))


def test_oku_numaradan_sonra_bosluk_olmayan_satir_dugum_olur(tmp_path):
    t = _oku(
        tmp_path, ["1.2.3.Levofloksasin", "4.7.10Benzatin penisilin", "1- Bu liste"]
    )
    assert [(d.no, d.ad) for d in t.dugumler] == [
        ("1.2.3", "Levofloksasin"),
        ("4.7.10", "Benzatin penisilin"),
    ]


def test_oku_rakamla_baslayan_ad_numaraya_karismaz(tmp_path):
    t = _oku(tmp_path, ["9.2.1. 6-Merkaptopürin", "1- Bu liste"])
    assert (t.dugumler[0].no, t.dugumler[0].ad) == ("9.2.1", "6-Merkaptopürin")


def test_oku_yildiz_icd_parantezindeki_yildizi_saymaz(tmp_path):
    t = _oku(
        tmp_path,
        ["1. Ustekinumab (M07.0*, M07.3*)", "2. Nintedanib *", "1- Bu liste"],
    )
    assert [d.yildiz for d in t.dugumler] == [False, True]


def test_oku_hastalik_ve_yaprak_ata_icd_sinden_gelir(tmp_path):
    t = _oku(tmp_path, ["1. Tüberküloz (A15-A19)", "1.1. Morfozinamid", "1- Bu liste"])
    ata, yaprak = t.dugumler
    assert (ata.yaprak, ata.hastalik, ata.icd) == (False, "1", ["A15-A19"])
    assert (yaprak.yaprak, yaprak.hastalik) == (True, "1")


def test_oku_icd_satiri_isaret_atar_bos_satiri_atlar(tmp_path):
    t = _oku(
        tmp_path,
        ["1- Bu liste"],
        [["A17.0†", "Tüberküloz menenjit (G01*)"], ["", ""], ["M34.0", "", "Skleroz"]],
    )
    assert [(s.icd, s.ad) for s in t.satirlar] == [
        ("A17.0", "Tüberküloz menenjit (G01*)"),
        ("M34.0", "Skleroz"),
    ]


@gercek_veri
def test_oku_gercek_ek4d_levofloksasin_ve_moksifloksasin_dugumleri_var():
    adlar = {d.ad for d in oku(EK4D_DOCX, date(2026, 9, 5)).dugumler}
    assert {"Levofloksasin", "Moksifloksasin"} <= adlar


@gercek_veri
def test_oku_gercek_ek4d_sayilar_degismez():
    t = oku(EK4D_DOCX, date(2026, 9, 5))
    yapraklar = [d for d in t.dugumler if d.yaprak]
    assert (len(t.satirlar), len(t.dugumler), len(yapraklar)) == (2535, 859, 708)
    assert sum(d.yildiz for d in yapraklar) == 234
