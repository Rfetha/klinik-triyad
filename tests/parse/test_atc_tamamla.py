from rxlab.parse.atc_tamamla import atc_tamamla

ADLAR = {
    "M01AE01": "ibuprofen",
    "M01AE02": "naproxen",
    "S01AA13": "fusidic acid",
    "S01AA14": "fusidic acid",
    "A01AD02": "benzydamine",
}


def urun(atc, etkenler, ad="X"):
    return {"barkod": 1, "ad": ad, "atc": atc, "etkenler": etkenler}


def durum(atc, etkenler):
    return atc_tamamla({"urunler": [urun(atc, etkenler)]}, ADLAR)[0]


def test_atc_tamamla_tek_etkenli_onekte_tek_kod_onerilir():
    o = durum("M01AE", ["İbuprofen"])
    assert (o.durum, o.kodlar) == ("tek_kod", {"M01AE01": "ibuprofen"})


def test_atc_tamamla_birden_cok_kod_uyarsa_hepsi_listelenir():
    o = durum("S01AA", ["Fusidik asit"])
    assert o.durum == "cok_kod"
    assert set(o.kodlar) == {"S01AA13", "S01AA14"}


def test_atc_tamamla_yakin_yazim_kanit_degil():
    assert durum("M01AE", ["Ibuprofin"]).durum == "eslesen_kod_yok"


def test_atc_tamamla_onekte_olmayan_kod_onerilmez():
    assert durum("M01AG", ["İbuprofen"]).durum == "eslesen_kod_yok"


def test_atc_tamamla_cok_etkenli_ve_etkensiz_ve_ilac_olmayan_ayri():
    assert durum("A01AD", ["Benzidamin", "Klorheksidin"]).durum == "cok_etkenli"
    assert durum("A01AD", ["Benzidamin / Klorheksidin"]).durum == "cok_etkenli"
    assert durum("A01AD", []).durum == "etken_yok"
    assert (
        durum("V07AY", ["Other non-therapeutic auxiliary products"]).durum
        == "ilac_degil"
    )
    assert durum("V06D", ["Levofloksasin"]).durum == "ilac_degil"


def test_atc_tamamla_yedi_karakterli_atc_listeye_girmez():
    assert atc_tamamla({"urunler": [urun("M01AE01", ["İbuprofen"])]}, ADLAR) == []
