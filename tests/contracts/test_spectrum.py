import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rxlab.contracts.spectrum import OrganismSpectrum, SpectrumTable

YOL = Path(__file__).resolve().parents[2] / "rules" / "spectrum_table.json"


@pytest.fixture(scope="module")
def tablo():
    return SpectrumTable.model_validate(json.loads(YOL.read_text(encoding="utf-8")))


def test_daha_dar_tez_ornegi_nitrofurantoini_dondurur(tablo):
    assert tablo.narrower("Escherichia coli", "siprofloksasin") == ["nitrofurantoin"]


def test_daha_dar_en_dar_ilac_icin_bos_dondurur(tablo):
    assert tablo.narrower("Escherichia coli", "nitrofurantoin") == []


def test_daha_dar_tabloda_olmayan_ilac_bos_dondurur(tablo):
    assert tablo.narrower("Escherichia coli", "meropenem") == []


def test_etken_spektrumu_tekrarli_sira_hata_verir():
    with pytest.raises(ValidationError):
        OrganismSpectrum(etken="x", sira=["a", "a"], kaynak="k")
