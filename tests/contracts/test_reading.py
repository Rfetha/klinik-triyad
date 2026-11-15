import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.reading import Reading

ORNEKLER = Path(__file__).resolve().parents[2] / "schemas" / "examples"


def _tez_ornegi() -> dict:
    return json.loads((ORNEKLER / "reading.thesis.json").read_text(encoding="utf-8"))


def test_okuma_tez_ornegi_gecer_ve_k47_alanlari_bos_kalir():
    okuma = Reading.model_validate(_tez_ornegi())
    assert okuma.ilaclar[0].ad == "Glifor"
    assert okuma.gebelik_hafta is None
    assert okuma.bobrek_normal_yazili is None


def test_okuma_bilinmeyen_alan_reddedilir():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_tez_ornegi(), "egfr": 25})


def test_okuma_tezdeki_alan_eksikse_reddedilir():
    belge = _tez_ornegi()
    del belge["kreatinin_birim"]
    with pytest.raises(ValidationError):
        Reading.model_validate(belge)


def test_okuma_kreatinin_birimi_kapali_kume():
    with pytest.raises(ValidationError):
        Reading.model_validate({**_tez_ornegi(), "kreatinin_birim": "mmol/L"})


def test_okuma_kultur_birden_cok_etken_tasir():
    kultur = [
        {
            "etken": "E. coli",
            "numune": "idrar",
            "antibiyogram": [
                {"antibiyotik": "siprofloksasin", "sonuc": "R", "mic": None}
            ],
        },
        {"etken": "K. pneumoniae", "numune": "idrar", "antibiyogram": []},
    ]
    okuma = Reading.model_validate({**_tez_ornegi(), "kultur": kultur})
    assert [k.etken for k in okuma.kultur] == ["E. coli", "K. pneumoniae"]


def test_okuma_gebelik_haftasi_ve_bobrek_normal_isareti_okunur():
    okuma = Reading.model_validate(
        {
            **_tez_ornegi(),
            "gebelik": True,
            "gebelik_hafta": 10,
            "bobrek_normal_yazili": True,
        }
    )
    assert (okuma.gebelik, okuma.gebelik_hafta, okuma.bobrek_normal_yazili) == (
        True,
        10,
        True,
    )
