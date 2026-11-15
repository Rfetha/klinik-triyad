import json
from pathlib import Path

import pytest

from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.reading import DrugReading, Reading
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]
DRUG_FILE = ROOT / "data" / "drug_identity.json"
_EMPTY = {
    "yas": None, "cinsiyet": None, "kilo_kg": None, "gebelik": None, "alerjiler": [],
    "kreatinin": None, "kreatinin_birim": None, "egfr_yazili": None, "lab": [],
    "kultur": None, "tani": [], "tani_icd10": [], "ilaclar": [], "hekim_brans": None,
    "recete_tarihi": None,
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


@pytest.fixture
def make_reading():
    """make_reading(ilaclar=[("Glifor", 1000, 2)], yas=68, ...) → Okuma; verilmeyen alan None."""

    def make(ilaclar=(), **field) -> Reading:
        items = [DrugReading(ad=a, doz_mg=d, kez_gun=k) for a, d, k in ilaclar]
        return Reading(**{**_EMPTY, "ilaclar": items, **field})

    return make


def synthetic_drug_file(
    path: Path, *, inconsistent=(), out_of_audit=(), correction=None, reset_class=True
) -> Path:
    """Gerçek birleşik dosyadan SENTETİK varyant: onaylı düzeltmelerin hepsi silinir, `duzeltme`
    {barkod: {atc, etkenler, ek_atc}} yazılır; sinif_sifirla ise tüm ürünler 'tutarli' olur,
    sonra `tutarsiz` ve `denetim_disi` barkodları işaretlenir."""
    document = json.loads(DRUG_FILE.read_text(encoding="utf-8"))
    flag = {
        **dict.fromkeys(inconsistent, "tutarsiz"),
        **dict.fromkeys(out_of_audit, "denetim_disi"),
    }
    correction = correction or {}
    for u in document["urunler"]:
        u["onayli"] = u["duzeltilmis_denetim"] = None
        u["atc"] = u["ham_atc"]
        if reset_class or u["barkod"] in flag:
            drug_class = flag.get(u["barkod"], "tutarli")
            u["sinif"] = u["ham_denetim"]["sinif"] = drug_class
            u["neden"] = u["ham_denetim"]["neden"] = ""
        if d := correction.get(u["barkod"]):
            u["onayli"] = {
                "ad": u["ad"], "etkenler": d["etkenler"], "atc": d["atc"], "ek_atc": d.get("ek_atc", []),
                "grup_kodu": False, "gerekce": "sentetik", "karar": None,
            }  # fmt: skip
            u["duzeltilmis_denetim"] = u["ham_denetim"]
            u["atc"] = d["atc"]
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    return path
