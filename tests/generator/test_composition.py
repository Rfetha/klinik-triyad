import json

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
            "target": 4,
            "fills": None,
            "config": {"excluded_styles": []},
        }
    ]
    manifests = {
        n: {"git_commit": "abc", "dataset_version": "v", "spec": {"subsets": sub}}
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


def test_build_hashes_mismatched_generator_commits_raises(tmp_path):
    for name, commit in (("test_id_2500", "a"), ("test_ood_2500", "b")):
        (tmp_path / f"{name}.jsonl").write_text("x\n")
        (tmp_path / f"{name}.manifest.json").write_text(
            json.dumps({"git_commit": commit})
        )
    (tmp_path / "test_bilesim.md").write_text("r\n")
    kub = _kub(tmp_path)
    try:
        build_hashes(tmp_path, kub)
    except ValueError:
        pass
    else:
        raise AssertionError("commit uyuşmazlığı ValueError vermeli")
    (tmp_path / "test_ood_2500.manifest.json").write_text(
        json.dumps({"git_commit": "a"})
    )
    out = build_hashes(tmp_path, kub)
    assert out["generator_commit"] == "a"
    assert out["kub_sha256"] == sha256_file(kub)
    assert set(out["files"]) == {
        "test_id_2500.jsonl",
        "test_ood_2500.jsonl",
        "test_bilesim.md",
    }


def test_every_check_type_is_mapped_to_a_leg_or_listed_unmapped():
    assert set(CheckType) == set(LEG_OF_CHECK) | set(UNMAPPED_CHECKS)
    assert not set(LEG_OF_CHECK) & set(UNMAPPED_CHECKS)


def test_render_report_leg_counts_and_subset_actuals(tmp_path):
    text = _report(tmp_path)
    assert "| T2 | 2 | 0 | 2 |" in text
    assert "| T3 | 0 | 1 | 1 |" in text
    assert "| test_id | normal | NORMAL | 4 | 3 | [] | None |" in text
