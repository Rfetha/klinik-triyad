import json

import pytest

from rxlab.contracts.generate_schemas import SCHEMA_DIR, SCHEMAS, schema_text
from rxlab.contracts.validate import errors, main

ORNEK_DOSYALARI = sorted((SCHEMA_DIR / "examples").glob("*.json"))


@pytest.mark.parametrize("ad", sorted(SCHEMAS))
def test_sema_dosyasi_modelden_uretilenle_ayni(ad):
    dosya = SCHEMA_DIR / f"{ad}.schema.json"
    assert dosya.read_text(encoding="utf-8") == schema_text(SCHEMAS[ad])


def test_ornekler_butun_semalari_kapsar():
    assert {p.name.split(".")[0] for p in ORNEK_DOSYALARI} == set(SCHEMAS)


@pytest.mark.parametrize("dosya", ORNEK_DOSYALARI, ids=lambda p: p.name)
def test_ornek_belge_kendi_semasindan_gecer(dosya):
    belge = json.loads(dosya.read_text(encoding="utf-8"))
    assert errors(dosya.name.split(".")[0], belge) == []


def test_dogrula_eksik_zorunlu_alani_reddeder(tmp_path, capsys):
    belge = json.loads(
        (SCHEMA_DIR / "examples" / "reading.thesis.json").read_text(encoding="utf-8")
    )
    del belge["ilaclar"]
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text(json.dumps(belge), encoding="utf-8")
    assert main(["reading", str(bozuk)]) == 1
    assert "ilaclar" in capsys.readouterr().out
