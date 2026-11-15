import json
import shutil
from math import inf
from types import SimpleNamespace

import pytest

from rxlab.arac.kimlik import KimlikCozucu
from rxlab.arac.taban import KuralTabani
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru
from rxlab.sozlesme.okuma import IlacOkumasi

from .conftest import KOK

ZORUNLU = (
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_ad_esleme.json", "spektrum_tablosu.json",
    "beklenen_direnc_elle.json",
)  # fmt: skip
UST = {"kaynak": "test", "kural_surum_tarihi": "2026-11-14", "gecerlilik_son": None}
# Gerçek ilaclardb satırı: A10BK01 (dapagliflozin) ATC'li ama etken alanı "Flurbiprofen" (K60 tutarsızlığı)
FORZIGA_BARKOD = 8699786092730


@pytest.fixture(scope="module")
def cozucu(taban_ornek):
    return KimlikCozucu(taban_ornek)


def _coz(cozucu, ad, doz=None, kez=None):
    return cozucu.coz(IlacOkumasi(ad=ad, doz_mg=doz, kez_gun=kez))


def _taban(tmp_path, tutarsiz=(), duzeltme=(), denetim_disi=(), ek_atc=()):
    for ad in ZORUNLU:
        shutil.copy(KOK / "kural" / ad, tmp_path / ad)
    (tmp_path / "archive").mkdir()
    shutil.copy(KOK / "kural" / "archive" / "ilac_ilaclardb_ham.json", tmp_path / "archive")
    if tutarsiz or denetim_disi:
        belge = {
            "ust": {"tablo": "ilac_tutarlilik", **UST},
            "sayim": {"tutarli": 0, "tutarsiz": len(tutarsiz), "belirsiz": 0, "denetlenmedi": 0},
            "denetlenmedi_nedenleri": {},
            "tutarsiz": [
                {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": ["Flurbiprofen"],
                 "who_adi": "dapagliflozin", "neden": "hic_eslesme"}
                for b in tutarsiz
            ],
            "belirsiz": [],
            "denetim_disi": [
                {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": ["Flurbiprofen"],
                 "who_adi": "grup adi", "neden": "who_adi_grup"}
                for b in denetim_disi
            ],
        }  # fmt: skip
        (tmp_path / "archive" / "ilac_tutarlilik_denetim.json").write_text(
            json.dumps(belge), encoding="utf-8"
        )
    if duzeltme:
        belge = {
            "ust": {"tablo": "ilac_duzeltme_elle", **UST},
            "onay_tarihi": "2026-11-14",
            "duzeltmeler": [
                {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": ["Dapagliflozin"],
                 "ek_atc": list(ek_atc), "gerekce": "test"}
                for b in duzeltme
            ],
        }  # fmt: skip
        (tmp_path / "archive" / "ilac_etken_duzeltme_onayli.json").write_text(
            json.dumps(belge), encoding="utf-8"
        )
    return KuralTabani.yukle(
        tmp_path,
        KOK / "sema" / "ornekler" / "kub.metformin.json",
        KOK / "sema" / "ornekler" / "sinif_etken.ornek.json",
    )


def test_coz_glifor_metformin_a10ba02(cozucu):
    c = _coz(cozucu, "Glifor", 1000, 2)
    assert (c.etkenler, c.atc, c.bulgular) == (("metformin",), "A10BA02", ())
    assert (c.doz_alt, c.doz_ust) == (2000, 2000)


def test_coz_arveles_deksketoprofen_m01ae17_k54(cozucu):
    c = _coz(cozucu, "Arveles", 25, 2)
    assert (c.etkenler, c.atc) == (("deksketoprofen trometamol",), "M01AE17")


def test_coz_beloc_sozcuk_oneki_ile_metoprolol(cozucu):
    c = _coz(cozucu, "Beloc", 50, 1)
    assert c.atc == "C07AB02" and c.etkenler == ("metoprolol tartarat",)


def test_coz_etken_adi_kolsisin_ve_klaritromisin(cozucu):
    assert _coz(cozucu, "Kolşisin", 0.5, 2).atc == "M04AC01"
    assert _coz(cozucu, "Klaritromisin", 500, 2).atc == "J01FA09"


def test_coz_etken_adi_kok_bilinen_kub_etkeninden_bulunur(kimlik_tablosu):
    taban = SimpleNamespace(
        ilac_kimlik=kimlik_tablosu,
        kub_etkenleri=lambda: frozenset({"verapamil", "metformin"}),
        duzeltme=lambda _: None,
        onaysiz_tutarsiz_mi=lambda _: False,
        denetim_disi_mi=lambda _: False,
    )
    c = _coz(KimlikCozucu(taban), "Metformin")
    assert c.etkenler == ("metformin",) and c.atc == "A10BA02"
    # etken adıyla ATC belirsiz: C08DA01 ve kombinasyon C09BB10
    v = _coz(KimlikCozucu(taban), "Verapamil", 120, 2)
    assert v.etkenler == () and v.atc is None
    assert v.bulgular[0].kontrol is KontrolTuru.KIMLIK
    assert v.bulgular[0].eylem_kumesi == [Eylem.KURAL_EKSIK]


def test_coz_largopen_etken_elle_atc_ile_amoksisilin_j01ca04_k55(cozucu):
    c = _coz(cozucu, "Largopen", 1000, 2)
    assert (c.etkenler, c.atc, c.bulgular) == (("amoksisilin",), "J01CA04", ())


def test_coz_bilinmeyen_ad_kimlik_bulgusu_doner(cozucu):
    c = _coz(cozucu, "Zzyxqol")
    assert c.atc is None and c.bulgular[0].kontrol is KontrolTuru.KIMLIK
    assert c.bulgular[0].eylem_kumesi == [Eylem.KURAL_EKSIK]


def test_coz_yakin_yazim_cozulmez_bulanik_esleme_yok(cozucu):
    assert _coz(cozucu, "Glifr").atc is None


def test_coz_doz_yok_urun_gucleri_ve_kez_bir_aralik_verir(cozucu):
    c = _coz(cozucu, "Neurontin", None, 1)
    assert c.doz_eksik == ("doz_mg",) and 0 < c.doz_alt <= c.doz_ust < inf


def test_coz_kez_yok_ust_sinir_sonsuz_ve_eksik_kez(cozucu):
    c = _coz(cozucu, "Glifor", 1000, None)
    assert (c.doz_alt, c.doz_ust, c.doz_eksik) == (1000, inf, ("kez_gun",))
    assert c.kimlik.gunluk_doz_mg is None


def test_coz_forziga_duzeltmesiz_tutarsiz_onay_bekler_kimlik_bulgusu(tmp_path):
    c = _coz(
        KimlikCozucu(_taban(tmp_path, tutarsiz=[FORZIGA_BARKOD])), "Forziga", 10, 1
    )
    assert c.etkenler == () and c.atc is None
    assert c.bulgular[0].kontrol is KontrolTuru.KIMLIK
    assert "K60 onay bekleyen tutarsızlık" in c.bulgular[0].kural


def test_coz_forziga_onayli_duzeltmeyle_dapagliflozin_a10bk01(tmp_path):
    taban = _taban(tmp_path, tutarsiz=[FORZIGA_BARKOD], duzeltme=[FORZIGA_BARKOD])
    c = _coz(KimlikCozucu(taban), "Forziga", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_coz_forziga_tutarsizlik_dosyasi_yoksa_ilaclardb_degeriyle_cozulur(tmp_path):
    c = _coz(KimlikCozucu(_taban(tmp_path)), "Forziga", 10, 1)
    assert c.atc == "A10BK01" and c.etkenler == ("flurbiprofen",) and not c.bulgular


# Aynı markanın iki gerçek ürünü (ikisi de Mirabegron, aynı ATC)
UROTREXIN = (8699527030076, 8699527030069)


def test_coz_karisik_marka_tutarsiz_urun_cikarilir_tutarli_urun_cozer(tmp_path):
    taban = _taban(tmp_path, tutarsiz=[UROTREXIN[0]])
    c = _coz(KimlikCozucu(taban), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


def test_coz_butun_adaylar_tutarsiz_kimlik_bulgusu(tmp_path):
    c = _coz(
        KimlikCozucu(_taban(tmp_path, tutarsiz=list(UROTREXIN))), "Urotrexin", 50, 1
    )
    assert c.atc is None and "K60 onay bekleyen tutarsızlık" in c.bulgular[0].kural


def test_coz_etken_adi_karisik_durumda_tutarsiz_urunler_kanit_sayilmaz(
    tmp_path, kimlik_tablosu
):
    # Flurbiprofen etiketli ürünlerin A10BK01'lileri yanlış etiketli (K60); çıkınca yalnız A01AD kalır
    yanlis = [
        u.barkod
        for u in kimlik_tablosu.urunler
        if u.etkenler == ["Flurbiprofen"] and u.atc == "A10BK01"
    ]
    c = _coz(KimlikCozucu(_taban(tmp_path, tutarsiz=yanlis)), "Flurbiprofen", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("flurbiprofen",), "A01AD", ())


def test_coz_etken_adi_dapagliflozin_onayli_duzeltmeyle_forziga_bulunur(tmp_path):
    taban = _taban(tmp_path, tutarsiz=[FORZIGA_BARKOD], duzeltme=[FORZIGA_BARKOD])
    c = _coz(KimlikCozucu(taban), "Dapagliflozin", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_coz_kombinasyon_urunu_butun_etkenleri_doner(cozucu):
    c = _coz(cozucu, "Exforge")
    assert len(c.etkenler) == 2 and c.atc == "C09DB01" and not c.bulgular


def test_coz_forziga_denetim_disi_onay_bekler_k64_kimlik_bulgusu(tmp_path):
    taban = _taban(tmp_path, denetim_disi=[FORZIGA_BARKOD])
    c = _coz(KimlikCozucu(taban), "Forziga", 10, 1)
    assert c.etkenler == () and c.atc is None
    assert c.bulgular[0].kontrol is KontrolTuru.KIMLIK
    assert "K64 denetim dışı" in c.bulgular[0].kural
    assert "K60" not in c.bulgular[0].kural


def test_coz_forziga_denetim_disi_onayli_duzeltmeyle_geri_alinir(tmp_path):
    taban = _taban(tmp_path, denetim_disi=[FORZIGA_BARKOD], duzeltme=[FORZIGA_BARKOD])
    c = _coz(KimlikCozucu(taban), "Forziga", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_coz_karisik_marka_denetim_disi_urun_cikarilir_tutarli_urun_cozer(tmp_path):
    taban = _taban(tmp_path, denetim_disi=[UROTREXIN[0]])
    c = _coz(KimlikCozucu(taban), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


SANOSITA = (
    8699536093703,
    8699536093697,
    8699536093710,
)  # aynı ad, 3 ürün, aynı etken/ATC


def test_coz_k69_adaylarin_yarisindan_fazlasi_tutarsizsa_cozulmez(tmp_path):
    taban = _taban(tmp_path, tutarsiz=list(SANOSITA[:2]))
    c = _coz(KimlikCozucu(taban), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69 çoğunluk tutarsız" in c.bulgular[0].kural
    assert c.bulgular[0].eylem_kumesi == [Eylem.KURAL_EKSIK]


def test_coz_k69_tutarsiz_azinlik_tutarli_cogunlukla_cozulur(tmp_path):
    taban = _taban(tmp_path, tutarsiz=[SANOSITA[0]])
    c = _coz(KimlikCozucu(taban), "Sanosita Plus Kapli", 50, 1)
    assert c.atc == "A10BD07" and not c.bulgular


def test_coz_k69_tam_yarisi_tutarsizsa_mevcut_davranis_tutarli_komsu_cozer(tmp_path):
    taban = _taban(tmp_path, tutarsiz=[UROTREXIN[0]])  # 1 / 2: "fazlası" değil
    c = _coz(KimlikCozucu(taban), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


def test_coz_k69_denetim_disi_urunler_sayima_girmez(tmp_path):
    # 1 tutarsız + 2 denetim dışı (K64): denetim dışılar sayıma girmez; tutarsız ürün çıkınca kalan aday yok,
    # sonuç K60/K64 bulgusudur, K69 çoğunluk gerekçesi değil
    taban = _taban(tmp_path, tutarsiz=[SANOSITA[0]], denetim_disi=list(SANOSITA[1:]))
    c = _coz(KimlikCozucu(taban), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69" not in c.bulgular[0].kural


# K74: ek_atc ve grup_kodu, gerçek taban (kural/archive/ilac_etken_duzeltme_onayli.json)
def test_atc_kumesi_k74_flexo_etofenamat_m01ag_ve_m02aa06(taban):
    assert {"M01AG", "M02AA06"} <= KimlikCozucu(taban).atc_kumesi("etofenamat")


def test_atc_kumesi_k74_ek_atc_kumeye_eklenir_birincil_atc_degismez(tmp_path):
    taban = _taban(
        tmp_path, tutarsiz=[FORZIGA_BARKOD], duzeltme=[FORZIGA_BARKOD], ek_atc=["A10BK99"]
    )
    kimlik = KimlikCozucu(taban)
    assert kimlik.atc_kumesi("dapagliflozin") == {"A10BK01", "A10BK99"}
    assert _coz(kimlik, "Forziga", 10, 1).atc == "A10BK01"


def test_coz_k74_flexo_im_tam_adla_birincil_atc_m01ag(taban):
    # "Flexo" tek başına jel/sprey (M02AA06) ile belirsizdir; tam ad IM ürünü seçer
    c = _coz(KimlikCozucu(taban), "FLEXO 1 G / 2 ML I.M. ENJEKSIYONLUK COZELTI ICEREN AMPUL (1 AMPUL)", 1000, 1)
    assert c.atc == "M01AG" and c.etkenler == ("etofenamat",) and not c.bulgular


def test_coz_k74_grup_kodlu_telmodip_plus_cozulur(taban):
    c = _coz(KimlikCozucu(taban), "Telmodip Plus", 80, 1)
    assert c.atc == "C09DX" and "telmisartan" in c.etkenler and not c.bulgular


def test_coz_k74_tenoretic_c07cb03(taban):
    c = _coz(KimlikCozucu(taban), "Tenoretic", 100, 1)
    assert c.atc == "C07CB03" and c.etkenler == ("atenolol", "klortalidon")


def test_duzeltme_k74_grup_kodu_okunur_ve_araca_davranis_eklemez(taban):
    d = taban.duzeltme(8697927014498)  # TELMODIP PLUS: C09DX grup kodu
    assert d.grup_kodu is True and d.atc == "C09DX"


# K75: kombinasyon etken adı bileşenlere bölünür; kombinasyon ATC'si tek etkene karışmaz
def test_atc_kumesi_k75_kombinasyon_kodu_tek_etkene_karismaz(taban):
    # AMLIPIN 8680199094190: amlodipin + lisinopril, C09BB03
    assert "C09BB03" not in KimlikCozucu(taban).atc_kumesi("amlodipin")


def test_coz_k75_amlipin_iki_bilesen_koku(taban):
    c = _coz(KimlikCozucu(taban), "Amlipin", 5, 1)
    assert c.etkenler == ("amlodipin besilat", "lisinopril dihidrat") and c.atc == "C09BB03"


@pytest.mark.parametrize(
    ("ham", "beklenen"),
    [
        ("Amlodipin Besilat/lisinopril Dihidrat", ("amlodipin besilat", "lisinopril dihidrat")),
        ("Empagliflozin / Metformin Hidroklorür", ("empagliflozin", "metformin")),
        ("didrogesteron ve östrojen", ("didrogesteron", "ostrojen")),
        ("a + b", ("a", "b")),
        # "ve" sözcük sınırında bölünür: Veris, Vera gibi sözcük içi/başı "ve" bölmez
        ("Primula Veris L. ve Primula Elatior", ("primula veris l", "primula elatior")),
        ("Veratrin", ("veratrin",)),
    ],
)
def test_kokler_k75_ve_arti_egik_cizgi_sozcuk_sinirinda_boler(taban, ham, beklenen):
    assert KimlikCozucu(taban)._kokler(ham) == beklenen


def test_coz_k85_v06_besin_urunu_denetim_disi_k64_kimlik_bulgusu(cozucu):
    c = _coz(cozucu, "Aptamil AR 400 G")
    assert c.etkenler == () and c.atc is None
    assert "K64 denetim dışı" in c.bulgular[0].kural
