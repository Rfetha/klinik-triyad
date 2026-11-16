"""ilaclardb ilac.json → rules/archive/drug_ilaclardb_raw.json (Kart 1.1.d).

Kullanım: uv run python -m rxlab.parsers.parse_ilaclardb
"""

import json
import re
from datetime import date
from pathlib import Path

from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable, Product
from rxlab.contracts.table_meta import TableMeta
from rxlab.text import normalize_name

ROOT = Path(__file__).resolve().parents[3]
SOURCE_DIR = ROOT / "sources" / "ilaclardb"
# Why: virgül yalnız ardından harf geliyorsa ayırır; "6B, 7F" ve "2,4-D" bölünmez
_SEPARATOR = re.compile(r"\+|,(?=\s*[^\W\d_])")
_STRENGTH = re.compile(r"(\d+(?:[.,]\d+)?)\s*MG\b")


def _ingredients(raw: str | None) -> list[str]:
    if not raw or "bulunamadı" in raw:
        return []
    return [e.strip() for e in _SEPARATOR.split(raw) if e.strip()]


def strength_mg(name: str) -> float | None:
    matched = _STRENGTH.search(name.upper())
    return float(matched.group(1).replace(",", ".")) if matched else None


def _commit_date(source_txt: Path) -> date:
    for row in source_txt.read_text(encoding="utf-8").splitlines():
        key, _, value = row.partition(": ")
        if key == "commit_tarihi":
            return date.fromisoformat(value)
    raise ValueError(f"{source_txt}: commit_tarihi yok")


def read(drug_json: Path, atc_manual: Path) -> DrugIdentityRawTable:
    raw = json.loads(drug_json.read_text(encoding="utf-8"))
    manual = json.loads(atc_manual.read_text(encoding="utf-8"))
    products = []
    for record in raw:
        info = record["İlaç Bilgisi"]
        ingredients, source = _ingredients(info["Active_Ingredient"]), "ilaclardb"
        if not ingredients:
            ingredients = manual.get(info["ATC Kodu"], {}).get("ingredients", [])
            source = "manual_atc" if ingredients else "none"
        products.append(
            Product(
                name=info["İlaç Adı"],
                name_normalized=normalize_name(info["İlaç Adı"]),
                ingredients=ingredients,
                ingredient_source=source,
                atc=info["ATC Kodu"],
                barcode=info["Barkod"],
                strength_mg=strength_mg(info["İlaç Adı"]),
            )
        )
    meta = TableMeta(
        table="drug_ilaclardb_raw",
        source="TABİP ilaclardb (CC0), sources/ilaclardb/KAYNAK.txt",
        rule_version_date=_commit_date(drug_json.with_name("KAYNAK.txt")),
        valid_until=None,
    )
    return DrugIdentityRawTable(meta=meta, products=products)


def main() -> None:
    table = read(
        SOURCE_DIR / "ilac.json", ROOT / "rules" / "atc_ingredient_manual.json"
    )
    (ROOT / "rules" / "archive" / "drug_ilaclardb_raw.json").write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
