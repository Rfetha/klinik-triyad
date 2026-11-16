import json
from datetime import date
from pathlib import Path

import pytest

from rxlab.contracts.expected_resistance import ExpectedResistanceTable

PATH = Path(__file__).resolve().parents[2] / "rules" / "expected_resistance_manual.json"
INGREDIENTS = [
    "Escherichia coli", "Klebsiella pneumoniae", "Proteus mirabilis", "Enterococcus faecalis",
    "Pseudomonas aeruginosa", "Staphylococcus aureus", "Streptococcus pyogenes",
    "Streptococcus pneumoniae", "Haemophilus influenzae", "Moraxella catarrhalis",
]  # fmt: skip


@pytest.fixture(scope="module")
def table():
    return ExpectedResistanceTable.model_validate(
        json.loads(PATH.read_text(encoding="utf-8"))
    )


def _ingredient(table, name):
    return next(e for e in table.organisms if e.organism == name)


def _agents(table, ingredient):
    return {a.name for a in _ingredient(table, ingredient).agents}


def test_table_approved_covers_ten_ingredients(table):
    assert [e.organism for e in table.organisms] == INGREDIENTS


def test_table_carries_user_approval_date(table):
    assert table.approval_date == date(2026, 11, 13)


def test_table_erp_pages_consistent_with_tables(table):
    page = {"Table 1": 3, "Table 2": 5, "Table 3": 6, "Table 4": 7}
    assert all(page[e.erp_table] == e.erp_page for e in table.organisms)


def test_table_proteus_mirabilis_resistant_to_nitrofurantoin(table):
    assert "Nitrofurantoin" in _agents(table, "Proteus mirabilis")


def test_table_e_coli_not_resistant_to_nitrofurantoin(table):
    assert "Nitrofurantoin" not in _agents(table, "Escherichia coli")


def test_table_e_coli_has_no_species_specific_row(table):
    e = _ingredient(table, "Escherichia coli")
    assert e.erp_row is None and all(a.location == "tablo_basligi" for a in e.agents)
    assert e.erp_binding == "satir_yok"


@pytest.mark.parametrize("name", ["Streptococcus pyogenes", "Streptococcus pneumoniae"])
def test_table_streptococcus_interpretation_flagged_from_genus_row(table, name):
    e = _ingredient(table, name)
    assert (e.erp_row, e.erp_binding) == ("4.6", "cins_satirindan_yorum")


def test_table_other_ingredients_link_directly(table):
    interpretation = {
        "Escherichia coli",
        "Streptococcus pyogenes",
        "Streptococcus pneumoniae",
    }
    assert all(
        e.erp_binding == "dogrudan"
        for e in table.organisms
        if e.organism not in interpretation
    )


def test_table_pseudomonas_aminoglycoside_only_kanamycin_neomycin(table):
    name = _agents(table, "Pseudomonas aeruginosa")
    assert "Kanamycin, Neomycin" in name and "Aminoglycosides" not in name
    a = next(
        a
        for a in _ingredient(table, "Pseudomonas aeruginosa").agents
        if a.name.startswith("Kana")
    )
    assert a.atc == ["J01GB04", "J01GB05"]


def test_table_lipoglycopeptide_contains_telavancin(table):
    atc = {
        tuple(a.atc)
        for e in table.organisms
        for a in e.agents
        if a.name == "Lipoglycopeptides"
    }
    assert atc == {("J01XA03", "J01XA04", "J01XA05")}
