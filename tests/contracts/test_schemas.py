import json

import pytest

from rxlab.contracts.generate_schemas import SCHEMA_DIR, SCHEMAS, schema_text
from rxlab.contracts.validate import errors, main

ORNEK_DOSYALARI = sorted((SCHEMA_DIR / "examples").glob("*.json"))


@pytest.mark.parametrize("name", sorted(SCHEMAS))
def test_sema_dosyasi_modelden_uretilenle_ayni(name):
    file = SCHEMA_DIR / f"{name}.schema.json"
    assert file.read_text(encoding="utf-8") == schema_text(SCHEMAS[name])


def test_ornekler_butun_semalari_kapsar():
    assert {p.name.split(".")[0] for p in ORNEK_DOSYALARI} == set(SCHEMAS)


@pytest.mark.parametrize("file", ORNEK_DOSYALARI, ids=lambda p: p.name)
def test_ornek_belge_kendi_semasindan_gecer(file):
    document = json.loads(file.read_text(encoding="utf-8"))
    assert errors(file.name.split(".")[0], document) == []


def test_dogrula_eksik_zorunlu_alani_reddeder(tmp_path, capsys):
    document = json.loads(
        (SCHEMA_DIR / "examples" / "reading.thesis.json").read_text(encoding="utf-8")
    )
    del document["ilaclar"]
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text(json.dumps(document), encoding="utf-8")
    assert main(["reading", str(bozuk)]) == 1
    assert "ilaclar" in capsys.readouterr().out
