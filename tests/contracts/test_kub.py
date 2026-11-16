import copy
import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.enums import FindingAction
from rxlab.contracts.kub import KubTable
from rxlab.contracts.table_meta import TableMeta

EXAMPLES = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _metformin() -> dict:
    return json.loads((EXAMPLES / "kub.metformin.json").read_text(encoding="utf-8"))


def test_kub_thesis_metformin_example_passes():
    bands = KubTable.model_validate(_metformin()).rules[0].bands
    assert [b.action for b in bands] == [
        FindingAction.CONTRAINDICATED,
        FindingAction.DOSE_LIMIT,
        FindingAction.DOSE_LIMIT,
    ]
    assert [b.max_mg_per_day for b in bands] == [None, 1000, 2000]


def test_kub_non_enum_action_rejected():
    document = _metformin()
    document["rules"][0]["bands"][0]["action"] = "YASAK"
    with pytest.raises(ValidationError):
        KubTable.model_validate(document)


def test_kub_dose_limit_band_requires_max_dose():
    document = _metformin()
    del document["rules"][0]["bands"][1]["max_mg_per_day"]
    with pytest.raises(ValidationError, match="max_mg_per_day"):
        KubTable.model_validate(document)


def test_kub_rule_with_band_requires_measure():
    document = _metformin()
    document["rules"][0]["measure"] = None
    with pytest.raises(ValidationError, match="measure"):
        KubTable.model_validate(document)


def test_kub_same_ingredient_twice_rejected():
    document = _metformin()
    document["rules"].append(copy.deepcopy(document["rules"][0]))
    with pytest.raises(ValidationError, match="K8"):
        KubTable.model_validate(document)


def test_table_valid_until_empty_every_prescription_valid():
    upper = TableMeta(
        table="KÜB",
        source="x",
        rule_version_date=date(2026, 8, 25),
        valid_until=None,
    )
    assert upper.is_valid_on(date(2030, 1, 1))


def test_table_prescription_after_valid_until_invalid():
    upper = TableMeta.model_validate(
        json.loads((EXAMPLES / "table_meta.example.json").read_text(encoding="utf-8"))
    )
    assert upper.is_valid_on(date(2026, 4, 16))
    assert not upper.is_valid_on(date(2026, 6, 1))


def test_kub_field_sources_defaults_empty_and_accepts_quote():
    from rxlab.contracts.kub import FieldSource

    document = _metformin()
    rule = KubTable.model_validate(document).rules[0]
    assert rule.field_sources == {}
    document["rules"][0]["field_sources"] = {
        "bands[0]": {"section": "4.2", "page": 3, "quote": "eGFR < 30"}
    }
    rule = KubTable.model_validate(document).rules[0]
    assert rule.field_sources["bands[0]"] == FieldSource(
        section="4.2", page=3, quote="eGFR < 30"
    )


def test_kub_field_source_empty_quote_rejected():
    document = _metformin()
    document["rules"][0]["field_sources"] = {
        "measure": {"section": "4.2", "page": None, "quote": ""}
    }
    with pytest.raises(ValidationError):
        KubTable.model_validate(document)


def test_kub_field_source_whitespace_only_quote_rejected():
    from rxlab.contracts.kub import FieldSource

    with pytest.raises(ValidationError):
        FieldSource(section="4.2", page=None, quote=" \n\t")
