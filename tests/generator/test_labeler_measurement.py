"""Kart 1.8.e-f ölçümleri (5.000 vaka): `uv run pytest -m slow tests/generator/test_labeler_measurement.py -s`.

Gereken: llama-server (`bash scripts/start_server.sh`); URL `RXLAB_LLAMA_URL`, varsayılan
http://localhost:8080. Sunucu yoksa token testi bağlantı hatasıyla düşer (atlanmaz).
"""

import collections
import os

import httpx
import pytest

from rxlab.contracts.enums import DecisionLabel, FindingAction
from rxlab.generator import note_generator as ng
from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.labeler import label_case

N = 5000
HARD_EVERY = 5  # her 5. vaka zor vaka (1.000), kalan 4.000 normal; zor türler dönüşümlü
THINK_LIMIT = 250  # K76


@pytest.fixture(scope="module")
def labeled_5000(rule_base):
    config = ng.GeneratorConfig()
    kinds = list(HardCaseType)
    out = []
    for i in range(N):
        if i % HARD_EVERY == 0:
            case = generate_hard_case(
                i, kinds[(i // HARD_EVERY) % len(kinds)], config, rule_base
            )
        else:
            case = ng.generate_case(i, config, rule_base)
        out.append(label_case(case, rule_base))
    return out


@pytest.mark.slow
def test_measure_label_finding_ask_and_a10b_distributions(labeled_5000):
    labels = collections.Counter(c.decision.label.value for c in labeled_5000)
    checks = collections.Counter(
        f.check.value for c in labeled_5000 for f in c.tool_output.findings
    )
    asks = [c for c in labeled_5000 if c.decision.label is DecisionLabel.ASK]
    missing = collections.Counter(m for c in asks for m in c.decision.missing)
    a10b = sum(
        1
        for c in labeled_5000
        for f in c.tool_output.findings
        if f.check.value == "DUPLICATE_THERAPY"
        and "A10B" in f.rule
        and FindingAction.WARN in f.action_set
    )
    hard = collections.Counter(
        c.case.hard_case_type.value if c.case.hard_case_type else "NORMAL"
        for c in labeled_5000
    )
    print(f"\nvaka payı: {dict(hard)}")
    print(f"etiket dağılımı: {dict(labels)}")
    print(f"bulgu türü dağılımı (bulgu sayısı): {dict(checks)}")
    print(
        f"ASK: {len(asks)}/{N} = {len(asks) / N:.4f}; istenen alanlar: {dict(missing)}"
    )
    for c in asks[:10]:
        print(
            "ASK örnek:",
            c.case.hard_case_type,
            "|",
            c.case.note_text,
            "| eksik:",
            c.decision.missing,
        )
    print(f"A10B ATC 3. düzey mükerrer WARN bulgusu: {a10b}")
    assert sum(labels.values()) == N


@pytest.mark.slow
def test_think_target_token_count_within_limit_with_llama_tokenizer(labeled_5000):
    url = os.environ.get("RXLAB_LLAMA_URL", "http://localhost:8080")
    counts = []
    with httpx.Client(timeout=60) as client:
        for c in labeled_5000:
            r = client.post(f"{url}/tokenize", json={"content": c.think_target})
            r.raise_for_status()
            counts.append(len(r.json()["tokens"]))
    counts.sort()
    over = sum(1 for n in counts if n > THINK_LIMIT)
    print(
        f"\nthink token: ortalama {sum(counts) / N:.1f}, p95 {counts[int(0.95 * N)]}, "
        f"en fazla {counts[-1]}, >{THINK_LIMIT}: {over}"
    )
    assert over == 0
