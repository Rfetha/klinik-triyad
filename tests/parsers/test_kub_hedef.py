from rxlab.parsers.kub_targets import hedef_uret, kok, yol


def _r(doc_id, ad, etken, tarih, url="https://x/a.pdf"):
    return {
        "doc_id": doc_id,
        "titck_name": ad,
        "active_ingredient": etken,
        "titck_firm": "F",
        "kub_date": tarih,
        "kub_url": url,
    }


def test_kok_tuz_atilir():
    assert kok("METFORMIN HIDROKLORUR") == "METFORMIN"


def test_yol_goz_damlasi_sistemik_degil():
    assert yol("XYZ GOZ DAMLASI") == "goz"
    assert yol("XYZ 500 MG FILM KAPLI TABLET") == "sistemik"


def test_hedef_uret_kok_basina_en_guncel_sistemik_kub():
    kayit = [
        _r("a", "GLIFOR 500 MG TABLET", "METFORMİN HİDROKLORÜR", "2020-01-01"),
        _r("b", "MATOFIN 1000 MG TABLET", "METFORMIN", "2024-05-01"),
        _r("c", "METFORMIN KREM", "METFORMIN", "2026-01-01"),  # topikal: seçilmez
        _r("d", "ARVELES KOMBI TABLET", "A + B", "2023-01-01"),
        _r("e", "SADECE GOZ DAMLASI", "TIMOLOL", "2023-01-01"),  # kök sistemik değil
        _r("f", "URL YOK TABLET", "PARASETAMOL", "2023-01-01", url=None),
    ]
    s = hedef_uret(kayit)
    assert [(h["kok"], h["doc_id"], h["urun_sayisi"]) for h in s["kok"]] == [
        ("METFORMIN", "b", 3)
    ]
    assert [h["kombinasyon"] for h in s["kombinasyon"]] == ["A + B"]
    assert s["sayim"]["kok_toplam"] == 2


def test_hedef_uret_ayni_tarihte_en_kucuk_doc_id():
    kayit = [
        _r("z9", "A 1 MG TABLET", "ETKEN", "2024-01-01"),
        _r("b1", "A 2 MG TABLET", "ETKEN", "2024-01-01"),
    ]
    assert hedef_uret(kayit)["kok"][0]["doc_id"] == "b1"


def test_hedef_uret_bos_tarih_en_sonda():
    kayit = [
        _r("a", "A TABLET", "ETKEN", None),
        _r("b", "B TABLET", "ETKEN", "2010-01-01"),
    ]
    assert hedef_uret(kayit)["kok"][0]["doc_id"] == "b"
    assert hedef_uret(kayit[:1])["kok"][0]["doc_id"] == "a"
