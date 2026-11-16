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
    assert reading.drugs[0].name == "Glifor"
    assert reading.pregnancy_weeks is None
    assert reading.renal_normal_stated is None


def test_reading_unknown_field_rejected():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), "egfr": 25})


def test_reading_thesis_field_missing_rejected():
    document = _thesis_example()
    del document["creatinine_unit"]
    with pytest.raises(ValidationError):
        Reading.model_validate(document)


def test_reading_creatinine_unit_closed_set():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_thesis_example(), "creatinine_unit": "mmol/L"})


def test_reading_culture_carries_multiple_organisms():
    culture = [
        {
            "organism": "E. coli",
            "specimen": "idrar",
            "antibiogram": [
                {"antibiotic": "siprofloksasin", "result": "R", "mic": None}
            ],
        },
        {"organism": "K. pneumoniae", "specimen": "idrar", "antibiogram": []},
    ]
    reading = Reading.model_validate({**_thesis_example(), "culture": culture})
    assert [k.organism for k in reading.culture] == ["E. coli", "K. pneumoniae"]


def test_reading_pregnancy_week_and_renal_normal_flag_read():
    reading = Reading.model_validate(
        {
            **_thesis_example(),
            "pregnancy": True,
            "pregnancy_weeks": 10,
            "renal_normal_stated": True,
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
