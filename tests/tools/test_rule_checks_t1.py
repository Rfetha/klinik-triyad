from dataclasses import replace

import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.rule_checks import ek4d_findings
from tests.tools.conftest import ROOT, synthetic_drug_file

FORZIGA_BARCODE = 8699786092730  # data/drug_identity.json: etken "Flurbiprofen" (K60 tutarsız), ATC A10BK01


def _ek4d(rule_base, reading):
    resolver = IdentityResolver(rule_base)
    return ek4d_findings(
        rule_base, reading, [resolver.resolve(i) for i in reading.drugs]
    )


def _corrected_rule_base(tmp_path, atc):
    """SENTETİK onaylı düzeltme (K60): birleşik dosyadaki gerçek onaylı düzeltmeler yerine yalnız Forziga."""
    drug = synthetic_drug_file(
        tmp_path / "ilac.json",
        correction={FORZIGA_BARCODE: {"atc": atc, "ingredients": ["dapagliflozin"]}},
        reset_class=False,
    )
    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        drug,
    )


def test_ek4d_t1_row_1_type_2_dm_glifor_compliant(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], diagnosis=["Tip 2 DM"], diagnosis_icd10=["E11"]
    )
    (b,) = _ek4d(rule_base, o)
    assert (b.check, b.action_set) == (CheckType.EK4D, [FindingAction.NO_ISSUE])


def test_ek4d_free_text_matches_exactly_by_ek4d_name_k28(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], diagnosis=["İnsülin-bağımlı olmayan Diyabetes mellitüs"]
    )
    assert _ek4d(rule_base, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_ek4d_t1_row_2_i10_glifor_regulatory_mismatch(rule_base, make_reading):
    o = make_reading([("Glifor", 1000, 2)], diagnosis_icd10=["I10"])
    assert _ek4d(rule_base, o)[0].action_set == [FindingAction.REGULATORY_MISMATCH]


def test_ek4d_t1_row_3_no_diagnosis_uncertain_set_diagnosis_icd10_missing_k28(
    rule_base, make_reading
):
    (b,) = _ek4d(rule_base, make_reading([("Glifor", 1000, 2)]))
    assert set(b.action_set) == {
        FindingAction.NO_ISSUE,
        FindingAction.REGULATORY_MISMATCH,
    }
    assert b.missing_fields == ["diagnosis_icd10"]


def test_ek4d_free_text_no_match_stays_uncertain_k28(rule_base, make_reading):
    # "Tip 2 DM" EK-4/D adına 0,8 oranında bile benzemez; ICD'ye kaynaksız eşleme yapılmaz
    (b,) = _ek4d(rule_base, make_reading([("Glifor", 1000, 2)], diagnosis=["Tip 2 DM"]))
    assert b.missing_fields == ["diagnosis_icd10"]


def test_ek4d_t1_row_4_forziga_real_data_k83_starred_leaf_compliant(
    rule_base, make_reading
):
    # Gerçek veri: K80 düzeltmesiyle Forziga = dapagliflozin A10BK01; K83 ile EK-4/D 4.1.12'ye bağlı
    o = make_reading([("Forziga", 10, 1)], diagnosis_icd10=["I50"])
    resolutions = [IdentityResolver(rule_base).resolve(i) for i in o.drugs]
    assert [b for c in resolutions for b in c.findings] == []
    assert ek4d_findings(rule_base, o, resolutions)[0].action_set == [
        FindingAction.NO_ISSUE
    ]


def test_ek4d_t1_row_4_after_k60_correction_starred_leaf_compliant(
    tmp_path, make_reading
):
    # SENTETİK: K60 düzeltmesi sonrası ek4d_atc yeniden üretimini modeller (4.1.12 A10BK01'e de bağlanır)
    t = _corrected_rule_base(tmp_path, "A10BK01")
    links = [
        b.model_copy(update={"atc": [*b.atc, "A10BK01"]}) if b.no == "4.1.12" else b
        for b in t.ek4d_atc.links
    ]
    t = replace(t, ek4d_atc=t.ek4d_atc.model_copy(update={"links": links}))
    o = make_reading([("Forziga", 10, 1)], diagnosis_icd10=["I50"])
    assert _ek4d(t, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_ek4d_starred_leaf_without_indication_data_missing_rule_k48(
    tmp_path, rule_base, make_reading
):
    empty = rule_base.kub.model_copy(update={"rules": [
        k.model_copy(update={"indication": None}) if k.active_ingredient == "dapagliflozin" else k
        for k in rule_base.kub.rules
    ]})  # fmt: skip
    t = _corrected_rule_base(tmp_path, "A10BD15")
    t = replace(t, kub=empty)
    o = make_reading([("Forziga", 10, 1)], diagnosis_icd10=["I50"])
    assert _ek4d(t, o)[0].action_set == [FindingAction.RULE_MISSING]


def test_ek4d_leaf_with_empty_disease_field_missing_rule(rule_base, make_reading):
    # Voltaren M01AB05 → 9.2.21 (M01A), hastalik alanı boş
    o = make_reading([("Voltaren", 75, 2)], diagnosis_icd10=["M54"])
    assert _ek4d(rule_base, o)[0].action_set == [FindingAction.RULE_MISSING]


def test_ek4d_drug_absent_from_ek4d_produces_no_finding(rule_base, make_reading):
    # Nexium (A02BC05): ek4d_atc.json'da hiçbir bağın öneki değil (aşağıda dosyadan doğrulanır)
    atc = next(
        u.atc
        for u in rule_base.drug_identity_raw.products
        if u.name_normalized.startswith("nexium")
    )
    assert not any(atc.startswith(o) for b in rule_base.ek4d_atc.links for o in b.atc)
    assert (
        _ek4d(rule_base, make_reading([("Nexium", 40, 1)], diagnosis_icd10=["K21"]))
        == []
    )


def test_ek4d_drug_with_atc_link_but_unresolved_identity_produces_no_finding(
    rule_base, make_reading
):
    assert _ek4d(rule_base, make_reading([("Bilinmeyenilac", 1, 1)])) == []


def test_ek4d_free_text_diagnosis_with_icd_written_ignored_k65(rule_base, make_reading):
    o = make_reading(
        [("Glifor", 1000, 2)], diagnosis=["Hipertansiyon"], diagnosis_icd10=["I10"]
    )
    (b,) = _ek4d(rule_base, o)
    assert (
        b.action_set == [FindingAction.REGULATORY_MISMATCH] and b.missing_fields == []
    )


def test_ek4d_icd_written_unmatched_abbreviation_produces_no_false_ask_k65(
    rule_base, make_reading
):
    o = make_reading(
        [("Glifor", 1000, 2)], diagnosis=["Tip 2 DM"], diagnosis_icd10=["I10"]
    )
    assert _ek4d(rule_base, o)[0].action_set == [FindingAction.REGULATORY_MISMATCH]


def test_ek4d_empty_icd_free_text_path_k28_as_before(rule_base, make_reading):
    o = make_reading([("Glifor", 1000, 2)], diagnosis=["Hipertansiyon"])
    (b,) = _ek4d(rule_base, o)
    assert b.missing_fields == ["diagnosis_icd10"]


def test_ek4d_lowercase_icd_uppercased(rule_base, make_reading):
    o = make_reading([("Glifor", 1000, 2)], diagnosis_icd10=["e11"])
    assert _ek4d(rule_base, o)[0].action_set == [FindingAction.NO_ISSUE]


def test_ek4d_invalid_format_icd_does_not_crash_unmatchable_diagnosis_ask(
    rule_base, make_reading
):
    for code in ("E11.", "E1", "xyz", "", "E11999"):
        o = make_reading([("Glifor", 1000, 2)], diagnosis_icd10=[code])
        (b,) = _ek4d(rule_base, o)
        assert set(b.action_set) == {
            FindingAction.NO_ISSUE,
            FindingAction.REGULATORY_MISMATCH,
        }, code
        assert b.missing_fields == ["diagnosis_icd10"]


def test_ek4d_dotless_icd_k66_read_as_dotted(rule_base, make_reading):
    # K66: harf + en az 3 rakam, 3. karakterden sonra nokta: E119 -> E11.9
    for code in ("E119", " e119 "):
        o = make_reading([("Glifor", 1000, 2)], diagnosis_icd10=[code])
        (b,) = _ek4d(rule_base, o)
        assert b.action_set == [FindingAction.NO_ISSUE], code
    from rxlab.tools.rule_checks import _diagnosis_candidates

    assert _diagnosis_candidates(rule_base, make_reading(diagnosis_icd10=["E119"])) == {
        "icd_0": ["E11.9"]
    }


def test_diagnosis_candidates_all_ek4d_codes_with_same_name_become_candidates(
    rule_base, make_reading
):
    from rxlab.tools.rule_checks import _diagnosis_candidates

    o = make_reading(diagnosis=["Nefritik sendrom, tanımlanmamış"])
    assert set(_diagnosis_candidates(rule_base, o)["tani_0"]) >= {"N05", "N05.9"}


def test_ek4d_k66_af_warfarin_leaf_with_own_icd_compliant(rule_base, make_reading):
    # 4.3.3 Antikoagülanlar (I48, I49.5): yaprağın kendi ICD'si, hastalık düğümününki (I47-I49) değil
    o = make_reading([("Warfmadin", 5, 1)], diagnosis_icd10=["I48"])
    (b,) = _ek4d(rule_base, o)
    assert b.action_set == [FindingAction.NO_ISSUE]


def test_ek4d_k66_8_2_anticoagulant_compliant_by_blood_disease_icd(
    rule_base, make_reading
):
    # 8.2.4 Antikoagülanlar: hastalık kümesi 8.1'deki kan hastalıkları (D61 aplastik anemi)
    o = make_reading([("Warfmadin", 5, 1)], diagnosis_icd10=["D61"])
    (b,) = _ek4d(rule_base, o)
    assert b.action_set == [FindingAction.NO_ISSUE]


def test_ek4d_k66_warfarin_unrelated_icd_regulatory_mismatch(rule_base, make_reading):
    o = make_reading([("Warfmadin", 5, 1)], diagnosis_icd10=["E11"])
    (b,) = _ek4d(rule_base, o)
    assert b.action_set == [FindingAction.REGULATORY_MISMATCH]


@pytest.mark.parametrize(
    ("icd", "expected"),
    [
        ("I25.1", FindingAction.REGULATORY_MISMATCH),  # SUT 4.2.7 yalnız I25.2-I25.5
        ("Z95.0", FindingAction.REGULATORY_MISMATCH),  # SUT 4.2.7 yalnız Z95.1-Z95.9
        ("Z950", FindingAction.REGULATORY_MISMATCH),
        ("I25.3", FindingAction.NO_ISSUE),
        ("Z95.1", FindingAction.NO_ISSUE),
    ],
)
def test_ek4d_icd_range_at_subcode_level_warfarin(
    rule_base, make_reading, icd, expected
):
    o = make_reading([("Warfmadin", 5, 1)], diagnosis_icd10=[icd])
    (b,) = _ek4d(rule_base, o)
    assert b.action_set == [expected]


@pytest.mark.parametrize("icd", ["D47.3", "D70", "D81.1", "M31.1", "T86.0", "D61"])
def test_ek4d_k67_8_2_anticoagulant_compliant_by_8_1_unnumbered_heading_icds(
    rule_base, make_reading, icd
):
    o = make_reading([("Warfmadin", 5, 1)], diagnosis_icd10=[icd])
    (b,) = _ek4d(rule_base, o)
    assert b.action_set == [FindingAction.NO_ISSUE]


def test_ek4d_k67_8_2_starred_leaf_union_node_indication_not_tried_missing_rule(
    rule_base, make_reading
):
    # Ö1: 8.2.x yaprağının hastalık düğümü ("Yalnızca bu hastalıkların...") hastalık adı değildir;
    # KÜB endikasyonu olsa bile ad eşleşmesi denenmez (K59-5): REGULATORY_MISMATCH değil RULE_MISSING
    from rxlab.tools.resolution import Resolution

    example = next(
        k for k in rule_base.kub.rules if k.active_ingredient == "dapagliflozin"
    )
    filgrastim = example.model_copy(
        update={"active_ingredient": "filgrastim", "indication": ["Nötropeni"]}
    )
    t = replace(
        rule_base,
        kub=rule_base.kub.model_copy(
            update={"rules": [*rule_base.kub.rules, filgrastim]}
        ),
    )
    c = Resolution("Granocyte", ("filgrastim",), "L03AA02", 0.0, float("inf"), (), ())
    o = make_reading(diagnosis_icd10=["D61"])
    (b,) = ek4d_findings(t, o, [c])
    assert b.action_set == [FindingAction.RULE_MISSING]
