from collections import Counter

import pytest

from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.contracts.drug_unsourced import DrugUnsourcedTable
from rxlab.parsers.drug_identity import ARCHIVE, OUTPUT
from rxlab.tools.rule_base import RuleBase
from tests.parsers.test_drug_identity import CLASS, KUB, ROOT


@pytest.fixture(scope="module")
def marked() -> DrugUnsourcedTable:
    return DrugUnsourcedTable.model_validate_json(
        (ARCHIVE / "drug_unsourced_approved.json").read_bytes()
    )


@pytest.fixture(scope="module")
def combined() -> DrugIdentityTable:
    return DrugIdentityTable.model_validate_json(OUTPUT.read_bytes())


def test_drug_unsourced_k100_624_products_220_out_of_audit_404_unsourced(marked):
    assert len(marked.products) == 624
    assert Counter(p.reason for p in marked.products) == {
        "not_a_drug": 213,
        "kub_out_of_evidence": 7,
        "unsourced": 404,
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


def test_drug_unsourced_class_counts_out_of_audit_565_not_audited_1944(combined):
    assert Counter(u.consistency_class for u in combined.products) == {
        "consistent": 4873,
        "inconsistent": 391,
        "uncertain": 143,
        "out_of_audit": 565,
        "not_audited": 1944,
        "kub_ingredient": 71,
    }
    not_audited = Counter(
        u.reason for u in combined.products if u.consistency_class == "not_audited"
    )
    assert not_audited == {
        "no_ingredient": 1448,
        "unsourced": 404,
        "atc_not_7_chars": 92,
    }


def test_drug_unsourced_old_out_of_audit_345_unchanged_difference_exactly_220_marked(
    marked, combined
):
    # Why: eski 345'in hepsi etkenli üründü (ATC 7 karakter değil / KÜB kanıt dışı dalı etken ister)
    out = {
        u.barcode for u in combined.products if u.consistency_class == "out_of_audit"
    }
    with_ingredient = {u.barcode for u in combined.products if u.raw_ingredients}
    marked_out = {p.barcode for p in marked.products if p.reason != "unsourced"}
    assert len(out & with_ingredient) == 345
    assert out - with_ingredient == marked_out and len(marked_out) == 220


def test_drug_unsourced_rule_base_out_of_audit_only_marked_220_added_unsourced_not(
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
        == 563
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
