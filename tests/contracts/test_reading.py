import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.reading import Reading

EXAMPLES = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _thesis_example() -> dict:
    return json.loads((EXAMPLES / "reading.thesis.json").read_text(encoding="utf-8"))


def test_reading_thesis_example_passes_and_k47_fields_stay_empty():
    reading = Reading.model_validate(_thesis_example())
    assert reading.ilaclar[0].ad == "Glifor"
    assert reading.gebelik_hafta is None
    assert reading.bobrek_normal_yazili is None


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
    assert [k.etken for k in reading.kultur] == ["E. coli", "K. pneumoniae"]


def test_reading_pregnancy_week_and_renal_normal_flag_read():
    reading = Reading.model_validate(
        {
            **_thesis_example(),
            "gebelik": True,
            "gebelik_hafta": 10,
            "bobrek_normal_yazili": True,
        }
    )
    assert (reading.gebelik, reading.gebelik_hafta, reading.bobrek_normal_yazili) == (
        True,
        10,
        True,
    )
