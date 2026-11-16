"""schemas/*.schema.json dosyalarını sözleşme modellerinden üretir.

Kullanım: uv run python -m rxlab.contracts.generate_schemas
"""

import json
from pathlib import Path

from pydantic import BaseModel

from rxlab.contracts.atc_who import AtcWhoTable
from rxlab.contracts.drug_class_ingredients import DrugClassIngredientTable
from rxlab.contracts.drug_consistency import DrugConsistencyTable
from rxlab.contracts.drug_correction import DrugCorrectionTable
from rxlab.contracts.drug_identity import DrugIdentityTable
from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable
from rxlab.contracts.drug_unsourced import DrugUnsourcedTable
from rxlab.contracts.ek4a import Ek4aTable
from rxlab.contracts.ek4d import Ek4dTable
from rxlab.contracts.ek4d_atc import (
    DrugClassMappingDraft,
    Ek4dAtcTable,
    Ek4dUnmatchedTable,
)
from rxlab.contracts.ek4e import Ek4eTable
from rxlab.contracts.eucast import EucastTable
from rxlab.contracts.eucast_name_mapping import NameMappingTable
from rxlab.contracts.expected_resistance import ExpectedResistanceTable
from rxlab.contracts.kub import KubTable
from rxlab.contracts.ozarda import OzardaTable
from rxlab.contracts.reading import Reading
from rxlab.contracts.spectrum import SpectrumTable
from rxlab.contracts.table_meta import TableMeta
from rxlab.contracts.tool_output import ToolOutput

SCHEMA_DIR = Path(__file__).resolve().parents[3] / "schemas"
SCHEMAS: dict[str, type[BaseModel]] = {
    "reading": Reading,
    "kub": KubTable,
    "table_meta": TableMeta,
    "tool_output": ToolOutput,
    "drug_identity": DrugIdentityTable,
    "drug_ilaclardb_raw": DrugIdentityRawTable,
    "ek4d": Ek4dTable,
    "ek4d_atc": Ek4dAtcTable,
    "ek4d_unmatched": Ek4dUnmatchedTable,
    "drug_class_mapping_ek4d": DrugClassMappingDraft,
    "ek4e": Ek4eTable,
    "ek4a": Ek4aTable,
    "ozarda": OzardaTable,
    "spectrum_table": SpectrumTable,
    "eucast": EucastTable,
    "eucast_name_mapping": NameMappingTable,
    "expected_resistance_manual": ExpectedResistanceTable,
    "atc_who": AtcWhoTable,
    "drug_consistency_audit": DrugConsistencyTable,
    "drug_class_ingredients": DrugClassIngredientTable,
    "drug_ingredient_correction_approved": DrugCorrectionTable,
    "drug_unsourced_approved": DrugUnsourcedTable,
}


def schema_text(model: type[BaseModel]) -> str:
    return json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n"


def main() -> None:
    for name, model in SCHEMAS.items():
        (SCHEMA_DIR / f"{name}.schema.json").write_text(
            schema_text(model), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
