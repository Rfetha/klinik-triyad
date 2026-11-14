import pytest

from rxlab.parse.ilac_tutarlilik import denetle, kanonik, karar, siniflandir
from rxlab.parse.titck_esle import titck_etken, titck_indeksi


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
    assert kanonik(tr) == kanonik(en)


def test_siniflandir_etken_adi_who_adiyla_ayni_tutarli():
    assert siniflandir(["Pramipeksol"], "pramipexole")[0] == "tutarli"
    assert siniflandir(["Deferasiroks"], "deferasirox")[0] == "tutarli"


def test_siniflandir_tuz_eki_atilir():
    assert siniflandir(["Metformin HCl"], "metformin")[0] == "tutarli"


def test_siniflandir_baska_etken_tutarsiz():
    assert siniflandir(["Flurbiprofen"], "dapagliflozin") == ("tutarsiz", "hic_eslesme")


def test_siniflandir_kombinasyonda_eksik_etken_belirsiz():
    assert siniflandir(["metformin"], "metformin and vildagliptin") == (
        "belirsiz",
        "kismi_eslesme",
    )
    assert (
        siniflandir(["vildagliptin", "metformin hcl"], "metformin and vildagliptin")[0]
        == "tutarli"
    )


def test_siniflandir_yakin_yazim_belirsiz():
    assert siniflandir(["Sennozid A"], "sennosides")[0] == "belirsiz"


def test_denetle_denetlenmeyenleri_nedeniyle_ayirir():
    u = lambda atc, et, b: {"barkod": b, "ad": "X", "atc": atc, "etkenler": et}
    kimlik = {
        "urunler": [
            u("A10BK01", ["Flurbiprofen"], 1),
            u("A10BK01", [], 2),
            u("A10", ["x"], 3),
            u("B01AA01", ["x"], 4),
            u("A10BK01", ["Dapagliflozin"], 5),
        ]
    }
    t = denetle(kimlik, {"adlar": {"A10BK01": "dapagliflozin"}}, [])
    assert t.sayim == {
        "tutarli": 1,
        "tutarsiz": 1,
        "belirsiz": 0,
        "denetim_disi": 0,
        "denetlenmedi": 3,
    }
    assert t.denetlenmedi_nedenleri == {
        "etken_yok": 1,
        "atc_7_karakter_degil": 1,
        "who_adi_yok": 1,
    }
    assert t.tutarsiz[0].barkod == 1


@pytest.mark.parametrize(
    ("etkenler", "who"),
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
def test_siniflandir_bilinen_es_anlamli_ad_tutarli(etkenler, who):
    assert siniflandir(etkenler, who)[0] == "tutarli"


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
    assert siniflandir(["Parasetamol"], who) == ("belirsiz", "who_adi_grup")


@pytest.mark.parametrize(
    ("etkenler", "who"),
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
        (["Losartan"], "losartan and diuretics"),
        (["Amoksisilin"], "amoxicillin and beta-lactamase inhibitor"),
    ],
)
def test_siniflandir_es_anlam_yazim_ve_sinif_sozcuku_tutarli(etkenler, who):
    assert siniflandir(etkenler, who)[0] == "tutarli"


@pytest.mark.parametrize(
    ("etkenler", "who"),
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
def test_siniflandir_gercek_tutarsizlik_tutarsiz_kalir(etkenler, who):
    assert siniflandir(etkenler, who)[0] == "tutarsiz"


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
    assert kanonik(tr) == kanonik(en)


def test_siniflandir_tuz_sozcugu_adin_kendisiyse_atilmaz():
    assert siniflandir(["Sodyum Klorür"], "sodium chloride")[0] == "tutarli"


def test_siniflandir_icerik_sozcuksuz_who_adi_grup_sayilir():
    assert siniflandir(["Parasetamol"], "combinations") == ("belirsiz", "who_adi_grup")


def test_denetle_grup_adi_denetim_disi_listesine_yazilir():
    kimlik = {
        "urunler": [
            {"barkod": 1, "ad": "X", "atc": "A01AD11", "etkenler": ["Benzidamin"]}
        ]
    }
    t = denetle(kimlik, {"adlar": {"A01AD11": "various"}}, [])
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


def test_titck_etken_tam_ad_ve_marka_eslemesi():
    i = titck_indeksi(TITCK)
    assert titck_etken("DAPRENZA 10 MG FILM TABLET", i) == "DAPAGLİFLOZİN"  # tam
    assert (
        titck_etken("ALEVE 220 MG 20 FILM TABLET", i) == "NAPROKSEN SODYUM"
    )  # önek/marka


def test_titck_etken_ayni_markanin_farkli_etkeni_sonuc_vermez():
    assert titck_etken("KARDORITM 5 MG", titck_indeksi(TITCK)) is None


def test_titck_etken_bilinmeyen_marka_none():
    assert titck_etken("YOKILAC 5 MG", titck_indeksi(TITCK)) is None


def test_karar_titck_etken_celisiyorsa_tutarsiz():
    assert karar(["Flurbiprofen"], "dapagliflozin", ["DAPAGLİFLOZİN"]) == (
        "tutarsiz",
        "etken_titck_ile_celisiyor",
        "titck",
    )


def test_karar_grup_adinda_titck_etkenle_uyumluysa_tutarli():
    assert karar(["Benzidamin"], "various", ["BENZİDAMİN HCL"]) == (
        "tutarli",
        "",
        "titck",
    )


def test_karar_grup_adinda_titck_yoksa_denetim_disi():
    assert karar(["Benzidamin"], "various", None) == (
        "denetim_disi",
        "who_adi_grup",
        "yok",
    )


def test_karar_eslenik_who_adi_titck_ile_tutarli():
    # "Mukopolisakkarit" ↔ "organo-heparinoid" eşanlamlı değil; TİTCK da WHO'ya uymaz: ATC şüpheli
    assert karar(["Prednasinolon"], "desonide", ["PREDNASİNOLON"]) == (
        "tutarsiz",
        "atc_etken_titck_ile_celisiyor",
        "titck",
    )


def test_karar_yakin_yazim_titck_dogrularsa_tutarli():
    assert karar(["Temozolamid"], "temozolomide", ["TEMOZOLOMİD"]) == (
        "tutarli",
        "",
        "titck",
    )


def test_karar_titck_yoksa_yakin_yazim_belirsiz_kalir():
    assert karar(["Temozolamid"], "temozolomide", None) == (
        "belirsiz",
        "yakin_eslesme",
        "who",
    )


def test_karar_who_tutarliysa_titck_bakilmaz():
    assert karar(["Dapagliflozin"], "dapagliflozin", ["BAŞKA"]) == (
        "tutarli",
        "",
        "who",
    )


def test_siniflandir_tuz_adlari_farkliysa_tutarli_degil():
    assert siniflandir(["Sodyum Klorür"], "potassium chloride")[0] != "tutarli"
