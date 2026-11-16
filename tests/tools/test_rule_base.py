import json
import shutil
from pathlib import Path

import pytest

from rxlab.contracts.drug_correction import DrugCorrection
from rxlab.contracts.tool_output import Range
from rxlab.tools.resolution import Resolution
from rxlab.tools.rule_base import RuleBase

from .conftest import DRUG_FILE, synthetic_drug_file

ROOT = Path(__file__).resolve().parents[2]

REQUIRED = (
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_name_mapping.json", "spectrum_table.json",
    "expected_resistance_manual.json",
)  # fmt: skip
EXAMPLE_KUB = ROOT / "schemas" / "examples" / "kub.metformin.json"
EXAMPLE_CLASS = ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json"


@pytest.fixture
def rule_dir(tmp_path):
    for name in REQUIRED:
        shutil.copy(ROOT / "rules" / name, tmp_path / name)
    return tmp_path


def _load(directory, drug=DRUG_FILE) -> RuleBase:
    return RuleBase.load(directory, EXAMPLE_KUB, EXAMPLE_CLASS, drug)


def _barcodes(n):
    return [
        u["barcode"] for u in json.loads(DRUG_FILE.read_text("utf-8"))["products"][:n]
    ]


def _synthetic(directory, **settings):
    return _load(directory, synthetic_drug_file(directory / "ilac.json", **settings))


def test_rule_base_example_identity_table_loads(example_rule_base, identity_table):
    assert example_rule_base.drug_identity_raw == identity_table.model_copy(
        update={"meta": example_rule_base.drug.meta}
    )
    assert len(example_rule_base.drug.products) == 7987


def test_kub_rule_metformin_found_in_example_rule_base(example_rule_base):
    assert example_rule_base.kub_rule("metformin") is not None
    assert example_rule_base.kub_ingredients() == frozenset({"metformin"})


def test_kub_rule_unknown_ingredient_returns_none(example_rule_base):
    assert example_rule_base.kub_rule("yok") is None


def test_table_metas_six_tables_including_ek4d_atc(example_rule_base):
    names = [u.table for u in example_rule_base.table_metas()]
    assert len(names) == 6
    assert example_rule_base.ek4d_atc.meta in example_rule_base.table_metas()


def test_load_unapproved_combined_file_has_no_correction_and_inconsistent(rule_dir):
    rule_base = _synthetic(rule_dir)
    assert rule_base.correction(_barcodes(1)[0]) is None
    assert not any(rule_base.is_unapproved_inconsistent(b) for b in _barcodes(50))


def test_is_unapproved_inconsistent_inconsistent_barcode_without_correction_true(
    rule_dir,
):
    a, b, c = _barcodes(3)
    rule_base = _synthetic(rule_dir, inconsistent=[a, b])
    assert rule_base.is_unapproved_inconsistent(
        a
    ) and rule_base.is_unapproved_inconsistent(b)
    assert not rule_base.is_unapproved_inconsistent(
        c
    ) and not rule_base.is_unapproved_inconsistent(111)


def test_is_unapproved_inconsistent_with_approved_correction_false_and_correction_returned(
    rule_dir,
):
    a, b = _barcodes(2)
    rule_base = _synthetic(
        rule_dir,
        inconsistent=[a, b],
        correction={a: {"atc": "A10BK01", "ingredients": ["Dapagliflozin"]}},
    )
    assert not rule_base.is_unapproved_inconsistent(a)
    assert rule_base.is_unapproved_inconsistent(b)
    assert isinstance(rule_base.correction(a), DrugCorrection)
    assert rule_base.correction(a).atc == "A10BK01"


def test_is_unapproved_inconsistent_real_combined_file_corrected_false_other_true():
    rule_base = _load(ROOT / "rules")
    inconsistent = [
        u for u in rule_base.drug.products if u.consistency_class == "inconsistent"
    ]
    corrected = next(u.barcode for u in inconsistent if u.approved)
    other_one = next(u.barcode for u in inconsistent if not u.approved)
    assert not rule_base.is_unapproved_inconsistent(corrected)
    assert rule_base.is_unapproved_inconsistent(other_one)


def test_is_out_of_audit_unapproved_out_of_audit_barcode_true(rule_dir):
    a, b, c = _barcodes(3)
    rule_base = _synthetic(rule_dir, inconsistent=[a], out_of_audit=[b, c])
    assert rule_base.is_out_of_audit(b) and rule_base.is_out_of_audit(c)
    assert not rule_base.is_out_of_audit(a) and not rule_base.is_out_of_audit(555)
    assert not rule_base.is_unapproved_inconsistent(b)


def test_is_out_of_audit_with_approved_correction_false(rule_dir):
    a, b = _barcodes(2)
    rule_base = _synthetic(
        rule_dir,
        out_of_audit=[a, b],
        correction={a: {"atc": "A10BK01", "ingredients": ["Dapagliflozin"]}},
    )
    assert not rule_base.is_out_of_audit(a) and rule_base.is_out_of_audit(b)


def test_load_missing_file_reports_file_name(rule_dir):
    (rule_dir / "ozarda.json").unlink()
    with pytest.raises(FileNotFoundError, match="ozarda.json"):
        _load(rule_dir)


def test_load_broken_json_reports_file_name(rule_dir):
    (rule_dir / "ek4e.json").write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="ek4e.json"):
        _load(rule_dir)


def test_load_duplicate_kub_ingredient_raises_clear_error(rule_dir, tmp_path_factory):
    document = json.loads(EXAMPLE_KUB.read_text("utf-8"))
    document["rules"].append(document["rules"][0])
    kub = tmp_path_factory.mktemp("kub") / "kub_yinelenen.json"
    kub.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(ValueError, match="kub_yinelenen.json"):
        RuleBase.load(rule_dir, kub, EXAMPLE_CLASS, DRUG_FILE)


def test_resolution_identity_dose_upper_infinite_range_none():
    c = Resolution(
        "Glifor", ("metformin",), "A10BA02", 0.0, float("inf"), ("dose_mg",), ()
    )
    assert c.identity.daily_dose_mg is None and c.name == "metformin"


def test_resolution_identity_dose_finite_returns_range():
    c = Resolution("Glifor", ("metformin",), "A10BA02", 2000.0, 2000.0, (), ())
    assert c.identity.daily_dose_mg == Range.exact(2000.0)
    assert c.identity.active_ingredient == "metformin"


def test_make_reading_missing_field_none_drugs_become_reading(make_reading):
    reading = make_reading(drugs=[("Glifor", 1000, 2)], age=68)
    assert reading.age == 68 and reading.weight_kg is None
    assert reading.drugs[0].name == "Glifor"


def test_load_combined_file_missing_file_not_found(rule_dir, tmp_path):
    with pytest.raises(FileNotFoundError, match="yok.json"):
        _load(rule_dir, tmp_path / "yok.json")


def test_load_combined_file_broken_reports_file_name(rule_dir, tmp_path):
    broken = tmp_path / "bozuk_ilac.json"
    broken.write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="bozuk_ilac.json"):
        _load(rule_dir, broken)
