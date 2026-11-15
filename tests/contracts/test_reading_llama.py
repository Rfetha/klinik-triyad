import os

import httpx
import pytest

from rxlab.contracts.reading import Reading

NOTE = (
    "68 y K, kre 2,1 mg/dL, K 5,9 mmol/L. Tanı: Tip 2 DM, HT. "
    "Rp/ Glifor 1000 2x1. Dahiliye, 10.05.2026"
)


@pytest.mark.slow
def test_reading_schema_with_llama_server_enforcement_yields_valid_json():
    url = os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")
    request = {
        "messages": [
            {
                "role": "system",
                "content": "Nottaki bilgileri JSON alanlarına yazıldığı gibi dök. "
                "Hesap yapma; yazılmayan alanı null bırak.",
            },
            {"role": "user", "content": NOTE},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "okuma", "schema": Reading.model_json_schema()},
        },
        "chat_template_kwargs": {"enable_thinking": False},
        "temperature": 0,
        "max_tokens": 512,
    }
    response = httpx.post(f"{url}/v1/chat/completions", json=request, timeout=180)
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    reading = Reading.model_validate_json(content)
    assert reading.ilaclar, content
