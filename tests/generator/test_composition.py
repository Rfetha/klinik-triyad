import json

import pytest

from rxlab.contracts.enums import CheckType
from rxlab.generator.composition import (
    LEG_OF_CHECK,
    UNMAPPED_CHECKS,
    build_hashes,
    render_report,
    sha256_file,
)


def _rec(label, kinds, case_type="normal", style="PLAIN"):
    return {
        "decision_label": label,
        "problem_kinds": kinds,
        "case_type": case_type,
        "style": style,
    }


def _kub(tmp_path):
    path = tmp_path / "kub.json"
    path.write_text(json.dumps({"meta": {"rule_version_date": "2026-01-01"}}))
    return path


def _report(tmp_path):
    id_rows = [
        _rec("CONTRAINDICATED", ["LAB"], "hard:LAB_NEAR_THRESHOLD"),
        _rec("ADJUST_DOSE", ["RENAL", "LAB"]),
        _rec("APPROVE", []),
        _rec("APPROVE", []),
    ]
    ood_rows = [_rec("WARN", ["ALLERGY"], "variant:FORMAT", "TABLE")]
    sub = [
        {
            "name": "normal",
            "kind": "NORMAL",
            "target": "kalan",
            "fills": None,
            "config": {"excluded_styles": []},
        },
        {
            "name": "hard:X",
            "kind": "HARD",
            "target": 1,
            "fills": None,
            "config": {"excluded_styles": []},
        },
    ]
    sampling = {
        "subsets": {
            "normal": {"target": "kalan", "taken": 3, "trimmed_at": None},
            "hard:X": {"target": 5, "taken": 1, "trimmed_at": 1},
        }
    }
    manifests = {
        n: {
            "git_commit": "abc",
            "dataset_version": "v",
            "spec": {"subsets": sub},
            "sampling": sampling,
        }
        for n in ("test_id", "test_ood")
    }
    return render_report(
        {"test_id": id_rows, "test_ood": ood_rows}, None, manifests, _kub(tmp_path)
    )


def test_render_report_label_hhr_and_kind_counts_are_correct(tmp_path):
    text = _report(tmp_path)
    assert "| APPROVE | 2 | 0 | 2 |" in text
    assert "| CONTRAINDICATED | 1 | 0 | 1 |" in text
    assert "| test_id | 4 | 2 | 50.0% |" in text
    assert "| test_id+test_ood | 5 | 2 | 40.0% |" in text
    assert "| T2 · LAB | 2 | 0 | 2 |" in text
    assert "| variant:FORMAT | 0 | 1 | 1 |" in text
    assert "| TABLE | 0 | 1 | 1 |" in text
    assert "normal 3, hard:LAB_NEAR_THRESHOLD 1" in text


def test_render_report_same_input_gives_same_bytes(tmp_path):
    assert _report(tmp_path) == _report(tmp_path)


def _write_split(tmp_path, kub, name, commit, **override):
    data = f"{name} satırı\n"
    (tmp_path / f"{name}.jsonl").write_text(data)
    manifest = {
        "git_commit": commit,
        "file_sha256": sha256_file(tmp_path / f"{name}.jsonl"),
        "kub_sha256": sha256_file(kub),
        **override,
    }
    (tmp_path / f"{name}.manifest.json").write_text(json.dumps(manifest))


def _hash_setup(tmp_path, ood_commit="a", **ood_override):
    kub = _kub(tmp_path)
    (tmp_path / "test_bilesim.md").write_text("r\n")
    _write_split(tmp_path, kub, "test_id_2500", "a")
    _write_split(tmp_path, kub, "test_ood_2500", ood_commit, **ood_override)
    return kub


def test_build_hashes_consistent_inputs_returns_hashes(tmp_path):
    kub = _hash_setup(tmp_path)
    out = build_hashes(tmp_path, kub)
    assert out["generator_commit"] == "a"
    assert out["kub_sha256"] == sha256_file(kub)
    assert set(out["files"]) == {
        "test_id_2500.jsonl",
        "test_ood_2500.jsonl",
        "test_bilesim.md",
    }


@pytest.mark.parametrize(
    "ood_commit, override",
    [("b", {}), ("a", {"file_sha256": "0"}), ("a", {"kub_sha256": "0"})],
)
def test_build_hashes_inconsistent_manifest_raises(tmp_path, ood_commit, override):
    kub = _hash_setup(tmp_path, ood_commit, **override)
    with pytest.raises(ValueError):
        build_hashes(tmp_path, kub)


def test_every_check_type_is_mapped_to_a_leg_or_listed_unmapped():
    assert set(CheckType) == set(LEG_OF_CHECK) | set(UNMAPPED_CHECKS)
    assert not set(LEG_OF_CHECK) & set(UNMAPPED_CHECKS)


def test_render_report_leg_counts_and_subset_actuals(tmp_path):
    text = _report(tmp_path)
    assert "| T2 | 2 | 0 | 2 |" in text
    assert "| T3 | 0 | 1 | 1 |" in text
    assert "| test_id | normal | NORMAL | kalan | 3 | - | [] | None |" in text
    assert "| test_id | hard:X | HARD | 5 | 1 | kısıldı (1) | [] | None |" in text
    assert "art arda 200" in text
    assert "K172" in text and "K177" in text
    assert "hedef 92" not in text
