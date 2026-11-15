import shutil
from math import inf
from types import SimpleNamespace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.reading import DrugReading
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase

from .conftest import ROOT, synthetic_drug_file

REQUIRED = (
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_name_mapping.json", "spectrum_table.json",
    "expected_resistance_manual.json",
)  # fmt: skip
# Gerçek ilaclardb satırı: A10BK01 (dapagliflozin) ATC'li ama etken alanı "Flurbiprofen" (K60 tutarsızlığı)
FORZIGA_BARCODE = 8699786092730


@pytest.fixture(scope="module")
def resolver(example_rule_base):
    return IdentityResolver(example_rule_base)


def _resolve(resolver, name, dose=None, times=None):
    return resolver.resolve(DrugReading(ad=name, doz_mg=dose, kez_gun=times))


def _rule_base(tmp_path, inconsistent=(), correction=(), out_of_audit=(), ek_atc=()):
    for name in REQUIRED:
        shutil.copy(ROOT / "rules" / name, tmp_path / name)
    drug = synthetic_drug_file(
        tmp_path / "ilac.json",
        inconsistent=inconsistent,
        out_of_audit=out_of_audit,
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


def test_resolve_glifor_metformin_a10ba02(resolver):
    c = _resolve(resolver, "Glifor", 1000, 2)
    assert (c.etkenler, c.atc, c.bulgular) == (("metformin",), "A10BA02", ())
    assert (c.doz_alt, c.doz_ust) == (2000, 2000)


def test_resolve_arveles_dexketoprofen_m01ae17_k54(resolver):
    c = _resolve(resolver, "Arveles", 25, 2)
    assert (c.etkenler, c.atc) == (("deksketoprofen trometamol",), "M01AE17")


def test_resolve_beloc_word_prefix_metoprolol(resolver):
    c = _resolve(resolver, "Beloc", 50, 1)
    assert c.atc == "C07AB02" and c.etkenler == ("metoprolol tartarat",)


def test_resolve_ingredient_name_colchicine_and_clarithromycin(resolver):
    assert _resolve(resolver, "Kolşisin", 0.5, 2).atc == "M04AC01"
    assert _resolve(resolver, "Klaritromisin", 500, 2).atc == "J01FA09"


def test_resolve_ingredient_name_root_found_from_known_kub_ingredient(identity_table):
    rule_base = SimpleNamespace(
        ilac_kimlik=identity_table,
        kub_ingredients=lambda: frozenset({"verapamil", "metformin"}),
        correction=lambda _: None,
        is_unapproved_inconsistent=lambda _: False,
        is_out_of_audit=lambda _: False,
    )
    c = _resolve(IdentityResolver(rule_base), "Metformin")
    assert c.etkenler == ("metformin",) and c.atc == "A10BA02"
    # etken adıyla ATC belirsiz: C08DA01 ve kombinasyon C09BB10
    v = _resolve(IdentityResolver(rule_base), "Verapamil", 120, 2)
    assert v.etkenler == () and v.atc is None
    assert v.bulgular[0].kontrol is CheckType.KIMLIK
    assert v.bulgular[0].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_resolve_largopen_ingredient_manual_atc_amoxicillin_j01ca04_k55(resolver):
    c = _resolve(resolver, "Largopen", 1000, 2)
    assert (c.etkenler, c.atc, c.bulgular) == (("amoksisilin",), "J01CA04", ())


def test_resolve_unknown_name_returns_identity_finding(resolver):
    c = _resolve(resolver, "Zzyxqol")
    assert c.atc is None and c.bulgular[0].kontrol is CheckType.KIMLIK
    assert c.bulgular[0].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_resolve_near_spelling_not_resolved_no_fuzzy_match(resolver):
    assert _resolve(resolver, "Glifr").atc is None


def test_resolve_no_dose_product_strengths_and_times_give_range(resolver):
    c = _resolve(resolver, "Neurontin", None, 1)
    assert c.doz_eksik == ("doz_mg",) and 0 < c.doz_alt <= c.doz_ust < inf


def test_resolve_no_times_upper_bound_infinite_and_missing_times(resolver):
    c = _resolve(resolver, "Glifor", 1000, None)
    assert (c.doz_alt, c.doz_ust, c.doz_eksik) == (1000, inf, ("kez_gun",))
    assert c.kimlik.gunluk_doz_mg is None


def test_resolve_forziga_inconsistent_without_correction_awaits_approval_identity_finding(
    tmp_path,
):
    c = _resolve(
        IdentityResolver(_rule_base(tmp_path, inconsistent=[FORZIGA_BARCODE])),
        "Forziga",
        10,
        1,
    )
    assert c.etkenler == () and c.atc is None
    assert c.bulgular[0].kontrol is CheckType.KIMLIK
    assert "K60 onay bekleyen tutarsızlık" in c.bulgular[0].kural


def test_resolve_forziga_with_approved_correction_dapagliflozin_a10bk01(tmp_path):
    rule_base = _rule_base(
        tmp_path, inconsistent=[FORZIGA_BARCODE], correction=[FORZIGA_BARCODE]
    )
    c = _resolve(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_resolve_forziga_without_inconsistency_file_resolved_with_ilaclardb_value(
    tmp_path,
):
    c = _resolve(IdentityResolver(_rule_base(tmp_path)), "Forziga", 10, 1)
    assert c.atc == "A10BK01" and c.etkenler == ("flurbiprofen",) and not c.bulgular


# Aynı markanın iki gerçek ürünü (ikisi de Mirabegron, aynı ATC)
UROTREXIN = (8699527030076, 8699527030069)


def test_resolve_mixed_brand_inconsistent_product_excluded_consistent_product_resolves(
    tmp_path,
):
    rule_base = _rule_base(tmp_path, inconsistent=[UROTREXIN[0]])
    c = _resolve(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


def test_resolve_all_candidates_inconsistent_identity_finding(tmp_path):
    c = _resolve(
        IdentityResolver(_rule_base(tmp_path, inconsistent=list(UROTREXIN))),
        "Urotrexin",
        50,
        1,
    )
    assert c.atc is None and "K60 onay bekleyen tutarsızlık" in c.bulgular[0].kural


def test_resolve_ingredient_name_mixed_case_inconsistent_products_not_counted_evidence(
    tmp_path, identity_table
):
    # Flurbiprofen etiketli ürünlerin A10BK01'lileri yanlış etiketli (K60); çıkınca yalnız A01AD kalır
    wrong = [
        u.barkod
        for u in identity_table.urunler
        if u.etkenler == ["Flurbiprofen"] and u.atc == "A10BK01"
    ]
    c = _resolve(
        IdentityResolver(_rule_base(tmp_path, inconsistent=wrong)),
        "Flurbiprofen",
        10,
        1,
    )
    assert (c.etkenler, c.atc, c.bulgular) == (("flurbiprofen",), "A01AD", ())


def test_resolve_ingredient_name_dapagliflozin_forziga_found_via_approved_correction(
    tmp_path,
):
    rule_base = _rule_base(
        tmp_path, inconsistent=[FORZIGA_BARCODE], correction=[FORZIGA_BARCODE]
    )
    c = _resolve(IdentityResolver(rule_base), "Dapagliflozin", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_resolve_combination_product_returns_all_ingredients(resolver):
    c = _resolve(resolver, "Exforge")
    assert len(c.etkenler) == 2 and c.atc == "C09DB01" and not c.bulgular


def test_resolve_forziga_out_of_audit_awaits_approval_k64_identity_finding(tmp_path):
    rule_base = _rule_base(tmp_path, out_of_audit=[FORZIGA_BARCODE])
    c = _resolve(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert c.etkenler == () and c.atc is None
    assert c.bulgular[0].kontrol is CheckType.KIMLIK
    assert "K64 denetim dışı" in c.bulgular[0].kural
    assert "K60" not in c.bulgular[0].kural


def test_resolve_forziga_out_of_audit_recovered_by_approved_correction(tmp_path):
    rule_base = _rule_base(
        tmp_path, out_of_audit=[FORZIGA_BARCODE], correction=[FORZIGA_BARCODE]
    )
    c = _resolve(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert (c.etkenler, c.atc, c.bulgular) == (("dapagliflozin",), "A10BK01", ())


def test_resolve_mixed_brand_out_of_audit_product_excluded_consistent_product_resolves(
    tmp_path,
):
    rule_base = _rule_base(tmp_path, out_of_audit=[UROTREXIN[0]])
    c = _resolve(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


SANOSITA = (
    8699536093703,
    8699536093697,
    8699536093710,
)  # aynı ad, 3 ürün, aynı etken/ATC


def test_resolve_k69_more_than_half_of_candidates_inconsistent_not_resolved(tmp_path):
    rule_base = _rule_base(tmp_path, inconsistent=list(SANOSITA[:2]))
    c = _resolve(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69 çoğunluk tutarsız" in c.bulgular[0].kural
    assert c.bulgular[0].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_resolve_k69_inconsistent_minority_resolved_by_consistent_majority(tmp_path):
    rule_base = _rule_base(tmp_path, inconsistent=[SANOSITA[0]])
    c = _resolve(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc == "A10BD07" and not c.bulgular


def test_resolve_k69_exactly_half_inconsistent_existing_behavior_consistent_neighbor_resolves(
    tmp_path,
):
    rule_base = _rule_base(
        tmp_path, inconsistent=[UROTREXIN[0]]
    )  # 1 / 2: "fazlası" değil
    c = _resolve(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.etkenler == ("mirabegron",) and not c.bulgular


def test_resolve_k69_out_of_audit_products_not_counted(tmp_path):
    # 1 tutarsız + 2 denetim dışı (K64): denetim dışılar sayıma girmez; tutarsız ürün çıkınca kalan aday yok,
    # sonuç K60/K64 bulgusudur, K69 çoğunluk gerekçesi değil
    rule_base = _rule_base(
        tmp_path, inconsistent=[SANOSITA[0]], out_of_audit=list(SANOSITA[1:])
    )
    c = _resolve(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69" not in c.bulgular[0].kural


# K74: ek_atc ve grup_kodu, gerçek taban (rules/archive/drug_ingredient_correction_approved.json)
def test_atc_set_k74_flexo_etofenamate_m01ag_and_m02aa06(rule_base):
    assert {"M01AG", "M02AA06"} <= IdentityResolver(rule_base).atc_set("etofenamat")


def test_atc_set_k74_extra_atc_added_to_set_primary_atc_unchanged(tmp_path):
    rule_base = _rule_base(
        tmp_path,
        inconsistent=[FORZIGA_BARCODE],
        correction=[FORZIGA_BARCODE],
        ek_atc=["A10BK99"],
    )
    identity = IdentityResolver(rule_base)
    assert identity.atc_set("dapagliflozin") == {"A10BK01", "A10BK99"}
    assert _resolve(identity, "Forziga", 10, 1).atc == "A10BK01"


def test_resolve_k74_flexo_im_exact_name_primary_atc_m01ag(rule_base):
    # "Flexo" tek başına jel/sprey (M02AA06) ile belirsizdir; tam ad IM ürünü seçer
    c = _resolve(
        IdentityResolver(rule_base),
        "FLEXO 1 G / 2 ML I.M. ENJEKSIYONLUK COZELTI ICEREN AMPUL (1 AMPUL)",
        1000,
        1,
    )
    assert c.atc == "M01AG" and c.etkenler == ("etofenamat",) and not c.bulgular


def test_resolve_k74_group_coded_telmodip_plus_resolves(rule_base):
    c = _resolve(IdentityResolver(rule_base), "Telmodip Plus", 80, 1)
    assert c.atc == "C09DX" and "telmisartan" in c.etkenler and not c.bulgular


def test_resolve_k74_tenoretic_c07cb03(rule_base):
    c = _resolve(IdentityResolver(rule_base), "Tenoretic", 100, 1)
    assert c.atc == "C07CB03" and c.etkenler == ("atenolol", "klortalidon")


def test_correction_k74_group_code_read_and_adds_no_tool_behavior(rule_base):
    d = rule_base.correction(8697927014498)  # TELMODIP PLUS: C09DX grup kodu
    assert d.grup_kodu is True and d.atc == "C09DX"


# K75: kombinasyon etken adı bileşenlere bölünür; kombinasyon ATC'si tek etkene karışmaz
def test_atc_set_k75_combination_code_not_confused_with_single_ingredient(rule_base):
    # AMLIPIN 8680199094190: amlodipin + lisinopril, C09BB03
    assert "C09BB03" not in IdentityResolver(rule_base).atc_set("amlodipin")


def test_resolve_k75_amlipin_two_component_root(rule_base):
    c = _resolve(IdentityResolver(rule_base), "Amlipin", 5, 1)
    assert (
        c.etkenler == ("amlodipin besilat", "lisinopril dihidrat")
        and c.atc == "C09BB03"
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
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
def test_roots_k75_and_plus_slash_split_at_word_boundary(rule_base, raw, expected):
    assert IdentityResolver(rule_base)._roots(raw) == expected


def test_resolve_k85_v06_nutrition_product_out_of_audit_k64_identity_finding(resolver):
    c = _resolve(resolver, "Aptamil AR 400 G")
    assert c.etkenler == () and c.atc is None
    assert "K64 denetim dışı" in c.bulgular[0].kural
