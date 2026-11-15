import copy
import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.enums import FindingAction
from rxlab.contracts.kub import KubTable
from rxlab.contracts.table_meta import TableMeta

ORNEKLER = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _metformin() -> dict:
    return json.loads((ORNEKLER / "kub.metformin.json").read_text(encoding="utf-8"))


def test_kub_tez_metformin_ornegi_gecer():
    bands = KubTable.model_validate(_metformin()).kurallar[0].bantlar
    assert [b.eylem for b in bands] == [
        FindingAction.KONTRENDIKASYON,
        FindingAction.DOZ_SINIRI,
        FindingAction.DOZ_SINIRI,
    ]
    assert [b.maks_mg_gun for b in bands] == [None, 1000, 2000]


def test_kub_enum_disi_eylem_reddedilir():
    document = _metformin()
    document["kurallar"][0]["bantlar"][0]["eylem"] = "YASAK"
    with pytest.raises(ValidationError):
        KubTable.model_validate(document)


def test_kub_doz_siniri_bandi_maks_doz_ister():
    document = _metformin()
    del document["kurallar"][0]["bantlar"][1]["maks_mg_gun"]
    with pytest.raises(ValidationError, match="maks_mg_gun"):
        KubTable.model_validate(document)


def test_kub_bandi_olan_kural_olcu_ister():
    document = _metformin()
    document["kurallar"][0]["olcu"] = None
    with pytest.raises(ValidationError, match="olcu"):
        KubTable.model_validate(document)


def test_kub_ayni_etken_iki_kez_reddedilir():
    document = _metformin()
    document["kurallar"].append(copy.deepcopy(document["kurallar"][0]))
    with pytest.raises(ValidationError, match="K8"):
        KubTable.model_validate(document)


def test_tablo_gecerlilik_sonu_bossa_her_recete_gecerli():
    upper = TableMeta(
        tablo="KÜB",
        kaynak="x",
        kural_surum_tarihi=date(2026, 8, 25),
        gecerlilik_son=None,
    )
    assert upper.is_valid_on(date(2030, 1, 1))


def test_tablo_recete_gecerlilik_sonundan_sonraysa_gecersiz():
    upper = TableMeta.model_validate(
        json.loads((ORNEKLER / "table_meta.example.json").read_text(encoding="utf-8"))
    )
    assert upper.is_valid_on(date(2026, 4, 16))
    assert not upper.is_valid_on(date(2026, 6, 1))
