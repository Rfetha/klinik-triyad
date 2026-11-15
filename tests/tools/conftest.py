import json
from pathlib import Path

import pytest

from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.reading import DrugReading, Reading
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[2]
ILAC_DOSYASI = ROOT / "data" / "drug_identity.json"
_BOS = {
    "yas": None, "cinsiyet": None, "kilo_kg": None, "gebelik": None, "alerjiler": [],
    "kreatinin": None, "kreatinin_birim": None, "egfr_yazili": None, "lab": [],
    "kultur": None, "tani": [], "tani_icd10": [], "ilaclar": [], "hekim_brans": None,
    "recete_tarihi": None,
}  # fmt: skip


@pytest.fixture(scope="session")
def kimlik_tablosu() -> DrugIdentityRawTable:
    return DrugIdentityRawTable.model_validate_json(
        (ROOT / "rules" / "archive" / "drug_ilaclardb_raw.json").read_bytes()
    )


@pytest.fixture(scope="session")
def taban_ornek() -> RuleBase:
    """Yalnız schemas/examples (metformin KÜB'ü); 3-A task'ları 3.1'i beklemeden bunu kullanır."""
    return RuleBase.load(
        ROOT / "rules",
        ROOT / "schemas" / "examples" / "kub.metformin.json",
        ROOT / "schemas" / "examples" / "drug_class_ingredients.example.json",
        ILAC_DOSYASI,
    )


@pytest.fixture(scope="session")
def rule_base() -> RuleBase:
    """3.1'in KÜB fikstürü (tests/fixtures/kub); 3-B'den itibaren kullanılır."""
    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        ILAC_DOSYASI,
    )


@pytest.fixture
def okuma_yap():
    """okuma_yap(ilaclar=[("Glifor", 1000, 2)], yas=68, ...) → Okuma; verilmeyen alan None."""

    def yap(ilaclar=(), **alan) -> Reading:
        items = [DrugReading(ad=a, doz_mg=d, kez_gun=k) for a, d, k in ilaclar]
        return Reading(**{**_BOS, "ilaclar": items, **alan})

    return yap


def sentetik_ilac_dosyasi(
    path: Path, *, tutarsiz=(), denetim_disi=(), correction=None, sinif_sifirla=True
) -> Path:
    """Gerçek birleşik dosyadan SENTETİK varyant: onaylı düzeltmelerin hepsi silinir, `duzeltme`
    {barkod: {atc, etkenler, ek_atc}} yazılır; sinif_sifirla ise tüm ürünler 'tutarli' olur,
    sonra `tutarsiz` ve `denetim_disi` barkodları işaretlenir."""
    document = json.loads(ILAC_DOSYASI.read_text(encoding="utf-8"))
    flag = {
        **dict.fromkeys(tutarsiz, "tutarsiz"),
        **dict.fromkeys(denetim_disi, "denetim_disi"),
    }
    correction = correction or {}
    for u in document["urunler"]:
        u["onayli"] = u["duzeltilmis_denetim"] = None
        u["atc"] = u["ham_atc"]
        if sinif_sifirla or u["barkod"] in flag:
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
