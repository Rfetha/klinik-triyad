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
def tablo():
    return ExpectedResistanceTable.model_validate(
        json.loads(YOL.read_text(encoding="utf-8"))
    )


def _etken(tablo, ad):
    return next(e for e in tablo.etkenler if e.etken == ad)


def _ajanlar(tablo, etken):
    return {a.ad for a in _etken(tablo, etken).ajanlar}


def test_tablo_onayli_on_etkeni_kapsar(tablo):
    assert [e.etken for e in tablo.etkenler] == ETKENLER


def test_tablo_kullanici_onay_tarihini_tasir(tablo):
    assert tablo.onay_tarihi == date(2026, 11, 13)


def test_tablo_erp_sayfalari_tablolarla_tutarlidir(tablo):
    sayfa = {"Table 1": 3, "Table 2": 5, "Table 3": 6, "Table 4": 7}
    assert all(sayfa[e.erp_tablo] == e.erp_sayfa for e in tablo.etkenler)


def test_tablo_proteus_mirabilis_nitrofurantoine_direnclidir(tablo):
    assert "Nitrofurantoin" in _ajanlar(tablo, "Proteus mirabilis")


def test_tablo_e_coli_nitrofurantoine_direncli_degildir(tablo):
    assert "Nitrofurantoin" not in _ajanlar(tablo, "Escherichia coli")


def test_tablo_e_coli_turune_ozgu_satir_yoktur(tablo):
    e = _etken(tablo, "Escherichia coli")
    assert e.erp_satir is None and all(a.yer == "tablo_basligi" for a in e.ajanlar)
    assert e.erp_baglama == "satir_yok"


@pytest.mark.parametrize("ad", ["Streptococcus pyogenes", "Streptococcus pneumoniae"])
def test_tablo_streptokok_cins_satirindan_yorum_isaretlidir(tablo, ad):
    e = _etken(tablo, ad)
    assert (e.erp_satir, e.erp_baglama) == ("4.6", "cins_satirindan_yorum")


def test_tablo_diger_etkenler_dogrudan_baglidir(tablo):
    yorum = {"Escherichia coli", "Streptococcus pyogenes", "Streptococcus pneumoniae"}
    assert all(
        e.erp_baglama == "dogrudan" for e in tablo.etkenler if e.etken not in yorum
    )


def test_tablo_pseudomonas_aminoglikozit_yalniz_kanamisin_neomisindir(tablo):
    ad = _ajanlar(tablo, "Pseudomonas aeruginosa")
    assert "Kanamycin, Neomycin" in ad and "Aminoglycosides" not in ad
    a = next(
        a
        for a in _etken(tablo, "Pseudomonas aeruginosa").ajanlar
        if a.ad.startswith("Kana")
    )
    assert a.atc == ["J01GB04", "J01GB05"]


def test_tablo_lipoglikopeptit_telavancini_icerir(tablo):
    atc = {
        tuple(a.atc)
        for e in tablo.etkenler
        for a in e.ajanlar
        if a.ad == "Lipoglycopeptides"
    }
    assert atc == {("J01XA03", "J01XA04", "J01XA05")}
