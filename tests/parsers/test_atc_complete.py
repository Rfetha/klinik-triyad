from rxlab.parsers.atc_complete import complete_atc

NAMES = {
    "M01AE01": "ibuprofen",
    "M01AE02": "naproxen",
    "S01AA13": "fusidic acid",
    "S01AA14": "fusidic acid",
    "A01AD02": "benzydamine",
}


def product(atc, ingredients, name="X"):
    return {"barcode": 1, "name": name, "atc": atc, "ingredients": ingredients}


def status(atc, ingredients):
    return complete_atc({"products": [product(atc, ingredients)]}, NAMES)[0]


def test_complete_atc_single_ingredient_prefix_suggests_single_code():
    o = status("M01AE", ["İbuprofen"])
    assert (o.status, o.codes) == ("single_code", {"M01AE01": "ibuprofen"})


def test_complete_atc_multiple_matching_codes_all_listed():
    o = status("S01AA", ["Fusidik asit"])
    assert o.status == "multiple_codes"
    assert set(o.codes) == {"S01AA13", "S01AA14"}


def test_complete_atc_near_spelling_is_not_evidence():
    assert status("M01AE", ["Ibuprofin"]).status == "no_matching_code"


def test_complete_atc_code_outside_prefix_not_suggested():
    assert status("M01AG", ["İbuprofen"]).status == "no_matching_code"


def test_complete_atc_multi_ingredient_ingredientless_and_non_drug_kept_separate():
    assert status("A01AD", ["Benzidamin", "Klorheksidin"]).status == "multi_ingredient"
    assert status("A01AD", ["Benzidamin / Klorheksidin"]).status == "multi_ingredient"
    assert status("A01AD", []).status == "no_ingredient"
    assert (
        status("V07AY", ["Other non-therapeutic auxiliary products"]).status
        == "not_a_drug"
    )
    assert status("V06D", ["Levofloksasin"]).status == "not_a_drug"


def test_complete_atc_seven_char_atc_not_listed():
    assert complete_atc({"products": [product("M01AE01", ["İbuprofen"])]}, NAMES) == []


def test_complete_atc_valid_who_group_code_not_counted_missing():
    identity = {"products": [product("B03AC", ["Demir sükroz"], "DEMROSE")]}
    o = complete_atc(identity, NAMES, {"B03AC": "iron, parenteral preparations"})[0]
    assert (o.status, o.group_name, o.codes) == (
        "who_group_code_valid",
        "iron, parenteral preparations",
        {},
    )


def test_complete_atc_code_absent_from_group_table_handled_as_before():
    assert status("A01AD", ["Flurbiprofen"]).status == "no_matching_code"
