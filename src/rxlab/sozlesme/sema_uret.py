"""schemas/*.schema.json dosyalarını sözleşme modellerinden üretir.

Kullanım: uv run python -m rxlab.sozlesme.sema_uret
"""

import json
from pathlib import Path

from pydantic import BaseModel

from rxlab.sozlesme.arac_cikti import AracCiktisi
from rxlab.sozlesme.atc_who import AtcWhoTablosu
from rxlab.sozlesme.beklenen_direnc import BeklenenDirencTablosu
from rxlab.sozlesme.ek4a import Ek4aTablosu
from rxlab.sozlesme.ek4d import Ek4dTablosu
from rxlab.sozlesme.ek4d_atc import (
    Ek4dAtcTablosu,
    Ek4dEslesmeyenTablosu,
    SinifEslemeTaslagi,
)
from rxlab.sozlesme.ek4e import Ek4eTablosu
from rxlab.sozlesme.eucast import EucastTablosu
from rxlab.sozlesme.eucast_ad_esleme import AdEslemeTablosu
from rxlab.sozlesme.ilac_duzeltme import IlacDuzeltmeTablosu
from rxlab.sozlesme.ilac_kimlik import IlacKimlikTablosu
from rxlab.sozlesme.ilac_kimlik_birlesik import BirlesikTablo
from rxlab.sozlesme.ilac_tutarlilik import IlacTutarlilikTablosu
from rxlab.sozlesme.kub import KubTablosu
from rxlab.sozlesme.kural_tablo import TabloUstVeri
from rxlab.sozlesme.okuma import Okuma
from rxlab.sozlesme.ozarda import OzardaTablosu
from rxlab.sozlesme.sinif_etken import SinifEtkenTablosu
from rxlab.sozlesme.spektrum import SpektrumTablosu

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
