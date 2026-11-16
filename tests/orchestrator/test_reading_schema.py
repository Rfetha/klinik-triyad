"""K127: okuma şeması nottaki ICD-10 koduna daraltılır; kesilme ayrımı."""

import json

import httpx
import pytest
from pydantic import ValidationError

from rxlab.contracts.reading import MAX_DIAGNOSES, Reading, lists_at_limit
from rxlab.contracts.reading_schema import note_icd10_codes, reading_schema
from rxlab.orchestrator.client import FakeClient, LlamaServerClient
from rxlab.orchestrator.orchestrator import read_note


def _icd(schema: dict) -> dict:
    return schema["properties"]["tani_icd10"]


def test_note_icd10_codes_no_code_gives_empty():
    assert note_icd10_codes("68 yaşında kadın, Tip 2 DM, HT. Glifor 1000 mg 2x1.") == []


@pytest.mark.parametrize(
    ("note", "codes"),
    [
        ("Tanı: E11.9, ilaç Glifor.", ["E11.9"]),
        ("HT (I10), AF (I48.0) ve KOAH J44; Sülfametoksazol.", ["I10", "I48.0", "J44"]),
        (
            "Böbreğin geç sifilizi (A52.7†); T86.- † ; E10-E14† ortak",
            ["A52.7", "T86", "E10", "E14"],
        ),
        ("I10, I10 yinelenir", ["I10"]),
        ("X1 ve ab12 ve 3E11 kod değil", []),
        ("HT I10,I48 yazıldı", ["I10", "I48"]),
        ("Tanı E119.", ["E11.9"]),
        ("tanı e11.9", ["E11.9"]),
        (
            "Tanı E11,9",
            ["E11,9"],
        ),  # geçersiz biçim üst koda kesilmez (K66 yolu bilinmeyen sayar)
        ("Tanı E11.649", ["E11.649"]),
        ("Tanı N18.3x", ["N18.3X"]),
    ],
)
def test_note_icd10_codes_formats(note, codes):
    assert note_icd10_codes(note) == codes


def test_reading_schema_no_code_forces_empty_list():
    node = _icd(reading_schema("kodsuz not"))
    assert node["maxItems"] == 0 and "enum" not in node["items"]


def test_reading_schema_single_code_enum():
    node = _icd(reading_schema("Tanı E11.9."))
    assert node["items"]["enum"] == ["E11.9"] and node["maxItems"] == 1


def test_reading_schema_many_codes_caps_at_k125_limit():
    note = " ".join(f"A0{i}" for i in range(9))
    node = _icd(reading_schema(note))
    assert len(node["items"]["enum"]) == 9 and node["maxItems"] == MAX_DIAGNOSES


def test_reading_schema_other_fields_unchanged():
    static = Reading.model_json_schema()
    narrowed = reading_schema("I10")
    assert {k: v for k, v in narrowed["properties"].items() if k != "tani_icd10"} == {
        k: v for k, v in static["properties"].items() if k != "tani_icd10"
    }


def test_read_note_sends_narrowed_schema_in_request_body():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen.update(json.loads(request.content))
        return httpx.Response(
            200,
            json={"choices": [{"finish_reason": "stop", "message": {"content": "{}"}}]},
        )

    client = LlamaServerClient("http://x", transport=httpx.MockTransport(handler))
    with pytest.raises(ValidationError):
        read_note(client, "Tanı I10 ve J44.")
    schema = seen["response_format"]["json_schema"]["schema"]
    assert _icd(schema)["items"]["enum"] == ["I10", "J44"]


def test_read_note_schema_passed_to_client():
    client = FakeClient(["{}"])
    with pytest.raises(ValidationError):
        read_note(client, "kodsuz")
    assert client.calls[0]["json_schema"] == reading_schema("kodsuz")


def test_lists_at_limit_narrowed_complete_list_is_not_truncation(make_reading):
    reading = make_reading([], diagnosis_icd10=["I10", "J44"])
    assert "diagnosis_icd10" not in lists_at_limit(reading)


def test_lists_at_limit_empty_icd_list_is_not_truncation(make_reading):
    assert "diagnosis_icd10" not in lists_at_limit(make_reading([], diagnosis_icd10=[]))


def test_lists_at_limit_icd_at_k125_limit_is_truncation(make_reading):
    codes = [f"A0{i}" for i in range(MAX_DIAGNOSES)]
    assert "diagnosis_icd10" in lists_at_limit(make_reading([], diagnosis_icd10=codes))
