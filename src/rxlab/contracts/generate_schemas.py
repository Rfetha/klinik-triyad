"""schemas/*.schema.json dosyalarını sözleşme modellerinden üretir.

Kullanım: uv run python -m rxlab.contracts.generate_schemas
"""

import json
from pathlib import Path

from pydantic import BaseModel

from rxlab.contracts.atc_who import AtcWhoTablosu
from rxlab.contracts.drug_class_ingredients import SinifEtkenTablosu
from rxlab.contracts.drug_consistency import IlacTutarlilikTablosu
from rxlab.contracts.drug_correction import IlacDuzeltmeTablosu
from rxlab.contracts.drug_identity import BirlesikTablo
from rxlab.contracts.drug_identity_raw import IlacKimlikTablosu
from rxlab.contracts.ek4a import Ek4aTablosu
from rxlab.contracts.ek4d import Ek4dTablosu
from rxlab.contracts.ek4d_atc import (
    Ek4dAtcTablosu,
    Ek4dEslesmeyenTablosu,
    SinifEslemeTaslagi,
)
from rxlab.contracts.ek4e import Ek4eTablosu
from rxlab.contracts.eucast import EucastTablosu
from rxlab.contracts.eucast_name_mapping import AdEslemeTablosu
from rxlab.contracts.expected_resistance import BeklenenDirencTablosu
from rxlab.contracts.kub import KubTablosu
from rxlab.contracts.ozarda import OzardaTablosu
from rxlab.contracts.reading import Okuma
from rxlab.contracts.spectrum import SpektrumTablosu
from rxlab.contracts.table_meta import TabloUstVeri
from rxlab.contracts.tool_output import AracCiktisi

SEMA_DIZINI = Path(__file__).resolve().parents[3] / "schemas"
SEMALAR: dict[str, type[BaseModel]] = {
    "reading": Okuma,
    "kub": KubTablosu,
    "table_meta": TabloUstVeri,
    "tool_output": AracCiktisi,
    "drug_identity": BirlesikTablo,
    "drug_ilaclardb_raw": IlacKimlikTablosu,
    "ek4d": Ek4dTablosu,
    "ek4d_atc": Ek4dAtcTablosu,
    "ek4d_unmatched": Ek4dEslesmeyenTablosu,
    "drug_class_mapping_ek4d": SinifEslemeTaslagi,
    "ek4e": Ek4eTablosu,
    "ek4a": Ek4aTablosu,
    "ozarda": OzardaTablosu,
    "spectrum_table": SpektrumTablosu,
    "eucast": EucastTablosu,
    "eucast_name_mapping": AdEslemeTablosu,
    "expected_resistance_manual": BeklenenDirencTablosu,
    "atc_who": AtcWhoTablosu,
    "drug_consistency_audit": IlacTutarlilikTablosu,
    "drug_class_ingredients": SinifEtkenTablosu,
    "drug_ingredient_correction_approved": IlacDuzeltmeTablosu,
}


def sema_metni(model: type[BaseModel]) -> str:
    return json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n"


def main() -> None:
    for ad, model in SEMALAR.items():
        (SEMA_DIZINI / f"{ad}.schema.json").write_text(
            sema_metni(model), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
