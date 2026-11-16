import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.reading import Reading

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "schemas" / "examples"
THESIS = ROOT / "docs" / "thesis" / "thesis_klinik_triyad_v0.md"


def _thesis_example() -> dict:
    return json.loads((EXAMPLES / "reading.thesis.json").read_text(encoding="utf-8"))


def test_reading_thesis_example_passes_and_k47_fields_stay_empty():
    reading = Reading.model_validate(_thesis_example())
    assert reading.drugs[0].name == "Glifor"
    assert reading.pregnancy_weeks is None
    assert reading.renal_normal_stated is None


def test_reading_unknown_field_rejected():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), "egfr": 25})


def test_reading_thesis_field_missing_rejected():
    document = _thesis_example()
    del document["kreatinin_birim"]
    with pytest.raises(ValidationError):
        Reading.model_validate(document)


def test_reading_creatinine_unit_closed_set():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), "kreatinin_birim": "mmol/L"})


def test_reading_culture_carries_multiple_organisms():
    culture = [
        {
            "etken": "E. coli",
            "numune": "idrar",
            "antibiyogram": [
                {"antibiyotik": "siprofloksasin", "sonuc": "R", "mic": None}
            ],
        },
        {"etken": "K. pneumoniae", "numune": "idrar", "antibiyogram": []},
    ]
    reading = Reading.model_validate({**_thesis_example(), "kultur": culture})
    assert [k.organism for k in reading.culture] == ["E. coli", "K. pneumoniae"]


def test_reading_pregnancy_week_and_renal_normal_flag_read():
    reading = Reading.model_validate(
        {
            **_thesis_example(),
            "gebelik": True,
            "gebelik_hafta": 10,
            "bobrek_normal_yazili": True,
        }
    )
    assert (
        reading.pregnancy,
        reading.pregnancy_weeks,
        reading.renal_normal_stated,
    ) == (
        True,
        10,
        True,
    )


def _thesis_json() -> str:
    text = THESIS.read_text(encoding="utf-8")
    start = text.index('{"yas": 68')
    return text[start : text.index("```", start)].strip()


def test_reading_thesis_file_example_validates_and_roundtrips_to_same_json():
    raw = _thesis_json()
    reading = Reading.model_validate_json(raw)
    assert reading.age == 68 and reading.drugs[0].times_per_day == 2
    assert reading.model_dump(mode="json") == json.loads(raw) | {
        "gebelik_hafta": None,
        "bobrek_normal_yazili": None,
    }


def test_reading_json_output_and_schema_use_turkish_keys():
    reading = Reading.model_validate_json(_thesis_json())
    assert '"yas":68' in reading.model_dump_json()
    properties = Reading.model_json_schema()["properties"]
    assert "yas" in properties and "age" not in properties


def test_reading_english_field_names_still_validate():
    english = {
        k: v for k, v in Reading.model_validate_json(_thesis_json()).__dict__.items()
    }
    english["drugs"] = [{"name": "Glifor", "dose_mg": 1000, "times_per_day": 2}]
    english["lab"] = [{"test": "K", "value": 5.9, "unit": "mmol/L"}]
    assert Reading.model_validate(english).drugs[0].name == "Glifor"


# K113 anahtarlarıyla (llama-server dilbilgisine giden şema): alan -> (yol, sınır)
_LIMITS = {
    "alerjiler": 12, "lab": 30, "tani": 6, "tani_icd10": 6, "ilaclar": 20, "kultur": 10,
}  # fmt: skip


def _schema_node(name: str) -> dict:
    node = Reading.model_json_schema()["properties"][name]
    return next(n for n in node.get("anyOf", [node]) if n.get("type") == "array")


@pytest.mark.parametrize("name,limit", sorted(_LIMITS.items()))
def test_reading_schema_list_has_max_items(name, limit):
    assert _schema_node(name)["maxItems"] == limit


def test_reading_schema_icd10_item_and_antibiogram_limits():
    schema = Reading.model_json_schema()
    assert _schema_node("tani_icd10")["items"]["maxLength"] == 12
    assert (
        schema["$defs"]["CultureResult"]["properties"]["antibiyogram"]["maxItems"] == 30
    )


@pytest.mark.parametrize("name,limit", sorted(_LIMITS.items()))
def test_reading_list_over_limit_rejected(name, limit):
    item = {
        "alerjiler": "penisilin", "tani": "HT", "tani_icd10": "I10",
        "lab": {"test": "K", "deger": 4.0, "birim": None},
        "ilaclar": {"ad": "Glifor", "doz_mg": 1000, "kez_gun": 2},
        "kultur": {"etken": "E. coli", "numune": None, "antibiyogram": []},
    }[name]  # fmt: skip
    base = _thesis_example()
    Reading.model_validate({**base, name: [item] * limit})
    with pytest.raises(ValidationError):
        Reading.model_validate({**base, name: [item] * (limit + 1)})


def test_reading_icd10_item_over_length_rejected():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), "tani_icd10": ["N10.00.00.0000"]})


def test_reading_antibiogram_over_limit_rejected():
    row = {"antibiyotik": "ampisilin", "sonuc": "R", "mic": None}
    culture = {"etken": "E. coli", "numune": None, "antibiyogram": [row] * 31}
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), "kultur": [culture]})


@pytest.fixture(scope="module")
def rule_base():
    from rxlab.tools.rule_base import RuleBase

    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        ROOT / "data" / "drug_identity.json",
    )


def _assert_gold_readings_pass(rule_base, seeds):
    from rxlab.generator import note_generator as ng

    config = ng.GeneratorConfig()
    for seed in seeds:
        gold = ng.generate_case(seed, config, rule_base).gold_reading
        Reading.model_validate(gold.model_dump(by_alias=True))


def test_reading_limits_cover_100_generated_gold_readings(rule_base):
    _assert_gold_readings_pass(rule_base, range(100))


@pytest.mark.slow
def test_reading_limits_cover_5000_generated_gold_readings(rule_base):
    _assert_gold_readings_pass(rule_base, range(5000))


def _icd_reading(count: int) -> Reading:
    return Reading.model_validate({**_thesis_example(), "tani_icd10": ["I10"] * count})


def test_reading_lists_at_limit_icd_full_reported():
    from rxlab.contracts.reading import MAX_DIAGNOSES, lists_at_limit

    assert lists_at_limit(_icd_reading(MAX_DIAGNOSES)) == ["diagnosis_icd10"]
    assert lists_at_limit(_icd_reading(MAX_DIAGNOSES - 1)) == []


def test_reading_lists_at_limit_antibiogram_full_reported():
    from rxlab.contracts.reading import MAX_ANTIBIOGRAM, lists_at_limit

    row = {"antibiyotik": "ampisilin", "sonuc": "R", "mic": None}
    culture = {
        "etken": "E. coli",
        "numune": None,
        "antibiyogram": [row] * MAX_ANTIBIOGRAM,
    }
    reading = Reading.model_validate({**_thesis_example(), "kultur": [culture]})
    assert lists_at_limit(reading) == ["antibiogram"]
