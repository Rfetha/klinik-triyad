import json
from pathlib import Path

import pymupdf
import pytest

from rxlab.parsers.kub_text import (
    ActiveIngredientNotFound,
    ActiveIngredientOutOfEvidence,
    extract_text_dir,
    is_suspicious,
    kub_active_ingredients,
)

PAGE_TEXT = "1. BESERI TIBBI URUNUN ADI ORNEK 500 mg tablet " * 5


def _text_pdf(path, page_count=2):
    doc = pymupdf.open()
    for i in range(page_count):
        doc.new_page().insert_text((72, 72), f"{PAGE_TEXT[:60]} s{i}")
    doc.save(path)


def _scanned_pdf(path):
    # Metin katmansız sayfa: yalnız çizim (tarama benzeri)
    doc = pymupdf.open()
    doc.new_page().draw_rect(pymupdf.Rect(50, 50, 300, 300), fill=(0.5, 0.5, 0.5))
    doc.save(path)


def test_extract_text_dir_classifies_and_writes_txt(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _text_pdf(pdf / "a.pdf")
    _scanned_pdf(pdf / "b.pdf")
    (pdf / "c.pdf").write_bytes(b"")  # boş dosya
    (pdf / "d.pdf").write_bytes(b"%PDF-1.4 bozuk bayt dizisi")  # ayrıştırılamaz

    summary = extract_text_dir(pdf, txt)

    assert summary["total"] == 4
    assert summary["with_text"] == ["a.pdf"]
    assert summary["scanned"] == ["b.pdf"]
    assert sorted(h["file"] for h in summary["broken"]) == ["c.pdf", "d.pdf"]
    assert json.loads((txt / "_summary.json").read_text(encoding="utf-8")) == summary
    text = (txt / "a.txt").read_text(encoding="utf-8")
    assert "<<<SAYFA 1>>>" in text and "<<<SAYFA 2>>>" in text and "BESERI" in text
    assert not (txt / "b.txt").exists() and not (txt / "c.txt").exists()


def test_extract_text_dir_truncated_pdf_counted_as_error(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _text_pdf(pdf / "tam.pdf", page_count=3)
    data = (pdf / "tam.pdf").read_bytes()
    (pdf / "kesik.pdf").write_bytes(data[: len(data) // 2])

    summary = extract_text_dir(pdf, txt)

    assert "tam.pdf" in summary["with_text"]
    assert [h["file"] for h in summary["broken"]] == ["kesik.pdf"]


def _names(result):
    """Kanıt dışı belgede de adlar bilgi olarak döner; ad testleri ikisini aynı okur."""
    return result.names if isinstance(result, ActiveIngredientOutOfEvidence) else result


# Fikstürler: gerçek KÜB metinlerinden Bölüm 2 parçaları (tests/fixtures/kub/active_ingredient/); beklenenler metinden okundu.
FIXTURE = Path(__file__).parent.parent / "fixtures" / "kub" / "active_ingredient"


@pytest.mark.parametrize(
    ("file", "expected"),
    [
        (
            "metilfenidat",
            ["metilfenidat"],
        ),  # tuz: hidroklorür; "metilfenidata eşdeğer" parantezde
        ("bupropiyon", ["bupropiyon"]),  # "Ad: miktar" biçimi
        (
            "gestoden",
            ["gestoden", "etinilestradiol"],
        ),  # cümle içinde miktar-önce kombinasyon
        (
            "metenamin",
            ["metenamin", "metenamin anhidrometilensitrat"],
        ),  # ad satırı, miktar ayrı satır
        (
            "amoklavin",
            ["amoksisilin", "klavulanik asit"],
        ),  # trihidrat, potasyum ayrılır; "Potasyum klavulanat" kanonik "klavulanik asit" olur
        (
            "vitamin_b",
            ["tiamin", "piridoksin", "siyanokobalamin", "tioktik asit"],
        ),  # Vitamin B1 (Tiamin HCl)
        (
            "imipenem",
            ["imipenem", "silastatin"],
        ),  # "500 mg imipeneme eşdeğer 542,5 mg imipenem monohidrat"
        (
            "alogliptin",
            ["alogliptin"],
        ),  # "12.5 mg alogliptine eşdeğer alogliptin benzoat"
        ("klindamisin", ["klindamisin"]),  # "Etken madde", "eş değer", fosfat
        ("sefaleksin", ["sefaleksin"]),  # "Etken Madde Adı | Miktarı | Excess" tablosu
        (
            "levosetirizin",
            ["levosetirizin", "montelukast"],
        ),  # etiket "Her bir ...; Etkin madde:"
        ("lauromakrogol", ["lauromakrogol 400"]),  # parantezli eş ad ve noktalı dolgu
        (
            "normotri",
            ["amlodipin", "indapamid", "perindopril"],
        ),  # "karşılık gelen" parantezi
        (
            "daratumumab",
            ["daratumumab"],
        ),  # "Etkin madde" etiketi yok, "100 mg daratumumab içerir"
        # Cümle sızması (Tur 2): ad sınırı ilk cümlede biter, iskelet sözcükleri ad olmaz
        (
            "setroreliks",
            ["setroreliks"],
        ),  # 2. cümle "mL başına ... etkin madde elde edilir"
        ("bicisate", ["bicisate"]),  # Flakon B tampon tuzları etkin madde değil
        (
            "efmoroktokog",
            ["efmoroktokog alfa"],
        ),  # "Rekonstitüye edildikten sonra ... mL'si"
        ("hidroksizin", ["hidroksizin"]),  # "Şurubun her bir mL'sinde:"
        (
            "busulfan",
            ["busulfan"],
        ),  # "Seyreltme sonrasında: 1 ml çözelti 0,5 mg busulfan"
        ("terbutalin", ["terbütalin", "guaifenesin"]),  # "Her 5 ml şurup"
        ("povidon", ["povidon iyot"]),  # "Her mL'de Povidon iyot: 100 mg"
        ("siponimod", ["siponimod"]),  # "Siponimod fumarik asit": fumarik asit koformer
        ("gadopentetik", ["gadopentetik asit"]),  # "gadopentetik asit dimeglumin tuzu"
        (
            "sitagliptin_metformin",
            ["sitagliptin", "metformin"],
        ),  # ")." cümle sonu sayılmaz (fiil yok)
        (
            "estradiol_valerat_siproteron",
            ["estradiol", "siproteron"],
        ),  # iki "içerir" cümlesi (beyaz/pembe tablet) ikisi de okunur
        ("iopamidol", ["iopamidol"]),  # "... iopamidol bulunmaktadır." fiil ad değil
        ("migalastat", ["migalastat"]),  # "... migalastat hidroklorür bulunmaktadır."
        (
            "vitamin_d3_yun",
            ["vitamin d3"],
        ),  # "Vitamin D3 (koyun yününden elde edilir)": parantez kaynak, eş ad değil
        ("estradiol_drospirenon", ["estradiol", "drospirenon"]),  # "…" dolgu karakteri
        (
            "potasyum_sitrat",
            ["potasyum sitrat monohidrat", "potasyum hidrojen karbonat", "sitrik asit"],
        ),  # 2. paragraf "... şeklinde, ... en az 13,3 mmol sitrat iyonları"
    ],
)
def test_kub_active_ingredients_real_part_gives_expected_names(file, expected):
    text = (FIXTURE / f"{file}.txt").read_text(encoding="utf-8")
    assert _names(kub_active_ingredients(text)) == expected


def test_kub_active_ingredients_section_2_missing_returns_not_found():
    result = kub_active_ingredients("KULLANMA TALİMATI\nBu ilacı kullanmadan önce...")
    assert isinstance(result, ActiveIngredientNotFound)
    assert "Bölüm 2" in result.reason


def _section_2(active_ingredient_row):
    return (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\n"
        f"{active_ingredient_row}\nYardımcı maddeler:\nLaktoz 5 mg\n3. FARMASÖTİK FORM\n"
    )


@pytest.mark.parametrize(
    ("row", "expected"),
    [
        ("Indometazin 25 mg", ["indometazin"]),  # ASCII I -> i (ı değil)
        ("İbuprofen 400 mg", ["ibuprofen"]),
        ("INDOMETAZIN 25 mg", ["indometazin"]),
        (
            "Demir III hidroksit polimaltoz kompleksi 100 mg",
            ["demir iii hidroksit polimaltoz kompleksi"],
        ),
        (
            "Kuzukulağı toprak üstü kısımları 10 mg",
            ["kuzukulağı toprak üstü kısımları"],
        ),  # kaynakta ı varsa korunur
    ],
)
def test_kub_active_ingredients_capital_i_lowercases_to_dotless_i(row, expected):
    assert kub_active_ingredients(_section_2(row)) == expected


@pytest.mark.parametrize(
    ("row", "expected"),
    [
        ("Potasyum klavulanat 51,1 mg", ["klavulanik asit"]),
        (
            "Klavulanik asit 125 mg",
            ["klavulanik asit"],
        ),  # ilaclardb: "Klavulanik Asit" (WHO INN: clavulanic acid)
        ("Perindopril tert-bütilamin tuzu 5 mg", ["perindopril"]),
        ("Ibandronik asit monosodyum tuzu monohidrat 150 mg", ["ibandronik asit"]),
        ("Sitrik asit 2 g", ["sitrik asit"]),  # asit tek başına etkin maddeyse korunur
    ],
)
def test_kub_active_ingredients_salt_and_equivalent_reduce_to_single_canonical_name(
    row, expected
):
    assert kub_active_ingredients(_section_2(row)) == expected


def _fixture(name):
    return (FIXTURE / f"{name}.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("file", "reason_part"),
    [
        ("hepatit_b_asisi", "aşı"),  # "bu aşı üretim prosesinde"
        ("faktor_viii", "plazma"),  # "insan plazma kaynaklı"
        ("bitkisel_karisim", "bitkisel"),  # "kuru ekstre", "Ekstraksiyon çözücüsü"
        ("amino_asit", "parenteral beslenme"),  # "Parenteral beslenmede ... asetat"
        ("daratumumab", "biyolojik"),  # "rekombinant DNA teknolojisi", "monoklonal"
        ("efmoroktokog", "biyolojik"),
    ],
)
def test_kub_active_ingredients_clearly_flagged_document_returns_out_of_evidence(
    file, reason_part
):
    result = kub_active_ingredients(_fixture(file))
    assert isinstance(result, ActiveIngredientOutOfEvidence)
    assert reason_part in result.reason
    assert result.names  # adlar bilgi olarak durur, kanıt sayılmaz


@pytest.mark.parametrize(
    ("atc", "reason_part"),
    [
        ("J07BC01", "aşı"),  # WHO ATC J07 Vaccines
        ("J06BB04", "immünoglobulin"),  # J06 Immune sera and immunoglobulins
        ("B05BA01", "parenteral beslenme"),  # B05BA Solutions for parenteral nutrition
        ("B02BD02", "pıhtılaşma faktörü"),  # B02BD Blood coagulation factors
        ("V09IX04", "radyofarmasötik"),  # V09 Diagnostic radiopharmaceuticals
    ],
)
def test_kub_active_ingredients_flags_if_atc_in_out_of_evidence_group(atc, reason_part):
    text = _section_2("Ornek madde 5 mg") + f"5.1 Farmakodinamik\nATC kodu: {atc}\n"
    result = kub_active_ingredients(text)
    assert isinstance(result, ActiveIngredientOutOfEvidence)
    assert reason_part in result.reason


def test_kub_active_ingredients_atc_code_read_even_with_capital_k():
    text = _section_2("Insan koagulasyon faktor 500 IU") + "ATC Kodu: B02BD06\n"
    assert isinstance(kub_active_ingredients(text), ActiveIngredientOutOfEvidence)


def test_kub_active_ingredients_small_molecule_atc_not_out_of_evidence():
    text = _section_2("Glimepirid 2 mg") + "ATC kodu: A10BB12\n"
    assert kub_active_ingredients(text) == ["glimepirid"]


def test_is_suspicious_five_word_or_slash_and_digit_name_counts_suspicious():
    assert is_suspicious(["a b c d e"])  # 5 kelime
    assert is_suspicious(["a/victoria/4897/2022 benzeri"])  # "/" ve rakam
    assert not is_suspicious(
        ["a b c d", "amlodipin", "meq/l"]
    )  # 4 kelime sınırda; "/" tek başına değil
    assert not is_suspicious([])


def test_extract_text_dir_rerun_old_txt_does_not_conflict_with_summary(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _text_pdf(pdf / "a.pdf")
    _text_pdf(pdf / "silinecek.pdf")
    extract_text_dir(pdf, txt)
    assert (txt / "a.txt").exists() and (txt / "silinecek.txt").exists()
    (txt / "elle_not.txt").write_text("hattın ürünü değil", encoding="utf-8")

    _scanned_pdf(pdf / "a.pdf")  # artık metinsiz
    (pdf / "silinecek.pdf").unlink()  # PDF dizinden kalktı
    summary = extract_text_dir(pdf, txt)

    assert summary["with_text"] == [] and summary["scanned"] == ["a.pdf"]
    assert not (txt / "a.txt").exists()
    assert not (txt / "silinecek.txt").exists()
    assert (txt / "elle_not.txt").exists()  # hattın yazmadığı dosyaya dokunulmaz
    remaining = {p.stem for p in txt.glob("*.txt")}
    assert remaining == {"elle_not"}


def test_extract_text_dir_uppercase_extension_accepted(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _text_pdf(pdf / "BUYUK.PDF")

    summary = extract_text_dir(pdf, txt)

    assert summary["total"] == 1 and summary["with_text"] == ["BUYUK.PDF"]
    assert (txt / "BUYUK.txt").exists()


def test_extract_text_dir_does_not_follow_symlink(tmp_path):
    pdf, txt, outside = tmp_path / "pdf", tmp_path / "txt", tmp_path / "disarida"
    pdf.mkdir()
    txt.mkdir()
    outside.mkdir()
    _text_pdf(outside / "gercek.pdf")
    (pdf / "bag.pdf").symlink_to(outside / "gercek.pdf")  # PDF bağı
    _text_pdf(pdf / "b.pdf")
    preserved = outside / "korunan.txt"
    preserved.write_text("dokunma", encoding="utf-8")
    (txt / "b.txt").symlink_to(preserved)  # hedef txt bağı

    summary = extract_text_dir(pdf, txt)

    assert [h["file"] for h in summary["broken"]] == ["bag.pdf"]
    assert "symlink" in summary["broken"][0]["reason"]
    assert not (txt / "bag.txt").exists()
    assert preserved.read_text(encoding="utf-8") == "dokunma"
    assert not (txt / "b.txt").is_symlink() and "BESERI" in (txt / "b.txt").read_text(
        encoding="utf-8"
    )


@pytest.mark.parametrize(
    "atc",
    [
        "B06AC01",  # c1-inhibitor, plasma derived
        "B02BB01",  # fibrinogen, human
        "B02BC30",  # fibrinogen + aprotinin (doku yapıştırıcısı)
        "L03AB07",  # interferon beta-1a
        "H01AB01",  # thyrotropin alfa
        "G03GA02",  # human menopausal gonadotrophin
        "A16AB03",  # agalsidase alfa
        "A16AB09",  # idursulfase
        "B01AD01",  # streptokinase
        "B03XA02",  # darbepoetin alfa
        "L04AA04",  # antithymocyte immunoglobulin
        "L04AB02",  # infliximab
        "L04AC05",  # ustekinumab
        "L04AG03",  # natalizumab
        "L01FA01",  # rituximab
        "A10AB01",  # insulin (human)
        "JO6BB05",  # OCR: sıfır yerine O harfi; J06BB05 anti-rabies immunoglobulin
    ],
)
def test_kub_active_ingredients_biological_atc_class_returns_out_of_evidence(atc):
    text = _section_2("Ornek madde 5 mg") + f"5.1 Farmakodinamik\nATC kodu: {atc}\n"
    assert isinstance(kub_active_ingredients(text), ActiveIngredientOutOfEvidence)


@pytest.mark.parametrize(
    "atc", ["B03XA05", "A10BB12", "B06AC02", "L04AA06", "G03GB02", "H01CB02"]
)
def test_kub_active_ingredients_small_molecule_atc_class_not_out_of_evidence(atc):
    # roxadustat, glimepirid, icatibant, mikofenolat, klomifen, oktreotid: B06AC02 yalnız B06AC01 değil
    text = _section_2("Glimepirid 2 mg") + f"5.1 Farmakodinamik\nATC kodu: {atc}\n"
    assert kub_active_ingredients(text) == ["glimepirid"]


def test_kub_active_ingredients_flag_mid_word_does_not_make_out_of_evidence():
    result = kub_active_ingredients(_section_2("Diyalizat çözeltisi, hidrolizat 5 mg"))
    assert not isinstance(result, ActiveIngredientOutOfEvidence)


@pytest.mark.parametrize(
    "row",
    [
        "Difteri toksoidi en az 30 IU\nTetanoz toksoidi en az 40 IU",
        "Liyofilize bakteri lizatı 7 mg",
        "Antikuduz serum 1000 IU",
        "Immünglobülin G 50 mg",  # "immünglobülin" yazımı
    ],
)
def test_kub_active_ingredients_biological_text_flag_without_atc_row_returns_out_of_evidence(
    row,
):
    assert isinstance(
        kub_active_ingredients(_section_2(row)), ActiveIngredientOutOfEvidence
    )


def test_kub_active_ingredients_broken_excipient_heading_orphan_label_onward_not_taken():
    # Bölüm 3 başlığı da yok: blok, yetim "(ler):" etiketinden sonra 4.2 metnine taşmamalı
    text = (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\nHer flakonda 59,88 mg foomolol\n \n"
        "(ler):\nSodyum sitrat tamponu (pH7) 30 mg\n\n3.\nBeyaz toz\n"
        "4.2 Pozoloji\nTetanoz immünglobülin tedavisine ek olarak 100 IU\n"
    )
    assert kub_active_ingredients(text) == ["foomolol"]
