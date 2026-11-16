from rxlab.contracts.drug_class_ingredients import DrugClass


def test_drug_class_aliases_default_empty():
    c = DrugClass(ingredients=[], atc_prefixes=["J01C"], source="x")
    assert c.aliases == []


def test_drug_class_aliases_roundtrip():
    c = DrugClass(ingredients=[], atc_prefixes=[], source="x", aliases=["a b"])
    assert DrugClass.model_validate(c.model_dump()).aliases == ["a b"]
