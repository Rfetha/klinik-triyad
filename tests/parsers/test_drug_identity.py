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
    raw, _, _, audit_result = sources
    assert [u.barkod for u in combined.urunler] == [u.barkod for u in raw.urunler]
    assert len(combined.urunler) == 7987
    count = Counter(u.sinif for u in combined.urunler)
    assert dict(count) == audit_result.sayim
    assert count["tutarli"] == 4873 and count["tutarsiz"] == 391
    assert count["belirsiz"] == 143 and count["denetim_disi"] == 345
    assert count["denetlenmedi"] == 2164


def test_rule_base_combined_file_gives_identical_result_to_old_separate_file_path(
    sources,
):
    """Eski yol (K60, K64): tutarsız ve denetim dışı liste + onaylı düzeltme dosyası, çalışma anında."""
    raw, correction, _, audit_result = sources
    old_inconsistent = {u.barkod for u in audit_result.tutarsiz}
    old_out_of_audit = {u.barkod for u in audit_result.denetim_disi}
    old_correction = {d.barkod: d for d in correction.duzeltmeler}
    rule_base = RuleBase.load(ROOT / "rules", KUB, CLASS, OUTPUT)

    assert rule_base.ilac_kimlik.urunler == raw.urunler
    for u in raw.urunler:
        b = u.barkod
        assert rule_base.correction(b) == old_correction.get(b)
        assert rule_base.is_unapproved_inconsistent(b) == (
            b in old_inconsistent and b not in old_correction
        )
        assert rule_base.is_out_of_audit(b) == (
            b in old_out_of_audit and b not in old_correction
        )
    # Why: karşılaştırma boş kümeler üzerinde geçmesin
    assert sum(rule_base.is_unapproved_inconsistent(u.barkod) for u in raw.urunler) > 0
    assert sum(rule_base.is_out_of_audit(u.barkod) for u in raw.urunler) > 0


def test_combined_raw_and_corrected_audit_separate_fields(combined):
    approved = [u for u in combined.urunler if u.onayli]
    assert approved and all(u.duzeltilmis_denetim for u in approved)
    assert not any(u.duzeltilmis_denetim for u in combined.urunler if not u.onayli)
    assert all(u.atc == u.onayli.atc for u in approved)


def test_combine_barcode_not_matching_table_rejected(sources):
    raw, correction, different, audit_result = sources
    missing = raw.model_copy(update={"urunler": raw.urunler[:-1]})
    with pytest.raises(ValueError, match="denetim"):
        combine(missing, correction, different, audit_result)


def test_combined_table_duplicate_barcode_rejected(combined):
    document = combined.model_dump(mode="json")
    document["urunler"][1]["barkod"] = document["urunler"][0]["barkod"]
    with pytest.raises(ValueError, match="barkod"):
        DrugIdentityTable.model_validate(document)


def test_combined_table_empty_products_rejected(combined):
    document = combined.model_dump(mode="json") | {"urunler": []}
    with pytest.raises(ValueError, match="urunler"):
        DrugIdentityTable.model_validate(document)


def test_combined_product_approved_atc_not_matching_approved_atc_rejected(combined):
    document = combined.model_dump(mode="json")
    u = next(u for u in document["urunler"] if u["onayli"])
    u["atc"] = u["onayli"]["atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(document)


def test_combined_product_unapproved_atc_not_matching_raw_atc_rejected(combined):
    document = combined.model_dump(mode="json")
    u = next(u for u in document["urunler"] if not u["onayli"])
    u["atc"] = u["ham_atc"] + "X"
    with pytest.raises(ValueError, match="atc"):
        DrugIdentityTable.model_validate(document)


def test_combine_correction_barcode_absent_from_raw_rejected(sources):
    raw, correction, different, audit_result = sources
    missing = raw.model_copy(update={"urunler": raw.urunler[1:]})
    audit_result = audit_result.model_copy(
        update={
            "urunler": [
                d for d in audit_result.urunler if d.barkod != raw.urunler[0].barkod
            ]
        }
    )
    flat = correction.duzeltmeler[0].model_copy(
        update={"barkod": raw.urunler[0].barkod}
    )
    correction = correction.model_copy(update={"duzeltmeler": [flat]})
    with pytest.raises(ValueError, match="düzeltme"):
        combine(missing, correction, different, audit_result)


def test_combine_kub_mismatch_barcode_absent_from_raw_rejected(sources):
    raw, correction, different, audit_result = sources
    k = different.kararlar[0].model_copy(update={"barkod": 1})
    different = different.model_copy(update={"kararlar": [k]})
    with pytest.raises(ValueError, match="KÜB farklı"):
        combine(raw, correction, different, audit_result)


def test_combine_duplicate_raw_barcode_rejected(sources):
    raw, correction, different, audit_result = sources
    duplicated = raw.model_copy(update={"urunler": [*raw.urunler, raw.urunler[0]]})
    with pytest.raises(ValueError, match="yinelenen"):
        combine(duplicated, correction, different, audit_result)
