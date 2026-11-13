import json
from pathlib import Path

from rxlab.parse.validate_kural import KURAL_DIZINI, main


def _yaz(dizin: Path, ad: str, icerik: object) -> None:
    (dizin / ad).write_text(json.dumps(icerik), encoding="utf-8")


def test_main_semasiz_dosya_hata_kodu_1(tmp_path, capsys):
    _yaz(tmp_path, "bilinmeyen.json", {})
    assert main([str(tmp_path)]) == 1
    assert "şeması olmayan kural dosyası" in capsys.readouterr().out


def test_main_gecersiz_belge_hata_kodu_1(tmp_path, capsys):
    _yaz(tmp_path, "ilac_kimlik.json", {"yanlis": 1})
    assert main([str(tmp_path)]) == 1
    assert "HATA ilac_kimlik.json" in capsys.readouterr().out


def test_main_elle_girdi_atla_olarak_raporlanir(tmp_path, capsys):
    _yaz(tmp_path, "atc_etken_elle.json", {})
    assert main([str(tmp_path)]) == 0
    assert "ATLA atc_etken_elle.json" in capsys.readouterr().out


def test_main_gercek_kural_dizini_cikis_0(capsys):
    assert main([str(KURAL_DIZINI)]) == 0, capsys.readouterr().out
