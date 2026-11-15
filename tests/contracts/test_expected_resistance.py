import json
from datetime import date
from pathlib import Path

import pytest

from rxlab.contracts.expected_resistance import ExpectedResistanceTable

YOL = Path(__file__).resolve().parents[2] / "rules" / "expected_resistance_manual.json"
ETKENLER = [
    "Escherichia coli", "Klebsiella pneumoniae", "Proteus mirabilis", "Enterococcus faecalis",
    "Pseudomonas aeruginosa", "Staphylococcus aureus", "Streptococcus pyogenes",
    "Streptococcus pneumoniae", "Haemophilus influenzae", "Moraxella catarrhalis",
]  # fmt: skip


@pytest.fixture(scope="module")
def table():
    return ExpectedResistanceTable.model_validate(
        json.loads(YOL.read_text(encoding="utf-8"))
    )


def _etken(table, name):
    return next(e for e in table.etkenler if e.etken == name)


def _ajanlar(table, ingredient):
    return {a.ad for a in _etken(table, ingredient).ajanlar}


def test_tablo_onayli_on_etkeni_kapsar(table):
    assert [e.etken for e in table.etkenler] == ETKENLER


def test_tablo_kullanici_onay_tarihini_tasir(table):
    assert table.onay_tarihi == date(2026, 11, 13)


def test_tablo_erp_sayfalari_tablolarla_tutarlidir(table):
    page = {"Table 1": 3, "Table 2": 5, "Table 3": 6, "Table 4": 7}
    assert all(page[e.erp_tablo] == e.erp_sayfa for e in table.etkenler)


def test_tablo_proteus_mirabilis_nitrofurantoine_direnclidir(table):
    assert "Nitrofurantoin" in _ajanlar(table, "Proteus mirabilis")


def test_tablo_e_coli_nitrofurantoine_direncli_degildir(table):
    assert "Nitrofurantoin" not in _ajanlar(table, "Escherichia coli")


def test_tablo_e_coli_turune_ozgu_satir_yoktur(table):
    e = _etken(table, "Escherichia coli")
    assert e.erp_satir is None and all(a.yer == "tablo_basligi" for a in e.ajanlar)
    assert e.erp_baglama == "satir_yok"


@pytest.mark.parametrize("name", ["Streptococcus pyogenes", "Streptococcus pneumoniae"])
def test_tablo_streptokok_cins_satirindan_yorum_isaretlidir(table, name):
    e = _etken(table, name)
    assert (e.erp_satir, e.erp_baglama) == ("4.6", "cins_satirindan_yorum")


def test_tablo_diger_etkenler_dogrudan_baglidir(table):
    interpretation = {"Escherichia coli", "Streptococcus pyogenes", "Streptococcus pneumoniae"}
    assert all(
        e.erp_baglama == "dogrudan" for e in table.etkenler if e.etken not in interpretation
    )


def test_tablo_pseudomonas_aminoglikozit_yalniz_kanamisin_neomisindir(table):
    name = _ajanlar(table, "Pseudomonas aeruginosa")
    assert "Kanamycin, Neomycin" in name and "Aminoglycosides" not in name
    a = next(
        a
        for a in _etken(table, "Pseudomonas aeruginosa").ajanlar
        if a.ad.startswith("Kana")
    )
    assert a.atc == ["J01GB04", "J01GB05"]


def test_tablo_lipoglikopeptit_telavancini_icerir(table):
    atc = {
        tuple(a.atc)
        for e in table.etkenler
        for a in e.ajanlar
        if a.ad == "Lipoglycopeptides"
    }
    assert atc == {("J01XA03", "J01XA04", "J01XA05")}
