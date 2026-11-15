import json
from pathlib import Path

import pytest

from rxlab.contracts.eucast_name_mapping import NameMappingTable
from rxlab.parsers.parse_eucast import XLSX, read

YOL = Path(__file__).resolve().parents[2] / "rules" / "eucast_name_mapping.json"
ONAYLI_SAYFALAR = {
    "Enterobacterales", "Enterococcus", "Pseudomonas", "Staphylococcus",
    "Streptococcus A,B,C,G", "S.pneumoniae", "H.influenzae", "M.catarrhalis",
}  # fmt: skip


@pytest.fixture(scope="module")
def table():
    return NameMappingTable.model_validate(json.loads(YOL.read_text(encoding="utf-8")))


def test_esleme_ad_tekrarsizdir(table):
    names = [e.eucast_ad for e in table.esleme]
    assert len(names) == len(set(names))


def test_esleme_tek_etkenli_satir_bir_ham_deger_tasir(table):
    assert all(
        len(e.ilaclardb_etkenler) == 1 for e in table.esleme if e.durum == "tek_etken"
    )


@pytest.mark.skipif(not XLSX.exists(), reason="sources/eucast git dışı")
def test_esleme_sayisal_satirlardaki_her_antibiyotigi_kapsar(table):
    gerekli = {
        s.antibiyotik for s in read(XLSX)
        if s.sayfa in ONAYLI_SAYFALAR and s.durum in ("sayisal", "parantez")
    }  # fmt: skip
    assert gerekli == {e.eucast_ad for e in table.esleme}


def test_esleme_siprofloksasin_ve_nitrofurantoin_ilaclardb_etkenine_baglanir(table):
    by = {e.eucast_ad: e for e in table.esleme}
    assert by["Ciprofloxacin"].ilaclardb_etkenler == ["Siprofloksasin"]
    assert by["Nitrofurantoin"].ilaclardb_etkenler == ["Nitrofurantoin"]


def test_esleme_her_satirin_atcsi_dolu(table):
    assert all(e.atc for e in table.esleme)
