import json

import pytest

from rxlab.contracts.generate_schemas import SEMA_DIZINI, SEMALAR, sema_metni
from rxlab.contracts.validate import hatalar, main

ORNEK_DOSYALARI = sorted((SEMA_DIZINI / "examples").glob("*.json"))


@pytest.mark.parametrize("ad", sorted(SEMALAR))
def test_sema_dosyasi_modelden_uretilenle_ayni(ad):
    dosya = SEMA_DIZINI / f"{ad}.schema.json"
    assert dosya.read_text(encoding="utf-8") == sema_metni(SEMALAR[ad])


def test_ornekler_butun_semalari_kapsar():
    assert {p.name.split(".")[0] for p in ORNEK_DOSYALARI} == set(SEMALAR)


@pytest.mark.parametrize("dosya", ORNEK_DOSYALARI, ids=lambda p: p.name)
def test_ornek_belge_kendi_semasindan_gecer(dosya):
    belge = json.loads(dosya.read_text(encoding="utf-8"))
    assert hatalar(dosya.name.split(".")[0], belge) == []


def test_dogrula_eksik_zorunlu_alani_reddeder(tmp_path, capsys):
    belge = json.loads(
        (SEMA_DIZINI / "examples" / "reading.thesis.json").read_text(encoding="utf-8")
    )
    del belge["ilaclar"]
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text(json.dumps(belge), encoding="utf-8")
    assert main(["reading", str(bozuk)]) == 1
    assert "ilaclar" in capsys.readouterr().out
