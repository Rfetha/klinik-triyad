import json
from pathlib import Path

import pytest

from rxlab.parsers.parse_ilaclardb import KAYNAK_DIZINI, KOK, oku
from rxlab.text import normalize_ad

ILAC_JSON = KAYNAK_DIZINI / "ilac.json"
ATC_ELLE = KOK / "rules" / "atc_ingredient_manual.json"
gercek_veri = pytest.mark.skipif(
    not (ILAC_JSON.exists() and (KAYNAK_DIZINI / "KAYNAK.txt").exists()),
    reason="sources/ilaclardb git dışı; scripts/download_ilaclardb.sh ile indirilir",
)


def _kayit(ad, etken, atc, barkod=1):
    return {
        "İlaç Bilgisi": {
            "İlaç Adı": ad,
            "Barkod": barkod,
            "ATC Kodu": atc,
            "Active_Ingredient": etken,
        }
    }


def _kur(tmp_path: Path, kayitlar, elle):
    (tmp_path / "ilac.json").write_text(json.dumps(kayitlar), encoding="utf-8")
    (tmp_path / "KAYNAK.txt").write_text(
        "commit_tarihi: 2026-10-12\n", encoding="utf-8"
    )
    (tmp_path / "elle.json").write_text(json.dumps(elle), encoding="utf-8")
    return oku(tmp_path / "ilac.json", tmp_path / "elle.json")


def test_oku_etken_ayrilir_elle_tablo_bos_etkeni_doldurur(tmp_path):
    kayitlar = [
        _kayit("A 850 MG TABLET", "Amoksisilin, Klavulanik Asit", "J01CR02"),
        _kayit("B 400,5 MG TABLET", "Etken maddesi bilgisi bulunamadı.", "M01AE01"),
        _kayit("C SURUP", None, "X00XX00"),
        _kayit("D", "Serotip 6B, 7F, 9V+2,4-D", "J07AL02"),
    ]
    elle = {"M01AE01": {"etkenler": ["ibuprofen"]}}
    tablo = _kur(tmp_path, kayitlar, elle)
    a, b, c, d = tablo.urunler
    assert (a.etkenler, a.etken_kaynagi) == (
        ["Amoksisilin", "Klavulanik Asit"],
        "ilaclardb",
    )
    assert (b.etkenler, b.etken_kaynagi, b.guc_mg) == (["ibuprofen"], "elle_atc", 400.5)
    assert (c.etkenler, c.etken_kaynagi, c.guc_mg) == ([], "yok", None)
    assert d.etkenler == ["Serotip 6B, 7F, 9V", "2,4-D"]
    assert str(tablo.ust.kural_surum_tarihi) == "2026-10-12"


@gercek_veri
def test_gercek_veri_urun_sayisi_ve_bos_etken_sayilari():
    tablo = oku(ILAC_JSON, ATC_ELLE)
    assert len(tablo.urunler) == 7987
    bos = [u for u in tablo.urunler if not u.etkenler]
    elle = [u for u in tablo.urunler if u.etken_kaynagi == "elle_atc"]
    assert len(bos) + len(elle) == 2137
    # M01AE01 29 (Brufen, Pedifen) + M01AE51 26 (Pedifen Cold & Flu) + J01CA04 10 (Largopen)
    assert len(elle) == 65


@gercek_veri
def test_gercek_veri_sekiz_test_markasindan_alti_etkenli():
    tablo = oku(ILAC_JSON, ATC_ELLE)
    markalar = [
        "glifor",
        "glucophage",
        "matofin",
        "pradaxa",
        "neurontin",
        "gabateva",
        "brufen",
        "pedifen",
    ]
    bulunan = {
        m: [u for u in tablo.urunler if u.ad_normal.split()[0] == m] for m in markalar
    }
    etkenli = {m for m, us in bulunan.items() if any(u.etkenler for u in us)}
    assert (
        not bulunan["glucophage"] and not bulunan["gabateva"]
    )  # ilaclardb'de yok (K55)
    assert etkenli == {"glifor", "matofin", "pradaxa", "neurontin", "brufen", "pedifen"}
    anahtar = normalize_ad("BRUFEN 400 MG 20 FILM TABLET")
    brufen = [u for u in tablo.urunler if u.ad_normal == anahtar]
    assert len(brufen) == 2 and all(u.etkenler == ["ibuprofen"] for u in brufen)
