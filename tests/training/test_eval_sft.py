import json
from pathlib import Path

import pytest

from rxlab.tools.identity import IdentityResolver
from rxlab.training.eval_sft import (
    append_cache,
    cache_key,
    load_cache,
    score_decision,
    score_reading,
    split_think,
    summarize_decision,
    summarize_reading,
)
from rxlab.training.sft_data import load_records

DATA = Path(__file__).resolve().parents[2] / "data" / "dogrulama_400.jsonl"


@pytest.fixture(scope="module")
def records() -> list[dict]:
    return load_records(DATA)[:20]


@pytest.fixture(scope="module")
def resolver(real_rule_base):
    return IdentityResolver(real_rule_base)


def _score(record, output, resolver, truncated=False):
    return score_reading(output, truncated, record, resolver)


def test_score_reading_gold_output_is_all_correct(records, resolver):
    r = _score(records[0], records[0]["reading_target"], resolver)
    assert r["status"] == "ok" and r["all_fields"]
    assert r["drugs"]["ingredient"] == r["drugs"]["dose"] == r["drugs"]["gold"]


def test_score_reading_shuffled_drug_order_still_matches(records, resolver):
    rec = next(r for r in records if len(r["gold_reading"]["ilaclar"]) > 1)
    g = json.loads(rec["reading_target"])
    g["ilaclar"].reverse()
    assert _score(rec, json.dumps(g), resolver)["all_fields"]


def test_score_reading_changed_dose_fails_dose_not_ingredient(records, resolver):
    rec = records[0]
    g = json.loads(rec["reading_target"])
    g["ilaclar"][0]["doz_mg"] += 1
    r = _score(rec, json.dumps(g), resolver)
    assert not r["fields"]["drugs"] and not r["all_fields"]
    assert r["drugs"]["ingredient"] == r["drugs"]["gold"]
    assert r["drugs"]["dose"] == r["drugs"]["gold"] - 1


def test_score_reading_broken_json_is_json_error(records, resolver):
    r = _score(records[0], '{"yas": ', resolver)
    assert r["status"] == "json_error" and not any(r["fields"].values())


def test_score_reading_schema_violation_is_schema_error(records, resolver):
    r = _score(records[0], '{"yas": "x"}', resolver)
    assert r["status"] == "schema_error"


def test_score_reading_truncated_flag_wins(records, resolver):
    r = _score(records[0], records[0]["reading_target"][:50], resolver, truncated=True)
    assert r["status"] == "truncated"


def test_summarize_reading_counts_statuses(records, resolver):
    rs = [
        _score(records[0], records[0]["reading_target"], resolver),
        _score(records[1], "{", resolver),
    ]
    s = summarize_reading(rs)
    assert (s["n"], s["ok"], s["json_error"], s["all_fields_correct"]) == (2, 1, 1, 1)


def _dec(records, output, truncated=False):
    return score_decision(output, truncated, 7, records[0], lambda s: len(s.split()))


def test_score_decision_gold_target_is_correct(records):
    # istem `<think>\n`'i verir; hedefin "<think>" sonrası kalanı üretilen metindir
    out = records[0]["decision_target"].removeprefix("<think>")
    r = _dec(records, out)
    assert r["correct"] and r["format_error"] is None and r["think_tokens"] > 0


def test_score_decision_wrong_label_is_not_correct(records):
    out = records[0]["decision_target"].removeprefix("<think>")
    wrong = out.replace(
        f"[AKSIYON: {out.split('[AKSIYON: ')[1].split(']')[0]}]", "[AKSIYON: ONAYLA]"
    )
    r = _dec(records, wrong)
    assert r["pred_label"] == "APPROVE" and not r["correct"]


def test_score_decision_missing_think_close_is_format_error(records):
    r = _dec(records, "uzun düşünce")
    assert r["format_error"] == "THINK_NOT_CLOSED" and not r["correct"]


def test_score_decision_truncated_is_never_correct(records):
    out = records[0]["decision_target"].removeprefix("<think>")
    assert not _dec(records, out, truncated=True)["correct"]


def test_summarize_decision_confusion_and_errors(records):
    good = records[0]["decision_target"].removeprefix("<think>")
    rs = [_dec(records, good), _dec(records, "x"), _dec(records, good, True)]
    s = summarize_decision(rs, [5], [9])
    lab = records[0]["decision_label"]
    assert s["correct"] == 1 and s["truncated"] == 1
    assert s["format_errors"] == {"THINK_NOT_CLOSED": 1}
    assert s["confusion"][lab] == {lab: 1, "FORMAT:THINK_NOT_CLOSED": 1, "TRUNCATED": 1}
    assert s["per_label"][lab]["n"] == 3


def test_split_think_without_close_returns_no_answer():
    assert split_think("<think>abc") == ("abc", "")
    assert split_think("a</think>\nb") == ("a", "\nb")


def test_score_decision_truncated_unclosed_think_counts_think_and_no_format_error(
    records,
):
    r = _dec(records, "uzun düşünce sürüyor", truncated=True)
    assert r["think_tokens"] == 3 and r["format_error"] is None


def test_summarize_decision_think_limit_rate_uses_all_cases_as_denominator(records):
    long_think = "kelime " * 300
    rs = [
        _dec(records, records[0]["decision_target"].removeprefix("<think>")),
        _dec(records, long_think, truncated=True),
    ]
    s = summarize_decision(rs, [5], [9])
    assert s["think_tokens"]["within_250"] == 0.5
    assert s["format_errors"] == {} and s["total_tokens_mean"] == 7


def _key(tmp_path, adapter="a"):
    data = tmp_path / "d.jsonl"
    data.write_text("x", encoding="utf-8")
    return cache_key(tmp_path / adapter, data)


def _row(seed, case_type="c", text="t"):
    return {
        "kind": "reading",
        "seed": seed,
        "case_type": case_type,
        "text": text,
        "truncated": False,
        "n_tokens": 3,
    }


def test_load_cache_missing_file_is_empty(tmp_path):
    assert load_cache(tmp_path / "c.jsonl", _key(tmp_path)) == {}


def test_load_cache_roundtrip_returns_appended_rows(tmp_path):
    key, path = _key(tmp_path), tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(f, key, [_row(1), _row(2)])
    assert load_cache(path, key) == {
        ("reading", 1, "c"): ("t", False, 3),
        ("reading", 2, "c"): ("t", False, 3),
    }


def test_load_cache_other_run_key_raises_value_error(tmp_path):
    path = tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(f, _key(tmp_path, "a"), [_row(1)])
    with pytest.raises(ValueError, match="başka koşu"):
        load_cache(path, _key(tmp_path, "b"))


def test_load_cache_partial_last_line_is_skipped(tmp_path, capsys):
    key, path = _key(tmp_path), tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(f, key, [_row(1)])
        f.write('{"key": {"ada')
    assert list(load_cache(path, key)) == [("reading", 1, "c")]
    assert "yarım son satır" in capsys.readouterr().out


def test_load_cache_partial_middle_line_raises(tmp_path):
    key, path = _key(tmp_path), tmp_path / "c.jsonl"
    path.write_text(
        '{"bad\n' + json.dumps({"key": key, **_row(1)}) + "\n", encoding="utf-8"
    )
    with pytest.raises(json.JSONDecodeError):
        load_cache(path, key)


def test_load_cache_same_seed_different_case_type_keeps_own_answers(tmp_path):
    key, path = _key(tmp_path), tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(
            f,
            key,
            [
                _row(7, "variant_source", "kaynak"),
                _row(7, "variant:FORMAT", "varyant"),
            ],
        )
    cached = load_cache(path, key)
    assert cached[("reading", 7, "variant_source")][0] == "kaynak"
    assert cached[("reading", 7, "variant:FORMAT")][0] == "varyant"


def test_load_cache_row_without_case_type_raises_value_error(tmp_path):
    key, path = _key(tmp_path), tmp_path / "c.jsonl"
    old = {k: v for k, v in _row(1).items() if k != "case_type"}
    path.write_text(json.dumps({"key": key, **old}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="eski biçim"):
        load_cache(path, key)


def test_load_cache_duplicate_key_last_row_wins(tmp_path):
    key, path = _key(tmp_path), tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(f, key, [_row(1, text="eski"), _row(1, text="yeni")])
    assert load_cache(path, key)[("reading", 1, "c")][0] == "yeni"
