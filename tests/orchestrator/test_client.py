import json
import os

import httpx
import pytest

from rxlab.orchestrator.client import (
    FakeClient,
    LlamaServerClient,
    Thinking,
    TruncatedOutput,
)

MESSAGES = [{"role": "user", "content": "merhaba"}]
SCHEMA = {"type": "object", "properties": {"a": {"type": "string"}}}


def _client(
    message: dict,
    seen: list | None = None,
    status: int = 200,
    finish_reason: str = "stop",
):
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append((request.url.path, json.loads(request.content)))
        return httpx.Response(
            status,
            json={"choices": [{"message": message, "finish_reason": finish_reason}]},
        )

    return LlamaServerClient("http://x", transport=httpx.MockTransport(handler))


@pytest.mark.parametrize("thinking", [Thinking.ON, Thinking.OFF])
def test_llama_client_complete_forwards_thinking_flag(thinking):
    seen: list = []
    _client({"content": "ok"}, seen).complete(
        MESSAGES, json_schema=None, thinking=thinking, max_tokens=64
    )
    path, body = seen[0]
    assert path == "/v1/chat/completions"
    assert body["chat_template_kwargs"] == {"enable_thinking": thinking is Thinking.ON}
    assert body["max_tokens"] == 64
    assert body["temperature"] == 0
    assert body["messages"] == MESSAGES
    assert "response_format" not in body


def test_llama_client_complete_with_schema_sends_response_format():
    seen: list = []
    _client({"content": "{}"}, seen).complete(
        MESSAGES, json_schema=SCHEMA, thinking=Thinking.OFF, max_tokens=8
    )
    assert seen[0][1]["response_format"] == {
        "type": "json_schema",
        "json_schema": {"name": "okuma", "schema": SCHEMA},
    }


def test_llama_client_complete_with_reasoning_content_wraps_think_block():
    out = _client({"content": "cevap", "reasoning_content": "düşünce"}).complete(
        MESSAGES, json_schema=None, thinking=Thinking.ON, max_tokens=8
    )
    assert out == "<think>düşünce</think>cevap"


def test_llama_client_complete_with_thinking_on_but_no_reasoning_returns_content_only():
    out = _client({"content": "cevap", "reasoning_content": None}).complete(
        MESSAGES, json_schema=None, thinking=Thinking.ON, max_tokens=8
    )
    assert out == "cevap"


@pytest.mark.parametrize("thinking", [Thinking.ON, Thinking.OFF])
def test_llama_client_complete_with_finish_reason_length_raises_truncated(thinking):
    with pytest.raises(TruncatedOutput):
        _client({"content": '{"a": "x'}, finish_reason="length").complete(
            MESSAGES, json_schema=SCHEMA, thinking=thinking, max_tokens=8
        )


def test_llama_client_complete_with_finish_reason_stop_returns_content():
    out = _client({"content": "ok"}, finish_reason="stop").complete(
        MESSAGES, json_schema=None, thinking=Thinking.OFF, max_tokens=8
    )
    assert out == "ok"


def test_fake_client_complete_with_exception_answer_raises_it():
    fake = FakeClient([TruncatedOutput("kesildi")])
    with pytest.raises(TruncatedOutput):
        fake.complete(MESSAGES, json_schema=None, thinking=Thinking.OFF, max_tokens=8)


def test_llama_client_complete_with_http_error_raises():
    with pytest.raises(httpx.HTTPStatusError):
        _client({"content": ""}, status=500).complete(
            MESSAGES, json_schema=None, thinking=Thinking.OFF, max_tokens=8
        )


def test_llama_client_count_tokens_returns_token_count():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/tokenize"
        assert json.loads(request.content) == {"content": "abc"}
        return httpx.Response(200, json={"tokens": [1, 2, 3]})

    client = LlamaServerClient("http://x", transport=httpx.MockTransport(handler))
    assert client.count_tokens("abc") == 3


def test_fake_client_complete_returns_answers_in_order_and_records_calls():
    fake = FakeClient(["a", "b"])
    assert (
        fake.complete(MESSAGES, json_schema=SCHEMA, thinking=Thinking.ON, max_tokens=5)
        == "a"
    )
    assert (
        fake.complete(MESSAGES, json_schema=None, thinking=Thinking.OFF, max_tokens=6)
        == "b"
    )
    assert fake.calls[0] == {
        "messages": MESSAGES,
        "json_schema": SCHEMA,
        "thinking": Thinking.ON,
        "max_tokens": 5,
    }
    assert len(fake.calls) == 2
    with pytest.raises(IndexError):
        fake.complete(MESSAGES, json_schema=None, thinking=Thinking.OFF, max_tokens=1)


def test_fake_client_count_tokens_splits_on_whitespace():
    assert FakeClient([]).count_tokens("bir iki  üç") == 3


LLAMA_URL = os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")


@pytest.mark.slow
def test_llama_server_off_answers_short_message():
    out = LlamaServerClient(LLAMA_URL, timeout=180).complete(
        [{"role": "user", "content": "Tek kelimeyle selam ver."}],
        json_schema=None,
        thinking=Thinking.OFF,
        max_tokens=32,
    )
    assert out.strip()
    assert "<think>" not in out


@pytest.mark.slow
def test_llama_server_on_answer_starts_with_closed_think_block():
    try:
        out = LlamaServerClient(LLAMA_URL, timeout=300).complete(
            [{"role": "user", "content": "2+2 kaçtır? Kısa düşün."}],
            json_schema=None,
            thinking=Thinking.ON,
            max_tokens=1024,
        )
    except TruncatedOutput as exc:
        # Why: ham ckpt0 düşünme ON'da max_tokens içinde bitmiyor; tez P1'de düşünme kapalı
        # koşuldu. SFT/Kart 1.4 düzeltmeli; kesilme dışındaki her hata testi düşürür.
        pytest.xfail(f"ham ckpt0 düşünmeyi max_tokens=1024'te bitirmedi ({exc})")
    assert out.startswith("<think>"), out
    assert "</think>" in out, out


@pytest.mark.slow
def test_llama_server_count_tokens_returns_positive_int():
    n = LlamaServerClient(LLAMA_URL, timeout=60).count_tokens("Rp/ Glifor 1000 2x1")
    assert isinstance(n, int) and n > 0


@pytest.mark.slow
def test_llama_server_count_tokens_grows_with_text():
    client = LlamaServerClient(LLAMA_URL, timeout=60)
    short = client.count_tokens("Metformin böbrek yetmezliğinde sınırlanır.")
    long = client.count_tokens("Metformin böbrek yetmezliğinde sınırlanır. " * 5)
    assert 0 < short < long
