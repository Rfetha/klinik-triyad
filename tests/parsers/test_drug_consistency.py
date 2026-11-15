import json
import re
from pathlib import Path

import pytest

from rxlab.contracts.drug_correction import DrugCorrection
from rxlab.parsers.drug_consistency import (
    LETTER_EQUIVALENTS,
    SYSTEMATIC_SPELLING,
    _fold,
    atc_single_component_in_combination,
    audit,
    canonical,
    classify,
    ingredient_dictionary,
    shortcut_name,
    tokens,
    verdict,
)
from rxlab.parsers.titck_match import titck_index, titck_ingredient


@pytest.mark.parametrize(
    ("tr", "en"),
    [
        ("tretinoin", "tretinoine"),  # sonda -in ↔ -ine
        ("pramipeksol", "pramipexole"),  # x ↔ ks, -ol ↔ -ole
        ("asetat", "acetate"),  # c(e) ↔ s
        ("kandesartan", "candesartan"),  # c ↔ k
        ("fenitoin", "phenytoin"),  # ph ↔ f, y ↔ i
        ("tiokolkikosid", "thiocolchicoside"),  # th ↔ t, ch ↔ k
        ("sodyum", "sodium"),  # y ↔ i
        ("kortizon", "cortisone"),  # z ↔ s
        ("amoksisilin", "amoxicillin"),  # çift harf
        ("kuinin", "quinine"),  # q ↔ k
        ("vankomisin", "wankomycin"),  # w ↔ v
    ],
)
def test_kanonik_harf_denkligi_iki_yazimi_esitler(tr, en):
    assert canonical(tr) == canonical(en)


def test_siniflandir_etken_adi_who_adiyla_ayni_tutarli():
    assert classify(["Pramipeksol"], "pramipexole")[0] == "tutarli"
    assert classify(["Deferasiroks"], "deferasirox")[0] == "tutarli"


def test_siniflandir_tuz_eki_atilir():
    assert classify(["Metformin HCl"], "metformin")[0] == "tutarli"


def test_siniflandir_baska_etken_tutarsiz():
    assert classify(["Flurbiprofen"], "dapagliflozin") == ("tutarsiz", "hic_eslesme")


def test_siniflandir_kombinasyonda_eksik_etken_belirsiz():
    assert classify(["metformin"], "metformin and vildagliptin") == (
        "belirsiz",
        "kismi_eslesme",
    )
    assert (
        classify(["vildagliptin", "metformin hcl"], "metformin and vildagliptin")[0]
        == "tutarli"
    )


def test_siniflandir_yakin_yazim_belirsiz():
    assert classify(["Temozolamid"], "temozolomide") == ("belirsiz", "yakin_eslesme")


def test_denetle_denetlenmeyenleri_nedeniyle_ayirir():
    u = lambda atc, et, b: {"barkod": b, "ad": "X", "atc": atc, "etkenler": et}
    identity = {
        "urunler": [
            u("A10BK01", ["Flurbiprofen"], 1),
            u("A10BK01", [], 2),
            u("A10", ["x"], 3),
            u("B01AA01", ["x"], 4),
            u("A10BK01", ["Dapagliflozin"], 5),
        ]
    }
    t = audit(identity, {"adlar": {"A10BK01": "dapagliflozin"}}, [])
    assert t.sayim == {
        "tutarli": 1,
        "tutarsiz": 1,
        "belirsiz": 0,
        "denetim_disi": 0,
        "denetlenmedi": 3,
        "kub_etken": 0,
    }
    assert t.denetlenmedi_nedenleri == {
        "etken_yok": 1,
        "atc_7_karakter_degil": 1,
        "who_adi_yok": 1,
    }
    assert t.tutarsiz[0].barkod == 1


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Sodyum Valproat"], "valproic acid"),
        (["Hiyosin-n-butilbromür"], "butylscopolamine"),
        (["Asetil Salisilik Asit"], "acetylsalicylic acid"),
        (["Kolistimetat Sodyum"], "colistin"),
        (["Nitrogliserin"], "glyceryl trinitrate"),
        (["Penisilin G potasyum"], "benzylpenicillin"),
        (["Epoetin zeta"], "erythropoietin"),
        (["Aktif Kömür"], "medicinal charcoal"),
    ],
)
def test_siniflandir_bilinen_es_anlamli_ad_tutarli(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


@pytest.mark.parametrize(
    "who",
    [
        "various",
        "ordinary salt combinations",
        "contact laxatives in combination",
        "artificial tears and other indifferent preparations",
        "silicones",
    ],
)
def test_siniflandir_who_adi_grup_adiysa_belirsiz(who):
    assert classify(["Parasetamol"], who) == ("belirsiz", "who_adi_grup")


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Metilen Mavisi"], "methylthioninium chloride"),
        (["Hidroksiüre"], "hydroxycarbamide"),
        (["Gliserin"], "glycerol"),
        (["sodyum fusidat"], "fusidic acid"),
        (["Metilergonovin maleat"], "methylergometrine"),
        (["L-triiodotironin sodyum"], "liothyronine sodium"),
        (["Hbs Antikoru"], "hepatitis b immunoglobulin"),
        (["Üre"], "carbamide"),
        (["Penisilin G potasyum"], "benzylpenicillin"),
        (["Penisilin V"], "phenoxymethylpenicillin"),
        (["Faktör Viii"], "coagulation factor viii"),
        (["Vitamin E"], "tocopherol (vit e)"),
        (["Çinko sülfat"], "zinc sulfate"),
        (["Gümüş Sülfadiazin"], "silver sulfadiazine"),
        (["Etinil estradiol", "Drospirenon"], "drospirenone and ethinylestradiol"),
        (["Metil Prednisolon Sodyum Süksinat"], "methylprednisolone"),
        (["Psödoefedrin HCl"], "pseudoephedrine"),
        (["Povidon İyot"], "povidone-iodine"),
        (["Askorbik Asit"], "ascorbic acid"),
        (["Sodyum Klorür"], "sodium chloride"),
        (["Losartan", "Hidroklorotiyazid"], "losartan and diuretics"),
        (["Ampisilin", "Sulbaktam"], "ampicillin and beta-lactamase inhibitor"),
        (["Piperasilin", "Tazobaktam"], "piperacillin and beta-lactamase inhibitor"),
        (["Atenolol", "Klortalidon"], "atenolol and other diuretics"),
        (
            ["Mikonazol Nitrat-triamsinolon Asetonit"],
            "imidazoles/triazoles in combination with corticosteroids",
        ),
        (
            ["izokonazol nitrat", "diflukortolon valerat"],
            "imidazoles/triazoles in combination with corticosteroids",
        ),
        (
            ["tiokonazol", "hidrokortizon asetat"],
            "imidazoles/triazoles in combination with corticosteroids",
        ),
    ],
)
def test_siniflandir_es_anlam_yazim_ve_sinif_sozcuku_tutarli(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Penisilin V"], "benzylpenicillin"),  # G ile V karışmaz
        (["Penisilin G"], "phenoxymethylpenicillin"),
        (["Naproksen"], "dapagliflozin"),
        (["Sodyum Valproat"], "colistin"),
        (["Gliserin"], "methylthioninium"),
        (["Çinko sülfat"], "magnesium sulfate"),
        (["Zoledronik asit"], "alendronic acid"),  # "asit" tek başına eşleştirmez
        (["Aktif Kömür"], "medicinal paraffin"),  # "medicinal" tek başına eşleştirmez
        (["Vitamin C"], "tocopherol (vit e)"),
    ],
)
def test_siniflandir_gercek_tutarsizlik_tutarsiz_kalir(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarsiz"


def test_siniflandir_imidazol_kortikosteroid_sinifinda_uye_olmayan_belirsiz():
    who = "imidazoles/triazoles in combination with corticosteroids"
    assert classify(["Flukonazol", "Triamsinolon"], who)[0] == "belirsiz"
    assert classify(["Mikonazol", "Parasetamol"], who)[0] != "tutarli"


@pytest.mark.parametrize(
    ("tr", "en"),
    [
        ("klorur", "chloride"),
        ("ketiapin", "quetiapine"),
        ("rasajilin", "rasagiline"),
        ("alendronat", "alendronic"),
        ("lantanyum", "lanthanum"),
    ],
)
def test_kanonik_yeni_harf_denklikleri(tr, en):
    assert canonical(tr) == canonical(en)


def test_siniflandir_tuz_sozcugu_adin_kendisiyse_atilmaz():
    assert classify(["Sodyum Klorür"], "sodium chloride")[0] == "tutarli"


def test_siniflandir_icerik_sozcuksuz_who_adi_grup_sayilir():
    assert classify(["Parasetamol"], "combinations") == ("belirsiz", "who_adi_grup")


def test_denetle_grup_adi_denetim_disi_listesine_yazilir():
    identity = {
        "urunler": [
            {"barkod": 1, "ad": "X", "atc": "A01AD11", "etkenler": ["Benzidamin"]}
        ]
    }
    t = audit(identity, {"adlar": {"A01AD11": "various"}}, [])
    assert t.sayim["denetim_disi"] == 1
    assert t.denetim_disi[0].barkod == 1
    assert t.denetim_disi[0].neden == "who_adi_grup"
    assert t.belirsiz == [] and t.tutarsiz == []


TITCK = [
    {"name": "DAPRENZA 10 MG FİLM TABLET", "element": "DAPAGLİFLOZİN"},
    {"name": "ALEVE 220 MG FİLM TABLET", "element": "NAPROKSEN SODYUM"},
    {"name": "KARDORITM 10 MG TABLET", "element": "BİSOPROLOL FUMARAT"},
    {"name": "KARDORITM PLUS 10 MG TABLET", "element": "BİSOPROLOL, HCTZ"},
]


def test_titck_etken_adim_tam():
    assert titck_ingredient("DAPRENZA 10 MG FILM TABLET", titck_index(TITCK)) == (
        "DAPAGLİFLOZİN",
        "tam",
    )


def test_titck_etken_adim_onek_parantezden_once():
    name = "DAPRENZA 10 MG FILM TABLET (28 TABLET)"
    assert titck_ingredient(name, titck_index(TITCK)) == ("DAPAGLİFLOZİN", "onek")


def test_titck_etken_adim_marka_form_fazladan_alfabetik_sozcuk_form_olabilir():
    # KARDORITM PLUS adaya ad dışı sözcük (PLUS) katar; düz form seçilir
    assert titck_ingredient("KARDORITM 5 MG 30 TABLET", titck_index(TITCK)) == (
        "BİSOPROLOL FUMARAT",
        "marka_form",
    )
    assert titck_ingredient("ALEVE 220 MG 20 FILM TABLET", titck_index(TITCK)) == (
        "NAPROKSEN SODYUM",
        "marka_form",
    )


@pytest.mark.parametrize(
    ("name", "items"),
    [
        ("SUDAFED PLUS 60 MG TABLET", [("SUDAFED 60 MG TABLET", "PSÖDOEFEDRIN")]),
        (
            "KLAVUNAT FORT 100 ML SUSPANSIYON",
            [("KLAVUNAT 625 MG FILM KAPLI TABLET", "AMOKSISILIN")],
        ),
        (
            "MOXICUM 400 MG/250 ML IV INFUZYON",
            [("MOXICUM 400 MG FILM KAPLI TABLET", "MOKSIFLOKSASIN")],
        ),
    ],
)
def test_titck_etken_marka_form_urundeki_ayirt_edici_sozcuk_adayda_yoksa_marka_adimina_duser(
    name, items
):
    records = [{"name": n, "element": e} for n, e in items]
    assert titck_ingredient(name, titck_index(records))[1] == "marka"


def test_titck_etken_marka_form_urunde_yalniz_form_ve_doz_fazlaysa_korunur():
    records = [{"name": "FOO 5 MG FILM TABLET", "element": "X"}]
    assert titck_ingredient("FOO 5 MG 30 FILM KAPLI TABLET", titck_index(records)) == (
        "X",
        "marka_form",
    )


def test_titck_etken_adim_marka_ikinci_sozcuk():
    items = [
        {"name": "FOO BAR PLUS JEL", "element": "X"},
        {"name": "FOO BAZ PLUS JEL", "element": "Y"},
    ]
    assert titck_ingredient("FOO BAR 5 MG", titck_index(items)) == ("X", "marka_ikinci")


def test_titck_etken_adim_yalniz_marka_tek_etkenliyse_zayif_kanit():
    items = [
        {"name": "FOO PLUS JEL", "element": "X"},
        {"name": "FOO KREM DUO", "element": "X"},
    ]
    assert titck_ingredient("FOO 5 MG", titck_index(items)) == ("X", "marka")


def test_titck_etken_ayni_markanin_farkli_etkeni_ve_form_ayirmaz_sonuc_vermez():
    items = [
        {"name": "FOO PLUS JEL", "element": "X"},
        {"name": "FOO DUO KREM", "element": "Y"},
    ]
    assert titck_ingredient("FOO 5 MG", titck_index(items)) is None


def test_titck_etken_bilinmeyen_marka_none():
    assert titck_ingredient("YOKILAC 5 MG", titck_index(TITCK)) is None


def test_karar_titck_etken_celisiyorsa_tutarsiz():
    assert verdict(["Flurbiprofen"], "dapagliflozin", ["DAPAGLİFLOZİN"]) == (
        "tutarsiz",
        "etken_titck_ile_celisiyor",
        "titck",
    )


def test_karar_grup_adinda_titck_yoksa_denetim_disi():
    assert verdict(["Benzidamin"], "various", None) == (
        "denetim_disi",
        "who_adi_grup",
        "yok",
    )


def test_karar_eslenik_who_adi_titck_ile_tutarli():
    # "Mukopolisakkarit" ↔ "organo-heparinoid" eşanlamlı değil; TİTCK da WHO'ya uymaz: ATC şüpheli
    assert verdict(["Prednasinolon"], "desonide", ["PREDNASİNOLON"]) == (
        "tutarsiz",
        "atc_etken_titck_ile_celisiyor",
        "titck",
    )


def test_karar_yakin_yazim_titck_dogrularsa_tutarli():
    assert verdict(["Temozolamid"], "temozolomide", ["TEMOZOLOMİD"]) == (
        "tutarli",
        "",
        "titck",
    )


def test_karar_titck_yoksa_yakin_yazim_belirsiz_kalir():
    assert verdict(["Temozolamid"], "temozolomide", None) == (
        "belirsiz",
        "yakin_eslesme",
        "who",
    )


def test_karar_who_tutarliysa_titck_bakilmaz():
    assert verdict(["Dapagliflozin"], "dapagliflozin", ["BAŞKA"]) == (
        "tutarli",
        "",
        "who",
    )


def test_siniflandir_tuz_adlari_farkliysa_tutarli_degil():
    assert classify(["Sodyum Klorür"], "potassium chloride")[0] != "tutarli"


# Tur 3: yakın yazım kanıt değildir (aynı sınıftan farklı etkenler)
@pytest.mark.parametrize(
    ("ingredients", "who", "titck"),
    [
        (["Empagliflozin"], "dapagliflozin", ["EMPAGLİFLOZİN"]),
        (["Losartan potasyum"], "valsartan", ["LOSARTAN POTASYUM"]),
        (
            ["Dapagliflozin"],
            "sodium-glucose co-transporter 2 (sglt2) inhibitors, in combination",
            ["EMPAGLİFLOZİN"],
        ),
        (["Sitagliptin"], "linagliptin", ["SİTAGLİPTİN"]),
        (["Prednisolon"], "methylprednisolone", ["PREDNİSOLON"]),
    ],
)
def test_karar_yakin_yazim_tek_basina_tutarli_degil(ingredients, who, titck):
    assert verdict(ingredients, who, titck)[0] != "tutarli"


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Esomeprazol", "omeprazole"),
        ("Levosetirizin", "cetirizine"),
        ("Deksketoprofen", "ketoprofen"),
    ],
)
def test_siniflandir_enantiyomer_ve_farkli_inn_birlesmez(a, b):
    assert classify([a], b)[0] != "tutarli"
    assert classify([b], a)[0] != "tutarli"


def test_karar_yalniz_marka_adimi_tutarsizi_who_zaten_kanitlar():
    assert verdict(["Flurbiprofen"], "dapagliflozin", ["DAPAGLİFLOZİN"], "marka") == (
        "tutarsiz",
        "hic_eslesme",
        "who",
    )


def test_karar_yalniz_marka_adimi_titck_kanitiyla_karar_vermez():
    args = (["Metformin"], "metformin and vildagliptin", ["METFORMİN", "VİLDAGLİPTİN"])
    assert verdict(*args, "marka") == ("belirsiz", "titck_yalniz_marka_eslemesi", "titck")
    assert verdict(*args, "tam") == ("tutarli", "", "titck")
    assert verdict(["Benzidamin"], "various", ["BENZİDAMİN"], "marka")[0] == "belirsiz"


def test_karar_grup_adi_titck_uyumlu_atc_dogrulanmadi_denetim_disi():
    assert verdict(["Benzidamin"], "various", ["BENZİDAMİN HCL"], "tam") == (
        "denetim_disi",
        "who_adi_grup_titck_uyumlu",
        "titck",
    )


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Telmisartan"], "telmisartan and diuretics"),
        (["Amoksisilin"], "amoxicillin and beta-lactamase inhibitor"),
        (["Benzatin penisilin"], "benzylpenicillin"),
    ],
)
def test_siniflandir_kombinasyon_ortagi_urunde_yoksa_tutarli_degil(ingredients, who):
    assert classify(ingredients, who)[0] != "tutarli"


def test_siniflandir_benzatin_who_adinda_varsa_tutarli():
    assert (
        classify(["Benzatin penisilin"], "benzathine benzylpenicillin")[0]
        == "tutarli"
    )


def test_atc_who_ayni_dorduncu_duzeyde_farkli_tek_madde_kodlari_uyumsuz():
    import json
    from itertools import combinations
    from pathlib import Path

    names = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["adlar"]
    dictionary = ingredient_dictionary(names)
    tek = {
        k: v
        for k, v in names.items()
        if len(k) == 7 and not re.search(r" and |,|combination|/|various", v)
    }
    gruplar: dict[str, list[str]] = {}
    for k in tek:
        gruplar.setdefault(k[:5], []).append(k)
    cift = compatible = 0
    bad = []
    for codes in gruplar.values():
        for x, y in combinations(codes, 2):
            if tokens(tek[x]) == tokens(tek[y]):
                continue  # yalnız tuz/ester farkı: aynı etkin kısım (ferrous fumarate/sulfate)
            for a, b in ((x, y), (y, x)):
                cift += 1
                s = classify([tek[a]], tek[b], dictionary)
                k = verdict([tek[a]], tek[b], [tek[a].upper()], "tam", dictionary)
                if s[0] == "tutarli" or k[0] == "tutarli":
                    compatible += 1
                    bad.append((tek[a], tek[b], s, k))
    assert cift  # veri boş değil
    # yakın yazım kanıt değil: tutarli sonucu 0; yakin_eslesme yalnız belirsiz
    assert compatible == 0, bad[:10]


def test_siniflandir_kolsisin_colchicine_tutarli_ama_yakin_yazim_kanit_degil():
    assert classify(["Kolşisin"], "colchicine") == ("tutarli", "")
    assert classify(["Temozolamid"], "temozolomide") == ("belirsiz", "yakin_eslesme")


# Tur 4: sınıf sözcüğünü karşılayan ortak etken WHO ATC'de o sınıfta olmalı
@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Losartan", "Amlodipin"], "losartan and diuretics"),  # amlodipin C08CA01
        (["Hidrokortizon", "Asiklovir"], "hydrocortisone and antibiotics"),  # J05AB01
        (["Atenolol", "Klortalidon"], "atenolol and thiazides"),  # C03BA: tiyazit değil
        (["Amoksisilin", "Sefaklor"], "amoxicillin and beta-lactamase inhibitor"),
        (["Levodopa", "Entakapon"], "levodopa and decarboxylase inhibitor"),
    ],
)
def test_siniflandir_sinif_ortagi_who_atc_sinifinda_degilse_tutarli_degil(
    ingredients, who
):
    assert classify(ingredients, who)[0] == "belirsiz"


def test_karar_herpazon_asiklovir_antibiyotik_yerine_gecmez_fusidik_asit_gecer():
    own = ["hydrocortisone and antibiotics"]
    assert (
        verdict(
            own,
            "hydrocortisone and antibiotics",
            ["ASİKLOVİR", "HİDROKORTİZON"],
            "tam",
        )[0]
        == "belirsiz"
    )
    assert (
        verdict(
            own,
            "hydrocortisone and antibiotics",
            ["FUSİDİK ASİT", "HİDROKORTİZON"],
            "tam",
        )[0]
        == "tutarli"
    )


def test_karar_omegaven_balik_yagi_epa_dha_ayni_ilac_tutarsiz_degil():
    titck = [
        "EIKOZAPENTAENOIK ASIT (EPA)",
        "DOKOZAHEKZAENOIK ASIT (DHA)",
        "DL-α-TOKOFEROL",
        "GLISEROL",
    ]
    assert (
        verdict(["Balik Yagi"], "fat emulsions", titck, "marka_ikinci")[0] == "belirsiz"
    )


def test_karar_polietilen_glikol_3350_makrogol_kombinasyonu_tutarli_ilgisiz_etken_tutarsiz():
    # K82: INN macrogol = polietilen glikol (WHO A06AD65 "macrogol, combinations")
    assert (
        verdict(["polietilen glikol 3350"], "macrogol, combinations", None)[0]
        == "tutarli"
    )
    assert verdict(["Metformin"], "macrogol, combinations", None)[0] == "tutarsiz"


# Tur 4: sistematik yazım farkları (son d↔t, çoğul -s, Türkçe iyelik, ö↔e)
@pytest.mark.parametrize(
    ("tr", "en"),
    [
        ("oksit", "oxide"),  # magnezyum oksit ↔ magnesium oxide
        ("pemetrekset", "pemetrexed"),
        ("apalutamit", "apalutamide"),
        ("imunoglobulini", "immunoglobulins"),  # iyelik ↔ çoğul
        ("faktoru", "factor"),
        ("virusu", "virus"),
        ("toksoidi", "toxoid"),
        ("kompleksi", "complexes"),
        ("fibrinogeni", "fibrinogen"),
        ("multivitamin", "multivitamins"),
        ("ostradiol", "estradiol"),  # östradiol: ö→o katlanır
        ("ostriol", "estriol"),
    ],
)
def test_kanonik_sistematik_yazim_farki_esitler(tr, en):
    assert canonical(tr) == canonical(en)


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Magnezyum Oksit"], "magnesium oxide"),
        (["Pemetrekset"], "pemetrexed"),
        (["Östradiol"], "estradiol"),
        (
            ["Insan immünoglobulini"],
            "immunoglobulins, normal human, for intravascular adm.",
        ),
    ],
)
def test_siniflandir_sistematik_yazim_farki_tutarli(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        # Kalekalsiferol ve Imikimod K90'da (K88 onayı) onaylı sinonim oldu
        (["Fampiridin"], "fampridine"),  # gerçek yazım hatası (veri düzeltmesi)
        (["Temozolamid"], "temozolomide"),
        (["Levotiroksin"], "thyroxine"),  # farklı madde
        (["Trokserutin"], "oxerutin"),
    ],
)
def test_siniflandir_yazim_hatasi_ve_farkli_madde_tutarli_degil(ingredients, who):
    assert classify(ingredients, who)[0] != "tutarli"


def _eski_kanonik(word):
    # sistematik kurallardan ÖNCEKİ biçim: yeni çakışmayı ölçmek için
    for pattern, instead in LETTER_EQUIVALENTS:
        word = re.sub(pattern, instead, word)
    return word


def test_sistematik_yazim_who_sozcuk_dagarciginda_farkli_inn_birlestirmez():
    import json
    from pathlib import Path

    names = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["adlar"]
    words = {s for name in names.values() for s in re.findall(r"[a-z]+", name)}
    new: dict[str, set[str]] = {}
    for s in words:
        new.setdefault(canonical(s), set()).add(s)
    birlesen = [k for k in new.values() if len({_eski_kanonik(x) for x in k}) > 1]
    # WHO'nun kendi tekil/çoğul yazımı dışında yeni çakışma yok
    assert birlesen == [{"immunoglobulin", "immunoglobulins"}] or birlesen == []


def test_sistematik_yazim_kurallari_konumludur():
    assert all(
        d.endswith("$") or d.startswith("^") or "$" in d for d, _ in SYSTEMATIC_SPELLING
    )


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Tetanos Toksoidi"], "tetanus toxoid"),
        (["Tetanoz Toksoid"], "tetanus toxoid"),
        (["Hepatit B Yüzey Antijeni"], "hepatitis b, purified antigen"),
        (["Difteri Toksoidi"], "diphtheria toxoid"),
        (["Koryonik Gonadotropin"], "chorionic gonadotrophin"),
        (["Fero Sülfat"], "ferrous sulfate"),
        (["Hidroksietil Nişasta"], "hydroxyethylstarch"),
        (["İmünglobülini"], "immunoglobulins, normal human, for intravascular adm."),
        (
            ["Normal İnsan Immünglobülini"],
            "immunoglobulins, normal human, for intravascular adm.",
        ),
        (["Klorfeniramin Maleat"], "chlorphenamine"),
    ],
)
def test_siniflandir_kaynakli_es_anlam_tur4_tutarli(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


def test_denetle_atc_tamamlama_onerisi_sinifi_degistirmez():
    identity = {
        "urunler": [
            {"barkod": 1, "ad": "X", "atc": "A10B", "etkenler": ["Dapagliflozin"]}
        ]
    }
    t = audit(identity, {"adlar": {"A10BK01": "dapagliflozin"}}, [])
    assert t.sayim["denetlenmedi"] == 1 and t.sayim["tutarli"] == 0
    assert [(o.durum, list(o.kodlar)) for o in t.atc_onerileri] == [
        ("tek_kod", ["A10BK01"])
    ]


# Tur 5: K68 sınıf üyeliği (klavulanik asit, benserazid)
@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (
            ["Amoksisilin", "Klavulanik Asit"],
            "amoxicillin and beta-lactamase inhibitor",
        ),
        (
            ["Amoksisilin Trihidrat", "Potasyum Klavulanat"],
            "amoxicillin and beta-lactamase inhibitor",
        ),
        (
            ["Levodopa", "Benserazid Hidroklorür"],
            "levodopa and decarboxylase inhibitor",
        ),
    ],
)
def test_siniflandir_k68_sinif_uyesi_tutarli(ingredients, who):
    assert classify(ingredients, who) == ("tutarli", "")


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        # sınıf üyeliği yalnız kendi WHO sınıfı için: ampisilin ≠ amoksisilin
        (["Amoksisilin", "Klavulanik Asit"], "ampicillin and beta-lactamase inhibitor"),
        # klavulanik asit dekarboksilaz inhibitörü değildir
        (["Levodopa", "Klavulanik Asit"], "levodopa and decarboxylase inhibitor"),
        (["Amoksisilin", "Benserazid"], "amoxicillin and beta-lactamase inhibitor"),
        (["Levodopa", "Entakapon"], "levodopa and decarboxylase inhibitor"),
    ],
)
def test_siniflandir_k68_sinif_uyeligi_baska_sinifa_gecmez(ingredients, who):
    assert classify(ingredients, who)[0] != "tutarli"


# Tur 5: K68 INN ↔ USAN/BAN eşanlamları
@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Pramoksin Hidroklorür"], "pramocaine"),
        (["Pramokain"], "pramocaine"),
        (["Nitrofurazon"], "nitrofural"),
        (["Nitrofural"], "nitrofural"),
        (["Klorfenamin"], "chlorphenamine"),
        (["Klorfeniramin Maleat"], "chlorphenamine"),
        (["Tetrahidrozolin HCl"], "tetryzoline"),
        (["Meklizin Dihidroklorür"], "meclozine"),
        (["Gadoksetat Disodyum"], "gadoxetic acid"),
    ],
)
def test_siniflandir_k68_inn_usan_ad_cifti_tutarli(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


def test_jetonlar_k68_klorfenamin_ve_klorfeniramin_ayni_madde():
    assert (
        tokens("Klorfenamin")
        == tokens("Klorfeniramin")
        == tokens("chlorphenamine")
    )


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Nitrofurantoin"], "nitrofural"),  # farklı madde, benzer yazım
        (["Pramipeksol"], "pramocaine"),
        (["Meklizin"], "meclofenoxate"),
        (["Tetrahidrozolin"], "xylometazoline"),
        (["Klorfenamin"], "chlorpromazine"),
    ],
)
def test_siniflandir_k68_benzer_yazimli_farkli_madde_tutarli_degil(ingredients, who):
    assert classify(ingredients, who)[0] != "tutarli"


# Tur 5: K67 yöntem kısayolu çıktıda görünür
def test_kisayol_adi_kolistimetat_isaretlenir_digerleri_yok():
    assert shortcut_name(["Kolistimetat Sodyum"]) == "kolistimetat"
    assert shortcut_name(["Kolistin Sülfat"]) is None
    assert shortcut_name(["Amoksisilin"]) is None


def test_denetle_kisayola_dayanan_urun_ayri_anahtarla_ve_barkodla_listelenir():
    u = lambda b, et: {"barkod": b, "ad": "X", "atc": "J01XB01", "etkenler": et}
    identity = {"urunler": [u(1, ["Kolistimetat Sodyum"]), u(2, ["Kolistin"])]}
    t = audit(identity, {"adlar": {"J01XB01": "colistin"}}, [])
    assert t.sayim["tutarli"] == 2
    assert t.tutarli_kanit == {"kisayol:kolistimetat": 1, "who": 1}
    assert t.kisayola_dayanan == {"kolistimetat": [1]}


# Tur 5: son [ie]d → t yalnız kapalı kök listesinde
@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("nitrit", "nitrid"),
        ("sulfit", "sulfid"),
        ("klorit", "klorid"),
        ("amid", "amit"),
        ("selenit", "selenid"),
        ("bromit", "bromid"),
    ],
)
def test_kanonik_son_d_t_kapali_listede_olmayan_ciftler_ayri_kalir(a, b):
    assert canonical(a) != canonical(b)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("oksid", "oksit"),
        ("pemetreksed", "pemetrekset"),
        ("apalutamid", "apalutamit"),
        ("polisakkarid", "polisakkarit"),
        ("asetonid", "asetonit"),
        ("furosemid", "furosemit"),
        ("isosorbid", "isosorbit"),
        ("sennosid", "sennozit"),
        ("hidroklorotiyazid", "hidroklorotiyazit"),
        ("tiyokolsikosid", "tiyokolsikosit"),
    ],
)
def test_kanonik_son_d_t_gerekli_koklerde_esitler(a, b):
    assert canonical(a) == canonical(b)


def _sozcuk_dagarcigi():
    """(WHO sözcükleri, ilaclardb + TİTCK sözcükleri); TİTCK listesi git dışıdır, yoksa atlanır."""
    who = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["adlar"]
    identity = json.loads(Path("rules/archive/drug_ilaclardb_raw.json").read_text(encoding="utf-8"))
    texts = [e for u in identity["urunler"] for e in u["etkenler"]]
    path = Path("sources/kub/titck_liste/liste.json")
    if path.exists():
        texts += [
            k["element"] for k in json.loads(path.read_text(encoding="utf-8"))["data"]
        ]
    ayir = lambda ms: {s for m in ms for s in _fold(m).split()}
    return ayir(who.values()), ayir(texts)


def _kenar_farki(a, b):
    ortak_bas = next(
        (i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))
    )
    a, b = a[ortak_bas:], b[ortak_bas:]
    ortak_son = next(
        (i for i, (x, y) in enumerate(zip(a[::-1], b[::-1])) if x != y),
        min(len(a), len(b)),
    )
    return max(len(a), len(b)) - ortak_son


def test_sistematik_yazim_who_ilaclardb_titck_dagarciginda_cakisma_yok():
    who, diger = _sozcuk_dagarcigi()
    gruplar: dict[str, set[str]] = {}
    for s in who | diger:
        gruplar.setdefault(canonical(s), set()).add(s)
    birlesen = [g for g in gruplar.values() if len({_eski_kanonik(x) for x in g}) > 1]
    # aynı kanonik gruptaki iki farklı WHO sözcüğü: biri tekil/çoğul olmadıkça aynı madde değil
    who_cakisan = [
        sorted(x for x in g if x in who)
        for g in birlesen
        if len({_eski_kanonik(x) for x in g if x in who}) > 1
    ]
    assert who_cakisan in ([], [["immunoglobulin", "immunoglobulins"]])
    # birleşme yalnız sözcük başı/sonunda: sözcük ortasında fark birleşmez
    for g in birlesen:
        siniflar = sorted({_eski_kanonik(x) for x in g})
        assert all(_kenar_farki(siniflar[0], x) <= 2 for x in siniflar[1:]), g


# Tur 5: marka_form ayırt edici sözcükler: uygulama yolu yazımları, harf+rakam sözcükleri, simetri
def _marka_adim(name, candidate):
    record = [{"name": candidate, "element": "X"}]
    return titck_ingredient(name, titck_index(record))[1]


@pytest.mark.parametrize(
    "name",
    [
        "TESTX IM/IV 750 MG 1 FLAKON",
        "TESTX I.V. 500 MG FLAKON",
        "TESTX I.M. 500 MG FLAKON",
        "TESTX S.C. 500 MG FLAKON",
        "TESTX IM / IV 500 MG FLAKON",
        "TESTX B12 500 MG FILM TABLET",
        "TESTX D3 500 MG FILM TABLET",
    ],
)
def test_titck_etken_marka_form_yol_ve_harf_rakam_sozcugu_adayda_yoksa_marka(name):
    assert _marka_adim(name, "TESTX 500 MG FILM KAPLI TABLET") == "marka"


@pytest.mark.parametrize(
    "candidate",
    [
        "TESTX IM ENJEKSIYONLUK COZELTI 500 MG",
        "TESTX I.V. 500 MG FLAKON",
        "TESTX B12 500 MG FILM TABLET",
    ],
)
def test_titck_etken_marka_form_adayda_fazladan_yol_ve_harf_rakam_sozcugu_marka(candidate):
    assert _marka_adim("TESTX 500 MG 28 TABLET", candidate) == "marka"


@pytest.mark.parametrize(
    ("name", "candidate"),
    [
        ("TESTX I.V. 500 MG FLAKON", "TESTX IV 500 MG 1 FLAKON"),
        ("AKSEF IM/IV 750 MG 1 FLAKON", "AKSEF IM IV 750 MG FLAKON"),
        ("TESTX B12 250 MG FILM TABLET", "TESTX B12 250 MG FILM KAPLI TABLET"),
    ],
)
def test_titck_etken_marka_form_ayni_yol_ve_harf_rakam_sozcugu_eslesir(name, candidate):
    assert _marka_adim(name, candidate) == "marka_form"


def test_denetle_who_grup_kodu_gecerli_atc_onerisinde_isaretlenir():
    identity = {
        "urunler": [{"barkod": 1, "ad": "X", "atc": "B03AC", "etkenler": ["Demir"]}]
    }
    who = {"adlar": {}, "grup_adlari": {"B03AC": "iron, parenteral preparations"}}
    t = audit(identity, who, [])
    assert [(o.durum, o.grup_adi) for o in t.atc_onerileri] == [
        ("who_grup_kodu_gecerli", "iron, parenteral preparations")
    ]


# K74: karbidopa dekarboksilaz inhibitörü; ön-ilaç adları yöntem kısayolu
def test_siniflandir_k74_karbidopa_dekarboksilaz_inhibitoru_uyesi_tutarli():
    who = "levodopa and decarboxylase inhibitor"
    assert classify(["Levodopa", "Karbidopa"], who) == ("tutarli", "")
    assert classify(["Levodopa", "Klavulanik Asit"], who)[0] != "tutarli"


@pytest.mark.parametrize(
    ("ingredients", "who", "shortcut"),
    [
        (["Fosaprepitant Dimeglumin"], "aprepitant", "fosaprepitant"),
        (["Mikofenolat Mofetil"], "mycophenolic acid", "mikofenolat mofetil"),
    ],
)
def test_siniflandir_k74_on_ilac_kisayolu_tutarli_ve_isaretlenir(
    ingredients, who, shortcut
):
    assert classify(ingredients, who) == ("tutarli", "")
    assert shortcut_name(ingredients) == shortcut


def test_siniflandir_k74_on_ilac_kisayolu_aktif_formu_ve_baska_etkeni_etkilemez():
    assert shortcut_name(["Aprepitant"]) is None
    assert shortcut_name(["Mikofenolik Asit"]) is None
    assert classify(["Mikofenolik Asit"], "mycophenolic acid") == ("tutarli", "")
    assert classify(["Fosaprepitant"], "ondansetron")[0] != "tutarli"


def test_kub_kaynagi_ayni_url_birden_cok_manifestte_cakismaz(tmp_path):
    from rxlab.parsers.kub_evidence import KubSource

    for name, documents in {
        "a.json": [{"url": "u1", "dosya": "x/d1.pdf"}],
        "b.json": [
            {"url": "u1", "dosya": "x/d1.pdf"},
            {"url": "u2", "dosya": "d2.pdf"},
        ],
    }.items():
        (tmp_path / name).write_text(
            json.dumps({"indirilen": documents}), encoding="utf-8"
        )
    source = KubSource([tmp_path / "a.json", tmp_path / "b.json"], tmp_path)
    assert source._dosya == {"u1": "d1.txt", "u2": "d2.txt"}


def test_denetle_ilac_olmayan_atc_7_karakter_olmasa_da_denetim_disi():
    u = lambda atc, b: {"barkod": b, "ad": "X", "atc": atc, "etkenler": ["y"]}
    identity = {"urunler": [u("V07AY", 1), u("V04CL", 2), u("V07", 3)]}
    t = audit(identity, {"adlar": {}, "grup_adlari": {"V04CL": "tests"}}, [])
    assert (t.sayim["denetim_disi"], t.sayim["denetlenmedi"]) == (2, 1)
    assert {r.neden for r in t.denetim_disi} == {"ilac_degil"}
    assert t.denetlenmedi_nedenleri == {"atc_7_karakter_degil": 1}


def test_denetle_k85_v06_besin_urunu_ilac_degil_ilac_atc_si_etkilenmez():
    u = lambda atc, b: {"barkod": b, "ad": "X", "atc": atc, "etkenler": ["y"]}
    identity = {"urunler": [u("V06D", 1), u("V06DF", 2), u("M01AE", 3)]}
    t = audit(identity, {"adlar": {}, "grup_adlari": {}}, [])
    assert (t.sayim["denetim_disi"], t.sayim["denetlenmedi"]) == (2, 1)
    assert {(r.barkod, r.neden) for r in t.denetim_disi} == {
        (1, "ilac_degil"),
        (2, "ilac_degil"),
    }


# K90: bağımsız doğrulanmış TR↔WHO sinonim çiftleri (etkenler, WHO adı, TİTCK etkenleri)
@pytest.mark.parametrize(
    ("ingredients", "who", "titck"),
    [
        (["Kurutulmuş Hedera Helix L. Yaprak Ekstresi (4-8:1)"], "hederae helicis folium", []),
        (["Imikimod"], "imiquimod", []),
        (["L-triiodotironin sodyum(T3)", "L-tiroksin sodyum(T4)"], "combinations of levothyroxine and liothyronine", []),
        (["Ramisirumab"], "ramucirumab", []),
        (["Daunorubusin Hidroklorür"], "daunorubicin", []),
        (["Deksmetomidin Hidroklorür"], "dexmedetomidine", []),
        (["Demir proteinsüksinilat"], "ferric proteinsuccinylate", []),
        (["Florometalon Asetat"], "fluorometholone", []),
        (["Alendronat Monosodyum Trihidrat", "Kalekalsiferol"], "alendronic acid and colecalciferol", []),
        (["demir", "vitamin B12 ve folik asit"], "iron, vitamin b12 and folic acid", []),
        (["İnsan Anti-d İmmunoglobulini"], "anti-d (rh) immunoglobulin", []),
        (["Fenofibrik Asit"], "choline fenofibrate", []),
        (["Iyodize Yağ Asitleri Etil Esterleri"], "ethyl esters of iodised fatty acids", []),
        (["Doksisilin"], "doxycycline", []),
        (["Oksinazol nitrat"], "oxiconazole", []),
        (["Dornaz alfa"], "dornase alfa (desoxyribonuclease)", []),
        (["Mepivakin Hidroklorür"], "mepivacaine", []),
    ],
)  # fmt: skip
def test_karar_k90_dogrulanmis_sinonim_tutarli(ingredients, who, titck):
    assert verdict(ingredients, who, titck)[0] == "tutarli"


def test_jetonlar_k90_levotiroksin_tiroksin_sinonimiyle_bozulmaz():
    assert tokens("Levotiroksin sodyum") == tokens("levothyroxine")


def test_karar_k90_alumunyum_magnezyum_hidroksit_antasit_tutarli_kalir():
    ingredients = ["Alüminyum hidroksit", "Magnezyum hidroksit"]
    who = "aluminium hydroxide and magnesium hydroxide"
    assert verdict(ingredients, who, [])[0] == "tutarli"


@pytest.mark.parametrize(
    ("ingredients", "who"),
    [
        (["Hidroksokobalamin"], "cyanocobalamin"),
        (["Hidroksokobalamin (vitamin B12)"], "cyanocobalamin"),
        (["Metilkobalamin (vitamin B12)"], "cyanocobalamin"),
        (["Metformin"], "iron"),
    ],
)
def test_karar_k90_dar_sinonim_baska_etkeni_tutarli_yapmaz(ingredients, who):
    assert verdict(ingredients, who, [])[0] != "tutarli"


# K90 (inceleme düzeltmesi): çiftin satırı silinirse kırılan gerçek ürün kayıtları
# (etkenler, WHO adı, TİTCK etkenleri, TİTCK eşleme adımı; ilac_kimlik + TİTCK listesinden)
@pytest.mark.parametrize(
    ("ingredients", "who", "titck", "step"),
    [
        (["Kolekalsiferol (vitamin D3)"], "colecalciferol", ["VİTAMİN D3"], "marka_form"),  # DESIFEROL S
        (["Clostridium botulinum tip A toksin-hemaglutinin kompleksi"], "botulinum toxin", [], ""),  # BOTOX
        (["Siyanokobalamin (vit. B12)"], "cyanocobalamin", ["B12 VİTAMİNİ"], "marka_form"),  # COBALEX
        (["Klobetazon 17-bütirat"], "clobetasone", ["KLOBETAZON 17-BÜTIRAT"], "marka_form"),  # EUMOVATE
        (["Demir III  Folik asit"], "ferric oxide polymaltose complexes and folic acid", ["DEMIR III", "FOLIK ASIT"], "marka_form"),  # MALTOFER FOL
        (["Vitamin K1 (fitomenadion)"], "phytomenadione", ["VITAMIN K1 (FITOMENADION)"], "onek"),  # SELOVITA-K1
        (["aritilmiş tetanoz toksoidi (alüminyum hidroksite adsorbe)"], "tetanus toxoid", ["ARITILMIŞ TETANOZ TOKSOİDİ (ALÜMİNYUM HİDROKSİTE ADSORBE)"], "marka"),  # TETAVAX
        (["Alfa Lipoik Asit (tioktik Asit)"], "thioctic acid", ["ALFA LİPOİK ASİT"], "marka_form"),  # ALATAB
    ],
)  # fmt: skip
def test_karar_k90_sinonim_gercek_urun_titck_ile_tutarli(ingredients, who, titck, step):
    names = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["adlar"]
    assert verdict(ingredients, who, titck, step, ingredient_dictionary(names))[0] == "tutarli"


_KOMB_SOZLUK = ingredient_dictionary(
    {
        "C07AB99": "foomolol",
        "C07AB98": "barmolol",
        "J01CE08": "benzathine benzylpenicillin",
    }
)


def test_atc_tek_bilesen_kombinasyonda_tek_madde_adi_ve_bilinen_ortak_dogru():
    assert atc_single_component_in_combination(
        ["Foomolol", "Barmolol"], "foomolol", _KOMB_SOZLUK
    )


# Her satır kombinasyon kuralının tek koşulunu bozar (koşul silinince kural True döner)
@pytest.mark.parametrize(
    ("ingredients", "who_name"),
    [
        (["Foomolol", "Barmolol"], ""),  # WHO adı jeton vermez
        (["Foomolol", "Zedmolol", "Barmolol"], "foomolol and zedmolol"),  # WHO adı çok bileşenli
        (["Foomolol", "Barmolol"], "foomolol salt"),  # grup sözcüğü
        (["Foomolol", "Analgesics", "Barmolol"], "foomolol analgesics"),  # sınıf sözcüğü
        (["Bazmolol", "Barmolol"], "foomolol"),  # WHO adı üründe yok
        (["Foomolol", "Benzathine"], "foomolol"),  # niteleyici fazlalık
        (["Foomolol", "Zedmolol"], "foomolol"),  # fazlalık sözlükte yok
    ],
)  # fmt: skip
def test_atc_tek_bilesen_kombinasyonda_tek_kosul_bozulunca_yanlis(ingredients, who_name):
    assert not atc_single_component_in_combination(ingredients, who_name, _KOMB_SOZLUK)


def test_denetle_urunler_ham_ve_duzeltilmis_denetimi_ayri_tasir_sayim_ayni():
    u = lambda et, b: {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": et}
    identity = {"urunler": [u(["Flurbiprofen"], 1), u(["Dapagliflozin"], 2)]}
    correction = {
        1: DrugCorrection(
            barkod=1, ad="X", atc="A10BK01", etkenler=["Dapagliflozin"], gerekce="t"
        )
    }
    t = audit(
        identity, {"adlar": {"A10BK01": "dapagliflozin"}}, [], correction=correction
    )
    count = audit(identity, {"adlar": {"A10BK01": "dapagliflozin"}}, []).sayim
    assert t.sayim == count
    (a, b) = t.urunler
    assert (a.ham.sinif, a.duzeltilmis.sinif) == ("tutarsiz", "tutarli")
    assert (b.ham.sinif, b.duzeltilmis) == ("tutarli", None)
