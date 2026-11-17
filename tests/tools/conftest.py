import json
from pathlib import Path

import pytest

from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.reading import DrugReading, Reading
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]
DRUG_FILE = ROOT / "data" / "drug_identity.json"
_EMPTY = {
    "age": None, "sex": None, "weight_kg": None, "pregnancy": None, "allergies": [],
    "creatinine": None, "creatinine_unit": None, "egfr_stated": None, "lab": [],
    "culture": None, "diagnosis": [], "diagnosis_icd10": [], "drugs": [], "physician_specialty": None,
    "prescription_date": None,
}  # fmt: skip


@pytest.fixture(scope="session")
def identity_table() -> DrugIdentityRawTable:
    return DrugIdentityRawTable.model_validate_json(
        (ROOT / "rules" / "archive" / "drug_ilaclardb_raw.json").read_bytes()
    )


@pytest.fixture(scope="session")
def example_rule_base() -> RuleBase:
    """Yalnız schemas/examples (metformin KÜB'ü); 3-A task'ları 3.1'i beklemeden bunu kullanır."""
    return RuleBase.load(
        ROOT / "rules",
        ROOT / "schemas" / "examples" / "kub.metformin.json",
        ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json",
        DRUG_FILE,
    )


@pytest.fixture(scope="session")
def rule_base() -> RuleBase:
    """3.1'in KÜB fikstürü (tests/fixtures/kub); 3-B'den itibaren kullanılır."""
    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        DRUG_FILE,
    )


@pytest.fixture(scope="session")
def real_rule_base() -> RuleBase:
    """Onaylı KÜB tabanı (rules/kub/kub.json, 50 etken) ve onaylı sınıf tablosu (K153, K159, 9.10)."""
    return RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        DRUG_FILE,
    )


@pytest.fixture
def make_reading():
    """make_reading(ilaclar=[("Glifor", 1000, 2)], yas=68, ...) → Okuma; verilmeyen alan None."""

    def make(drugs=(), **field) -> Reading:
        items = [DrugReading(name=a, dose_mg=d, times_per_day=k) for a, d, k in drugs]
        return Reading(**{**_EMPTY, "drugs": items, **field})

    return make


def synthetic_drug_file(
    path: Path, *, inconsistent=(), out_of_audit=(), correction=None, reset_class=True
) -> Path:
    """Gerçek birleşik dosyadan SENTETİK varyant: onaylı düzeltmelerin hepsi silinir, `duzeltme`
    {barkod: {atc, etkenler, ek_atc}} yazılır; sinif_sifirla ise tüm ürünler 'consistent' olur,
    sonra `inconsistent` ve `out_of_audit` barkodları işaretlenir."""
    document = json.loads(DRUG_FILE.read_text(encoding="utf-8"))
    flag = {
        **dict.fromkeys(inconsistent, "inconsistent"),
        **dict.fromkeys(out_of_audit, "out_of_audit"),
    }
    correction = correction or {}
    for u in document["products"]:
        u["approved"] = u["corrected_audit"] = None
        u["atc"] = u["raw_atc"]
        if reset_class or u["barcode"] in flag:
            drug_class = flag.get(u["barcode"], "consistent")
            u["consistency_class"] = u["raw_audit"]["consistency_class"] = drug_class
            u["reason"] = u["raw_audit"]["reason"] = ""
        if d := correction.get(u["barcode"]):
            u["approved"] = {
                "name": u["name"], "ingredients": d["ingredients"], "atc": d["atc"], "extra_atc": d.get("extra_atc", []),
                "is_group_code": False, "rationale": "sentetik", "decision_ref": None,
            }  # fmt: skip
            u["corrected_audit"] = u["raw_audit"]
            u["atc"] = d["atc"]
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    return path
