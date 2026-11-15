import json
from pathlib import Path

import pytest

from rxlab.contracts.eucast_name_mapping import NameMappingTable
from rxlab.parsers.parse_eucast import XLSX, oku

YOL = Path(__file__).resolve().parents[2] / "rules" / "eucast_name_mapping.json"
ONAYLI_SAYFALAR = {
    "Enterobacterales", "Enterococcus", "Pseudomonas", "Staphylococcus",
    "Streptococcus A,B,C,G", "S.pneumoniae", "H.influenzae", "M.catarrhalis",
}  # fmt: skip


@pytest.fixture(scope="module")
def tablo():
    return NameMappingTable.model_validate(json.loads(YOL.read_text(encoding="utf-8")))


def test_esleme_ad_tekrarsizdir(tablo):
    adlar = [e.eucast_ad for e in tablo.esleme]
    assert len(adlar) == len(set(adlar))


def test_esleme_tek_etkenli_satir_bir_ham_deger_tasir(tablo):
    assert all(
        len(e.ilaclardb_etkenler) == 1 for e in tablo.esleme if e.durum == "tek_etken"
    )


@pytest.mark.skipif(not XLSX.exists(), reason="sources/eucast git dışı")
def test_esleme_sayisal_satirlardaki_her_antibiyotigi_kapsar(tablo):
    gerekli = {
        s.antibiyotik for s in oku(XLSX)
        if s.sayfa in ONAYLI_SAYFALAR and s.durum in ("sayisal", "parantez")
    }  # fmt: skip
    assert gerekli == {e.eucast_ad for e in tablo.esleme}


def test_esleme_siprofloksasin_ve_nitrofurantoin_ilaclardb_etkenine_baglanir(tablo):
    by = {e.eucast_ad: e for e in tablo.esleme}
    assert by["Ciprofloxacin"].ilaclardb_etkenler == ["Siprofloksasin"]
    assert by["Nitrofurantoin"].ilaclardb_etkenler == ["Nitrofurantoin"]


def test_esleme_her_satirin_atcsi_dolu(tablo):
    assert all(e.atc for e in tablo.esleme)
