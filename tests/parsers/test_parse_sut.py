import zipfile
from datetime import date

import pytest

from rxlab.parsers.parse_sut import EK4D_DOCX, icd_normallestir, oku

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
gercek_veri = pytest.mark.skipif(
    not EK4D_DOCX.exists(),
    reason="sources/sut git dışı; scripts/ek4d_docx.sh ile üretilir",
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


def test_oku_k66_8_2_yapraklari_8_1_kan_hastaliklari_icd_birlesimini_alir(tmp_path):
    # K66: 8.2 "yalnızca bu hastalıkların tedavisine yönelik" = 8.1'de sayılan hastalıklar
    t = _oku(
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


def test_oku_k67_8_2_birlesimi_8_1_numarasiz_alt_basliklarin_icdsini_de_alir(tmp_path):
    # Ö3: "Nötropeniler (D70)" gibi numarasız 8.1 başlıkları düğüm olmaz ama 8.1 hastalığıdır
    t = _oku(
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


@pytest.mark.parametrize(
    ("ham", "beklenen"),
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
def test_icd_normallestir_mekanik_duzeltir_kod_degilse_none(ham, beklenen):
    assert icd_normallestir(ham) == beklenen


def test_oku_degisiklik_notu_adi_bosaltmaz(tmp_path):
    t = _oku(
        tmp_path,
        [
            "4.8.3. (Değişik: RG-28/04/2021-31468/26-b md. Yürürlük:06/05/2021) Reçineler",
            "1- Bu liste",
        ],
    )
    assert t.dugumler[0].ad == "Reçineler"


def test_oku_kod_olmayan_parantez_icd_hamda_kalir(tmp_path):
    t = _oku(tmp_path, ["1. X (G30 ve alt kodlarında)", "1- Bu liste"])
    assert (t.dugumler[0].icd, t.dugumler[0].icd_ham) == ([], ["G30 ve alt kodlarında"])


@gercek_veri
def test_oku_gercek_ek4d_ad_bos_degil_icd_kodlari_gecerli():
    t = oku(EK4D_DOCX, date(2026, 9, 5))
    assert all(d.ad for d in t.dugumler)
    assert sum(len(d.icd_ham) for d in t.dugumler) == 8
    assert [s.icd_ham for s in t.satirlar if s.icd is None] == [
        ["D13.5.1"],
        ["G12.1.2"],
        ["G12.1.3"],
        ["G12.1.4"],
        ["G12.1.5"],
    ]
