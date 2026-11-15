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

SAYFA_METNI = "1. BESERI TIBBI URUNUN ADI ORNEK 500 mg tablet " * 5


def _metinli_pdf(path, sayfa_sayisi=2):
    doc = pymupdf.open()
    for i in range(sayfa_sayisi):
        doc.new_page().insert_text((72, 72), f"{SAYFA_METNI[:60]} s{i}")
    doc.save(path)


def _taranmis_pdf(path):
    # Metin katmansız sayfa: yalnız çizim (tarama benzeri)
    doc = pymupdf.open()
    doc.new_page().draw_rect(pymupdf.Rect(50, 50, 300, 300), fill=(0.5, 0.5, 0.5))
    doc.save(path)


def test_metin_cikar_dizin_siniflar_ve_txt_yazar(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _metinli_pdf(pdf / "a.pdf")
    _taranmis_pdf(pdf / "b.pdf")
    (pdf / "c.pdf").write_bytes(b"")  # boş dosya
    (pdf / "d.pdf").write_bytes(b"%PDF-1.4 bozuk bayt dizisi")  # ayrıştırılamaz

    summary = extract_text_dir(pdf, txt)

    assert summary["toplam"] == 4
    assert summary["metinli"] == ["a.pdf"]
    assert summary["taranmis"] == ["b.pdf"]
    assert sorted(h["dosya"] for h in summary["hatali"]) == ["c.pdf", "d.pdf"]
    assert json.loads((txt / "_ozet.json").read_text(encoding="utf-8")) == summary
    text = (txt / "a.txt").read_text(encoding="utf-8")
    assert "<<<SAYFA 1>>>" in text and "<<<SAYFA 2>>>" in text and "BESERI" in text
    assert not (txt / "b.txt").exists() and not (txt / "c.txt").exists()


def test_metin_cikar_dizin_kesik_pdf_hatali_sayilir(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _metinli_pdf(pdf / "tam.pdf", sayfa_sayisi=3)
    data = (pdf / "tam.pdf").read_bytes()
    (pdf / "kesik.pdf").write_bytes(data[: len(data) // 2])

    summary = extract_text_dir(pdf, txt)

    assert "tam.pdf" in summary["metinli"]
    assert [h["dosya"] for h in summary["hatali"]] == ["kesik.pdf"]


def _names(result):
    """Kanıt dışı belgede de adlar bilgi olarak döner; ad testleri ikisini aynı okur."""
    return result.adlar if isinstance(result, ActiveIngredientOutOfEvidence) else result


# Fikstürler: gerçek KÜB metinlerinden Bölüm 2 parçaları (tests/fixtures/kub/active_ingredient/); beklenenler metinden okundu.
FIKSTUR = Path(__file__).parent.parent / "fixtures" / "kub" / "active_ingredient"


@pytest.mark.parametrize(
    ("file", "beklenen"),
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
def test_kub_etkin_maddeler_gercek_parca_beklenen_adlari_verir(file, beklenen):
    text = (FIKSTUR / f"{file}.txt").read_text(encoding="utf-8")
    assert _names(kub_active_ingredients(text)) == beklenen


def test_kub_etkin_maddeler_bolum_2_yoksa_bulunamadi_doner():
    result = kub_active_ingredients("KULLANMA TALİMATI\nBu ilacı kullanmadan önce...")
    assert isinstance(result, ActiveIngredientNotFound)
    assert "Bölüm 2" in result.neden


def _bolum_2(etkin_madde_satiri):
    return (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\n"
        f"{etkin_madde_satiri}\nYardımcı maddeler:\nLaktoz 5 mg\n3. FARMASÖTİK FORM\n"
    )


@pytest.mark.parametrize(
    ("row", "beklenen"),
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
def test_kub_etkin_maddeler_buyuk_i_kucuk_i_olur(row, beklenen):
    assert kub_active_ingredients(_bolum_2(row)) == beklenen


@pytest.mark.parametrize(
    ("row", "beklenen"),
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
def test_kub_etkin_maddeler_tuz_ve_esdeger_tek_kanonik_ada_iner(row, beklenen):
    assert kub_active_ingredients(_bolum_2(row)) == beklenen


def _fikstur(name):
    return (FIKSTUR / f"{name}.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("file", "neden_parcasi"),
    [
        ("hepatit_b_asisi", "aşı"),  # "bu aşı üretim prosesinde"
        ("faktor_viii", "plazma"),  # "insan plazma kaynaklı"
        ("bitkisel_karisim", "bitkisel"),  # "kuru ekstre", "Ekstraksiyon çözücüsü"
        ("amino_asit", "parenteral beslenme"),  # "Parenteral beslenmede ... asetat"
        ("daratumumab", "biyolojik"),  # "rekombinant DNA teknolojisi", "monoklonal"
        ("efmoroktokog", "biyolojik"),
    ],
)
def test_kub_etkin_maddeler_belirgin_isaretli_belge_kanit_disi_doner(
    file, neden_parcasi
):
    result = kub_active_ingredients(_fikstur(file))
    assert isinstance(result, ActiveIngredientOutOfEvidence)
    assert neden_parcasi in result.neden
    assert result.adlar  # adlar bilgi olarak durur, kanıt sayılmaz


@pytest.mark.parametrize(
    ("atc", "neden_parcasi"),
    [
        ("J07BC01", "aşı"),  # WHO ATC J07 Vaccines
        ("J06BB04", "immünoglobulin"),  # J06 Immune sera and immunoglobulins
        ("B05BA01", "parenteral beslenme"),  # B05BA Solutions for parenteral nutrition
        ("B02BD02", "pıhtılaşma faktörü"),  # B02BD Blood coagulation factors
        ("V09IX04", "radyofarmasötik"),  # V09 Diagnostic radiopharmaceuticals
    ],
)
def test_kub_etkin_maddeler_atc_kanit_disi_grubundaysa_isaretler(atc, neden_parcasi):
    text = _bolum_2("Ornek madde 5 mg") + f"5.1 Farmakodinamik\nATC kodu: {atc}\n"
    result = kub_active_ingredients(text)
    assert isinstance(result, ActiveIngredientOutOfEvidence)
    assert neden_parcasi in result.neden


def test_kub_etkin_maddeler_atc_kodu_buyuk_k_ile_yazilsa_da_okunur():
    text = _bolum_2("Insan koagulasyon faktor 500 IU") + "ATC Kodu: B02BD06\n"
    assert isinstance(kub_active_ingredients(text), ActiveIngredientOutOfEvidence)


def test_kub_etkin_maddeler_kucuk_molekul_atc_ile_kanit_disi_olmaz():
    text = _bolum_2("Glimepirid 2 mg") + "ATC kodu: A10BB12\n"
    assert kub_active_ingredients(text) == ["glimepirid"]


def test_supheli_mi_bes_kelimeli_ya_da_bolu_ve_rakamli_ad_supheli_sayilir():
    assert is_suspicious(["a b c d e"])  # 5 kelime
    assert is_suspicious(["a/victoria/4897/2022 benzeri"])  # "/" ve rakam
    assert not is_suspicious(
        ["a b c d", "amlodipin", "meq/l"]
    )  # 4 kelime sınırda; "/" tek başına değil
    assert not is_suspicious([])


def test_metin_cikar_dizin_yeniden_kosuda_eski_txt_ozetle_celismez(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _metinli_pdf(pdf / "a.pdf")
    _metinli_pdf(pdf / "silinecek.pdf")
    extract_text_dir(pdf, txt)
    assert (txt / "a.txt").exists() and (txt / "silinecek.txt").exists()
    (txt / "elle_not.txt").write_text("hattın ürünü değil", encoding="utf-8")

    _taranmis_pdf(pdf / "a.pdf")  # artık metinsiz
    (pdf / "silinecek.pdf").unlink()  # PDF dizinden kalktı
    summary = extract_text_dir(pdf, txt)

    assert summary["metinli"] == [] and summary["taranmis"] == ["a.pdf"]
    assert not (txt / "a.txt").exists()
    assert not (txt / "silinecek.txt").exists()
    assert (txt / "elle_not.txt").exists()  # hattın yazmadığı dosyaya dokunulmaz
    kalan = {p.stem for p in txt.glob("*.txt")}
    assert kalan == {"elle_not"}


def test_metin_cikar_dizin_buyuk_harf_uzanti_alinir(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _metinli_pdf(pdf / "BUYUK.PDF")

    summary = extract_text_dir(pdf, txt)

    assert summary["toplam"] == 1 and summary["metinli"] == ["BUYUK.PDF"]
    assert (txt / "BUYUK.txt").exists()


def test_metin_cikar_dizin_sembolik_bagi_izlemez(tmp_path):
    pdf, txt, disarida = tmp_path / "pdf", tmp_path / "txt", tmp_path / "disarida"
    pdf.mkdir()
    txt.mkdir()
    disarida.mkdir()
    _metinli_pdf(disarida / "gercek.pdf")
    (pdf / "bag.pdf").symlink_to(disarida / "gercek.pdf")  # PDF bağı
    _metinli_pdf(pdf / "b.pdf")
    korunan = disarida / "korunan.txt"
    korunan.write_text("dokunma", encoding="utf-8")
    (txt / "b.txt").symlink_to(korunan)  # hedef txt bağı

    summary = extract_text_dir(pdf, txt)

    assert [h["dosya"] for h in summary["hatali"]] == ["bag.pdf"]
    assert "sembolik" in summary["hatali"][0]["neden"]
    assert not (txt / "bag.txt").exists()
    assert korunan.read_text(encoding="utf-8") == "dokunma"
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
def test_kub_etkin_maddeler_biyolojik_atc_sinifi_kanit_disi_doner(atc):
    text = _bolum_2("Ornek madde 5 mg") + f"5.1 Farmakodinamik\nATC kodu: {atc}\n"
    assert isinstance(kub_active_ingredients(text), ActiveIngredientOutOfEvidence)


@pytest.mark.parametrize(
    "atc", ["B03XA05", "A10BB12", "B06AC02", "L04AA06", "G03GB02", "H01CB02"]
)
def test_kub_etkin_maddeler_kucuk_molekul_atc_sinifi_kanit_disi_olmaz(atc):
    # roxadustat, glimepirid, icatibant, mikofenolat, klomifen, oktreotid: B06AC02 yalnız B06AC01 değil
    text = _bolum_2("Glimepirid 2 mg") + f"5.1 Farmakodinamik\nATC kodu: {atc}\n"
    assert kub_active_ingredients(text) == ["glimepirid"]


def test_kub_etkin_maddeler_isaret_sozcuk_ortasinda_kanit_disi_yapmaz():
    result = kub_active_ingredients(_bolum_2("Diyalizat çözeltisi, hidrolizat 5 mg"))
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
def test_kub_etkin_maddeler_atc_satiri_olmayan_biyolojik_metin_isareti_kanit_disi_doner(
    row,
):
    assert isinstance(kub_active_ingredients(_bolum_2(row)), ActiveIngredientOutOfEvidence)


def test_kub_etkin_maddeler_yardimci_madde_basligi_bozuksa_yetim_etiketten_sonrasi_alinmaz():
    # Bölüm 3 başlığı da yok: blok, yetim "(ler):" etiketinden sonra 4.2 metnine taşmamalı
    text = (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\nHer flakonda 59,88 mg foomolol\n \n"
        "(ler):\nSodyum sitrat tamponu (pH7) 30 mg\n\n3.\nBeyaz toz\n"
        "4.2 Pozoloji\nTetanoz immünglobülin tedavisine ek olarak 100 IU\n"
    )
    assert kub_active_ingredients(text) == ["foomolol"]
