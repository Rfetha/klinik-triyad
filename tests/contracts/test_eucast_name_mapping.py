import json
from pathlib import Path

import pytest

from rxlab.contracts.eucast_name_mapping import NameMappingTable
from rxlab.parsers.parse_eucast import XLSX, read

PATH = Path(__file__).resolve().parents[2] / "rules" / "eucast_name_mapping.json"
APPROVED_PAGES = {
    "Enterobacterales", "Enterococcus", "Pseudomonas", "Staphylococcus",
    "Streptococcus A,B,C,G", "S.pneumoniae", "H.influenzae", "M.catarrhalis",
}  # fmt: skip


@pytest.fixture(scope="module")
def table():
    return NameMappingTable.model_validate(json.loads(PATH.read_text(encoding="utf-8")))


def test_mapping_names_are_unique(table):
    names = [e.eucast_name for e in table.mapping]
    assert len(names) == len(set(names))


def test_mapping_single_ingredient_row_carries_one_raw_value(table):
    assert all(
        len(e.ilaclardb_ingredients) == 1
        for e in table.mapping
        if e.status == "single_ingredient"
    )


@pytest.mark.skipif(not XLSX.exists(), reason="sources/eucast git dışı")
def test_mapping_covers_every_antibiotic_in_numeric_rows(table):
    required = {
        s.antibiotic for s in read(XLSX)
        if s.page in APPROVED_PAGES and s.status in ("numeric", "parenthesis")
    }  # fmt: skip
    assert required == {e.eucast_name for e in table.mapping}


def test_mapping_ciprofloxacin_and_nitrofurantoin_link_to_ilaclardb_ingredient(table):
    by = {e.eucast_name: e for e in table.mapping}
    assert by["Ciprofloxacin"].ilaclardb_ingredients == ["Siprofloksasin"]
    assert by["Nitrofurantoin"].ilaclardb_ingredients == ["Nitrofurantoin"]


def test_mapping_every_row_has_atc(table):
    assert all(e.atc for e in table.mapping)
