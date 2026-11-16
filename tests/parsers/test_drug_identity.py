from collections import Counter
from pathlib import Path

import pytest

from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.parsers.drug_identity import ARCHIVE, OUTPUT, SOURCES, combine
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]
KUB = ROOT / "schemas" / "examples" / "kub.metformin.json"
CLASS = ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json"


@pytest.fixture(scope="module")
def sources():
    return [
        m.model_validate_json((ARCHIVE / name).read_bytes())
        for name, m in SOURCES.items()
    ]


@pytest.fixture(scope="module")
def combined() -> DrugIdentityTable:
    return DrugIdentityTable.model_validate_json(OUTPUT.read_bytes())


def test_combined_file_matches_regenerated_from_sources(sources, combined):
    assert combine(*sources) == combined


def test_combined_7987_products_counts_equal_audit_count(sources, combined):
    raw, _, _, audit_result, _ = sources
    assert [u.barcode for u in combined.products] == [u.barcode for u in raw.products]
    assert len(combined.products) == 7987
    count = Counter(u.consistency_class for u in combined.products)
    assert dict(count) == audit_result.counts
    assert count["consistent"] == 4873 and count["inconsistent"] == 391
    assert (
        count["uncertain"] == 143 and count["out_of_audit"] == 578
    )  # 345 + 233 kanıt dışı (K100; not_audited 2164 - 233 = 1931)
    assert count["not_audited"] == 1931  # 2164 - 233 (K100)


def test_rule_base_combined_file_gives_identical_result_to_old_separate_file_path(
    sources,
):
    """Eski yol (K60, K64): tutarsız ve denetim dışı liste + onaylı düzeltme dosyası, çalışma anında."""
    raw, correction, _, audit_result, _ = sources
    old_inconsistent = {u.barcode for u in audit_result.inconsistent}
    old_out_of_audit = {u.barcode for u in audit_result.out_of_audit}
    old_correction = {d.barcode: d for d in correction.corrections}
    rule_base = RuleBase.load(ROOT / "rules", KUB, CLASS, OUTPUT)

    assert rule_base.drug_identity_raw.products == raw.products
    for u in raw.products:
        b = u.barcode
        assert rule_base.correction(b) == old_correction.get(b)
        assert rule_base.is_unapproved_inconsistent(b) == (
            b in old_inconsistent and b not in old_correction
        )
        assert rule_base.is_out_of_audit(b) == (
            b in old_out_of_audit and b not in old_correction
        )
    # Why: karşılaştırma boş kümeler üzerinde geçmesin
    assert (
        sum(rule_base.is_unapproved_inconsistent(u.barcode) for u in raw.products) > 0
    )
    assert sum(rule_base.is_out_of_audit(u.barcode) for u in raw.products) > 0


def test_combined_raw_and_corrected_audit_separate_fields(combined):
    approved = [u for u in combined.products if u.approved]
    assert approved and all(u.corrected_audit for u in approved)
    assert not any(u.corrected_audit for u in combined.products if not u.approved)
    assert all(u.atc == u.approved.atc for u in approved)


def test_combine_barcode_not_matching_table_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    missing = raw.model_copy(update={"products": raw.products[:-1]})
    with pytest.raises(ValueError, match="denetim"):
        combine(missing, correction, different, audit_result, unsourced)


def test_combined_table_duplicate_barcode_rejected(combined):
    document = combined.model_dump(mode="json")
    document["products"][1]["barcode"] = document["products"][0]["barcode"]
    with pytest.raises(ValueError, match="barcode"):
        DrugIdentityTable.model_validate(document)


def test_combined_table_empty_products_rejected(combined):
    document = combined.model_dump(mode="json") | {"products": []}
    with pytest.raises(ValueError, match="products"):
        DrugIdentityTable.model_validate(document)


def test_combined_product_approved_atc_not_matching_approved_atc_rejected(combined):
    document = combined.model_dump(mode="json")
    u = next(u for u in document["products"] if u["approved"])
    u["atc"] = u["approved"]["atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(document)


def test_combined_product_unapproved_atc_not_matching_raw_atc_rejected(combined):
    document = combined.model_dump(mode="json")
    u = next(u for u in document["products"] if not u["approved"])
    u["atc"] = u["raw_atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(document)


def test_combine_correction_barcode_absent_from_raw_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    missing = raw.model_copy(update={"products": raw.products[1:]})
    audit_result = audit_result.model_copy(
        update={
            "products": [
                d for d in audit_result.products if d.barcode != raw.products[0].barcode
            ]
        }
    )
    flat = correction.corrections[0].model_copy(
        update={"barcode": raw.products[0].barcode}
    )
    correction = correction.model_copy(update={"corrections": [flat]})
    with pytest.raises(ValueError, match="düzeltme"):
        combine(missing, correction, different, audit_result, unsourced)


def test_combine_kub_mismatch_barcode_absent_from_raw_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    k = different.decisions[0].model_copy(update={"barcode": 1})
    different = different.model_copy(update={"decisions": [k]})
    with pytest.raises(ValueError, match="KÜB farklı"):
        combine(raw, correction, different, audit_result, unsourced)


def test_combine_duplicate_raw_barcode_rejected(sources):
    raw, correction, different, audit_result, unsourced = sources
    duplicated = raw.model_copy(update={"products": [*raw.products, raw.products[0]]})
    with pytest.raises(ValueError, match="yinelenen"):
        combine(duplicated, correction, different, audit_result, unsourced)
