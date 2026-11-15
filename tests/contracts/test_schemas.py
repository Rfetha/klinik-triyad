import json

import pytest

from rxlab.contracts.generate_schemas import SCHEMA_DIR, SCHEMAS, schema_text
from rxlab.contracts.validate import errors, main

EXAMPLE_FILES = sorted((SCHEMA_DIR / "examples").glob("*.json"))


@pytest.mark.parametrize("name", sorted(SCHEMAS))
def test_schema_file_matches_model_generated(name):
    file = SCHEMA_DIR / f"{name}.schema.json"
    assert file.read_text(encoding="utf-8") == schema_text(SCHEMAS[name])


def test_examples_cover_all_schemas():
    assert {p.name.split(".")[0] for p in EXAMPLE_FILES} == set(SCHEMAS)


@pytest.mark.parametrize("file", EXAMPLE_FILES, ids=lambda p: p.name)
def test_example_document_passes_its_own_schema(file):
    document = json.loads(file.read_text(encoding="utf-8"))
    assert errors(file.name.split(".")[0], document) == []


def test_validate_missing_required_field_rejects(tmp_path, capsys):
    document = json.loads(
        (SCHEMA_DIR / "examples" / "reading.thesis.json").read_text(encoding="utf-8")
    )
    del document["ilaclar"]
    broken = tmp_path / "bozuk.json"
    broken.write_text(json.dumps(document), encoding="utf-8")
    assert main(["reading", str(broken)]) == 1
    assert "ilaclar" in capsys.readouterr().out
