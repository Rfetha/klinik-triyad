import json
from pathlib import Path

import pymupdf
import pytest

from rxlab.parse.kub_metin import (
    EtkinMaddeBulunamadi,
    kub_etkin_maddeler,
    metin_cikar_dizin,
)

SAYFA_METNI = "1. BESERI TIBBI URUNUN ADI ORNEK 500 mg tablet " * 5


def _metinli_pdf(yol, sayfa_sayisi=2):
    doc = pymupdf.open()
    for i in range(sayfa_sayisi):
        doc.new_page().insert_text((72, 72), f"{SAYFA_METNI[:60]} s{i}")
    doc.save(yol)


def _taranmis_pdf(yol):
    # Metin katmansız sayfa: yalnız çizim (tarama benzeri)
    doc = pymupdf.open()
    doc.new_page().draw_rect(pymupdf.Rect(50, 50, 300, 300), fill=(0.5, 0.5, 0.5))
    doc.save(yol)


def test_metin_cikar_dizin_siniflar_ve_txt_yazar(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _metinli_pdf(pdf / "a.pdf")
    _taranmis_pdf(pdf / "b.pdf")
    (pdf / "c.pdf").write_bytes(b"")  # boş dosya
    (pdf / "d.pdf").write_bytes(b"%PDF-1.4 bozuk bayt dizisi")  # ayrıştırılamaz

    ozet = metin_cikar_dizin(pdf, txt)

    assert ozet["toplam"] == 4
    assert ozet["metinli"] == ["a.pdf"]
    assert ozet["taranmis"] == ["b.pdf"]
    assert sorted(h["dosya"] for h in ozet["hatali"]) == ["c.pdf", "d.pdf"]
    assert json.loads((txt / "_ozet.json").read_text(encoding="utf-8")) == ozet
    metin = (txt / "a.txt").read_text(encoding="utf-8")
    assert "<<<SAYFA 1>>>" in metin and "<<<SAYFA 2>>>" in metin and "BESERI" in metin
    assert not (txt / "b.txt").exists() and not (txt / "c.txt").exists()


def test_metin_cikar_dizin_kesik_pdf_hatali_sayilir(tmp_path):
    pdf, txt = tmp_path / "pdf", tmp_path / "txt"
    pdf.mkdir()
    _metinli_pdf(pdf / "tam.pdf", sayfa_sayisi=3)
    veri = (pdf / "tam.pdf").read_bytes()
    (pdf / "kesik.pdf").write_bytes(veri[: len(veri) // 2])

    ozet = metin_cikar_dizin(pdf, txt)

    assert "tam.pdf" in ozet["metinli"]
    assert [h["dosya"] for h in ozet["hatali"]] == ["kesik.pdf"]


# Fikstürler: gerçek KÜB metinlerinden Bölüm 2 parçaları (tests/fikstur/kub/etkin_madde/); beklenenler metinden okundu.
FIKSTUR = Path(__file__).parent.parent / "fikstur" / "kub" / "etkin_madde"


@pytest.mark.parametrize(
    ("dosya", "beklenen"),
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
        ("estradiol_drospirenon", ["estradiol", "drospirenon"]),  # "…" dolgu karakteri
        (
            "potasyum_sitrat",
            ["potasyum sitrat monohidrat", "potasyum hidrojen karbonat", "sitrik asit"],
        ),  # 2. paragraf "... şeklinde, ... en az 13,3 mmol sitrat iyonları"
    ],
)
def test_kub_etkin_maddeler_gercek_parca_beklenen_adlari_verir(dosya, beklenen):
    metin = (FIKSTUR / f"{dosya}.txt").read_text(encoding="utf-8")
    assert kub_etkin_maddeler(metin) == beklenen


def test_kub_etkin_maddeler_bolum_2_yoksa_bulunamadi_doner():
    sonuc = kub_etkin_maddeler("KULLANMA TALİMATI\nBu ilacı kullanmadan önce...")
    assert isinstance(sonuc, EtkinMaddeBulunamadi)
    assert "Bölüm 2" in sonuc.neden


def _bolum_2(etkin_madde_satiri):
    return (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\n"
        f"{etkin_madde_satiri}\nYardımcı maddeler:\nLaktoz 5 mg\n3. FARMASÖTİK FORM\n"
    )


@pytest.mark.parametrize(
    ("satir", "beklenen"),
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
def test_kub_etkin_maddeler_buyuk_i_kucuk_i_olur(satir, beklenen):
    assert kub_etkin_maddeler(_bolum_2(satir)) == beklenen


@pytest.mark.parametrize(
    ("satir", "beklenen"),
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
def test_kub_etkin_maddeler_tuz_ve_esdeger_tek_kanonik_ada_iner(satir, beklenen):
    assert kub_etkin_maddeler(_bolum_2(satir)) == beklenen
