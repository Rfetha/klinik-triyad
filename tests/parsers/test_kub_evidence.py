import json

import pytest

from rxlab.contracts.drug_consistency import KubEvidence, KubMismatchDecision
from rxlab.parsers.drug_consistency import denetle
from rxlab.parsers.kub_evidence import KubKaynagi
from rxlab.parsers.titck_match import titck_eslesme, titck_indeksi


def _bolum_2(satir):
    return (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\n"
        f"{satir}\nYardımcı maddeler:\nLaktoz 5 mg\n3. FARMASÖTİK FORM\n"
    )


def _kayit(ad, element, url=None):
    k = {"name": ad, "element": element}
    if url:
        k["documentPathKub"] = (
            f'<div><a href="https://t.example/{url}" class="badge">PDF</a></div>'
        )
    return k


@pytest.fixture
def ortam(tmp_path):
    """Sentetik kaynak: txt dizini + manifest; belgeler ad -> KÜB metni."""
    txt = tmp_path / "txt"
    txt.mkdir()
    girisler = []

    def belge(dosya, metin, url):
        (txt / f"{dosya}.txt").write_text(metin, encoding="utf-8")
        girisler.append({"url": f"https://t.example/{url}", "dosya": f"{dosya}.pdf"})

    def kaynak():
        m = tmp_path / "manifest.json"
        m.write_text(json.dumps({"indirilen": girisler}), encoding="utf-8")
        return m, txt

    return belge, kaynak


def _kanit(ortam, liste, ad, etkenler):
    _, kaynak = ortam
    manifest, txt = kaynak()
    k = KubKaynagi([manifest], txt)
    return k.kanit(ad, etkenler, titck_indeksi(liste))


def test_titck_eslesme_adimi_ve_eslesen_kayitlari_verir():
    liste = [
        _kayit("FOO 5 MG TABLET", "X", "u1"),
        _kayit("FOO 10 MG TABLET", "X", "u2"),
    ]
    adim, kayitlar = titck_eslesme("FOO 5 MG TABLET", titck_indeksi(liste))
    assert adim == "tam"
    assert [k["documentPathKub"] for k in kayitlar] == [liste[0]["documentPathKub"]]


def test_kub_kaniti_kanonik_kume_esitse_esit_ve_yolu_kaydeder(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol hidroklorür 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL HCL", "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"])
    assert (k.durum, k.adim, k.dosya, k.kume) == (
        "esit",
        "tam",
        "foo.txt",
        ["foomolol"],
    )


def test_kub_kaniti_klavulanat_ve_klavulanik_asit_tek_bicimdir(ortam):
    belge, _ = ortam
    belge("ak", _bolum_2("Amoksisilin trihidrat 875 mg\nKlavulanik asit 125 mg"), "u1")
    liste = [_kayit("AK 1000 MG TABLET", "AMOKSISILIN + KLAVULANIK ASIT", "u1")]
    k = _kanit(
        ortam,
        liste,
        "AK 1000 MG TABLET",
        ["Amoksisilin Trihidrat", "Potasyum Klavulanat"],
    )
    assert k.durum == "esit"


@pytest.mark.parametrize(
    ("etkenler", "satir"),
    [
        (
            ["Foomolol HCl/barmolol HCl"],
            "Foomolol 5 mg\nBarmolol 2 mg",
        ),  # "/" ile tek dizge
        (["foomolol ve barmolol"], "Foomolol 5 mg\nBarmolol 2 mg"),
        (["foomolol sileksetil_x000D_\nbarmolol"], "Foomolol 5 mg\nBarmolol 2 mg"),
        (
            ["Foomolol 4000 (polietilen Glikol 4000)"],
            "Foomolol 4000 4 g",
        ),  # parantez eş ad
    ],
)
def test_kub_kaniti_ilaclardb_tek_dizgeli_coklu_etken_ayrilarak_karsilastirilir(
    ortam, etkenler, satir
):
    belge, _ = ortam
    belge("foo", _bolum_2(satir), "u1")
    element = " + ".join(["FOOMOLOL", "BARMOLOL"][: satir.count("\n") + 1])
    liste = [_kayit("FOO 5 MG TABLET", element, "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", etkenler)
    assert k.durum == "esit"


def test_kub_kaniti_alt_kume_kanit_degildir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol", "Barmolol"])
    assert k.durum == "farkli"


def test_kub_kaniti_farkli_etken_farkli(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Barmolol"])
    assert (k.durum, k.kume) == ("farkli", ["foomolol"])


def test_kub_kaniti_titck_etken_sayisi_kub_adindan_fazlaysa_esit_sayilmaz(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")  # ikinci ad ayrıştırıcıda düştü
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL", "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.durum == "farkli"
    assert "titck_etken_sayisi" in k.neden


@pytest.mark.parametrize(
    "element", ["FOOMOLOL, BARMOLOL", "FOOMOLOL ve BARMOLOL", "FOOMOLOL VE BARMOLOL"]
)
def test_kub_kaniti_titck_etken_sayisi_virgul_ve_ve_ayirac_sayilir(ortam, element):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", element, "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.durum == "farkli"
    assert "titck_etken_sayisi" in k.neden


def test_kub_kaniti_titck_etken_ondalik_virgul_ayirac_degildir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL (0,5 MG VITAMIN D3)", "u1")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.durum == "esit"


def test_kub_kaniti_kanit_disi_belge_kanit_degildir(ortam):
    belge, _ = ortam
    belge("asi", _bolum_2("Hepatit B aşısı 20 mcg"), "u1")
    liste = [_kayit("ASI 20 MCG", "HEPATIT B", "u1")]
    k = _kanit(ortam, liste, "ASI 20 MCG", ["Hepatit B"])
    assert k.durum == "kanit_disi"


def test_kub_kaniti_bolum_2_yoksa_bulunamadi(ortam):
    belge, _ = ortam
    belge("foo", "KULLANMA TALİMATI\nbu ilacı", "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    assert _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"]).durum == "bulunamadi"


def test_kub_kaniti_baska_urunun_kubu_kullanilmaz(ortam):
    belge, _ = ortam
    belge("diger", _bolum_2("Foomolol 5 mg"), "u9")
    # aynı etken, başka firmanın ürünü; ürünün kendi adı listede yok
    liste = [_kayit("DIGER 5 MG TABLET", "FOOMOLOL", "u9")]
    k = _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.durum == "ulasilamadi"


def test_kub_kaniti_zayif_marka_eslemesi_kullanilmaz(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    k = _kanit(ortam, liste, "FOO PLUS 5 MG TABLET", ["Foomolol"])
    assert k.durum == "ulasilamadi"


def test_kub_kaniti_manifestte_olmayan_url_ulasilamadi(ortam):
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "yok-url")]
    assert _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"]).durum == "ulasilamadi"


def test_kub_kaniti_url_yoksa_ulasilamadi(ortam):
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL")]
    assert _kanit(ortam, liste, "FOO 5 MG TABLET", ["Foomolol"]).durum == "ulasilamadi"


WHO_IKI = {"adlar": {"C07AB99": "foomolol", "C07AB98": "barmolol"}}


def _kimlik(*urunler):
    return {
        "urunler": [
            {"barkod": b, "ad": ad, "atc": atc, "etkenler": et}
            for b, ad, atc, et in urunler
        ]
    }


def _kaynak(ortam):
    _, kaynak = ortam
    manifest, txt = kaynak()
    return KubKaynagi([manifest], txt)


def test_denetle_kub_esit_belirsizi_kub_etken_sinifina_cevirir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg\nBarmolol 2 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    who = {
        "adlar": {"C07AB99": "foomolol, barmolol and bazmolol"}
    }  # WHO adı üç bileşen, ürün ikisi: belirsiz; tek bileşen adı olmadığı için K90 kuralı işlemez
    onceki = denetle(kimlik, who, liste)
    assert onceki.sayim["belirsiz"] == 1 and onceki.kub_kaniti == "yok"

    t = denetle(kimlik, who, liste, kub=_kaynak(ortam))

    assert (t.sayim["kub_etken"], t.sayim["tutarli"], t.sayim["belirsiz"]) == (1, 0, 0)
    assert t.tutarli_kanit == {}
    assert t.kub_kaniti == "var"
    assert t.kub_sonuclari[0].onceki_sinif == "belirsiz"
    assert t.kub_sonuclari[0].kub.dosya == "foo.txt"
    assert t.kub_olcum == {"belirsiz": {"esit": 1}}


def _kombinasyon_ortami(ortam, kub_etkenleri, url="u1"):
    belge, _ = ortam
    belge("foo", _bolum_2(kub_etkenleri), url)
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL", url)]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    return kimlik, liste


def test_denetle_k90_atc_tek_bilesen_kub_etken_kumesi_esitse_tutarli(ortam):
    kimlik, liste = _kombinasyon_ortami(ortam, "Foomolol 5 mg\nBarmolol 2 mg")
    t = denetle(kimlik, WHO_IKI, liste, kub=_kaynak(ortam))
    assert (t.sayim["tutarli"], t.sayim["belirsiz"], t.sayim["kub_etken"]) == (1, 0, 0)
    assert t.tutarli_kanit == {"kub": 1}
    assert t.kub_sonuclari[0].onceki_sinif == "belirsiz"


def test_denetle_k90_kardes_kub_esit_olsa_da_tutarli_olmaz(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg\nBarmolol 2 mg"), "u1")
    liste = [
        _kayit("FOO 50 MG TABLET", "FOOMOLOL + BARMOLOL", "u1")
    ]  # kardeş: güç farklı
    kimlik = _kimlik((1, "FOO 25 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    t = denetle(kimlik, WHO_IKI, liste, kub=_kaynak(ortam))
    assert t.kub_sonuclari[0].kub.kardes is True
    assert (t.sayim["tutarli"], t.sayim["kub_etken"]) == (0, 1)


def test_denetle_k90_kub_farkliysa_tutarli_olmaz(ortam):
    kimlik, liste = _kombinasyon_ortami(ortam, "Foomolol 5 mg")
    t = denetle(kimlik, WHO_IKI, liste, kub=_kaynak(ortam))
    assert (t.sayim["tutarli"], t.sayim["belirsiz"]) == (0, 1)


def test_denetle_k90_kub_yoksa_tutarli_olmaz(ortam):
    kimlik, _ = _kombinasyon_ortami(ortam, "Foomolol 5 mg\nBarmolol 2 mg")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL")]  # KÜB URL'si yok
    t = denetle(kimlik, WHO_IKI, liste, kub=_kaynak(ortam))
    assert (t.sayim["tutarli"], t.sayim["belirsiz"]) == (0, 1)
    assert t.belirsiz[0].kub.durum == "ulasilamadi"


def test_denetle_k90_kub_kaynagi_hic_yoksa_tutarli_olmaz(ortam):
    kimlik, liste = _kombinasyon_ortami(ortam, "Foomolol 5 mg\nBarmolol 2 mg")
    t = denetle(kimlik, WHO_IKI, liste)
    assert (t.sayim["tutarli"], t.sayim["belirsiz"]) == (0, 1)


def test_denetle_k90_atc_birden_cok_bileseni_adlandiriyorsa_kural_kub_kanitina_baglanmaz(
    ortam,
):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg\nBarmolol 2 mg\nBazmolol 1 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL + BAZMOLOL", "u1")]
    kimlik = _kimlik(
        (1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol", "Bazmolol"])
    )
    who = {"adlar": {"C07AB99": "foomolol and barmolol", "C07AB98": "bazmolol"}}
    t = denetle(kimlik, who, liste, kub=_kaynak(ortam))
    assert t.tutarli_kanit == {"who": 1} and t.kub_sonuclari == []


def test_denetle_kub_farkli_sinifi_degistirmez_kumeyi_gosterir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    t = denetle(kimlik, WHO_IKI, liste, kub=_kaynak(ortam))
    assert t.sayim["belirsiz"] == 1 and t.sayim["tutarli"] == 0
    assert t.belirsiz[0].kub.durum == "farkli"
    assert t.belirsiz[0].kub.kume == ["foomolol"]


def test_denetle_kub_tutarsiz_urunde_yalniz_kanit_eklenir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "A10BK01", ["Foomolol"]))
    t = denetle(
        kimlik, {"adlar": {"A10BK01": "dapagliflozin"}}, liste, kub=_kaynak(ortam)
    )
    assert t.sayim["tutarsiz"] == 1 and t.sayim["tutarli"] == 0
    assert t.tutarsiz[0].kub.durum == "esit"


def test_denetle_kub_tutarli_urune_dokunmaz(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol"]))
    t = denetle(kimlik, {"adlar": {"C07AB99": "foomolol"}}, liste, kub=_kaynak(ortam))
    assert t.tutarli_kanit == {"who": 1} and t.kub_sonuclari == []


def test_denetle_kub_atc_eksik_denetlenmedi_urunu_kub_etken_sinifina_cevirir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07", ["Foomolol"]))
    t = denetle(kimlik, {"adlar": {}}, liste, kub=_kaynak(ortam))
    assert (t.sayim["kub_etken"], t.sayim["tutarli"], t.sayim["denetlenmedi"]) == (
        1,
        0,
        0,
    )
    assert t.denetlenmedi_nedenleri == {}
    assert t.kub_sonuclari[0].onceki_sinif == "denetlenmedi"


def test_denetle_kub_etkeni_olmayan_denetlenmedi_urunde_kume_yalniz_gosterilir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07AB99", []))
    t = denetle(kimlik, {"adlar": {"C07AB99": "foomolol"}}, liste, kub=_kaynak(ortam))
    assert t.sayim["denetlenmedi"] == 1
    assert t.kub_sonuclari[0].kub.durum == "farkli"
    assert t.kub_sonuclari[0].kub.kume == ["foomolol"]


def test_denetle_kub_yoksa_kaniti_yok_yazar():
    t = denetle(_kimlik(), {"adlar": {}}, [])
    assert t.kub_kaniti == "yok" and t.kub_olcum == {}


def _marka_form_kanit(ortam, urun, kayit_adi):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit(kayit_adi, "FOOMOLOL", "u1")]
    return _kanit(ortam, liste, urun, ["Foomolol"])


@pytest.mark.parametrize(
    ("urun", "kayit", "kardes"),
    [
        ("FOO 25 MG TABLET (30 ADET)", "FOO 50 MG TABLET", True),  # güç farklı
        ("FOO 5 MG/10 MG TABLET", "FOO 5/10 MG TABLET", False),  # yazım farkı
        ("FOO %1 MERHEM", "FOO % 1 KREM", True),  # form farklı
        (
            "FOO 5 MG 30 FILM TABLET",
            "FOO 5 MG FILM KAPLI TABLET",
            False,
        ),  # paket sayısı
        ("FOO 5 MG TABLET", "FOO 5 MG TABLET", False),  # tam eşleşme
    ],
)
def test_kub_kaniti_kardes_guc_ya_da_form_kayitla_tutmuyorsa_isaretlenir(
    ortam, urun, kayit, kardes
):
    k = _marka_form_kanit(ortam, urun, kayit)
    assert k.durum == "esit"  # kardeş KÜB kanıt sayılmaya devam eder
    assert k.kardes is kardes


def test_kub_kaniti_kardes_varsayilani_yanlistir():
    assert KubEvidence(durum="ulasilamadi").kardes is False


def _farkli_tutarli(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    belge("bar", _bolum_2("Foomolol 5 mg"), "u2")
    liste = [
        _kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1"),
        _kayit("BAR 5 MG TABLET", "FOOMOLOL", "u2"),
    ]
    kimlik = _kimlik(
        (1, "FOO 5 MG TABLET", "C07AB99", ["Barmolol"]),
        (2, "BAR 5 MG TABLET", "C07AB99", ["Barmolol"]),
    )
    who = {"adlar": {"C07AB99": "barmolol"}}
    return kimlik, who, liste


def _karar(barkod, sinif):
    return KubMismatchDecision(
        barkod=barkod,
        ad="X",
        sinif=sinif,
        gerekce="g",
        kub_etkin_madde_satiri="Foomolol 5 mg",
    )


def test_denetle_tutarli_ama_kub_farkli_urun_elle_karari_yoksa_tutarsiz_siniflanmamis(
    ortam,
):
    # K71: onaylanana kadar tutarsız; elle tabloda olmayan "farkli" ürün sessizce tutarlı kalmaz
    kimlik, who, liste = _farkli_tutarli(ortam)
    t = denetle(kimlik, who, liste, kub=_kaynak(ortam))
    assert t.sayim["tutarli"] == 0 and t.sayim["tutarsiz"] == 2
    assert {(u.neden, u.kanit) for u in t.tutarsiz} == {
        ("kub_farkli_siniflanmamis", "kub")
    }
    assert [(s.barkod, s.onceki_sinif) for s in t.kub_sonuclari] == [
        (1, "tutarli"),
        (2, "tutarli"),
    ]
    assert t.kub_olcum == {"tutarli": {"farkli": 2}}


def test_denetle_kub_farkli_yalniz_elle_tablosunda_olmayan_urun_siniflanmamis_olur(
    ortam,
):
    kimlik, who, liste = _farkli_tutarli(ortam)
    elle = {1: _karar(1, "normallestirme")}
    t = denetle(kimlik, who, liste, kub=_kaynak(ortam), kub_elle=elle)
    assert (t.sayim["tutarli"], t.sayim["tutarsiz"]) == (1, 1)
    assert [(u.barkod, u.neden) for u in t.tutarsiz] == [
        (2, "kub_farkli_siniflanmamis")
    ]


def test_denetle_kub_farkli_gercek_etken_hatasi_tutarsiz_sayilir_digerleri_tutarli(
    ortam,
):
    kimlik, who, liste = _farkli_tutarli(ortam)
    elle = {1: _karar(1, "gercek_etken_hatasi"), 2: _karar(2, "normallestirme")}
    t = denetle(kimlik, who, liste, kub=_kaynak(ortam), kub_elle=elle)
    assert (t.sayim["tutarsiz"], t.sayim["tutarli"]) == (1, 1)
    u = t.tutarsiz[0]
    assert (u.barkod, u.neden, u.kanit) == (1, "kub_etken_farkli", "kub")
    assert u.kub.kume == ["foomolol"]  # düzeltme önerisi: KÜB etkeni


def test_denetle_kub_elle_karari_kub_yoksa_uygulanmaz():
    kimlik = _kimlik((1, "FOO 5 MG TABLET", "C07AB99", ["Barmolol"]))
    t = denetle(
        kimlik,
        {"adlar": {"C07AB99": "barmolol"}},
        [],
        kub_elle={1: _karar(1, "gercek_etken_hatasi")},
    )
    assert t.sayim["tutarli"] == 1 and t.sayim["tutarsiz"] == 0


def test_denetle_kardes_esit_tutarli_urun_kaydedilir(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol 5 mg"), "u1")
    liste = [_kayit("FOO 50 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik((1, "FOO 25 MG TABLET", "C07AB99", ["Foomolol"]))
    t = denetle(kimlik, {"adlar": {"C07AB99": "foomolol"}}, liste, kub=_kaynak(ortam))
    assert t.sayim["tutarli"] == 1
    assert t.kub_sonuclari[0].kub.kardes is True


def test_denetle_atc_7_karakter_degil_kub_kanit_disi_urunu_denetim_disi_yapar(ortam):
    belge, _ = ortam
    belge("foo", _bolum_2("Foomolol kuru ekstresi 5 mg"), "u1")
    liste = [_kayit("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    kimlik = _kimlik(
        (1, "FOO 5 MG TABLET", "C07", ["Foomolol"]),
        (2, "BAR 5 MG TABLET", "C07", ["Foomolol"]),
    )
    t = denetle(kimlik, {"adlar": {}}, liste, kub=_kaynak(ortam))
    assert t.kub_sonuclari[0].kub.durum == "kanit_disi"
    assert (t.sayim["denetim_disi"], t.sayim["denetlenmedi"]) == (1, 1)
    assert t.denetim_disi[0].neden == "kub_kanit_disi"
