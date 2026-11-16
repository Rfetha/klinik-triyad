import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.spectrum import OrganismSpectrum, SpectrumTable

PATH = Path(__file__).resolve().parents[2] / "rules" / "spectrum_table.json"


@pytest.fixture(scope="module")
def table():
    return SpectrumTable.model_validate(json.loads(PATH.read_text(encoding="utf-8")))


def test_narrower_thesis_example_returns_nitrofurantoin(table):
    assert table.narrower("Escherichia coli", "siprofloksasin") == ["nitrofurantoin"]


def test_narrower_narrowest_drug_returns_empty(table):
    assert table.narrower("Escherichia coli", "nitrofurantoin") == []


def test_narrower_drug_not_in_table_returns_empty(table):
    assert table.narrower("Escherichia coli", "meropenem") == []


def test_organism_spectrum_repeated_order_raises_error():
    with pytest.raises(ValidationError):
        OrganismSpectrum(organism="x", order=["a", "a"], source="k")
