import json
import os
import re
from pathlib import Path

import pytest

from rxlab.orchestrator.client import LlamaServerClient
from rxlab.orchestrator.orchestrator import DECISION_MAX_TOKENS, READING_MAX_TOKENS
from rxlab.selected_config import THINK_LIMIT_TOKENS

DATA = Path(__file__).resolve().parents[2] / "data"
LLAMA_URL = os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")
_THINK = re.compile(r"<think>(.*?)</think>", re.DOTALL)


@pytest.mark.slow
@pytest.mark.parametrize(
    "name", ["sft/v1/sft_ilk.jsonl", "dogrulama/v1/dogrulama_400.jsonl"]
)
def test_training_files_targets_fit_token_budgets(name):
    client = LlamaServerClient(LLAMA_URL, timeout=60)
    too_long = []
    for line in (DATA / name).read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        blocks = _THINK.findall(r["decision_target"])
        assert len(blocks) == 1, (r["seed"], r["case_type"], len(blocks))
        think = blocks[0]
        for what, text, limit in (
            ("think", think, THINK_LIMIT_TOKENS),
            ("decision", r["decision_target"], DECISION_MAX_TOKENS),
            ("reading", r["reading_target"], READING_MAX_TOKENS),
        ):
            n = client.count_tokens(text)
            if n > limit:
                too_long.append((r["seed"], r["case_type"], what, n))
    assert not too_long, too_long[:10]
