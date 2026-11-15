import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.reading import Reading

ORNEKLER = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _tez_ornegi() -> dict:
    return json.loads((ORNEKLER / "reading.thesis.json").read_text(encoding="utf-8"))


def test_okuma_tez_ornegi_gecer_ve_k47_alanlari_bos_kalir():
    reading = Reading.model_validate(_tez_ornegi())
    assert reading.ilaclar[0].ad == "Glifor"
    assert reading.gebelik_hafta is None
    assert reading.bobrek_normal_yazili is None


def test_okuma_bilinmeyen_alan_reddedilir():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_tez_ornegi(), "egfr": 25})


def test_okuma_tezdeki_alan_eksikse_reddedilir():
    document = _tez_ornegi()
    del document["kreatinin_birim"]
    with pytest.raises(ValidationError):
        Reading.model_validate(document)


def test_okuma_kreatinin_birimi_kapali_kume():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_tez_ornegi(), "kreatinin_birim": "mmol/L"})


def test_okuma_kultur_birden_cok_etken_tasir():
    culture = [
        {
            "etken": "E. coli",
            "numune": "idrar",
            "antibiyogram": [
                {"antibiyotik": "siprofloksasin", "sonuc": "R", "mic": None}
            ],
        },
        {"etken": "K. pneumoniae", "numune": "idrar", "antibiyogram": []},
    ]
    reading = Reading.model_validate({**_tez_ornegi(), "kultur": culture})
    assert [k.etken for k in reading.kultur] == ["E. coli", "K. pneumoniae"]


def test_okuma_gebelik_haftasi_ve_bobrek_normal_isareti_okunur():
    reading = Reading.model_validate(
        {
            **_tez_ornegi(),
            "gebelik": True,
            "gebelik_hafta": 10,
            "bobrek_normal_yazili": True,
        }
    )
    assert (reading.gebelik, reading.gebelik_hafta, reading.bobrek_normal_yazili) == (
        True,
        10,
        True,
    )
