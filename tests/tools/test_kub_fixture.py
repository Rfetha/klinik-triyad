import json
from pathlib import Path

from rxlab.contracts.drug_class_ingredients import DrugClassIngredientTable
from rxlab.contracts.kub import KubTable
from rxlab.contracts.validate import errors
from rxlab.text import normalize_name

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "kub"


def _document(name):
    return json.loads((FIXTURE / name).read_text(encoding="utf-8"))


def test_kub_fixture_passes_schema_and_model():
    document = _document("kub_fixture.json")
    assert errors("kub", document) == []
    KubTable.model_validate(document)


def test_class_ingredient_fixture_passes_schema_and_model():
    document = _document("drug_class_ingredient_fixture.json")
    assert errors("drug_class_ingredients", document) == []
    DrugClassIngredientTable.model_validate(document)


def test_kub_fixture_every_rule_has_source():
    assert all(k["kaynak"].strip() for k in _document("kub_fixture.json")["kurallar"])


def test_kub_fixture_example_only_rules_listed_in_readme():
    readme = (FIXTURE / "README.md").read_text(encoding="utf-8")
    example = [
        k["etken"]
        for k in _document("kub_fixture.json")["kurallar"]
        if k["kaynak"].startswith("örnek amaçlı")
    ]
    assert example and all(e in readme for e in example)


def test_kub_fixture_spironolactone_source_is_example_only():
    rule = next(
        k
        for k in _document("kub_fixture.json")["kurallar"]
        if k["etken"] == "spironolakton"
    )
    assert rule["kaynak"].startswith("örnek amaçlı")


def test_kub_fixture_gabapentin_bands_same_as_table2():
    rule = next(
        k
        for k in _document("kub_fixture.json")["kurallar"]
        if k["etken"] == "gabapentin"
    )
    assert [(b["alt"], b["ust"], b["maks_mg_gun"]) for b in rule["bantlar"]] == [
        (None, 15, 300), (15, 30, 600), (30, 50, 900), (50, 80, 1800),
    ]  # fmt: skip


def test_rule_base_fixture_loads(rule_base):
    assert {"metformin", "gabapentin", "diklofenak"} <= set(rule_base.kub_ingredients())


def test_kub_fixture_class_keys_and_references_same_as_normalize_name():
    # Why: normalize_name rakamları atar ("cyp3a4" → "cyp a"); üreten ve arayan aynı fonksiyon olmalı.
    classes = _document("drug_class_ingredient_fixture.json")["siniflar"]
    kub = _document("kub_fixture.json")["kurallar"]
    references = {
        e["ile"]
        for k in kub
        for e in k["etkilesim"]
        if e["ile"] in classes or e["ile"] not in {x["etken"] for x in kub}
    }
    references |= {a for k in kub for a in k["asiri_duyarlilik"]}
    for name in [*classes, *references]:
        assert normalize_name(name) == name
