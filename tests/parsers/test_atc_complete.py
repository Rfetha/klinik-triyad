from rxlab.parsers.atc_complete import complete_atc

ADLAR = {
    "M01AE01": "ibuprofen",
    "M01AE02": "naproxen",
    "S01AA13": "fusidic acid",
    "S01AA14": "fusidic acid",
    "A01AD02": "benzydamine",
}


def product(atc, ingredients, name="X"):
    return {"barkod": 1, "ad": name, "atc": atc, "etkenler": ingredients}


def status(atc, ingredients):
    return complete_atc({"urunler": [product(atc, ingredients)]}, ADLAR)[0]


def test_atc_tamamla_tek_etkenli_onekte_tek_kod_onerilir():
    o = status("M01AE", ["İbuprofen"])
    assert (o.durum, o.kodlar) == ("tek_kod", {"M01AE01": "ibuprofen"})


def test_atc_tamamla_birden_cok_kod_uyarsa_hepsi_listelenir():
    o = status("S01AA", ["Fusidik asit"])
    assert o.durum == "cok_kod"
    assert set(o.kodlar) == {"S01AA13", "S01AA14"}


def test_atc_tamamla_yakin_yazim_kanit_degil():
    assert status("M01AE", ["Ibuprofin"]).durum == "eslesen_kod_yok"


def test_atc_tamamla_onekte_olmayan_kod_onerilmez():
    assert status("M01AG", ["İbuprofen"]).durum == "eslesen_kod_yok"


def test_atc_tamamla_cok_etkenli_ve_etkensiz_ve_ilac_olmayan_ayri():
    assert status("A01AD", ["Benzidamin", "Klorheksidin"]).durum == "cok_etkenli"
    assert status("A01AD", ["Benzidamin / Klorheksidin"]).durum == "cok_etkenli"
    assert status("A01AD", []).durum == "etken_yok"
    assert (
        status("V07AY", ["Other non-therapeutic auxiliary products"]).durum
        == "ilac_degil"
    )
    assert status("V06D", ["Levofloksasin"]).durum == "ilac_degil"


def test_atc_tamamla_yedi_karakterli_atc_listeye_girmez():
    assert complete_atc({"urunler": [product("M01AE01", ["İbuprofen"])]}, ADLAR) == []


def test_atc_tamamla_who_grup_kodu_gecerliyse_eksik_sayilmaz():
    identity = {"urunler": [product("B03AC", ["Demir sükroz"], "DEMROSE")]}
    o = complete_atc(identity, ADLAR, {"B03AC": "iron, parenteral preparations"})[0]
    assert (o.durum, o.grup_adi, o.kodlar) == (
        "who_grup_kodu_gecerli",
        "iron, parenteral preparations",
        {},
    )


def test_atc_tamamla_grup_tablosunda_olmayan_kod_eskisi_gibi_isler():
    assert status("A01AD", ["Flurbiprofen"]).durum == "eslesen_kod_yok"
