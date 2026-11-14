import pytest

from rxlab.parse.ilac_tutarlilik import denetle, kanonik, siniflandir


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
    t = denetle(kimlik, {"adlar": {"A10BK01": "dapagliflozin"}})
    assert t.sayim == {"tutarli": 1, "tutarsiz": 1, "belirsiz": 0, "denetlenmedi": 3}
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
