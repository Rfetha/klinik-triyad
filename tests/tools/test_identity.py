import json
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
    return resolver.resolve(DrugReading(name=name, dose_mg=dose, times_per_day=times))


def _rule_base(tmp_path, inconsistent=(), correction=(), out_of_audit=(), extra_atc=()):
    for name in REQUIRED:
        shutil.copy(ROOT / "rules" / name, tmp_path / name)
    drug = synthetic_drug_file(
        tmp_path / "ilac.json",
        inconsistent=inconsistent,
        out_of_audit=out_of_audit,
        correction={
            b: {
                "atc": "A10BK01",
                "ingredients": ["Dapagliflozin"],
                "extra_atc": list(extra_atc),
            }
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
    assert (c.ingredients, c.atc, c.findings) == (("metformin",), "A10BA02", ())
    assert (c.dose_low, c.dose_high) == (2000, 2000)


def test_resolve_arveles_dexketoprofen_m01ae17_k54(resolver):
    c = _resolve(resolver, "Arveles", 25, 2)
    assert (c.ingredients, c.atc) == (("deksketoprofen trometamol",), "M01AE17")


def test_resolve_beloc_word_prefix_metoprolol(resolver):
    c = _resolve(resolver, "Beloc", 50, 1)
    assert c.atc == "C07AB02" and c.ingredients == ("metoprolol tartarat",)


def test_resolve_ingredient_name_colchicine_and_clarithromycin(resolver):
    assert _resolve(resolver, "Kolşisin", 0.5, 2).atc == "M04AC01"
    assert _resolve(resolver, "Klaritromisin", 500, 2).atc == "J01FA09"


def test_resolve_ingredient_name_root_found_from_known_kub_ingredient(identity_table):
    rule_base = SimpleNamespace(
        drug_identity_raw=identity_table,
        kub_ingredients=lambda: frozenset({"verapamil", "metformin"}),
        correction=lambda _: None,
        is_unapproved_inconsistent=lambda _: False,
        is_out_of_audit=lambda _: False,
    )
    c = _resolve(IdentityResolver(rule_base), "Metformin")
    assert c.ingredients == ("metformin",) and c.atc == "A10BA02"
    # K165: kombinasyon C09BB10 (verapamil + trandolapril) tekli etken adayından ayrılır
    v = _resolve(IdentityResolver(rule_base), "Verapamil", 120, 2)
    assert v.ingredients == ("verapamil",) and v.atc == "C08DA01" and not v.findings


def test_resolve_largopen_ingredient_manual_atc_amoxicillin_j01ca04_k55(resolver):
    c = _resolve(resolver, "Largopen", 1000, 2)
    assert (c.ingredients, c.atc, c.findings) == (("amoksisilin",), "J01CA04", ())


def test_resolve_unknown_name_returns_identity_finding(resolver):
    c = _resolve(resolver, "Zzyxqol")
    assert c.atc is None and c.findings[0].check is CheckType.IDENTITY
    assert c.findings[0].action_set == [FindingAction.RULE_MISSING]


def test_resolve_near_spelling_not_resolved_no_fuzzy_match(resolver):
    assert _resolve(resolver, "Glifr").atc is None


def test_resolve_no_dose_product_strengths_and_times_give_range(resolver):
    c = _resolve(resolver, "Neurontin", None, 1)
    assert c.dose_missing_fields == ("dose_mg",) and 0 < c.dose_low <= c.dose_high < inf


def test_resolve_no_times_upper_bound_infinite_and_missing_times(resolver):
    c = _resolve(resolver, "Glifor", 1000, None)
    assert (c.dose_low, c.dose_high, c.dose_missing_fields) == (
        1000,
        inf,
        ("times_per_day",),
    )
    assert c.identity.daily_dose_mg is None


def test_resolve_forziga_inconsistent_without_correction_awaits_approval_identity_finding(
    tmp_path,
):
    c = _resolve(
        IdentityResolver(_rule_base(tmp_path, inconsistent=[FORZIGA_BARCODE])),
        "Forziga",
        10,
        1,
    )
    assert c.ingredients == () and c.atc is None
    assert c.findings[0].check is CheckType.IDENTITY
    assert "K60 onay bekleyen tutarsızlık" in c.findings[0].rule


def test_resolve_forziga_with_approved_correction_dapagliflozin_a10bk01(tmp_path):
    rule_base = _rule_base(
        tmp_path, inconsistent=[FORZIGA_BARCODE], correction=[FORZIGA_BARCODE]
    )
    c = _resolve(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert (c.ingredients, c.atc, c.findings) == (("dapagliflozin",), "A10BK01", ())


def test_resolve_forziga_without_inconsistency_file_resolved_with_ilaclardb_value(
    tmp_path,
):
    c = _resolve(IdentityResolver(_rule_base(tmp_path)), "Forziga", 10, 1)
    assert c.atc == "A10BK01" and c.ingredients == ("flurbiprofen",) and not c.findings


# Aynı markanın iki gerçek ürünü (ikisi de Mirabegron, aynı ATC)
UROTREXIN = (8699527030076, 8699527030069)


def test_resolve_mixed_brand_inconsistent_product_excluded_consistent_product_resolves(
    tmp_path,
):
    rule_base = _rule_base(tmp_path, inconsistent=[UROTREXIN[0]])
    c = _resolve(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.ingredients == ("mirabegron",) and not c.findings


def test_resolve_all_candidates_inconsistent_identity_finding(tmp_path):
    c = _resolve(
        IdentityResolver(_rule_base(tmp_path, inconsistent=list(UROTREXIN))),
        "Urotrexin",
        50,
        1,
    )
    assert c.atc is None and "K60 onay bekleyen tutarsızlık" in c.findings[0].rule


def test_resolve_ingredient_name_mixed_case_inconsistent_products_not_counted_evidence(
    tmp_path, identity_table
):
    # Flurbiprofen etiketli ürünlerin A10BK01'lileri yanlış etiketli (K60); çıkınca yalnız A01AD kalır
    wrong = [
        u.barcode
        for u in identity_table.products
        if u.ingredients == ["Flurbiprofen"] and u.atc == "A10BK01"
    ]
    c = _resolve(
        IdentityResolver(_rule_base(tmp_path, inconsistent=wrong)),
        "Flurbiprofen",
        10,
        1,
    )
    assert (c.ingredients, c.atc, c.findings) == (("flurbiprofen",), "A01AD", ())


def test_resolve_ingredient_name_dapagliflozin_forziga_found_via_approved_correction(
    tmp_path,
):
    rule_base = _rule_base(
        tmp_path, inconsistent=[FORZIGA_BARCODE], correction=[FORZIGA_BARCODE]
    )
    c = _resolve(IdentityResolver(rule_base), "Dapagliflozin", 10, 1)
    assert (c.ingredients, c.atc, c.findings) == (("dapagliflozin",), "A10BK01", ())


def test_resolve_combination_product_returns_all_ingredients(resolver):
    c = _resolve(resolver, "Exforge")
    assert len(c.ingredients) == 2 and c.atc == "C09DB01" and not c.findings


def test_resolve_forziga_out_of_audit_awaits_approval_k64_identity_finding(tmp_path):
    rule_base = _rule_base(tmp_path, out_of_audit=[FORZIGA_BARCODE])
    c = _resolve(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert c.ingredients == () and c.atc is None
    assert c.findings[0].check is CheckType.IDENTITY
    assert "K64 denetim dışı" in c.findings[0].rule
    assert "K60" not in c.findings[0].rule


def test_resolve_forziga_out_of_audit_recovered_by_approved_correction(tmp_path):
    rule_base = _rule_base(
        tmp_path, out_of_audit=[FORZIGA_BARCODE], correction=[FORZIGA_BARCODE]
    )
    c = _resolve(IdentityResolver(rule_base), "Forziga", 10, 1)
    assert (c.ingredients, c.atc, c.findings) == (("dapagliflozin",), "A10BK01", ())


def test_resolve_mixed_brand_out_of_audit_product_excluded_consistent_product_resolves(
    tmp_path,
):
    rule_base = _rule_base(tmp_path, out_of_audit=[UROTREXIN[0]])
    c = _resolve(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.ingredients == ("mirabegron",) and not c.findings


SANOSITA = (
    8699536093703,
    8699536093697,
    8699536093710,
)  # aynı ad, 3 ürün, aynı etken/ATC


def test_resolve_k69_more_than_half_of_candidates_inconsistent_not_resolved(tmp_path):
    rule_base = _rule_base(tmp_path, inconsistent=list(SANOSITA[:2]))
    c = _resolve(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69 çoğunluk tutarsız" in c.findings[0].rule
    assert c.findings[0].action_set == [FindingAction.RULE_MISSING]


def test_resolve_k69_inconsistent_minority_resolved_by_consistent_majority(tmp_path):
    rule_base = _rule_base(tmp_path, inconsistent=[SANOSITA[0]])
    c = _resolve(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc == "A10BD07" and not c.findings


def test_resolve_k69_exactly_half_inconsistent_existing_behavior_consistent_neighbor_resolves(
    tmp_path,
):
    rule_base = _rule_base(
        tmp_path, inconsistent=[UROTREXIN[0]]
    )  # 1 / 2: "fazlası" değil
    c = _resolve(IdentityResolver(rule_base), "Urotrexin", 50, 1)
    assert c.ingredients == ("mirabegron",) and not c.findings


def test_resolve_k69_out_of_audit_products_not_counted(tmp_path):
    # 1 tutarsız + 2 denetim dışı (K64): denetim dışılar sayıma girmez; tutarsız ürün çıkınca kalan aday yok,
    # sonuç K60/K64 bulgusudur, K69 çoğunluk gerekçesi değil
    rule_base = _rule_base(
        tmp_path, inconsistent=[SANOSITA[0]], out_of_audit=list(SANOSITA[1:])
    )
    c = _resolve(IdentityResolver(rule_base), "Sanosita Plus Kapli", 50, 1)
    assert c.atc is None and "K69" not in c.findings[0].rule


# K74: ek_atc ve grup_kodu, gerçek taban (rules/archive/drug_ingredient_correction_approved.json)
def test_atc_set_k74_flexo_etofenamate_m01ag_and_m02aa06(rule_base):
    assert {"M01AG", "M02AA06"} <= IdentityResolver(rule_base).atc_set("etofenamat")


def test_atc_set_k74_extra_atc_added_to_set_primary_atc_unchanged(tmp_path):
    rule_base = _rule_base(
        tmp_path,
        inconsistent=[FORZIGA_BARCODE],
        correction=[FORZIGA_BARCODE],
        extra_atc=["A10BK99"],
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
    assert c.atc == "M01AG" and c.ingredients == ("etofenamat",) and not c.findings


def test_resolve_k74_group_coded_telmodip_plus_resolves(rule_base):
    c = _resolve(IdentityResolver(rule_base), "Telmodip Plus", 80, 1)
    assert c.atc == "C09DX" and "telmisartan" in c.ingredients and not c.findings


def test_resolve_k74_tenoretic_c07cb03(rule_base):
    c = _resolve(IdentityResolver(rule_base), "Tenoretic", 100, 1)
    assert c.atc == "C07CB03" and c.ingredients == ("atenolol", "klortalidon")


def test_correction_k74_group_code_read_and_adds_no_tool_behavior(rule_base):
    d = rule_base.correction(8697927014498)  # TELMODIP PLUS: C09DX grup kodu
    assert d.is_group_code is True and d.atc == "C09DX"


# K75: kombinasyon etken adı bileşenlere bölünür; kombinasyon ATC'si tek etkene karışmaz
def test_atc_set_k75_combination_code_not_confused_with_single_ingredient(rule_base):
    # AMLIPIN 8680199094190: amlodipin + lisinopril, C09BB03
    assert "C09BB03" not in IdentityResolver(rule_base).atc_set("amlodipin")


def test_resolve_k75_amlipin_two_component_root(rule_base):
    c = _resolve(IdentityResolver(rule_base), "Amlipin", 5, 1)
    assert (
        c.ingredients == ("amlodipin besilat", "lisinopril dihidrat")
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
        # K165: tire (bir yanı boşluklu), satır sonu kalıntısı ve tuz sonrası boşluk da ayırıcıdır
        ("Ampisilin- Sulbaktam", ("ampisilin", "sulbaktam")),
        ("Budesonid - Formoterol Fumarat", ("budesonid", "formoterol fumarat")),
        (
            "kandesartan sileksetil_x000D_\namlodipin besilat_x000D_\nhidroklorotiyazid",
            ("kandesartan sileksetil", "amlodipin besilat", "hidroklorotiyazid"),
        ),
        ("Verapamil hidroklorür Trandolapril", ("verapamil", "trandolapril")),
        # K165: bitişik tire (tuz/ön ek biçimi) ve tuza ait hidrat sözcüğü bölünmez
        ("naproksen-sodyum", ("naproksen sodyum",)),
        ("Verapamil Hidroklorür Dihidrat", ("verapamil",)),
    ],
)
def test_roots_k75_and_plus_slash_split_at_word_boundary(rule_base, raw, expected):
    assert IdentityResolver(rule_base)._roots(raw) == expected


def test_resolve_k85_v06_nutrition_product_out_of_audit_k64_identity_finding(resolver):
    c = _resolve(resolver, "Aptamil AR 400 G")
    assert c.ingredients == () and c.atc is None
    assert "K64 denetim dışı" in c.findings[0].rule


def _stub_resolver(*atcs, ingredient="x"):
    products = [
        SimpleNamespace(
            name=f"P{i}", name_normalized=f"p{i}", ingredients=[ingredient],
            atc=atc, barcode=i, strength_mg=None,
        )
        for i, atc in enumerate(atcs)
    ]  # fmt: skip
    return IdentityResolver(
        SimpleNamespace(
            drug_identity_raw=SimpleNamespace(products=products),
            kub_ingredients=lambda: frozenset({ingredient}),
            correction=lambda _: None,
            is_unapproved_inconsistent=lambda _: False,
            is_out_of_audit=lambda _: False,
        )
    )


@pytest.mark.parametrize(
    ("atcs", "atc"),
    [
        (("J01MA02", "S01AE03"), "J01MA02"),
        (("M01AB05", "M02AA15", "D11AX18", "S01BC03"), "M01AB05"),
        (
            ("S01AE03", "D06AX"),
            None,
        ),  # yalnız topikal: eleme yok, mevcut davranış (belirsiz)
        (("L04AX03", "L01BA01"), None),
        (("C08DA01", "C09BB10"), None),
        (("M01AB05", "M01AE01", "S01BC03"), None),  # elemeden sonra hâlâ iki sistemik
        (
            ("D01BA02", "D01AE15"),
            "D01BA02",
        ),  # K165: D01B sistemik antifungal topikal sayılmaz
    ],
)
def test_resolve_k163_topical_atc_prefixes_dropped_only_when_systemic_remains(
    atcs, atc
):
    c = _resolve(_stub_resolver(*atcs), "x")
    assert c.atc == atc
    if atc is None:
        assert c.findings[0].action_set == [FindingAction.RULE_MISSING]
    else:
        assert not c.findings


@pytest.mark.parametrize(
    ("name", "atc"),
    [
        ("Siprofloksasin", "J01MA02"),
        ("Levofloksasin", "J01MA12"),
        ("Gentamisin", "J01GB03"),
    ],
)
def test_resolve_k163_real_base_systemic_atc(real_rule_base, name, atc):
    c = _resolve(IdentityResolver(real_rule_base), name)
    assert c.atc == atc and not c.findings


@pytest.mark.parametrize(
    ("name", "atc"),
    [
        ("Ampisilin", "J01CA01"),
        ("Kandesartan", "C09CA06"),
        ("Verapamil", "C08DA01"),
        ("Terbinafin", "D01BA02"),
    ],
)
def test_resolve_k165_real_base_combination_and_d01b_resolved(
    real_rule_base, name, atc
):
    c = _resolve(IdentityResolver(real_rule_base), name)
    assert c.atc == atc and not c.findings


@pytest.mark.parametrize("name", ["Budesonid", "Flurbiprofen", "Metotreksat"])
def test_resolve_k165_real_base_still_ambiguous_no_silent_pass(real_rule_base, name):
    c = _resolve(IdentityResolver(real_rule_base), name)
    assert c.atc is None and c.findings


def test_resolve_sefaklor_ham_etkenli_teofilin_ve_tenofovir_urunleri_dogru_etkene_cozulur(
    real_rule_base,
):
    """K183(3): ilaclardb ham etkeni 'Sefaklor' olan R03DA04/J05AF07 ürünleri onaylı düzeltmeyle çözülür."""
    products = json.loads((ROOT / "data" / "drug_identity.json").read_text("utf-8"))[
        "products"
    ]
    by_atc = {"R03DA04": "teofilin", "J05AF07": "tenofovir"}
    cases = [
        (p["name"], by_atc[p["atc"]])
        for p in products
        if p["atc"] in by_atc
        and any("sefaklor" in r.lower() for r in p["raw_ingredients"])
    ]
    assert cases, "ham 'Sefaklor' etkenli teofilin/tenofovir ürünü bulunamadı"
    resolver = IdentityResolver(real_rule_base)
    for name, expected in cases:
        c = _resolve(resolver, name)
        assert not c.findings, name
        assert any(i.lower().startswith(expected) for i in c.ingredients), name
        assert not any("sefaklor" in i.lower() for i in c.ingredients), name
