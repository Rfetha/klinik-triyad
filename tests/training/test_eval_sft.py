import gc
import json
import weakref
from collections import Counter
from pathlib import Path

import httpx
import pytest
import torch

from rxlab.tools.identity import IdentityResolver
from rxlab.training.eval_sft import (
    Engine,
    append_cache,
    cache_key,
    complete_tokens,
    generate_split,
    load_cache,
    parse_args,
    score_decision,
    score_reading,
    split_think,
    summarize_decision,
    summarize_reading,
)
from rxlab.training.sft_data import load_records

DATA = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "dogrulama"
    / "v1"
    / "dogrulama_400.jsonl"
)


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


def _key(tmp_path, adapter="a", batch_size=8):
    data = tmp_path / "d.jsonl"
    data.write_text("x", encoding="utf-8")
    return cache_key(tmp_path / adapter, data, batch_size)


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


def test_cache_key_batch_size_differs_load_cache_raises(tmp_path):
    path = tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(f, _key(tmp_path, batch_size=8), [_row(1)])
    with pytest.raises(ValueError, match="başka koşuya ait"):
        load_cache(path, _key(tmp_path, batch_size=4))


def _oom_above(limit, calls):
    def run(chunk):
        calls.append(list(chunk))
        if len(chunk) > limit:
            raise torch.OutOfMemoryError("sahte")
        return [x * 10 for x in chunk]

    return run


def test_generate_split_no_oom_single_call():
    calls, stats = [], Counter()
    assert generate_split(_oom_above(8, calls), [1, 2, 3], stats) == [10, 20, 30]
    assert len(calls) == 1 and stats["oom_splits"] == 0


def test_generate_split_oom_halves_and_keeps_order():
    calls, stats = [], Counter()
    out = generate_split(_oom_above(2, calls), [1, 2, 3, 4, 5], stats)
    assert out == [10, 20, 30, 40, 50]
    assert stats["oom_splits"] == 2  # 5 → 2+3, 3 → 1+2


def test_generate_split_single_example_oom_raises():
    with pytest.raises(torch.OutOfMemoryError):
        generate_split(_oom_above(0, []), [1], Counter())


def test_generate_split_oom_frees_failed_frames_before_retry():
    class Big:
        pass

    refs, alive_at_retry = [], []

    def run(chunk):
        alive_at_retry.extend(r() is not None for r in refs)
        refs.clear()
        if len(chunk) > 1:
            big = Big()
            refs.append(weakref.ref(big))
            raise torch.OutOfMemoryError("sahte")
        return chunk

    gc.disable()  # döngüsüz referans: yalnız traceback tutarsa canlı kalır
    try:
        generate_split(run, [1, 2], Counter())
    finally:
        gc.enable()
    assert alive_at_retry == [False]


def _run(code: str):
    import subprocess
    import sys

    return subprocess.run(
        [sys.executable, "-c", code],
        check=False,
        capture_output=True,
        text=True,
        timeout=300,
    )


def test_kernels_block_fla_in_fresh_process_resolves_gdn_to_torch_reference():
    pytest.importorskip("fla")
    r = _run(
        "from rxlab.training.kernels import block_fla, require_reference_gdn\n"
        "block_fla()\nprint(require_reference_gdn())"
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip().splitlines()[-1] == "torch_reference"


def test_kernels_require_reference_gdn_after_fla_import_raises():
    pytest.importorskip("fla")
    r = _run(
        "from transformers.models.qwen3_5 import modeling_qwen3_5\n"
        "from rxlab.training.kernels import block_fla, require_reference_gdn\n"
        "block_fla()\nrequire_reference_gdn()"
    )
    assert r.returncode != 0
    assert "torch_reference" in r.stderr and "RuntimeError" in r.stderr


STOP = [7, 8]


def _server(response: dict, seen: list):
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(200, json=response)

    return httpx.Client(base_url="http://llama", transport=httpx.MockTransport(handler))


def test_complete_tokens_eos_strips_eos_and_sends_greedy_token_prompt():
    seen: list = []
    client = _server({"tokens": [1, 2, 8], "stop_type": "eos"}, seen)
    assert complete_tokens(client, [5, 6], 1280, STOP) == ([1, 2], False)
    assert seen == [
        {
            "prompt": [5, 6],
            "temperature": 0,
            "n_predict": 1280,
            "cache_prompt": False,
            "return_tokens": True,
            "stream": False,
        }
    ]


def test_complete_tokens_limit_is_truncated_and_keeps_all_tokens():
    client = _server({"tokens": [1, 2, 3], "stop_type": "limit"}, [])
    assert complete_tokens(client, [5], 3, STOP) == ([1, 2, 3], True)


def test_complete_tokens_eos_with_foreign_last_token_raises():
    client = _server({"tokens": [1, 2], "stop_type": "eos"}, [])
    with pytest.raises(ValueError, match="beklenmeyen"):
        complete_tokens(client, [5], 3, STOP)


def test_complete_tokens_http_error_raises():
    client = httpx.Client(
        base_url="http://llama",
        transport=httpx.MockTransport(lambda r: httpx.Response(500)),
    )
    with pytest.raises(httpx.HTTPStatusError):
        complete_tokens(client, [5], 3, STOP)


def test_cache_key_engine_differs_and_other_engine_cache_raises(tmp_path):
    data = tmp_path / "d.jsonl"
    data.write_text("x", encoding="utf-8")
    hf = cache_key(tmp_path / "a", data, 8)
    llama = cache_key(None, data, None, engine=Engine.LLAMA, gguf_sha256="ab")
    assert hf != llama and llama["engine"] == "llama"
    path = tmp_path / "c.jsonl"
    with path.open("a", encoding="utf-8") as f:
        append_cache(f, hf, [_row(1)])
    with pytest.raises(ValueError, match="başka koşuya ait"):
        load_cache(path, llama)


def test_cache_key_llama_gguf_differs_keys_differ(tmp_path):
    data = tmp_path / "d.jsonl"
    data.write_text("x", encoding="utf-8")
    a = cache_key(None, data, None, engine=Engine.LLAMA, gguf_sha256="a")
    b = cache_key(None, data, None, engine=Engine.LLAMA, gguf_sha256="b")
    assert a != b


def test_parse_args_llama_without_url_or_gguf_errors(capsys):
    with pytest.raises(SystemExit):
        parse_args(["--engine", "llama", "--llama-url", "http://x"])
    assert "--gguf" in capsys.readouterr().err


def test_parse_args_hf_without_adapter_errors():
    with pytest.raises(SystemExit):
        parse_args([])


def test_parse_args_llama_complete_without_adapter_ok():
    ns = parse_args(
        ["--engine", "llama", "--llama-url", "http://x", "--gguf", "m.gguf"]
    )
    assert ns.engine is Engine.LLAMA and ns.adapter is None


class _GuardPassed(Exception):
    pass


def _run_main_on_split(split, tmp_path, monkeypatch, records):
    from rxlab.training import eval_sft

    data = tmp_path / "d.jsonl"
    data.write_text(json.dumps({**records[0], "split": split}) + "\n", encoding="utf-8")

    def stop(*_):
        raise _GuardPassed

    monkeypatch.setattr(eval_sft, "build_examples", stop)
    eval_sft.main(
        None, data, None, "cpu", 1, tmp_path, tmp_path / "c.jsonl",
        engine=Engine.LLAMA, llama_url="http://x", gguf=tmp_path / "m.gguf",
    )  # fmt: skip


@pytest.mark.parametrize("split", ["dogrulama", "sft"])
def test_main_split_validation_or_sft_passes_guard(
    split, tmp_path, monkeypatch, records
):
    with pytest.raises(_GuardPassed):
        _run_main_on_split(split, tmp_path, monkeypatch, records)


@pytest.mark.parametrize("split", ["test_id", "test_ood"])
def test_main_split_test_sets_raises_value_error(split, tmp_path, monkeypatch, records):
    with pytest.raises(ValueError, match="split"):
        _run_main_on_split(split, tmp_path, monkeypatch, records)
