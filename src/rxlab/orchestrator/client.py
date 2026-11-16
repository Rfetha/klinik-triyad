"""llama-server istemcisi: modelle konuşulan tek yer (K53, K114)."""

from enum import StrEnum
from typing import Any, Protocol

import httpx


class Thinking(StrEnum):
    """Okuma çağrısı OFF, karar çağrısı ON (K53); eşlemeyi çağıran seçer."""

    ON = "on"
    OFF = "off"


class TruncatedOutput(Exception):
    """Cevap `max_tokens`'ta kesildi (`finish_reason == "length"`); biçim hatasından ayrı sayılır."""


class ModelClient(Protocol):
    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        json_schema: dict | None,
        thinking: Thinking,
        max_tokens: int,
    ) -> str: ...

    def count_tokens(self, text: str) -> int: ...


class LlamaServerClient:
    """Senkron; HTTP hatası yükselir. Düşünme açıkken `<think>…</think>` + içerik döner."""

    def __init__(
        self,
        url: str,
        timeout: float = 300.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._http = httpx.Client(base_url=url, timeout=timeout, transport=transport)

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        json_schema: dict | None,
        thinking: Thinking,
        max_tokens: int,
    ) -> str:
        body: dict[str, Any] = {
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": 0,
            "chat_template_kwargs": {"enable_thinking": thinking is Thinking.ON},
        }
        if json_schema is not None:
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "okuma", "schema": json_schema},
            }
        response = self._http.post("/v1/chat/completions", json=body)
        response.raise_for_status()
        choice = response.json()["choices"][0]
        if choice.get("finish_reason") == "length":
            raise TruncatedOutput(f"max_tokens={max_tokens} sınırında kesildi")
        message = choice["message"]
        content = message.get("content") or ""
        # Why: llama-server düşünmeyi ayrı alana alabilir; parse_decision <think> bloğunu başta bekler
        reasoning = message.get("reasoning_content")
        return f"<think>{reasoning}</think>{content}" if reasoning else content

    def count_tokens(self, text: str) -> int:
        response = self._http.post("/tokenize", json={"content": text})
        response.raise_for_status()
        return len(response.json()["tokens"])


class FakeClient:
    """Test çifti: SAHTE istemci. Cevapları sırayla döner (istisna örneği verilirse yükseltir),
    çağrıları `calls`'a yazar;
    `count_tokens` boşlukla bölen sahte sayaçtır (gerçek belirteç sayısı değil)."""

    def __init__(self, answers: list[str | Exception]) -> None:
        self._answers = iter(answers)
        self.calls: list[dict[str, Any]] = []

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        json_schema: dict | None,
        thinking: Thinking,
        max_tokens: int,
    ) -> str:
        self.calls.append(
            {
                "messages": messages,
                "json_schema": json_schema,
                "thinking": thinking,
                "max_tokens": max_tokens,
            }
        )
        try:
            answer = next(self._answers)
        except StopIteration:
            raise IndexError("FakeClient: cevap listesi bitti") from None
        if isinstance(answer, Exception):
            raise answer
        return answer

    def count_tokens(self, text: str) -> int:
        return len(text.split())
