import json
from pathlib import Path

import pytest

from rxlab.parsers.parse_ilaclardb import ROOT, SOURCE_DIR, read
from rxlab.text import normalize_name

DRUG_JSON = SOURCE_DIR / "ilac.json"
ATC_MANUAL = ROOT / "rules" / "atc_ingredient_manual.json"
real_data = pytest.mark.skipif(
    not (DRUG_JSON.exists() and (SOURCE_DIR / "KAYNAK.txt").exists()),
    reason="sources/ilaclardb git dışı; scripts/download_ilaclardb.sh ile indirilir",
)


def _record(name, ingredient, atc, barcode=1):
    return {
        "İlaç Bilgisi": {
            "İlaç Adı": name,
            "Barkod": barcode,
            "ATC Kodu": atc,
            "Active_Ingredient": ingredient,
        }
    }


def _setup(tmp_path: Path, records, manual):
    (tmp_path / "ilac.json").write_text(json.dumps(records), encoding="utf-8")
    (tmp_path / "KAYNAK.txt").write_text(
        "commit_tarihi: 2026-10-12\n", encoding="utf-8"
    )
    (tmp_path / "elle.json").write_text(json.dumps(manual), encoding="utf-8")
    return read(tmp_path / "ilac.json", tmp_path / "elle.json")


def test_read_ingredient_split_manual_table_fills_empty_ingredient(tmp_path):
    records = [
        _record("A 850 MG TABLET", "Amoksisilin, Klavulanik Asit", "J01CR02"),
        _record("B 400,5 MG TABLET", "Etken maddesi bilgisi bulunamadı.", "M01AE01"),
        _record("C SURUP", None, "X00XX00"),
        _record("D", "Serotip 6B, 7F, 9V+2,4-D", "J07AL02"),
    ]
    manual = {"M01AE01": {"ingredients": ["ibuprofen"]}}
    table = _setup(tmp_path, records, manual)
    a, b, c, d = table.products
    assert (a.ingredients, a.ingredient_source) == (
        ["Amoksisilin", "Klavulanik Asit"],
        "ilaclardb",
    )
    assert (b.ingredients, b.ingredient_source, b.strength_mg) == (
        ["ibuprofen"],
        "manual_atc",
        400.5,
    )
    assert (c.ingredients, c.ingredient_source, c.strength_mg) == ([], "none", None)
    assert d.ingredients == ["Serotip 6B, 7F, 9V", "2,4-D"]
    assert str(table.meta.rule_version_date) == "2026-10-12"


@real_data
def test_real_data_product_count_and_empty_ingredient_counts():
    table = read(DRUG_JSON, ATC_MANUAL)
    assert len(table.products) == 7987
    empty = [u for u in table.products if not u.ingredients]
    manual = [u for u in table.products if u.ingredient_source == "manual_atc"]
    assert len(empty) + len(manual) == 2137
    # M01AE01 29 (Brufen, Pedifen) + M01AE51 26 (Pedifen Cold & Flu) + J01CA04 10 (Largopen)
    assert len(manual) == 65


@real_data
def test_real_data_eight_test_brands_six_with_ingredients():
    table = read(DRUG_JSON, ATC_MANUAL)
    brands = [
        "glifor",
        "glucophage",
        "matofin",
        "pradaxa",
        "neurontin",
        "gabateva",
        "brufen",
        "pedifen",
    ]
    found = {
        m: [u for u in table.products if u.name_normalized.split()[0] == m]
        for m in brands
    }
    with_ingredient = {m for m, us in found.items() if any(u.ingredients for u in us)}
    assert not found["glucophage"] and not found["gabateva"]  # ilaclardb'de yok (K55)
    assert with_ingredient == {
        "glifor",
        "matofin",
        "pradaxa",
        "neurontin",
        "brufen",
        "pedifen",
    }
    key = normalize_name("BRUFEN 400 MG 20 FILM TABLET")
    brufen = [u for u in table.products if u.name_normalized == key]
    assert len(brufen) == 2 and all(u.ingredients == ["ibuprofen"] for u in brufen)
