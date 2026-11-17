from dataclasses import replace
from datetime import date

import pytest

from rxlab.contracts.ek4e import Ek4eRow, Ek4eTable
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.tool_output import is_regulatory_finding
from rxlab.text import normalize_class_key
from rxlab.tools import rule_checks as ke
from rxlab.tools.identity import IdentityResolver


def _c(rule_base, reading):
    resolver = IdentityResolver(rule_base)
    return [resolver.resolve(i) for i in reading.drugs]


def test_duplicate_therapy_t3_arveles_voltaren_m01a_warn_k50(rule_base, make_reading):
    o = make_reading([("Arveles", 25, 2), ("Voltaren", 75, 2)])
    (b,) = ke.duplicate_therapy_findings(_c(rule_base, o))
    assert (b.check, b.action_set) == (
        CheckType.DUPLICATE_THERAPY,
        [FindingAction.WARN],
    )


def test_duplicate_therapy_different_class_produces_no_finding(rule_base, make_reading):
    assert (
        ke.duplicate_therapy_findings(
            _c(rule_base, make_reading([("Glifor", 1000, 2), ("Arveles", 25, 2)]))
        )
        == []
    )


def test_interaction_t3_verapamil_colchicine_kub_severity_direct_ingredient(
    rule_base, make_reading
):
    o = make_reading([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)])
    (b,) = ke.interaction_findings(rule_base, _c(rule_base, o))
    assert b.action_set == [FindingAction.DOSE_LIMIT] and "örnek amaçlı" in b.source
    assert ke.interaction_conflicts(rule_base, _c(rule_base, o)) == []


def test_interaction_t3_colchicine_clarithromycin_class_and_conflict_heavier_taken(
    rule_base, make_reading
):
    o = make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    c = _c(rule_base, o)
    (b,) = ke.interaction_findings(rule_base, c)
    (conflict,) = ke.interaction_conflicts(rule_base, c)
    assert b.action_set == [FindingAction.CONTRAINDICATED]
    assert set(conflict.severities) == {
        FindingAction.CONTRAINDICATED,
        FindingAction.WARN,
    }
    assert len(conflict.drugs) == 2 and len(conflict.sources) == 2


def test_interaction_class_key_keeps_digits_k138(rule_base):
    assert "guclu cyp3a4 inhibitorleri" in rule_base.drug_class_ingredients.drug_classes
    assert (
        normalize_class_key("güçlü CYP3A4 inhibitörleri")
        == "guclu cyp3a4 inhibitorleri"
    )


def test_pregnancy_t3_29_y_f_pregnant_warfarin_contraindication(
    rule_base, make_reading
):
    o = make_reading(
        [("Warfmadin", 5, 1)], age=29, sex="K", pregnancy=True, pregnancy_weeks=10
    )
    (b,) = ke.pregnancy_findings(rule_base, o, _c(rule_base, o))
    assert b.action_set == [FindingAction.CONTRAINDICATED]


def test_pregnancy_t3_32_y_f_not_written_uncertain_set_pregnancy_missing_k43(
    rule_base, make_reading
):
    o = make_reading([("Warfmadin", 5, 1)], age=32, sex="K")
    (b,) = ke.pregnancy_findings(rule_base, o, _c(rule_base, o))
    assert set(b.action_set) == {FindingAction.CONTRAINDICATED, FindingAction.NO_ISSUE}
    assert b.missing_fields == ["pregnancy"]


def test_pregnancy_t3_55_y_f_out_of_range_not_tried(rule_base, make_reading):
    o = make_reading([("Warfmadin", 5, 1)], age=55, sex="K")
    assert ke.pregnancy_findings(rule_base, o, _c(rule_base, o)) == []


def test_pregnancy_no_sex_not_tried(rule_base, make_reading):
    o = make_reading([("Warfmadin", 5, 1)], age=30)
    assert ke.pregnancy_findings(rule_base, o, _c(rule_base, o)) == []


def test_allergy_t3_penicillin_largopen_atc_class_contraindication(
    rule_base, make_reading
):
    o = make_reading([("Largopen", 1000, 2)], allergies=["Penisilin"])
    (b,) = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert (b.check, b.action_set) == (
        CheckType.ALLERGY,
        [FindingAction.CONTRAINDICATED],
    )


def test_allergy_field_empty_no_finding(rule_base, make_reading):
    o = make_reading([("Largopen", 1000, 2)], allergies=[])
    assert ke.allergy_findings(rule_base, o, _c(rule_base, o)) == []


def test_allergy_unrelated_drug_no_finding(rule_base, make_reading):
    o = make_reading([("Glifor", 1000, 2)], allergies=["Penisilin"])
    assert ke.allergy_findings(rule_base, o, _c(rule_base, o)) == []


def _single_row_ek4e(rule_base, **field):
    """SENTETİK satır: gerçek tabloda saf branş koşullu, etken adıyla birebir eşleşen satır yok."""
    rule_base_field = dict(  # noqa: C408
        index=0, section="sentetik", no="S1", drug="Tamsulosin", raw_rule="x", rule="x",
        valid=True, codes=[], specialties=["üroloji"], report_required=None, extra_condition=None,
        free_text=True, defer=False, structured_on=date(2026, 11, 14),
    )  # fmt: skip
    row = Ek4eRow(**{**rule_base_field, **field})
    e = Ek4eTable(meta=rule_base.ek4e.meta, code_definitions={}, rows=[row])
    return replace(rule_base, ek4e=e)


def _ek4e(t, o):
    return ke.ek4e_findings(t, o, _c(t, o))


def test_ek4e_specialty_not_met_regulatory_mismatch_synthetic_row(
    rule_base, make_reading
):
    t = _single_row_ek4e(rule_base)
    o = make_reading([("Flomax", 0.4, 1)], physician_specialty="Dahiliye")
    (b,) = _ek4e(t, o)
    assert (b.check, b.action_set) == (
        CheckType.EK4E,
        [FindingAction.REGULATORY_MISMATCH],
    )


def test_ek4e_specialty_matches_compliant_synthetic_row(rule_base, make_reading):
    t = _single_row_ek4e(rule_base)
    o = make_reading([("Flomax", 0.4, 1)], physician_specialty="Üroloji")
    assert _ek4e(t, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_ek4e_specialty_not_written_uncertain_physician_specialty_missing_synthetic_row(
    rule_base, make_reading
):
    t = _single_row_ek4e(rule_base)
    (b,) = _ek4e(t, make_reading([("Flomax", 0.4, 1)]))
    assert set(b.action_set) == {
        FindingAction.NO_ISSUE,
        FindingAction.REGULATORY_MISMATCH,
    }
    assert b.missing_fields == ["physician_specialty"]


def test_ek4e_ky_code_compliant_synthetic_row(rule_base, make_reading):
    t = _single_row_ek4e(rule_base, codes=["KY"], specialties=[])
    assert _ek4e(t, make_reading([("Flomax", 0.4, 1)], physician_specialty="Dahiliye"))[
        0
    ].action_set == [FindingAction.NO_ISSUE]


@pytest.mark.parametrize(
    "field",
    [
        {"codes": ["UH-P"]},
        {"report_required": True},
        {"extra_condition": "x"},
        {"defer": True},
    ],
)
def test_ek4e_conditions_outside_phase3_missing_rule_synthetic_row(
    rule_base, make_reading, field
):
    t = _single_row_ek4e(rule_base, **field)
    assert _ek4e(t, make_reading([("Flomax", 0.4, 1)], physician_specialty="Üroloji"))[
        0
    ].action_set == [FindingAction.RULE_MISSING]


def test_ek4e_ingredient_without_row_produces_no_finding(rule_base, make_reading):
    t = _single_row_ek4e(rule_base)
    assert _ek4e(t, make_reading([("Glifor", 1000, 2)])) == []


def _rows_ek4e(rule_base, *rows):
    """SENTETİK EK-4/E: (no, ilac, kodlar) satırları."""
    full_match = [
        Ek4eRow(
            index=i, section="sentetik", no=no, drug=drug, raw_rule="x", rule="x",
            valid=True, codes=codes, specialties=[], report_required=None, extra_condition=None,
            free_text=False, defer=False, structured_on=date(2026, 11, 14),
        )
        for i, (no, drug, codes) in enumerate(rows)
    ]  # fmt: skip
    e = Ek4eTable(meta=rule_base.ek4e.meta, code_definitions={}, rows=full_match)
    return replace(rule_base, ek4e=e)


def test_ek4e_real_table_augmentin_links_to_combination_row_missing_rule_by_route(
    rule_base, make_reading
):
    # Satır 1 yalnız "Amoksisilin" (KY); Augmentin'e NO_ISSUE verilmez (K59-5)
    (b,) = _ek4e(rule_base, make_reading([("Augmentin", 1000, 2)]))
    assert b.action_set == [FindingAction.RULE_MISSING]
    assert b.rule == "EK-4/E satır 2, 2.1"


def test_ek4e_real_table_single_ingredient_amoxicillin_row_1_compliant(
    rule_base, make_reading
):
    (b,) = _ek4e(rule_base, make_reading([("Largopen", 1000, 2)]))
    assert b.action_set == [FindingAction.NO_ISSUE] and b.rule == "EK-4/E satır 1"


def test_ek4e_form_suffix_oral_row_matches(rule_base, make_reading):
    t = _rows_ek4e(rule_base, ("1", "Klaritromisin Oral", ["KY"]))
    (b,) = _ek4e(t, make_reading([("Klacid", 500, 2)]))
    assert b.action_set == [FindingAction.NO_ISSUE]


def test_ek4e_rows_split_by_route_route_unknown_missing_rule(rule_base, make_reading):
    t = _rows_ek4e(
        rule_base,
        ("1", "Klaritromisin Oral", ["KY"]),
        ("1.1", "Klaritromisin Parenteral", ["UH-P"]),
    )
    assert _ek4e(t, make_reading([("Klacid", 500, 2)]))[0].action_set == [
        FindingAction.RULE_MISSING
    ]


def test_ek4e_rows_split_by_route_same_result_route_not_needed(rule_base, make_reading):
    t = _rows_ek4e(
        rule_base,
        ("1", "Klaritromisin Oral", ["KY"]),
        ("1.1", "Klaritromisin Parenteral", ["KY"]),
    )
    assert _ek4e(t, make_reading([("Klacid", 500, 2)]))[0].action_set == [
        FindingAction.NO_ISSUE
    ]


def test_ek4e_combination_product_not_linked_to_single_component_row_only(
    rule_base, make_reading
):
    t = _rows_ek4e(rule_base, ("1", "Amoksisilin", ["KY"]))
    (b,) = _ek4e(t, make_reading([("Augmentin", 1000, 2)]))
    assert b.action_set == [FindingAction.RULE_MISSING]


def test_ek4e_combination_row_not_linked_to_single_ingredient_product(
    rule_base, make_reading
):
    t = _rows_ek4e(rule_base, ("2", "Amoksisilin-Klavulanat (Oral)", ["KY"]))
    assert _ek4e(t, make_reading([("Largopen", 1000, 2)])) == []


def test_ek4e_comma_separated_alternative_list_links_to_every_ingredient(
    rule_base, make_reading
):
    t = _rows_ek4e(rule_base, ("1", "Klaritromisin, Amoksisilin", ["KY"]))
    assert _ek4e(t, make_reading([("Largopen", 1000, 2)]))[0].action_set == [
        FindingAction.NO_ISSUE
    ]


def test_ek4e_real_table_single_string_combination_tazeracin_to_piperacillin_tazobactam_row(
    rule_base, make_reading
):
    # ilaclardb etkeni tek dizgi: "Piperasilin sodyum Tazobaktam sodyum"; satır 9 (yalnız Piperasilin) değil
    (b,) = _ek4e(rule_base, make_reading([("Tazeracin", 4500, 3)]))
    assert b.rule == "EK-4/E satır 10"


def test_ek4e_real_table_single_string_combination_sulbactam_not_linked_to_ampicillin_row(
    rule_base, make_reading
):
    (b,) = _ek4e(rule_base, make_reading([("Sulbaksit", 1000, 3)]))
    # K165: Sulbaksit artık iki bileşen (ampisilin, sulbaktam); EK-4/E satırı tek bileşen
    # "Ampisilin Sulbaktam" olduğu için örtülmez: sessiz geçiş yok, kural eksik (satır 3 de bağlanmaz)
    assert b.action_set == [FindingAction.RULE_MISSING]
    assert "tüm bileşenlerini kapsayan satır yok" in b.rule


def test_ek4e_single_string_combination_with_own_row_compliant(rule_base, make_reading):
    t = _rows_ek4e(rule_base, ("1", "Piperasilin-Tazobaktam", ["KY"]))
    assert _ek4e(t, make_reading([("Tazeracin", 4500, 3)]))[0].action_set == [
        FindingAction.NO_ISSUE
    ]


def test_ek4e_single_string_combination_without_row_missing_rule_k66(
    rule_base, make_reading
):
    # Yalnız bir bileşenin KY satırı var: kombinasyona uygulanmaz, sessiz geçilmez
    t = _rows_ek4e(rule_base, ("1", "Piperasilin", ["KY"]), ("2", "Tazobaktam", ["KY"]))
    (b,) = _ek4e(t, make_reading([("Tazeracin", 4500, 3)]))
    assert b.action_set == [FindingAction.RULE_MISSING]


def _resolution(name, ingredients, atc):
    from rxlab.tools.resolution import Resolution

    return Resolution(name, ingredients, atc, 0.0, float("inf"), (), ())


@pytest.mark.parametrize(
    "text",
    [
        "Penisilinler",
        "penisilin alerjisi",
        "Penisiline alerjisi var",
        "PENİSİLİN",
        "Beta-laktam",
        "Beta laktam antibiyotikler",
    ],
)
def test_allergy_spelling_variants_largopen_contraindication(
    rule_base, make_reading, text
):
    o = make_reading([("Largopen", 1000, 2)], allergies=[text])
    (b,) = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert b.action_set == [FindingAction.CONTRAINDICATED], text


@pytest.mark.parametrize("text", ["Sefalosporin", "Sefalosporinler", "Beta-laktam"])
def test_allergy_cephalosporin_and_beta_lactam_match_atc_j01d(
    rule_base, make_reading, text
):
    o = make_reading(allergies=[text])
    c = [_resolution("Zinnat", ("sefuroksim",), "J01DC02")]
    (b,) = ke.allergy_findings(rule_base, o, c)
    assert b.action_set == [FindingAction.CONTRAINDICATED]


@pytest.mark.parametrize(
    ("atc", "contra"),
    [
        ("J01DB01", True),
        ("J01DC02", True),
        ("J01DD01", True),
        ("J01DE01", True),
        ("J01DI54", True),  # seftolozan: sefalosporin
        ("J01DI03", False),  # faropenem: penem, K66 dışında bırakır
        ("J01DH02", False),  # karbapenem
    ],
)
def test_allergy_cephalosporin_class_k66_j01di_cephalosporin_only(
    rule_base, make_reading, atc, contra
):
    o = make_reading(allergies=["Sefalosporin"])
    findings = ke.allergy_findings(rule_base, o, [_resolution("X", ("x",), atc)])
    assert (
        [b.action_set for b in findings if "tanınmadı" not in b.rule]
        == [[FindingAction.CONTRAINDICATED]]
    ) is contra


_AMOXICILLIN = ("Largopen", ("amoksisilin",), "J01CA04")
_CEFUROXIME = ("Zinnat", ("sefuroksim",), "J01DC02")
_METFORMIN = ("Glifor", ("metformin",), "A10BA02")


def _allergy_actions(rule_base, make_reading, text):
    o = make_reading(allergies=[text])
    c = [_resolution(*x) for x in (_AMOXICILLIN, _CEFUROXIME, _METFORMIN)]
    return {b.drugs[0]: b.action_set for b in ke.allergy_findings(rule_base, o, c)}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Penisilinlere alerjisi", {"amoksisilin"}),
        ("Penisilinlere alerjisi var", {"amoksisilin"}),
        ("Sefalosporinlere", {"sefuroksim"}),
        ("Beta laktam antibiyotiklere", {"amoksisilin", "sefuroksim"}),
        ("Beta-laktamlara", {"amoksisilin", "sefuroksim"}),
        ("Betalaktamlara alerji", {"amoksisilin", "sefuroksim"}),
        ("Sefalosporin grubu", {"sefuroksim"}),
        ("Penisilin grubuna alerjisi", {"amoksisilin"}),
        ("penisilin ve sefalosporin", {"amoksisilin", "sefuroksim"}),
        ("Penisilinler, sefalosporinler", {"amoksisilin", "sefuroksim"}),
    ],
)
def test_allergy_turkish_suffixes_and_list_k66_contraindication(
    rule_base, make_reading, text, expected
):
    result = _allergy_actions(rule_base, make_reading, text)
    assert {
        k for k, v in result.items() if v == [FindingAction.CONTRAINDICATED]
    } == expected
    assert not any(v == [FindingAction.RULE_MISSING] for v in result.values()), result


@pytest.mark.parametrize(
    "text",
    ["var yok", "yok var", "Penisilin yok alerjisi", "alerjisi var", "Iyot"],
)
def test_allergy_ambiguous_text_not_silently_passed_missing_rule(
    rule_base, make_reading, text
):
    result = _allergy_actions(rule_base, make_reading, text)
    assert set(result) == {"amoksisilin", "sefuroksim", "metformin"}, text
    assert all(v == [FindingAction.RULE_MISSING] for v in result.values()), text


def _allergy_all_actions(
    rule_base, make_reading, allergies, drugs=(("Largopen", 1000, 2),)
):
    o = make_reading(list(drugs), allergies=allergies)
    return [b.action_set for b in ke.allergy_findings(rule_base, o, _c(rule_base, o))]


# K67: araç alerji metninde olumsuzluk aramaz; tanımadığı her öğe RULE_MISSING. Sessiz yanlış negatif yok.
@pytest.mark.parametrize(
    "text",
    [
        "Penisilinle anafilaksi. Diğer alerji yok.",
        "Penisilin alerjisi. Diğer ilaç alerjisi yok",
        "Penisilin allerjisi: döküntü. Sefalosporin yok",
        "amoksisilin: ürtiker. sefalosporin yok",
        "Penisilin - anafilaksi. Sulfa yok",
        "Alerji öyküsü: penisilin. Lateks alerjisi yok",
        "Penisilin\nAlerji yok",
        "Penisilin. Alerji yok",
        "Penisilin, alerji yok",
        "Penisilin; alerjisi yok",
        "Penisilin alerjisi yok",
        "penisilin alerjisi (-)",
        "Penisilin dışında alerjisi yok",
        "Penisilin hariç alerjisi yok",
        "Penisilin alerjisi var, lateks yok",
        "Penisilin alerjisi olmadığını belirtiyor",
        "penisilin değil",
        "Penisilin alerjisi bulunmamaktadır",
        "penisilin alerjisi yok, amoksisilin alerjisi var",
        "Penisilin alerjisi yok fakat amoksisilinle döküntü",
    ],
)
def test_allergy_k67_negative_text_never_without_finding(rule_base, make_reading, text):
    actions = _allergy_all_actions(rule_base, make_reading, [text])
    assert actions, text
    assert all(
        e in ([FindingAction.CONTRAINDICATED], [FindingAction.RULE_MISSING])
        for e in actions
    ), text


@pytest.mark.parametrize(
    "text",
    ["alerji yok", "yok", "Alerjisi yoktur", "NKDA", "Hayır", "penisilin alerjisi yok"],
)
def test_allergy_k67_negative_expression_only_missing_rule(
    rule_base, make_reading, text
):
    assert _allergy_all_actions(rule_base, make_reading, [text]) == [
        [FindingAction.RULE_MISSING]
    ]


def test_allergy_k67_empty_list_no_finding(rule_base, make_reading):
    assert _allergy_all_actions(rule_base, make_reading, []) == []


def test_allergy_k67_allergen_name_and_negative_item_both_processed(
    rule_base, make_reading
):
    # Model K67'ye göre ["penisilin"] yazar; olumsuz öğe gelirse yanında yine tanınan ad işlenir
    assert _allergy_all_actions(
        rule_base, make_reading, ["penisilin", "alerji yok"]
    ) == [
        [FindingAction.CONTRAINDICATED],
        [FindingAction.RULE_MISSING],
    ]


def test_allergy_cross_class_cross_reaction_not_added_penicillin_not_to_cephalosporin(
    rule_base, make_reading
):
    # Çapraz reaksiyon kaynaksız klinik karar: kullanıcıya soru (rapor)
    o = make_reading(allergies=["Penisilin"])
    c = [_resolution("Zinnat", ("sefuroksim",), "J01DC02")]
    assert ke.allergy_findings(rule_base, o, c) == []
    o2 = make_reading(allergies=["Sefalosporin"])
    assert (
        ke.allergy_findings(
            rule_base, o2, _c(rule_base, make_reading([("Largopen", 1000, 2)]))
        )
        == []
    )


def test_allergy_unrecognized_text_not_silently_passed_missing_rule(
    rule_base, make_reading
):
    o = make_reading([("Largopen", 1000, 2), ("Glifor", 1000, 2)], allergies=["Iyot"])
    findings = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert [b.drugs for b in findings] == [["amoksisilin"], ["metformin"]]
    assert all(
        b.action_set == [FindingAction.RULE_MISSING] and "Iyot" in b.rule
        for b in findings
    )
    assert not any(is_regulatory_finding(b) for b in findings)


def test_allergy_known_ingredient_not_missing_rule_for_other_drug(
    rule_base, make_reading
):
    o = make_reading([("Glifor", 1000, 2)], allergies=["Varfarin"])
    assert ke.allergy_findings(rule_base, o, _c(rule_base, o)) == []


def test_interaction_single_kub_direct_and_class_row_different_severity_not_conflict_heavier_taken(
    rule_base, make_reading
):
    from rxlab.contracts.kub import InteractionRule

    rules = []
    for k in rule_base.kub.rules:
        if k.active_ingredient == "klaritromisin":
            k = k.model_copy(update={"interactions": []})
        elif k.active_ingredient == "kolsisin":
            ek = InteractionRule(
                partner="klaritromisin", action=FindingAction.WARN, source="sentetik"
            )
            k = k.model_copy(update={"interactions": [*k.interactions, ek]})
        rules.append(k)
    t = replace(rule_base, kub=rule_base.kub.model_copy(update={"rules": rules}))
    c = _c(t, make_reading([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]))
    (b,) = ke.interaction_findings(t, c)
    assert b.action_set == [FindingAction.CONTRAINDICATED]
    assert ke.interaction_conflicts(t, c) == []


def test_ek4d_k63_missing_rule_and_regulatory_mismatch_produced_together_in_same_prescription(
    rule_base, make_reading
):
    # Glifor: EK-4/D, I10 ile REGULATORY_MISMATCH; Voltaren: hastalık alanı boş yaprak RULE_MISSING (K63)
    from rxlab.tools.rule_checks import ek4d_findings

    o = make_reading(
        [("Glifor", 1000, 2), ("Voltaren", 75, 2)], diagnosis_icd10=["I10"]
    )
    b = ek4d_findings(rule_base, o, _c(rule_base, o))
    assert sorted(x.action_set[0].value for x in b) == [
        "REGULATORY_MISMATCH",
        "RULE_MISSING",
    ]
    assert all(is_regulatory_finding(x) for x in b)


def test_ek4d_combine_alternative_leaves_one_compliant_compliant_else_missing_rule_first():
    from rxlab.tools.rule_checks import _combine

    assert (
        _combine([FindingAction.REGULATORY_MISMATCH, FindingAction.NO_ISSUE])
        is FindingAction.NO_ISSUE
    )
    assert (
        _combine([FindingAction.REGULATORY_MISMATCH, FindingAction.RULE_MISSING])
        is FindingAction.RULE_MISSING
    )
    assert (
        _combine([FindingAction.REGULATORY_MISMATCH])
        is FindingAction.REGULATORY_MISMATCH
    )


def test_allergy_finding_is_not_regulatory(rule_base, make_reading):
    o = make_reading([("Largopen", 1000, 2)], allergies=["Penisilin"])
    assert not any(
        is_regulatory_finding(b)
        for b in ke.allergy_findings(rule_base, o, _c(rule_base, o))
    )


def test_ek4e_k67_ingredient_word_left_unmatched_to_row_after_salt_dropped_missing_rule(
    rule_base, make_reading
):
    # Ö4: "imipenem monohidrat silastatin sodyum" (CILAPEM): silastatin satırı yok, "Imipenem" KY satırına NO_ISSUE bağlanmaz
    t = _rows_ek4e(rule_base, ("1", "Imipenem", ["KY"]))
    (b,) = _ek4e(t, make_reading([("Cilapem", 500, 3)]))
    assert b.action_set == [FindingAction.RULE_MISSING]


def test_ek4e_k67_ingredient_word_left_after_salt_dropped_amoxicillin_clavulanate_missing_rule(
    rule_base, make_reading
):
    from rxlab.tools.resolution import Resolution

    t = _rows_ek4e(rule_base, ("1", "Amoksisilin", ["KY"]))
    c = Resolution(
        "X", ("amoksisilin potasyum klavulanat",), "J01CR02", 0.0, float("inf"), (), ()
    )
    (b,) = ke.ek4e_findings(t, make_reading(), [c])
    assert b.action_set == [FindingAction.RULE_MISSING]


@pytest.mark.parametrize("text", ["-", "?", "", "  ", "...", "123", "(-)", "+", "!!!"])
def test_allergy_k67_item_without_allergen_name_missing_rule_not_skipped(
    rule_base, make_reading, text
):
    o = make_reading([("Largopen", 1000, 2)], allergies=[text])
    (b,) = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert b.action_set == [FindingAction.RULE_MISSING], repr(text)


@pytest.mark.parametrize("drug", ["Fucidin", "Metrolynx 500"])
def test_ek4e_k67_salts_combinations_word_noise_links_to_row(
    rule_base, make_reading, drug
):
    o = make_reading([(drug, 1, 1)])
    (b,) = _ek4e(rule_base, o)
    assert b.action_set == [FindingAction.NO_ISSUE], drug


@pytest.mark.parametrize("drug", ["Devapen 400", "Devapen 800", "Fenopen 1.200.000"])
def test_ek4e_k70_form_word_counted_if_in_row_parenthesis_links_to_row_8e(
    rule_base, make_reading, drug
):
    o = make_reading([(drug, 1, 1)])
    (b,) = _ek4e(rule_base, o)
    assert (b.rule, b.action_set) == ("EK-4/E satır 8", [FindingAction.NO_ISSUE]), drug


def test_ek4e_k70_liposomal_amphotericin_links_to_row_9a_not_classic(
    rule_base, make_reading
):
    o = make_reading([("Ambisome", 1, 1)])
    (b,) = _ek4e(rule_base, o)
    assert (b.rule, b.action_set) == (
        "EK-4/E satır 9",
        [FindingAction.RULE_MISSING],
    )  # 10-ANTİFUNGAL satır 9, Klasik satır 1 değil


def test_ek4e_k67_salt_remainder_only_partial_match_not_counted_heparin_sodium_no_finding(
    rule_base, make_reading
):
    o = make_reading([("Biemparin", 1, 1)])
    assert _ek4e(rule_base, o) == []


# --- K71: ilaç dışı alerjen, eşanlam, sınıf üyeliği, NSAİİ ---------------------------------


def _allergy_finding_actions(rule_base, make_reading, allergy, drugs):
    o = make_reading(allergies=[allergy])
    return [
        b.action_set
        for b in ke.allergy_findings(rule_base, o, [_resolution(*i) for i in drugs])
    ]


@pytest.mark.parametrize(
    "text",
    ["Lateks", "lateks alerjisi", "Polen", "Polenler", "Ev tozu"],
)  # fmt: skip
def test_allergy_k71_non_drug_list_produces_no_finding(rule_base, make_reading, text):
    assert (
        _allergy_finding_actions(rule_base, make_reading, text, [_AMOXICILLIN]) == []
    ), text


@pytest.mark.parametrize(
    "text",
    [
        "Iyot",
        "Sülfa",
        "Gıda",
        "İlaç",
        "Yumurta",
        "Fıstık",
        "Deniz ürünleri",
        "Lateks penisilin",
        "Lateks yok",
        "Lateks alerjisi yok",
    ],
)
def test_allergy_k71_item_not_in_list_or_mixed_missing_rule(
    rule_base, make_reading, text
):
    assert _allergy_finding_actions(rule_base, make_reading, text, [_METFORMIN]) == [
        [FindingAction.RULE_MISSING]
    ], text


def test_allergy_k71_non_drug_and_drug_separate_parts_drug_processed(
    rule_base, make_reading
):
    # "ve" parçalar: lateks sessiz, penisilin CONTRAINDICATED; başka bulgu çıkmaz (K72)
    assert _allergy_finding_actions(
        rule_base, make_reading, "Lateks ve penisilin", [_AMOXICILLIN]
    ) == [[FindingAction.CONTRAINDICATED]]


_ASPIRIN = ("Aspirin", ("asetilsalisilik asit",), "N02BA01")
_VOLTAREN = ("Voltaren", ("diklofenak",), "M01AB05")
_BRUFEN = ("Brufen", ("ibuprofen",), "M01AE01")
_CEFTRIAXONE = ("Rocephin", ("seftriakson",), "J01DD04")
_METAMIZOLE = ("Novalgin", ("metamizol",), "N02BB02")


def test_allergy_k71_aspirin_acetylsalicylic_acid_synonym(rule_base, make_reading):
    assert _allergy_finding_actions(rule_base, make_reading, "Aspirin", [_ASPIRIN]) == [
        [FindingAction.CONTRAINDICATED]
    ]
    assert _allergy_finding_actions(
        rule_base, make_reading, "Aspirin", [_VOLTAREN]
    ) == [[FindingAction.WARN]]


@pytest.mark.parametrize(
    ("allergy", "drug", "expected"),
    [
        ("Ampisilin", _AMOXICILLIN, [[FindingAction.CONTRAINDICATED]]),
        ("Ampisiline alerjisi", _AMOXICILLIN, [[FindingAction.CONTRAINDICATED]]),
        (
            "Amoksisilin",
            ("Augmentin", ("amoksisilin", "klavulanik asit"), "J01CR02"),
            [[FindingAction.CONTRAINDICATED]],
        ),
        ("Sefuroksim", _CEFTRIAXONE, [[FindingAction.CONTRAINDICATED]]),
        ("Seftriakson", _CEFUROXIME, [[FindingAction.CONTRAINDICATED]]),
        ("Seftriakson", _AMOXICILLIN, []),  # sınıflar arası geçiş yok (K66)
        ("Ampisilin", _CEFUROXIME, []),  # sınıflar arası geçiş yok (K66)
        ("Ampisilin", _CEFTRIAXONE, []),
        ("Sefuroksim", _AMOXICILLIN, []),
        ("Ampisilin", _METFORMIN, []),
        ("Ampisilin", ("Meronem", ("meropenem",), "J01DH02"), []),
        ("Meropenem", _CEFUROXIME, []),
        (
            "Meropenem",
            ("Tienam", ("imipenem", "silastatin"), "J01DH51"),
            [[FindingAction.CONTRAINDICATED]],
        ),
        (
            "Karbapenem",
            ("Tienam", ("imipenem", "silastatin"), "J01DH51"),
            [[FindingAction.CONTRAINDICATED]],
        ),
        ("Meropenem", ("Azactam", ("aztreonam",), "J01DF01"), []),  # aztreonam sınıfsız
        ("Meropenem", _AMOXICILLIN, []),
    ],
)
def test_allergy_k71_class_membership_same_class_contraindication_no_cross(
    rule_base, make_reading, allergy, drug, expected
):
    assert (
        _allergy_finding_actions(rule_base, make_reading, allergy, [drug]) == expected
    )


@pytest.mark.parametrize(
    ("allergy", "drug", "expected"),
    [
        ("Ibuprofen", _BRUFEN, [[FindingAction.CONTRAINDICATED]]),
        ("Ibuprofen", _VOLTAREN, [[FindingAction.WARN]]),
        ("Diklofenak", _BRUFEN, [[FindingAction.WARN]]),
        ("Ibuprofene alerjisi", _VOLTAREN, [[FindingAction.WARN]]),
        (
            "Ibuprofen",
            _ASPIRIN,
            [[FindingAction.WARN]],
        ),  # K72: aspirin ↔ M01A iki yönlü
        ("Ibuprofen", _METAMIZOLE, []),  # M01A dışı
        ("Aspirin", _VOLTAREN, [[FindingAction.WARN]]),  # K72
        ("Aspirin", _BRUFEN, [[FindingAction.WARN]]),
        ("Aspirin", _ASPIRIN, [[FindingAction.CONTRAINDICATED]]),
        ("Aspirin", _METAMIZOLE, []),
        (
            "Ibuprofen",
            ("Tikagrelor ASA", ("tikagrelor", "asetilsalisilik asit"), "B01AC30"),
            [[FindingAction.WARN]],
        ),
        ("Ibuprofen", _METFORMIN, []),
    ],
)
def test_allergy_k71_nsaii_same_ingredient_contraindication_m01a_other_ingredient_warn(
    rule_base, make_reading, allergy, drug, expected
):
    assert (
        _allergy_finding_actions(rule_base, make_reading, allergy, [drug]) == expected
    )


# K72: tanınan ama ATC'si belirlenemeyen alerjen sessiz geçmez (gerçek rules/archive/drug_ilaclardb_raw.json)
@pytest.mark.parametrize("allergy", ["sefoperazon", "ketorolak trometamin"])
def test_allergy_k72_recognized_ingredient_without_atc_missing_rule_per_drug(
    rule_base, make_reading, allergy
):
    actions = _allergy_finding_actions(
        rule_base, make_reading, allergy, [_CEFUROXIME, _VOLTAREN]
    )
    assert actions == [[FindingAction.RULE_MISSING]] * 2


@pytest.mark.parametrize(
    "allergy",
    [
        "ketorolak trometamin",
        "dietilamin salisilat",
        "klorheksidin glukonat benzidamin hcl",
    ],
)
def test_allergy_k72_nsaii_with_data_gap_not_silently_passed(
    rule_base, make_reading, allergy
):
    # kimlik tablosunda yalnız topikal ATC (M02AA/A01AD): sınıf üyeliği belirlenemez
    assert _allergy_finding_actions(rule_base, make_reading, allergy, [_VOLTAREN]) == [
        [FindingAction.RULE_MISSING]
    ]


# K93: bu etkenlerin sistemik ürünleri (ALGOPET, BI-PROFENID, CYCLADOL) kimlik tablosuna eklendi: sınıf belirlenir
@pytest.mark.parametrize("allergy", ["ketoprofen", "flurbiprofen", "piroksikam"])
def test_allergy_k93_nsaii_allergy_with_systemic_product_warns_for_voltaren(
    rule_base, make_reading, allergy
):
    assert _allergy_finding_actions(rule_base, make_reading, allergy, [_VOLTAREN]) == [
        [FindingAction.WARN]
    ]


def test_allergy_k72_aspirin_allergy_unrelated_drug_not_missing_rule(
    rule_base, make_reading
):
    assert (
        _allergy_finding_actions(rule_base, make_reading, "Aspirin", [_METFORMIN]) == []
    )


def test_allergy_k72_class_name_atc_set_empty_still_no_missing_rule(
    rule_base, make_reading
):
    assert (
        _allergy_finding_actions(rule_base, make_reading, "Penisilin", [_CEFUROXIME])
        == []
    )


@pytest.mark.parametrize("allergen", ["lateks", "polen"])
def test_allergy_k72_drug_kub_hypersensitivity_list_before_non_drug_skip(
    rule_base, make_reading, allergen
):
    rules = [
        k.model_copy(update={"hypersensitivity": [*k.hypersensitivity, allergen]})
        if k.active_ingredient == "amoksisilin" else k
        for k in rule_base.kub.rules
    ]  # fmt: skip
    t = replace(rule_base, kub=rule_base.kub.model_copy(update={"rules": rules}))
    assert _allergy_finding_actions(
        t, make_reading, allergen, [_AMOXICILLIN, _METFORMIN]
    ) == [[FindingAction.CONTRAINDICATED]]


# K73: gerçek ürün adları ve gerçek kimlik tablosu (rules/archive/drug_ilaclardb_raw.json)
def _real_allergy_actions(rule_base, make_reading, allergy, drug):
    o = make_reading([(drug, 100, 1)], allergies=[allergy])
    return [b.action_set for b in ke.allergy_findings(rule_base, o, _c(rule_base, o))]


@pytest.mark.parametrize(
    ("allergy", "drug", "expected"),
    [
        (
            "Aspirin",
            "Coraspin",
            [[FindingAction.CONTRAINDICATED]],
        ),  # etken "Asetil Salisilik Asit", B01AC06
        ("Asetil salisilik asit", "Coraspin", [[FindingAction.CONTRAINDICATED]]),
        ("Asetilsalisilik asit", "Coraspin", [[FindingAction.CONTRAINDICATED]]),
        ("Ibuprofen", "Coraspin", [[FindingAction.WARN]]),
        ("Diklofenak", "Coraspin", [[FindingAction.WARN]]),
        ("Aspirin", "Voltaren", [[FindingAction.WARN]]),
        ("Aspirin", "Glifor", []),
        # Tienam ve Meronem kimlik tablosunda yok (IDENTITY DEFER); gerçek karbapenem ürünleri:
        ("Meropenem", "Cilapem", [[FindingAction.CONTRAINDICATED]]),
        ("Imipenem", "Maxipen", [[FindingAction.CONTRAINDICATED]]),
        ("Karbapenem", "Merosid", [[FindingAction.CONTRAINDICATED]]),
        ("Ertapenem", "Maxipen", [[FindingAction.CONTRAINDICATED]]),
        ("Meropenem", "Largopen", []),
    ],
)
def test_allergy_k73_aspirin_and_carbapenem_with_real_product_names(
    rule_base, make_reading, allergy, drug, expected
):
    assert _real_allergy_actions(rule_base, make_reading, allergy, drug) == expected


@pytest.mark.parametrize(
    "ingredient", ["tikagrelor ve asetilsalisilik asit", "asetil salisilik asit"]
)
def test_allergy_k73_aspirin_recognition_independent_of_spelling(
    rule_base, make_reading, ingredient
):
    assert _allergy_finding_actions(
        rule_base, make_reading, "Ibuprofen", [("X", (ingredient,), "B01AC30")]
    ) == [[FindingAction.WARN]]
    assert _allergy_finding_actions(
        rule_base, make_reading, "Aspirin", [("X", (ingredient,), "B01AC30")]
    ) == [[FindingAction.CONTRAINDICATED]]


@pytest.mark.parametrize(
    "allergy",
    ["gentamisin", "siprofloksasin", "klotrimazol", "mupirosin", "povidon iyod"],
)
def test_allergy_k73_ingredient_not_linked_to_families_catches_only_same_ingredient(
    rule_base, make_reading, allergy
):
    assert (
        _allergy_finding_actions(
            rule_base, make_reading, allergy, [_AMOXICILLIN, _VOLTAREN]
        )
        == []
    )


@pytest.mark.parametrize(
    "allergy",
    [
        "ketorolak trometamin",
        "dietilamin salisilat",
        "klorheksidin glukonat benzidamin hcl",
        "bromfenak",
        "nimesulid lidokain hcl",
        "sefoperazon",
    ],
)
def test_allergy_k73_linked_to_families_only_by_topical_or_combination_code_defer(
    rule_base, make_reading, allergy
):
    assert (
        _allergy_finding_actions(
            rule_base, make_reading, allergy, [_AMOXICILLIN, _VOLTAREN]
        )
        == [[FindingAction.RULE_MISSING]] * 2
    )


@pytest.mark.parametrize(
    ("drug", "expected"),
    [
        ("Voltaren", [[FindingAction.WARN]]),
        ("Aleve", [[FindingAction.CONTRAINDICATED]]),
    ],
)
def test_allergy_k71_naproxen_with_real_identity_m01a_warn_same_ingredient_contraindication(
    rule_base, make_reading, drug, expected
):
    assert _real_allergy_actions(rule_base, make_reading, "Naproksen", drug) == expected


def _ingredient_allergy_actions(rule_base, make_reading, allergy, ingredient):
    o = make_reading([("X", 100, 1)], allergies=[allergy])
    c = replace(_c(rule_base, o)[0], ingredients=(ingredient,))
    return [b.action_set for b in ke.allergy_findings(rule_base, o, [c])]


@pytest.mark.parametrize(
    ("allergy", "ingredient", "is_contraindication"),
    [
        ("naproksen", "naproksen sodyum", True),
        ("naproksen sodyum", "naproksen", True),  # K74: alerjen tuz eki atılır
        ("flutikazon propionat", "flutikazon", True),  # K74: KÜB yazımı propionat
        ("beklometazon dipropionat", "beklometazon", True),
        ("naproks", "naproksen sodyum", False),  # sözcük sınırı
        ("naproksen", "naproksenat", False),
    ],
)
def test_allergy_same_ingredient_salt_prefix_matches_at_word_boundary(
    rule_base, make_reading, allergy, ingredient, is_contraindication
):
    actions = _ingredient_allergy_actions(rule_base, make_reading, allergy, ingredient)
    assert ([FindingAction.CONTRAINDICATED] in actions) is is_contraindication


# K74: alerjen tuz/ester eki
@pytest.mark.parametrize(
    ("allergy", "drug"),
    [
        ("Diklofenak sodyum", "Voltaren"),
        ("Diklofenak sodyum", "Cataflam"),
        ("Diklofenak potasyum", "Voltaren"),
        ("Diklofenak potasyum", "Cataflam"),
        ("Diklofenak potasyuma alerjisi", "Cataflam"),
    ],
)
def test_allergy_k74_allergen_salt_suffix_dropped_same_ingredient_contraindication(
    rule_base, make_reading, allergy, drug
):
    assert _real_allergy_actions(rule_base, make_reading, allergy, drug) == [
        [FindingAction.CONTRAINDICATED]
    ]


# K74: NSAİİ çapraz WARN bileşen etkenin ATC'sine bakar
@pytest.mark.parametrize(
    ("allergy", "drug", "expected"),
    [
        (
            "Ibuprofen",
            "Apranax Plus",
            [[FindingAction.WARN]],
        ),  # naproksen + kodein, N02AJ09
        ("Aspirin", "Apranax Plus", [[FindingAction.WARN]]),
        ("Ibuprofen", "Voltaren Emulgel", [[FindingAction.WARN]]),  # M02AA15
        ("Ibuprofen", "Dolphin", [[FindingAction.WARN]]),  # diflunisal N02BA11
        ("Aspirin", "Dolphin", [[FindingAction.WARN]]),
        ("Aspirin", "Voltaren Emulgel", [[FindingAction.WARN]]),
        ("Diflunisal", "Voltaren", [[FindingAction.WARN]]),
        ("Naproksen", "Apranax Plus", [[FindingAction.CONTRAINDICATED]]),
        ("Diflunisal", "Dolphin", [[FindingAction.CONTRAINDICATED]]),
        ("Diklofenak", "Voltaren Emulgel", [[FindingAction.CONTRAINDICATED]]),
        ("Ibuprofen", "Glifor", []),
    ],
)
def test_allergy_k74_nsaii_cross_warn_with_component_ingredient(
    rule_base, make_reading, allergy, drug, expected
):
    assert _real_allergy_actions(rule_base, make_reading, allergy, drug) == expected


# K74: "X ve Y" yalnız bütün parçalar tanınırsa bölünür
@pytest.mark.parametrize(
    "text",
    [
        "Penisilin ve sefalosporin alerjisi yok",
        "Penisilin ve bilinmeyenmadde",
        "Penisilin alerjisi ve alerji yok",
    ],
)
def test_allergy_k74_unrecognized_part_and_item_whole_missing_rule(
    rule_base, make_reading, text
):
    assert _allergy_all_actions(rule_base, make_reading, [text]) == [
        [FindingAction.RULE_MISSING]
    ]


def test_allergy_k74_all_parts_recognized_two_classes_work(rule_base, make_reading):
    drugs = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _allergy_all_actions(
        rule_base, make_reading, ["Penisilin ve sefalosporin"], drugs
    ) == _allergy_all_actions(
        rule_base, make_reading, ["Penisilin", "Sefalosporin"], drugs
    )


# K72/K73 inceleme boşlukları
@pytest.mark.parametrize(
    ("atc", "expected"),
    [
        ("N02BA49", False),
        ("N02BA50", True),
        ("N02BA51", True),
        ("N02AJ09", True),
        ("N02AJ01", True),
        ("M01AE02", False),
        ("N02BA", False),
        ("J01CR02", False),
    ],
)
def test_is_combination_code_level_5_50_limit_and_n02aj(atc, expected):
    assert ke._is_combination_code(atc) is expected


@pytest.mark.parametrize(
    ("drug", "expected"),
    [
        (
            "Ekiperta",
            [[FindingAction.CONTRAINDICATED]],
        ),  # J01DH03; alerjenin tek kodu J01DH51 (kombinasyon)
        ("Aklav", [[FindingAction.RULE_MISSING]]),  # sınıf dışı: K73 ilaç başına DEFER
    ],
)
def test_allergy_k73_allergen_with_combination_code_only_class_membership_kept(
    rule_base, make_reading, drug, expected
):
    assert _real_allergy_actions(rule_base, make_reading, "Imipenem", drug) == expected


def test_allergy_k74_all_parts_recognized_fixed_expected(rule_base, make_reading):
    drugs = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _allergy_all_actions(
        rule_base, make_reading, ["Penisilin ve sefalosporin"], drugs
    ) == [[FindingAction.CONTRAINDICATED], [FindingAction.CONTRAINDICATED]]


@pytest.mark.parametrize("allergy", ["Sodyum", "Magnezyum", "Kalsiyum"])
@pytest.mark.parametrize("drug", ["Voltaren", "Glifor", "Parol", "Largopen"])
def test_allergy_k74_salt_suffix_only_allergen_does_not_match_random_product(
    rule_base, make_reading, allergy, drug
):
    assert _real_allergy_actions(rule_base, make_reading, allergy, drug) == []


def test_allergy_k74_diclofenac_diethylamine_today_missing_rule(
    rule_base, make_reading
):
    # Bugünkü davranış sabitlenir: dietilamin tuz eki listesinde yok.
    assert _real_allergy_actions(
        rule_base, make_reading, "Diklofenak dietilamin", "Voltaren"
    ) == [[FindingAction.RULE_MISSING]]


def test_allergy_k74_ibuprofen_allergy_parol_no_finding(rule_base, make_reading):
    assert _real_allergy_actions(rule_base, make_reading, "Ibuprofen", "Parol") == []


def test_allergy_k74_ibuprofen_allergy_flexo_im_warns_via_m01ag(
    rule_base, make_reading
):
    name = "FLEXO 1 G / 2 ML I.M. ENJEKSIYONLUK COZELTI ICEREN AMPUL (1 AMPUL)"
    assert _real_allergy_actions(rule_base, make_reading, "Ibuprofen", name) == [
        [FindingAction.WARN]
    ]


# K75: alerjen kökü metalse tuz eki atılmaz ("demir sülfat" demir sukrozu tutmaz)
@pytest.mark.parametrize(
    ("allergy", "ingredient", "is_contraindication"),
    [
        ("Demir sülfat", "demir sukroz", False),
        ("Demir sülfat", "demir", False),
        ("Demir sülfat", "demir sulfat", True),
        ("Kalsiyum karbonat", "kalsiyum asetat", False),
        ("Kalsiyum karbonat", "kalsiyum karbonat", True),
        ("Çinko sülfat", "cinko", False),
        ("Diklofenak sodyum", "diklofenak", True),  # metal kök değil: K74 sürer
    ],
)
def test_allergy_k75_metal_root_allergen_salt_suffix_not_dropped(
    rule_base, make_reading, allergy, ingredient, is_contraindication
):
    actions = _ingredient_allergy_actions(rule_base, make_reading, allergy, ingredient)
    assert ([FindingAction.CONTRAINDICATED] in actions) is is_contraindication


@pytest.mark.parametrize("drug", ["Oroferon Depo", "Tardyferon"])
def test_allergy_k75_iron_sulfate_real_product_gives_no_contraindication(
    rule_base, make_reading, drug
):
    # Ürün etkeni "demir ii sulfat"; alerjen "demir sulfat" tanınmıyor: RULE_MISSING, sessiz geçiş yok
    assert _real_allergy_actions(rule_base, make_reading, "Demir sülfat", drug) == [
        [FindingAction.RULE_MISSING]
    ]


# K75: virgülle ayrılmış alerji öğesine de K74 bölme kuralı uygulanır
def test_allergy_k75_comma_separated_item_unrecognized_part_whole_missing_rule(
    rule_base, make_reading
):
    assert _allergy_all_actions(
        rule_base, make_reading, ["Penisilin, sefalosporin alerjisi yok"]
    ) == [[FindingAction.RULE_MISSING]]


def test_allergy_k75_comma_separated_all_parts_recognized_two_class_contraindication(
    rule_base, make_reading
):
    drugs = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _allergy_all_actions(
        rule_base, make_reading, ["Penisilin, sefalosporin"], drugs
    ) == [
        [FindingAction.CONTRAINDICATED],
        [FindingAction.CONTRAINDICATED],
    ]


def test_allergy_k75_separate_list_items_unchanged(rule_base, make_reading):
    assert _allergy_all_actions(
        rule_base, make_reading, ["penisilin", "alerji yok"]
    ) == [
        [FindingAction.CONTRAINDICATED],
        [FindingAction.RULE_MISSING],
    ]
