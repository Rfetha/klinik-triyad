import os

import httpx
import pytest

from rxlab.contracts.reading import Reading

NOT = (
    "68 y K, kre 2,1 mg/dL, K 5,9 mmol/L. Tanı: Tip 2 DM, HT. "
    "Rp/ Glifor 1000 2x1. Dahiliye, 10.05.2026"
)


@pytest.mark.slow
def test_okuma_semasi_llama_server_zorlamasiyla_gecerli_json_uretir():
    url = os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")
    istek = {
        "messages": [
            {
                "role": "system",
                "content": "Nottaki bilgileri JSON alanlarına yazıldığı gibi dök. "
                "Hesap yapma; yazılmayan alanı null bırak.",
            },
            {"role": "user", "content": NOT},
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "okuma", "schema": Reading.model_json_schema()},
        },
        "chat_template_kwargs": {"enable_thinking": False},
        "temperature": 0,
        "max_tokens": 512,
    }
    cevap = httpx.post(f"{url}/v1/chat/completions", json=istek, timeout=180)
    cevap.raise_for_status()
    icerik = cevap.json()["choices"][0]["message"]["content"]
    okuma = Reading.model_validate_json(icerik)
    assert okuma.ilaclar, icerik
