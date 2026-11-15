import shutil
from math import inf
from types import SimpleNamespace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import DrugReading
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase

from .conftest import ROOT, sentetik_ilac_dosyasi

ZORUNLU = (
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_name_mapping.json", "spectrum_table.json",
    "expected_resistance_manual.json",
)  # fmt: skip
# Gerçek ilaclardb satırı: A10BK01 (dapagliflozin) ATC'li ama etken alanı "Flurbiprofen" (K60 tutarsızlığı)
FORZIGA_BARKOD = 8699786092730


@pytest.fixture(scope="module")
def resolver(taban_ornek):
    return IdentityResolver(taban_ornek)


def _coz(resolver, name, dose=None, kez=None):
    return resolver.resolve(DrugReading(ad=name, doz_mg=dose, kez_gun=kez))


def _rule_base(tmp_path, tutarsiz=(), correction=(), denetim_disi=(), ek_atc=()):
    for name in ZORUNLU:
        shutil.copy(ROOT / "rules" / name, tmp_path / name)
    drug = sentetik_ilac_dosyasi(
        tmp_path / "ilac.json",
        tutarsiz=tutarsiz,
        denetim_disi=denetim_disi,
        correction={
            b: {"atc": "A10BK01", "etkenler": ["Dapagliflozin"], "ek_atc": list(ek_atc)}
            for b in correction
        },
    )
    return RuleBase.load(
        tmp_path,
        ROOT / "schemas" / "examples" / "kub.metformin.json",
        ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json",
        drug,
    )


def test_coz_glifor_metformin_a10ba02(resolver):
    c = _coz(resolver, "Glifor", 1000, 2)
    assert (c.etkenler, c.atc, c.bulgular) == (("metformin",), "A10BA02", ())
    assert (c.doz_alt, c.doz_ust) == (2000, 2000)


def test_coz_arveles_deksketoprofen_m01ae17_k54(resolver):
    c = _coz(resolver, "Arveles", 25, 2)
    assert (c.etkenler, c.atc) == (("deksketoprofen trometamol",), "M01AE17")


def test_coz_beloc_sozcuk_oneki_ile_metoprolol(resolver):
    c = _coz(resolver, "Beloc", 50, 1)
    assert c.atc == "C07AB02" and c.etkenler == ("metoprolol tartarat",)


def test_coz_etken_adi_kolsisin_ve_klaritromisin(resolver):
    assert _coz(resolver, "Kolşisin", 0.5, 2).atc == "M04AC01"
    assert _coz(resolver, "Klaritromisin", 500, 2).atc == "J01FA09"


def test_coz_etken_adi_kok_bilinen_kub_etkeninden_bulunur(kimlik_tablosu):
    rule_base = SimpleNamespace(
        ilac_kimlik=kimlik_tablosu,
        kub_ingredients=lambda: frozenset({"verapamil", "metformin"}),
        correction=lambda _: None,
        is_unapproved_inconsistent=lambda _: False,
        is_out_of_audit=lambda _: False,
    )
    c = _coz(IdentityResolver(rule_base), "Metformin")
    assert c.etkenler == ("metformin",) and c.atc == "A10BA02"
    # etken adıyla ATC belirsiz: C08DA01 ve kombinasyon C09BB10
    v = _coz(IdentityResolver(rule_base), "Verapamil", 120, 2)
    assert v.etkenler == () and v.atc is None
    assert v.bulgular[0].kontrol is CheckType.KIMLIK
    assert v.bulgular[0].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_coz_largopen_etken_elle_atc_ile_amoksisilin_j01ca04_k55(resolver):
    c = _coz(resolver, "Largopen", 1000, 2)
    assert (c.etkenler, c.atc, c.bulgular) == (("amoksisilin",), "J01CA04", ())


def test_coz_bilinmeyen_ad_kimlik_bulgusu_doner(resolver):
    c = _coz(resolver, "Zzyxqol")
    assert c.atc is None and c.bulgular[0].kontrol is CheckType.KIMLIK
    assert c.bulgular[0].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_coz_yakin_yazim_cozulmez_bulanik_esleme_yok(resolver):
    assert _coz(resolver, "Glifr").atc is None


def test_coz_doz_yok_urun_gucleri_ve_kez_bir_aralik_verir(resolver):
    c = _coz(resolver, "Neurontin", None, 1)
    assert c.doz_eksik == ("doz_mg",) and 0 < c.doz_alt <= c.doz_ust < inf


def test_coz_kez_yok_ust_sinir_sonsuz_ve_eksik_kez(resolver):
    c = _coz(resolver, "Glifor", 1000, None)
    assert (c.doz_alt, c.doz_ust, c.doz_eksik) == (1000, inf, ("kez_gun",))
    assert c.kimlik.gunluk_doz_mg is None


def test_coz_forziga_duzeltmesiz_tutarsiz_onay_bekler_kimlik_bulgusu(tmp_path):
    c = _coz(
        IdentityResolver(_rule_base(tmp_path, tutarsiz=[FORZIGA_BARKOD])), "Forziga", 10, 1
    )
    assert c.etkenler == () and c.atc is None
    assert c.bulgular[0].kontrol is CheckType.KIMLIK
    assert "K60 onay bekleyen tutarsızlık" in c.bulgular[0].kural


def test_coz_forziga_onayli_duzeltmeyle_dapagliflozin_a10bk01(tmp_path):
    rule_base = _rule_base(tmp_path, tutarsiz=[FORZIGA_BARKOD], correction=[FORZIGA_BARKOD])
    c = _coz(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_coz_forziga_tutarsizlik_dosyasi_yoksa_ilaclardb_degeriyle_cozulur(tmp_path):
    c = _coz(IdentityResolver(_rule_base(tmp_path)), "Forziga", 10, 1)
    assert c.atc == "A10BK01" and c.etkenler == ("flurbiprofen",) and not c.bulgular


# Aynı markanın iki gerçek ürünü (ikisi de Mirabegron, aynı ATC)
UROTREXIN = (8699527030076, 8699527030069)


def test_coz_karisik_marka_tutarsiz_urun_cikarilir_tutarli_urun_cozer(tmp_path):
    rule_base = _rule_base(tmp_path, tutarsiz=[UROTREXIN[0]])
    c = _coz(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


def test_coz_butun_adaylar_tutarsiz_kimlik_bulgusu(tmp_path):
    c = _coz(
        IdentityResolver(_rule_base(tmp_path, tutarsiz=list(UROTREXIN))), "Urotrexin", 50, 1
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
    c = _coz(IdentityResolver(_rule_base(tmp_path, tutarsiz=yanlis)), "Flurbiprofen", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("flurbiprofen",), "A01AD", ())


def test_coz_etken_adi_dapagliflozin_onayli_duzeltmeyle_forziga_bulunur(tmp_path):
    rule_base = _rule_base(tmp_path, tutarsiz=[FORZIGA_BARKOD], correction=[FORZIGA_BARKOD])
    c = _coz(IdentityResolver(rule_base), "Dapagliflozin", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_coz_kombinasyon_urunu_butun_etkenleri_doner(resolver):
    c = _coz(resolver, "Exforge")
    assert len(c.etkenler) == 2 and c.atc == "C09DB01" and not c.bulgular


def test_coz_forziga_denetim_disi_onay_bekler_k64_kimlik_bulgusu(tmp_path):
    rule_base = _rule_base(tmp_path, denetim_disi=[FORZIGA_BARKOD])
    c = _coz(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert c.etkenler == () and c.atc is None
    assert c.bulgular[0].kontrol is CheckType.KIMLIK
    assert "K64 denetim dışı" in c.bulgular[0].kural
    assert "K60" not in c.bulgular[0].kural


def test_coz_forziga_denetim_disi_onayli_duzeltmeyle_geri_alinir(tmp_path):
    rule_base = _rule_base(tmp_path, denetim_disi=[FORZIGA_BARKOD], correction=[FORZIGA_BARKOD])
    c = _coz(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_coz_karisik_marka_denetim_disi_urun_cikarilir_tutarli_urun_cozer(tmp_path):
    rule_base = _rule_base(tmp_path, denetim_disi=[UROTREXIN[0]])
    c = _coz(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


SANOSITA = (
    8699536093703,
    8699536093697,
    8699536093710,
)  # aynı ad, 3 ürün, aynı etken/ATC


def test_coz_k69_adaylarin_yarisindan_fazlasi_tutarsizsa_cozulmez(tmp_path):
    rule_base = _rule_base(tmp_path, tutarsiz=list(SANOSITA[:2]))
    c = _coz(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69 çoğunluk tutarsız" in c.bulgular[0].kural
    assert c.bulgular[0].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_coz_k69_tutarsiz_azinlik_tutarli_cogunlukla_cozulur(tmp_path):
    rule_base = _rule_base(tmp_path, tutarsiz=[SANOSITA[0]])
    c = _coz(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc == "A10BD07" and not c.bulgular


def test_coz_k69_tam_yarisi_tutarsizsa_mevcut_davranis_tutarli_komsu_cozer(tmp_path):
    rule_base = _rule_base(tmp_path, tutarsiz=[UROTREXIN[0]])  # 1 / 2: "fazlası" değil
    c = _coz(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


def test_coz_k69_denetim_disi_urunler_sayima_girmez(tmp_path):
    # 1 tutarsız + 2 denetim dışı (K64): denetim dışılar sayıma girmez; tutarsız ürün çıkınca kalan aday yok,
    # sonuç K60/K64 bulgusudur, K69 çoğunluk gerekçesi değil
    rule_base = _rule_base(tmp_path, tutarsiz=[SANOSITA[0]], denetim_disi=list(SANOSITA[1:]))
    c = _coz(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69" not in c.bulgular[0].kural


# K74: ek_atc ve grup_kodu, gerçek taban (rules/archive/drug_ingredient_correction_approved.json)
def test_atc_kumesi_k74_flexo_etofenamat_m01ag_ve_m02aa06(rule_base):
    assert {"M01AG", "M02AA06"} <= IdentityResolver(rule_base).atc_set("etofenamat")


def test_atc_kumesi_k74_ek_atc_kumeye_eklenir_birincil_atc_degismez(tmp_path):
    rule_base = _rule_base(
        tmp_path,
        tutarsiz=[FORZIGA_BARKOD],
        correction=[FORZIGA_BARKOD],
        ek_atc=["A10BK99"],
    )
    identity = IdentityResolver(rule_base)
    assert identity.atc_set("dapagliflozin") == {"A10BK01", "A10BK99"}
    assert _coz(identity, "Forziga", 10, 1).atc == "A10BK01"


def test_coz_k74_flexo_im_tam_adla_birincil_atc_m01ag(rule_base):
    # "Flexo" tek başına jel/sprey (M02AA06) ile belirsizdir; tam ad IM ürünü seçer
    c = _coz(
        IdentityResolver(rule_base),
        "FLEXO 1 G / 2 ML I.M. ENJEKSIYONLUK COZELTI ICEREN AMPUL (1 AMPUL)",
        1000,
        1,
    )
    assert c.atc == "M01AG" and c.etkenler == ("etofenamat",) and not c.bulgular


def test_coz_k74_grup_kodlu_telmodip_plus_cozulur(rule_base):
    c = _coz(IdentityResolver(rule_base), "Telmodip Plus", 80, 1)
    assert c.atc == "C09DX" and "telmisartan" in c.etkenler and not c.bulgular


def test_coz_k74_tenoretic_c07cb03(rule_base):
    c = _coz(IdentityResolver(rule_base), "Tenoretic", 100, 1)
    assert c.atc == "C07CB03" and c.etkenler == ("atenolol", "klortalidon")


def test_duzeltme_k74_grup_kodu_okunur_ve_araca_davranis_eklemez(rule_base):
    d = rule_base.correction(8697927014498)  # TELMODIP PLUS: C09DX grup kodu
    assert d.grup_kodu is True and d.atc == "C09DX"


# K75: kombinasyon etken adı bileşenlere bölünür; kombinasyon ATC'si tek etkene karışmaz
def test_atc_kumesi_k75_kombinasyon_kodu_tek_etkene_karismaz(rule_base):
    # AMLIPIN 8680199094190: amlodipin + lisinopril, C09BB03
    assert "C09BB03" not in IdentityResolver(rule_base).atc_set("amlodipin")


def test_coz_k75_amlipin_iki_bilesen_koku(rule_base):
    c = _coz(IdentityResolver(rule_base), "Amlipin", 5, 1)
    assert (
        c.etkenler == ("amlodipin besilat", "lisinopril dihidrat")
        and c.atc == "C09BB03"
    )


@pytest.mark.parametrize(
    ("raw", "beklenen"),
    [
        (
            "Amlodipin Besilat/lisinopril Dihidrat",
            ("amlodipin besilat", "lisinopril dihidrat"),
        ),
        ("Empagliflozin / Metformin Hidroklorür", ("empagliflozin", "metformin")),
        ("didrogesteron ve östrojen", ("didrogesteron", "ostrojen")),
        ("a + b", ("a", "b")),
        # "ve" sözcük sınırında bölünür: Veris, Vera gibi sözcük içi/başı "ve" bölmez
        ("Primula Veris L. ve Primula Elatior", ("primula veris l", "primula elatior")),
        ("Veratrin", ("veratrin",)),
    ],
)
def test_kokler_k75_ve_arti_egik_cizgi_sozcuk_sinirinda_boler(rule_base, raw, beklenen):
    assert IdentityResolver(rule_base)._roots(raw) == beklenen


def test_coz_k85_v06_besin_urunu_denetim_disi_k64_kimlik_bulgusu(resolver):
    c = _coz(resolver, "Aptamil AR 400 G")
    assert c.etkenler == () and c.atc is None
    assert "K64 denetim dışı" in c.bulgular[0].kural
