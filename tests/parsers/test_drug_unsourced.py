from collections import Counter

import pytest

from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.contracts.drug_unsourced import DrugUnsourcedTable
from rxlab.parsers.drug_identity import ARCHIVE, OUTPUT, SOURCES, combine
from rxlab.tools.rule_base import RuleBase
from tests.parsers.test_drug_identity import CLASS, KUB, ROOT


@pytest.fixture(scope="module")
def marked() -> DrugUnsourcedTable:
    return DrugUnsourcedTable.model_validate_json(
        (ARCHIVE / "drug_unsourced_approved.json").read_bytes()
    )


@pytest.fixture(scope="module")
def sources():
    return [
        m.model_validate_json((ARCHIVE / name).read_bytes())
        for name, m in SOURCES.items()
    ]


@pytest.fixture(scope="module")
def combined() -> DrugIdentityTable:
    return DrugIdentityTable.model_validate_json(OUTPUT.read_bytes())


def test_drug_unsourced_k100_k128_1029_products_259_out_of_audit_770_unsourced(marked):
    assert len(marked.products) == 1029  # K100 624 + K128 405
    assert Counter(p.reason for p in marked.products) == {
        "not_a_drug": 226,
        "kub_out_of_evidence": 33,  # 7 + 26 (K128)
        "unsourced": 770,  # 391 + 379 (K128)
    }
    assert all("kullanıcı onayı 2026-11-16" in p.rationale for p in marked.products)


def test_drug_unsourced_every_barcode_in_identity_empty_ingredient_not_corrected(
    marked, combined
):
    by_barcode = {u.barcode: u for u in combined.products}
    for p in marked.products:
        u = by_barcode[p.barcode]
        assert u.raw_ingredients == [] and u.approved is None
        assert u.reason == p.reason


def test_drug_unsourced_class_counts_out_of_audit_604_not_audited_1905(combined):
    assert Counter(u.consistency_class for u in combined.products) == {
        "consistent": 4873,
        "inconsistent": 391,
        "uncertain": 143,
        "out_of_audit": 604,
        "not_audited": 1905,
        "kub_ingredient": 71,
    }
    not_audited = Counter(
        u.reason for u in combined.products if u.consistency_class == "not_audited"
    )
    assert not_audited == {
        "no_ingredient": 1043,
        "unsourced": 770,
        "atc_not_7_chars": 92,
    }


def test_drug_unsourced_old_out_of_audit_345_unchanged_difference_exactly_259_marked(
    marked, combined
):
    # Why: eski 345'in hepsi etkenli üründü (ATC 7 karakter değil / KÜB kanıt dışı dalı etken ister)
    out = {
        u.barcode for u in combined.products if u.consistency_class == "out_of_audit"
    }
    with_ingredient = {u.barcode for u in combined.products if u.raw_ingredients}
    marked_out = {p.barcode for p in marked.products if p.reason != "unsourced"}
    assert (
        len(out & with_ingredient) == 345
    )  # fark: yalnız işaretli 259 (233 K100 + 26 K128 kanıt dışı)
    assert out - with_ingredient == marked_out and len(marked_out) == 259


def test_drug_unsourced_rule_base_out_of_audit_only_marked_259_added_unsourced_not(
    marked, combined
):
    rule_base = RuleBase.load(ROOT / "rules", KUB, CLASS, OUTPUT)
    for p in marked.products:
        assert rule_base.is_out_of_audit(p.barcode) == (p.reason != "unsourced")
    # Why: onaylı düzeltmesi olan denetim dışı ürün kimlik çözümünden çıkarılmaz (K64)
    uncorrected = sum(
        u.consistency_class == "out_of_audit" and u.approved is None
        for u in combined.products
    )
    assert (
        sum(rule_base.is_out_of_audit(u.barcode) for u in combined.products)
        == uncorrected
        == 602
    )


def test_drug_unsourced_who_candidates_and_ingredient_products_untouched(
    marked, combined
):
    marked_barcodes = {p.barcode for p in marked.products}
    # WHO ATC adı adayı 569 etkensiz ürün DEVRET (not_audited/no_ingredient) kalır; yalnız ONCO-TICE (BCG) kanıt dışı
    assert 8699636790403 in marked_barcodes
    assert not any(
        u.raw_ingredients for u in combined.products if u.barcode in marked_barcodes
    )


def test_drug_unsourced_v01aa_all_not_a_drug_same_atc_same_reason(marked, combined):
    v01aa = {u.barcode for u in combined.products if u.raw_atc.startswith("V01AA")}
    flagged = {p.barcode: p.reason for p in marked.products if p.barcode in v01aa}
    assert len(flagged) == 53 and set(flagged.values()) == {"not_a_drug"}


def test_drug_unsourced_onco_tice_rationale_intravesical_bcg_immunotherapy(marked):
    p = next(p for p in marked.products if p.barcode == 8699636790403)
    assert "intravezikal BCG immünoterapisi" in p.rationale and "aşı" not in p.rationale


def test_combine_marked_barcode_absent_from_raw_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    ghost = unsourced.products[0].model_copy(update={"barcode": 1})
    with pytest.raises(ValueError, match="ham tabloda yok"):
        combine(
            raw,
            correction,
            different,
            audit_result,
            unsourced.model_copy(update={"products": [ghost]}),
        )


def test_combine_marked_product_with_ingredient_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    filled = next(u.barcode for u in raw.products if u.ingredients)
    bad = unsourced.products[0].model_copy(update={"barcode": filled})
    with pytest.raises(ValueError, match="etkeni dolu"):
        combine(
            raw,
            correction,
            different,
            audit_result,
            unsourced.model_copy(update={"products": [bad]}),
        )


def test_combine_marked_product_with_approved_correction_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    b = correction.corrections[0].barcode
    bad = unsourced.products[0].model_copy(update={"barcode": b})
    with pytest.raises(ValueError, match="etkeni dolu ya da onaylı"):
        combine(
            raw,
            correction,
            different,
            audit_result,
            unsourced.model_copy(update={"products": [bad]}),
        )


def test_combine_marked_reason_not_matching_audit_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    p = unsourced.products[0]
    other = "unsourced" if p.reason != "unsourced" else "not_a_drug"
    bad = p.model_copy(update={"reason": other})
    with pytest.raises(ValueError, match="tutmuyor"):
        combine(
            raw,
            correction,
            different,
            audit_result,
            unsourced.model_copy(update={"products": [bad]}),
        )


def test_drug_unsourced_table_duplicate_barcode_rejected(marked):
    document = marked.model_dump(mode="json")
    document["products"][1]["barcode"] = document["products"][0]["barcode"]
    with pytest.raises(ValueError, match="barcode"):
        DrugUnsourcedTable.model_validate(document)
