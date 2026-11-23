"""Test kümeleri donmuş (10.13): hash dosyası ve dosyalar var olmalı; uyuşmazlık ya da eksik = FAIL.

Değiştirme = yeni sürüm dosyası (v2), üzerine yazma yok (CLAUDE.md kural 7)."""

import json

from rxlab.generator.composition import HASHED_FILES, TEST_DIR, sha256_file
from rxlab.generator.feasibility import KUB_FILE


def test_test_files_match_recorded_hashes():
    recorded = json.loads((TEST_DIR / "test_hashes.json").read_text("utf-8"))
    actual = {f: sha256_file(TEST_DIR / f) for f in HASHED_FILES}
    assert actual == recorded["files"]


def test_kub_json_matches_recorded_hash():
    recorded = json.loads((TEST_DIR / "test_hashes.json").read_text("utf-8"))
    assert sha256_file(KUB_FILE) == recorded["kub_sha256"]
