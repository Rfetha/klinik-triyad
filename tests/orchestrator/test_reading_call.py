import json
import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.reading_schema import reading_schema
from rxlab.orchestrator.client import (
    FakeClient,
    LlamaServerClient,
    Thinking,
    TruncatedOutput,
)
from rxlab.orchestrator.orchestrator import (
    READING_MAX_TOKENS,
    READING_PROMPT,
    read_note,
    reading_messages,
)

ROOT = Path(__file__).resolve().parents[2]
THESIS_JSON = (ROOT / "schemas" / "examples" / "reading.thesis.json").read_text(
    encoding="utf-8"
)
NOTE = "68 yaşında kadın, Tip 2 DM, HT. Glifor 1000 mg 2x1."


def test_reading_messages_system_prompt_from_file_then_note():
    assert reading_messages(NOTE) == [
        {"role": "system", "content": READING_PROMPT},
        {"role": "user", "content": NOTE},
    ]
    assert (
        READING_PROMPT
        == (ROOT / "src/rxlab/orchestrator/prompts/reading.txt")
        .read_text(encoding="utf-8")
        .strip()
    )


def test_read_note_request_has_schema_thinking_off_and_max_tokens():
    client = FakeClient([THESIS_JSON])
    read_note(client, NOTE)
    (call,) = client.calls
    assert call["messages"] == reading_messages(NOTE)
    assert call["thinking"] is Thinking.OFF
    assert call["json_schema"] == reading_schema(NOTE)
    assert "yas" in json.dumps(call["json_schema"])
    assert call["max_tokens"] == READING_MAX_TOKENS


def test_read_note_thesis_example_returns_reading():
    reading = read_note(FakeClient([THESIS_JSON]), NOTE)
    assert reading.age == 68
    assert reading.sex == "K"
    assert reading.drugs[0].name == "Glifor"
    assert reading.drugs[0].dose_mg == 1000


def test_read_note_invalid_json_raises_validation_error():
    with pytest.raises(ValidationError):
        read_note(FakeClient(['{"yas": "elli"']), NOTE)


def test_prompt_has_no_english_field_or_enum_names():
    for banned in ("age", "drugs", "allergies", "dose_mg", "egfr"):
        assert banned not in READING_PROMPT.replace("eGFR", "")


@pytest.fixture(scope="module")
def rule_base():
    """tests/generator/conftest.py ile aynı fikstür yolları."""
    from rxlab.tools.rule_base import RuleBase

    fikstur = ROOT / "tests" / "fixtures" / "kub"
    return RuleBase.load(
        ROOT / "rules",
        fikstur / "kub_fixture.json",
        fikstur / "drug_class_ingredient_fixture.json",
        ROOT / "data" / "drug_identity.json",
    )


@pytest.mark.slow
def test_read_note_100_generated_notes_no_syntax_or_schema_error(rule_base):
    from rxlab.generator import note_generator as ng

    client = LlamaServerClient(
        os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")
    )
    config = ng.GeneratorConfig()
    # Why: K134 kesilme ayrıca sayılır ve raporlanır; "0 kesilme" ölçütü SFT sonrası ckpt1'e taşındı (Kart 1.4.g / 1.3.g)
    errors, truncated, agree, total = [], [], {}, 0
    for seed in range(100):
        case = ng.generate_case(seed, config, rule_base)
        try:
            got = read_note(client, case.note_text)
        except TruncatedOutput:
            truncated.append(seed)
            continue
        except (ValidationError, ValueError) as exc:
            errors.append((seed, repr(exc)[:200]))
            continue
        gold = case.gold_reading
        total += 1
        checks = {
            "age": got.age == gold.age,
            "sex": got.sex == gold.sex,
            "weight_kg": got.weight_kg == gold.weight_kg,
            "creatinine": got.creatinine == gold.creatinine,
            "drug_names": [d.name for d in got.drugs] == [d.name for d in gold.drugs],
            "dose": [(d.dose_mg, d.times_per_day) for d in got.drugs]
            == [(d.dose_mg, d.times_per_day) for d in gold.drugs],
        }
        for key, ok in checks.items():
            agree[key] = agree.get(key, 0) + ok
    print(f"\nhata: {len(errors)}/100 {errors}")
    print(f"kesilme: {len(truncated)}/100 {truncated}")
    for key, n in agree.items():
        print(f"uyum {key}: {n}/{total}")
    assert errors == []
