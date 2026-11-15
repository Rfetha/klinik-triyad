import json
from pathlib import Path

from rxlab.parsers.validate_rules import RULES_DIR, main


def _write(directory: Path, name: str, content: object) -> None:
    (directory / name).write_text(json.dumps(content), encoding="utf-8")


def test_main_schemaless_file_error_code_1(tmp_path, capsys):
    _write(tmp_path, "bilinmeyen.json", {})
    assert main([str(tmp_path)]) == 1
    assert "şeması olmayan kural dosyası" in capsys.readouterr().out


def test_main_invalid_document_error_code_1(tmp_path, capsys):
    _write(tmp_path, "drug_ilaclardb_raw.json", {"yanlis": 1})
    assert main([str(tmp_path)]) == 1
    assert "HATA drug_ilaclardb_raw.json" in capsys.readouterr().out


def test_main_manual_entry_reported_as_skip(tmp_path, capsys):
    _write(tmp_path, "atc_ingredient_manual.json", {})
    assert main([str(tmp_path)]) == 0
    assert "ATLA atc_ingredient_manual.json" in capsys.readouterr().out


def test_main_real_rules_dir_exit_0(capsys):
    assert main([str(RULES_DIR)]) == 0, capsys.readouterr().out


def test_main_broken_json_prints_error_line_and_continues(tmp_path, capsys):
    (tmp_path / "ek4d.json").write_text("{bozuk", encoding="utf-8")
    _write(tmp_path, "atc_ingredient_manual.json", {})
    assert main([str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "HATA ek4d.json" in output
    assert "ATLA atc_ingredient_manual.json" in output
    assert "1 HATA" in output


def test_main_missing_dir_error_code_1(tmp_path, capsys):
    assert main([str(tmp_path / "yok")]) == 1
    assert "doğrulanacak bir şey yok" in capsys.readouterr().out


def test_main_empty_dir_error_code_1(tmp_path, capsys):
    assert main([str(tmp_path)]) == 1
    assert "doğrulanacak bir şey yok" in capsys.readouterr().out


def test_main_stale_exception_error_code_1(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        "rxlab.parsers.validate_rules.SCHEMALESS_ENTRIES", frozenset({"ek4d"})
    )
    _write(tmp_path, "ek4d.json", {})
    assert main([str(tmp_path)]) == 1
    assert "istisna eskidi" in capsys.readouterr().out
