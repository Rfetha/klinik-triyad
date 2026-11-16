import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.model_boundary import READING_KEYS
from rxlab.contracts.reading import Reading
from tests.tools.conftest import rule_base  # noqa: F401

ICD_KEY = READING_KEYS["diagnosis_icd10"]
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


def test_reading_invalid_icd10_code_rejected():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), ICD_KEY: ["Glifor"]})


@pytest.mark.parametrize("code", ["E11", "I48", "E11.9", "I25.2", "N18.3"])
def test_reading_valid_icd10_codes_accepted(code):
    Reading.model_validate({**_thesis_example(), ICD_KEY: [code]})


def test_reading_generator_1000_cases_have_valid_icd10_codes(rule_base):  # noqa: F811
    from rxlab.generator import note_generator as ng

    config = ng.GeneratorConfig()
    for seed in range(1000):
        reading = ng.generate_case(seed, config, rule_base).gold_reading
        Reading.model_validate(reading.model_dump(by_alias=True))
