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
    ("tr", "narrowest"),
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
def test_canonical_letter_equivalence_equates_two_spellings(tr, narrowest):
    assert canonical(tr) == canonical(narrowest)


def test_classify_ingredient_name_same_as_who_name_consistent():
    assert classify(["Pramipeksol"], "pramipexole")[0] == "tutarli"
    assert classify(["Deferasiroks"], "deferasirox")[0] == "tutarli"


def test_classify_salt_suffix_dropped():
    assert classify(["Metformin HCl"], "metformin")[0] == "tutarli"


def test_classify_other_ingredient_inconsistent():
    assert classify(["Flurbiprofen"], "dapagliflozin") == ("tutarsiz", "hic_eslesme")


def test_classify_missing_ingredient_in_combination_uncertain():
    assert classify(["metformin"], "metformin and vildagliptin") == (
        "belirsiz",
        "kismi_eslesme",
    )
    assert (
        classify(["vildagliptin", "metformin hcl"], "metformin and vildagliptin")[0]
        == "tutarli"
    )


def test_classify_near_spelling_uncertain():
    assert classify(["Temozolamid"], "temozolomide") == ("belirsiz", "yakin_eslesme")


def test_audit_separates_unaudited_by_reason():
    u = lambda atc, et, b: {"barcode": b, "name": "X", "atc": atc, "ingredients": et}
    identity = {
        "products": [
            u("A10BK01", ["Flurbiprofen"], 1),
            u("A10BK01", [], 2),
            u("A10", ["x"], 3),
            u("B01AA01", ["x"], 4),
            u("A10BK01", ["Dapagliflozin"], 5),
        ]
    }
    t = audit(identity, {"names": {"A10BK01": "dapagliflozin"}}, [])
    assert t.counts == {
        "tutarli": 1,
        "tutarsiz": 1,
        "belirsiz": 0,
        "denetim_disi": 0,
        "denetlenmedi": 3,
        "kub_etken": 0,
    }
    assert t.unaudited_reasons == {
        "etken_yok": 1,
        "atc_7_karakter_degil": 1,
        "who_adi_yok": 1,
    }
    assert t.inconsistent[0].barcode == 1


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
def test_classify_known_synonym_name_consistent(ingredients, who):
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
def test_classify_who_name_is_group_name_uncertain(who):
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
def test_classify_synonym_spelling_and_class_word_consistent(ingredients, who):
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
def test_classify_genuine_inconsistency_stays_inconsistent(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarsiz"


def test_classify_imidazole_corticosteroid_class_non_member_uncertain():
    who = "imidazoles/triazoles in combination with corticosteroids"
    assert classify(["Flukonazol", "Triamsinolon"], who)[0] == "belirsiz"
    assert classify(["Mikonazol", "Parasetamol"], who)[0] != "tutarli"


@pytest.mark.parametrize(
    ("tr", "narrowest"),
    [
        ("klorur", "chloride"),
        ("ketiapin", "quetiapine"),
        ("rasajilin", "rasagiline"),
        ("alendronat", "alendronic"),
        ("lantanyum", "lanthanum"),
    ],
)
def test_canonical_new_letter_equivalences(tr, narrowest):
    assert canonical(tr) == canonical(narrowest)


def test_classify_salt_word_is_the_name_itself_not_dropped():
    assert classify(["Sodyum Klorür"], "sodium chloride")[0] == "tutarli"


def test_classify_who_name_without_content_word_counted_as_group():
    assert classify(["Parasetamol"], "combinations") == ("belirsiz", "who_adi_grup")


def test_audit_group_name_written_to_out_of_audit_list():
    identity = {
        "products": [
            {"barcode": 1, "name": "X", "atc": "A01AD11", "ingredients": ["Benzidamin"]}
        ]
    }
    t = audit(identity, {"names": {"A01AD11": "various"}}, [])
    assert t.counts["denetim_disi"] == 1
    assert t.out_of_audit[0].barcode == 1
    assert t.out_of_audit[0].reason == "who_adi_grup"
    assert t.uncertain == [] and t.inconsistent == []


TITCK = [
    {"name": "DAPRENZA 10 MG FİLM TABLET", "element": "DAPAGLİFLOZİN"},
    {"name": "ALEVE 220 MG FİLM TABLET", "element": "NAPROKSEN SODYUM"},
    {"name": "KARDORITM 10 MG TABLET", "element": "BİSOPROLOL FUMARAT"},
    {"name": "KARDORITM PLUS 10 MG TABLET", "element": "BİSOPROLOL, HCTZ"},
]


def test_titck_ingredient_step_exact():
    assert titck_ingredient("DAPRENZA 10 MG FILM TABLET", titck_index(TITCK)) == (
        "DAPAGLİFLOZİN",
        "tam",
    )


def test_titck_ingredient_step_prefix_before_parenthesis():
    name = "DAPRENZA 10 MG FILM TABLET (28 TABLET)"
    assert titck_ingredient(name, titck_index(TITCK)) == ("DAPAGLİFLOZİN", "onek")


def test_titck_ingredient_step_brand_form_extra_alphabetic_word_may_be_form():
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
def test_titck_ingredient_brand_form_distinguishing_word_missing_in_candidate_falls_to_brand_step(
    name, items
):
    records = [{"name": n, "element": e} for n, e in items]
    assert titck_ingredient(name, titck_index(records))[1] == "marka"


def test_titck_ingredient_brand_form_only_form_and_dose_extra_in_product_kept():
    records = [{"name": "FOO 5 MG FILM TABLET", "element": "X"}]
    assert titck_ingredient("FOO 5 MG 30 FILM KAPLI TABLET", titck_index(records)) == (
        "X",
        "marka_form",
    )


def test_titck_ingredient_step_brand_second_word():
    items = [
        {"name": "FOO BAR PLUS JEL", "element": "X"},
        {"name": "FOO BAZ PLUS JEL", "element": "Y"},
    ]
    assert titck_ingredient("FOO BAR 5 MG", titck_index(items)) == ("X", "marka_ikinci")


def test_titck_ingredient_step_brand_only_single_ingredient_weak_evidence():
    items = [
        {"name": "FOO PLUS JEL", "element": "X"},
        {"name": "FOO KREM DUO", "element": "X"},
    ]
    assert titck_ingredient("FOO 5 MG", titck_index(items)) == ("X", "marka")


def test_titck_ingredient_same_brand_different_ingredient_and_form_not_separated_gives_no_result():
    items = [
        {"name": "FOO PLUS JEL", "element": "X"},
        {"name": "FOO DUO KREM", "element": "Y"},
    ]
    assert titck_ingredient("FOO 5 MG", titck_index(items)) is None


def test_titck_ingredient_unknown_brand_none():
    assert titck_ingredient("YOKILAC 5 MG", titck_index(TITCK)) is None


def test_verdict_titck_ingredient_conflicting_inconsistent():
    assert verdict(["Flurbiprofen"], "dapagliflozin", ["DAPAGLİFLOZİN"]) == (
        "tutarsiz",
        "etken_titck_ile_celisiyor",
        "titck",
    )


def test_verdict_group_name_without_titck_out_of_audit():
    assert verdict(["Benzidamin"], "various", None) == (
        "denetim_disi",
        "who_adi_grup",
        "yok",
    )


def test_verdict_paired_who_name_consistent_with_titck():
    # "Mukopolisakkarit" ↔ "organo-heparinoid" eşanlamlı değil; TİTCK da WHO'ya uymaz: ATC şüpheli
    assert verdict(["Prednasinolon"], "desonide", ["PREDNASİNOLON"]) == (
        "tutarsiz",
        "atc_etken_titck_ile_celisiyor",
        "titck",
    )


def test_verdict_near_spelling_confirmed_by_titck_consistent():
    assert verdict(["Temozolamid"], "temozolomide", ["TEMOZOLOMİD"]) == (
        "tutarli",
        "",
        "titck",
    )


def test_verdict_no_titck_near_spelling_stays_uncertain():
    assert verdict(["Temozolamid"], "temozolomide", None) == (
        "belirsiz",
        "yakin_eslesme",
        "who",
    )


def test_verdict_who_consistent_titck_not_consulted():
    assert verdict(["Dapagliflozin"], "dapagliflozin", ["BAŞKA"]) == (
        "tutarli",
        "",
        "who",
    )


def test_classify_different_salt_names_not_consistent():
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
def test_verdict_near_spelling_alone_not_consistent(ingredients, who, titck):
    assert verdict(ingredients, who, titck)[0] != "tutarli"


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Esomeprazol", "omeprazole"),
        ("Levosetirizin", "cetirizine"),
        ("Deksketoprofen", "ketoprofen"),
    ],
)
def test_classify_enantiomer_and_different_inn_do_not_merge(a, b):
    assert classify([a], b)[0] != "tutarli"
    assert classify([b], a)[0] != "tutarli"


def test_verdict_brand_only_step_inconsistency_already_proven_by_who():
    assert verdict(["Flurbiprofen"], "dapagliflozin", ["DAPAGLİFLOZİN"], "marka") == (
        "tutarsiz",
        "hic_eslesme",
        "who",
    )


def test_verdict_brand_only_step_titck_evidence_gives_no_verdict():
    args = (["Metformin"], "metformin and vildagliptin", ["METFORMİN", "VİLDAGLİPTİN"])
    assert verdict(*args, "marka") == (
        "belirsiz",
        "titck_yalniz_marka_eslemesi",
        "titck",
    )
    assert verdict(*args, "tam") == ("tutarli", "", "titck")
    assert verdict(["Benzidamin"], "various", ["BENZİDAMİN"], "marka")[0] == "belirsiz"


def test_verdict_group_name_titck_compatible_atc_unverified_out_of_audit():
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
def test_classify_combination_partner_absent_in_product_not_consistent(
    ingredients, who
):
    assert classify(ingredients, who)[0] != "tutarli"


def test_classify_benzathine_present_in_who_name_consistent():
    assert (
        classify(["Benzatin penisilin"], "benzathine benzylpenicillin")[0] == "tutarli"
    )


def test_atc_who_same_fourth_level_different_single_ingredient_codes_mismatch():
    import json
    from itertools import combinations
    from pathlib import Path

    names = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["names"]
    dictionary = ingredient_dictionary(names)
    single = {
        k: v
        for k, v in names.items()
        if len(k) == 7 and not re.search(r" and |,|combination|/|various", v)
    }
    groups: dict[str, list[str]] = {}
    for k in single:
        groups.setdefault(k[:5], []).append(k)
    pair = compatible = 0
    bad = []
    for codes in groups.values():
        for x, y in combinations(codes, 2):
            if tokens(single[x]) == tokens(single[y]):
                continue  # yalnız tuz/ester farkı: aynı etkin kısım (ferrous fumarate/sulfate)
            for a, b in ((x, y), (y, x)):
                pair += 1
                s = classify([single[a]], single[b], dictionary)
                k = verdict(
                    [single[a]], single[b], [single[a].upper()], "tam", dictionary
                )
                if s[0] == "tutarli" or k[0] == "tutarli":
                    compatible += 1
                    bad.append((single[a], single[b], s, k))
    assert pair  # veri boş değil
    # yakın yazım kanıt değil: tutarli sonucu 0; yakin_eslesme yalnız belirsiz
    assert compatible == 0, bad[:10]


def test_classify_kolsisin_colchicine_consistent_but_near_spelling_not_evidence():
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
def test_classify_class_partner_not_in_who_atc_class_not_consistent(ingredients, who):
    assert classify(ingredients, who)[0] == "belirsiz"


def test_verdict_herpazon_acyclovir_does_not_replace_antibiotic_fusidic_acid_does():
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


def test_verdict_omegaven_fish_oil_epa_dha_same_drug_not_inconsistent():
    titck = [
        "EIKOZAPENTAENOIK ASIT (EPA)",
        "DOKOZAHEKZAENOIK ASIT (DHA)",
        "DL-α-TOKOFEROL",
        "GLISEROL",
    ]
    assert (
        verdict(["Balik Yagi"], "fat emulsions", titck, "marka_ikinci")[0] == "belirsiz"
    )


def test_verdict_polyethylene_glycol_3350_macrogol_combination_consistent_unrelated_ingredient_inconsistent():
    # K82: INN macrogol = polietilen glikol (WHO A06AD65 "macrogol, combinations")
    assert (
        verdict(["polietilen glikol 3350"], "macrogol, combinations", None)[0]
        == "tutarli"
    )
    assert verdict(["Metformin"], "macrogol, combinations", None)[0] == "tutarsiz"


# Tur 4: sistematik yazım farkları (son d↔t, çoğul -s, Türkçe iyelik, ö↔e)
@pytest.mark.parametrize(
    ("tr", "narrowest"),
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
def test_canonical_systematic_spelling_difference_equates(tr, narrowest):
    assert canonical(tr) == canonical(narrowest)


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
def test_classify_systematic_spelling_difference_consistent(ingredients, who):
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
def test_classify_typo_and_different_ingredient_not_consistent(ingredients, who):
    assert classify(ingredients, who)[0] != "tutarli"


def _old_canonical(word):
    # sistematik kurallardan ÖNCEKİ biçim: yeni çakışmayı ölçmek için
    for pattern, instead in LETTER_EQUIVALENTS:
        word = re.sub(pattern, instead, word)
    return word


def test_systematic_spelling_who_word_pool_does_not_merge_different_inn():
    import json
    from pathlib import Path

    names = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["names"]
    words = {s for name in names.values() for s in re.findall(r"[a-z]+", name)}
    new: dict[str, set[str]] = {}
    for s in words:
        new.setdefault(canonical(s), set()).add(s)
    merged = [k for k in new.values() if len({_old_canonical(x) for x in k}) > 1]
    # WHO'nun kendi tekil/çoğul yazımı dışında yeni çakışma yok
    assert merged == [{"immunoglobulin", "immunoglobulins"}] or merged == []


def test_systematic_spelling_rules_are_position_bound():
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
def test_classify_sourced_synonym_type4_consistent(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


def test_audit_atc_completion_suggestion_does_not_change_class():
    identity = {
        "products": [
            {"barcode": 1, "name": "X", "atc": "A10B", "ingredients": ["Dapagliflozin"]}
        ]
    }
    t = audit(identity, {"names": {"A10BK01": "dapagliflozin"}}, [])
    assert t.counts["denetlenmedi"] == 1 and t.counts["tutarli"] == 0
    assert [(o.status, list(o.codes)) for o in t.atc_suggestions] == [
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
def test_classify_k68_class_member_consistent(ingredients, who):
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
def test_classify_k68_class_membership_does_not_cross_to_other_class(ingredients, who):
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
def test_classify_k68_inn_usan_name_pair_consistent(ingredients, who):
    assert classify(ingredients, who)[0] == "tutarli"


def test_tokens_k68_chlorphenamine_and_chlorpheniramine_same_ingredient():
    assert tokens("Klorfenamin") == tokens("Klorfeniramin") == tokens("chlorphenamine")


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
def test_classify_k68_similarly_spelled_different_ingredient_not_consistent(
    ingredients, who
):
    assert classify(ingredients, who)[0] != "tutarli"


# Tur 5: K67 yöntem kısayolu çıktıda görünür
def test_shortcut_name_colistimethate_flagged_others_none():
    assert shortcut_name(["Kolistimetat Sodyum"]) == "kolistimetat"
    assert shortcut_name(["Kolistin Sülfat"]) is None
    assert shortcut_name(["Amoksisilin"]) is None


def test_audit_shortcut_based_product_listed_under_separate_key_and_barcode():
    u = lambda b, et: {"barcode": b, "name": "X", "atc": "J01XB01", "ingredients": et}
    identity = {"products": [u(1, ["Kolistimetat Sodyum"]), u(2, ["Kolistin"])]}
    t = audit(identity, {"names": {"J01XB01": "colistin"}}, [])
    assert t.counts["tutarli"] == 2
    assert t.consistent_evidence == {"kisayol:kolistimetat": 1, "who": 1}
    assert t.relies_on_shortcut == {"kolistimetat": [1]}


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
def test_canonical_final_d_t_pairs_outside_closed_list_stay_separate(a, b):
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
def test_canonical_final_d_t_equates_in_required_roots(a, b):
    assert canonical(a) == canonical(b)


def _word_pool():
    """(WHO sözcükleri, ilaclardb + TİTCK sözcükleri); TİTCK listesi git dışıdır, yoksa atlanır."""
    who = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["names"]
    identity = json.loads(
        Path("rules/archive/drug_ilaclardb_raw.json").read_text(encoding="utf-8")
    )
    texts = [e for u in identity["products"] for e in u["ingredients"]]
    path = Path("sources/kub/titck_liste/liste.json")
    if path.exists():
        texts += [
            k["element"] for k in json.loads(path.read_text(encoding="utf-8"))["data"]
        ]
    split = lambda ms: {s for m in ms for s in _fold(m).split()}
    return split(who.values()), split(texts)


def _edge_diff(a, b):
    common_start = next(
        (i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b))
    )
    a, b = a[common_start:], b[common_start:]
    common_end = next(
        (i for i, (x, y) in enumerate(zip(a[::-1], b[::-1])) if x != y),
        min(len(a), len(b)),
    )
    return max(len(a), len(b)) - common_end


def test_systematic_spelling_who_ilaclardb_titck_word_pool_no_collision():
    who, other = _word_pool()
    groups: dict[str, set[str]] = {}
    for s in who | other:
        groups.setdefault(canonical(s), set()).add(s)
    merged = [g for g in groups.values() if len({_old_canonical(x) for x in g}) > 1]
    # aynı kanonik gruptaki iki farklı WHO sözcüğü: biri tekil/çoğul olmadıkça aynı madde değil
    who_colliding = [
        sorted(x for x in g if x in who)
        for g in merged
        if len({_old_canonical(x) for x in g if x in who}) > 1
    ]
    assert who_colliding in ([], [["immunoglobulin", "immunoglobulins"]])
    # birleşme yalnız sözcük başı/sonunda: sözcük ortasında fark birleşmez
    for g in merged:
        classes = sorted({_old_canonical(x) for x in g})
        assert all(_edge_diff(classes[0], x) <= 2 for x in classes[1:]), g


# Tur 5: marka_form ayırt edici sözcükler: uygulama yolu yazımları, harf+rakam sözcükleri, simetri
def _brand_step(name, candidate):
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
def test_titck_ingredient_brand_form_route_and_letter_digit_word_missing_in_candidate_brand(
    name,
):
    assert _brand_step(name, "TESTX 500 MG FILM KAPLI TABLET") == "marka"


@pytest.mark.parametrize(
    "candidate",
    [
        "TESTX IM ENJEKSIYONLUK COZELTI 500 MG",
        "TESTX I.V. 500 MG FLAKON",
        "TESTX B12 500 MG FILM TABLET",
    ],
)
def test_titck_ingredient_brand_form_extra_route_and_letter_digit_word_in_candidate_brand(
    candidate,
):
    assert _brand_step("TESTX 500 MG 28 TABLET", candidate) == "marka"


@pytest.mark.parametrize(
    ("name", "candidate"),
    [
        ("TESTX I.V. 500 MG FLAKON", "TESTX IV 500 MG 1 FLAKON"),
        ("AKSEF IM/IV 750 MG 1 FLAKON", "AKSEF IM IV 750 MG FLAKON"),
        ("TESTX B12 250 MG FILM TABLET", "TESTX B12 250 MG FILM KAPLI TABLET"),
    ],
)
def test_titck_ingredient_brand_form_same_route_and_letter_digit_word_matches(
    name, candidate
):
    assert _brand_step(name, candidate) == "marka_form"


def test_audit_who_group_code_flagged_in_valid_atc_suggestion():
    identity = {
        "products": [
            {"barcode": 1, "name": "X", "atc": "B03AC", "ingredients": ["Demir"]}
        ]
    }
    who = {"names": {}, "group_names": {"B03AC": "iron, parenteral preparations"}}
    t = audit(identity, who, [])
    assert [(o.status, o.group_name) for o in t.atc_suggestions] == [
        ("who_grup_kodu_gecerli", "iron, parenteral preparations")
    ]


# K74: karbidopa dekarboksilaz inhibitörü; ön-ilaç adları yöntem kısayolu
def test_classify_k74_carbidopa_decarboxylase_inhibitor_member_consistent():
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
def test_classify_k74_prodrug_shortcut_consistent_and_flagged(
    ingredients, who, shortcut
):
    assert classify(ingredients, who) == ("tutarli", "")
    assert shortcut_name(ingredients) == shortcut


def test_classify_k74_prodrug_shortcut_does_not_affect_active_form_or_other_ingredient():
    assert shortcut_name(["Aprepitant"]) is None
    assert shortcut_name(["Mikofenolik Asit"]) is None
    assert classify(["Mikofenolik Asit"], "mycophenolic acid") == ("tutarli", "")
    assert classify(["Fosaprepitant"], "ondansetron")[0] != "tutarli"


def test_kub_source_same_url_in_multiple_manifests_no_collision(tmp_path):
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


def test_audit_non_drug_atc_out_of_audit_even_if_not_7_chars():
    u = lambda atc, b: {"barcode": b, "name": "X", "atc": atc, "ingredients": ["y"]}
    identity = {"products": [u("V07AY", 1), u("V04CL", 2), u("V07", 3)]}
    t = audit(identity, {"names": {}, "group_names": {"V04CL": "tests"}}, [])
    assert (t.counts["denetim_disi"], t.counts["denetlenmedi"]) == (2, 1)
    assert {r.reason for r in t.out_of_audit} == {"ilac_degil"}
    assert t.unaudited_reasons == {"atc_7_karakter_degil": 1}


def test_audit_k85_v06_nutrition_product_not_drug_drug_atc_unaffected():
    u = lambda atc, b: {"barcode": b, "name": "X", "atc": atc, "ingredients": ["y"]}
    identity = {"products": [u("V06D", 1), u("V06DF", 2), u("M01AE", 3)]}
    t = audit(identity, {"names": {}, "group_names": {}}, [])
    assert (t.counts["denetim_disi"], t.counts["denetlenmedi"]) == (2, 1)
    assert {(r.barcode, r.reason) for r in t.out_of_audit} == {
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
def test_verdict_k90_verified_synonym_consistent(ingredients, who, titck):
    assert verdict(ingredients, who, titck)[0] == "tutarli"


def test_tokens_k90_levothyroxine_not_broken_by_thyroxine_synonym():
    assert tokens("Levotiroksin sodyum") == tokens("levothyroxine")


def test_verdict_k90_aluminium_magnesium_hydroxide_antacid_stays_consistent():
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
def test_verdict_k90_narrow_synonym_does_not_make_other_ingredient_consistent(
    ingredients, who
):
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
def test_verdict_k90_synonym_real_product_consistent_with_titck(
    ingredients, who, titck, step
):
    names = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))["names"]
    assert (
        verdict(ingredients, who, titck, step, ingredient_dictionary(names))[0]
        == "tutarli"
    )


_COMBO_DICTIONARY = ingredient_dictionary(
    {
        "C07AB99": "foomolol",
        "C07AB98": "barmolol",
        "J01CE08": "benzathine benzylpenicillin",
    }
)


def test_atc_single_component_in_combination_single_ingredient_name_and_known_partner_true():
    assert atc_single_component_in_combination(
        ["Foomolol", "Barmolol"], "foomolol", _COMBO_DICTIONARY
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
def test_atc_single_component_in_combination_one_condition_broken_false(
    ingredients, who_name
):
    assert not atc_single_component_in_combination(
        ingredients, who_name, _COMBO_DICTIONARY
    )


def test_audit_products_carry_raw_and_corrected_audit_separately_same_count():
    u = lambda et, b: {"barcode": b, "name": "X", "atc": "A10BK01", "ingredients": et}
    identity = {"products": [u(["Flurbiprofen"], 1), u(["Dapagliflozin"], 2)]}
    correction = {
        1: DrugCorrection(
            barcode=1,
            name="X",
            atc="A10BK01",
            ingredients=["Dapagliflozin"],
            rationale="t",
        )
    }
    t = audit(
        identity, {"names": {"A10BK01": "dapagliflozin"}}, [], correction=correction
    )
    count = audit(identity, {"names": {"A10BK01": "dapagliflozin"}}, []).counts
    assert t.counts == count
    (a, b) = t.products
    assert (a.raw.consistency_class, a.corrected.consistency_class) == (
        "tutarsiz",
        "tutarli",
    )
    assert (b.raw.consistency_class, b.corrected) == ("tutarli", None)
