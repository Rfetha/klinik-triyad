from rxlab.parsers.kub_targets import generate_targets, path, root


def _r(doc_id, name, ingredient, date, url="https://x/a.pdf"):
    return {
        "doc_id": doc_id,
        "titck_name": name,
        "active_ingredient": ingredient,
        "titck_firm": "F",
        "kub_date": date,
        "kub_url": url,
    }


def test_root_salt_dropped():
    assert root("METFORMIN HIDROKLORUR") == "METFORMIN"


def test_path_eye_drops_not_systemic():
    assert path("XYZ GOZ DAMLASI") == "eye"
    assert path("XYZ 500 MG FILM KAPLI TABLET") == "systemic"


def test_generate_targets_latest_systemic_kub_per_root():
    record = [
        _r("a", "GLIFOR 500 MG TABLET", "METFORMİN HİDROKLORÜR", "2020-01-01"),
        _r("b", "MATOFIN 1000 MG TABLET", "METFORMIN", "2024-05-01"),
        _r("c", "METFORMIN KREM", "METFORMIN", "2026-01-01"),  # topikal: seçilmez
        _r("d", "ARVELES KOMBI TABLET", "A + B", "2023-01-01"),
        _r("e", "SADECE GOZ DAMLASI", "TIMOLOL", "2023-01-01"),  # kök sistemik değil
        _r("f", "URL YOK TABLET", "PARASETAMOL", "2023-01-01", url=None),
    ]
    s = generate_targets(record)
    assert [(h["root"], h["doc_id"], h["product_count"]) for h in s["root"]] == [
        ("METFORMIN", "b", 3)
    ]
    assert [h["combination"] for h in s["combination"]] == ["A + B"]
    assert s["counts"]["root_total"] == 2


def test_generate_targets_same_date_smallest_doc_id():
    record = [
        _r("z9", "A 1 MG TABLET", "ETKEN", "2024-01-01"),
        _r("b1", "A 2 MG TABLET", "ETKEN", "2024-01-01"),
    ]
    assert generate_targets(record)["root"][0]["doc_id"] == "b1"


def test_generate_targets_empty_date_last():
    record = [
        _r("a", "A TABLET", "ETKEN", None),
        _r("b", "B TABLET", "ETKEN", "2010-01-01"),
    ]
    assert generate_targets(record)["root"][0]["doc_id"] == "b"
    assert generate_targets(record[:1])["root"][0]["doc_id"] == "a"


# --- Faz 9.1c (K129): kök düzeltmeleri, yol denetimi ve yol düzeltmeleri ---

import json

import pytest

from rxlab.parsers.kub_targets import (
    LOCAL_ATC_PREFIXES,
    identify,
    load_root_overrides,
    load_route_overrides,
    route_candidates,
    route_of,
)

OVERRIDES = {
    "DIMETIL FUMARAT": {"root": "DIMETIL FUMARAT"},
    "KALSIYUM KARBONAT VITAMIN D3": {"combination": "KALSIYUM KARBONAT, VITAMIN D3"},
}


def test_identify_without_override_uses_root_and_combination_rule():
    assert identify("METFORMIN HIDROKLORUR", {}) == ("root", "METFORMIN")
    assert identify("A + B", {}) == ("combination", "A + B")


def test_identify_override_replaces_root_or_makes_combination():
    assert identify("DIMETIL FUMARAT", OVERRIDES) == ("root", "DIMETIL FUMARAT")
    assert identify("KALSIYUM KARBONAT VITAMIN D3", OVERRIDES) == (
        "combination",
        "KALSIYUM KARBONAT, VITAMIN D3",
    )


def test_generate_targets_applies_root_override_and_combination_override():
    record = [
        _r("a", "TENIPRA TABLET", "DİMETİL FUMARAT", "2024-01-01"),
        _r("b", "CALCI D3 TABLET", "KALSİYUM KARBONAT VİTAMİN D3", "2024-01-01"),
    ]
    s = generate_targets(record, root_overrides=OVERRIDES)
    assert [h["root"] for h in s["root"]] == ["DIMETIL FUMARAT"]
    assert [h["combination"] for h in s["combination"]] == [
        "KALSIYUM KARBONAT, VITAMIN D3"
    ]


def test_generate_targets_route_override_turns_product_systemic():
    record = [_r("a", "XYZ GOZ DAMLASI", "ETKEN", "2024-01-01")]
    assert generate_targets(record)["root"] == []
    s = generate_targets(record, route_overrides={"a": "systemic"})
    assert [h["doc_id"] for h in s["root"]] == ["a"]


def test_route_of_override_wins_over_name():
    assert route_of("a", "XYZ GOZ DAMLASI", {"a": "systemic"}) == "systemic"
    assert route_of("b", "XYZ GOZ DAMLASI", {"a": "systemic"}) == "eye"


def test_load_root_overrides_reads_file_and_rejects_entry_without_evidence(tmp_path):
    p = tmp_path / "o.json"
    entry = {"ai": "A", "root": "B", "evidence": "alıntı", "decision": "K129"}
    p.write_text(json.dumps({"overrides": [entry]}), encoding="utf-8")
    assert load_root_overrides(p) == {"A": {"root": "B"}}
    p.write_text(
        json.dumps({"overrides": [{**entry, "evidence": ""}]}), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="evidence"):
        load_root_overrides(p)


def test_load_route_overrides_validates_route_and_reason(tmp_path):
    p = tmp_path / "r.json"
    p.write_text(
        json.dumps(
            {
                "overrides": [
                    {"doc_id": "a", "route": "eye", "reason": "x", "decision": "K129"}
                ]
            }
        ),
        encoding="utf-8",
    )
    assert load_route_overrides(p) == {"a": "eye"}
    p.write_text(
        json.dumps({"overrides": [{"doc_id": "a", "route": "mars", "reason": "x"}]}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="route"):
        load_route_overrides(p)


def test_load_overrides_real_files_are_valid():
    assert isinstance(load_route_overrides(), dict)
    assert load_root_overrides()["DIMETIL FUMARAT"] == {"root": "DIMETIL FUMARAT"}


def test_local_atc_prefixes_are_the_k129_list():
    assert LOCAL_ATC_PREFIXES == (
        "D", "S01", "S02", "S03", "R01A", "R02", "A01", "G01", "C05A", "M02",
    )  # fmt: skip


def _atc(**kw):
    return kw


def test_route_candidates_both_directions_and_ambiguous_flag():
    record = [
        _r("a", "ABC TABLET", "ETKEN1", "2024-01-01"),  # systemic yol, yerel ATC
        _r("b", "DEF KREM", "ETKEN2", "2024-01-01"),  # yerel yol, sistemik ATC
        _r("c", "GHI TABLET", "ETKEN3", "2024-01-01"),  # tutarlı
        _r("d", "JKL KREM", "ETKEN4", "2024-01-01"),  # tutarlı (yerel/yerel)
        _r("e", "MNO TABLET", "ETKEN5", "2024-01-01"),  # N01B: işaretli, düzeltme yok
    ]
    atc = {
        "ETKEN1": ["D01AC01"],
        "ETKEN2": ["N02BE01"],
        "ETKEN3": ["N02BE01"],
        "ETKEN4": ["D01AC01"],
        "ETKEN5": ["N01BB02"],
    }
    out = route_candidates(record, atc)
    assert [c["doc_id"] for c in out["systemic_route_local_atc"]] == ["a"]
    assert [c["doc_id"] for c in out["local_route_systemic_atc"]] == ["b"]
    assert [c["doc_id"] for c in out["ambiguous_n01b"]] == ["e"]
    first = out["systemic_route_local_atc"][0]
    assert first["root"] == "ETKEN1" and first["route"] == "systemic"
    assert first["atc"] == ["D01AC01"] and first["name_hint"]


def test_route_candidates_skips_product_without_atc():
    assert route_candidates([_r("a", "ABC TABLET", "X", "2024-01-01")], {}) == {
        "systemic_route_local_atc": [],
        "local_route_systemic_atc": [],
        "ambiguous_n01b": [],
    }
