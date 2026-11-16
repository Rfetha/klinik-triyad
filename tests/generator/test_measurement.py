"""Kart 1.8.a-b ölçümleri (5.000 not): `uv run pytest -m slow tests/generator -s` ile yeniden üretilir."""

import collections
import random

import pytest

from rxlab.generator import note_generator as ng

N = 5000
P11_UNIQUE = 4938 / 5000


@pytest.mark.slow
def test_measure_unique_ratio_and_format_unit_counts(rule_base):
    config = ng.GeneratorConfig()
    notes, cells = set(), collections.Counter()
    for seed in range(N):
        case = ng.generate_case(seed, config, rule_base)
        notes.add(case.note_text)
        # Why: biçim Case'te tutulmaz; aynı tohumla altın okuma çizimi biçimi verir (generate_case ile aynı rng akışı)
        _, style = ng._draw_reading(random.Random(seed), config, rule_base)
        g = case.gold_reading
        unit = (
            "kreatinin yok"
            if g.creatinine is None
            else (g.creatinine_unit or "birimsiz")
        )
        cells[(style.value, unit)] += 1
    ratio = len(notes) / N
    print(f"\ntekil not: {len(notes)}/{N} = {ratio:.4f} (P11: {P11_UNIQUE:.4f})")
    for key in sorted(cells):
        print(f"{key[0]:9s} x {key[1]:14s} {cells[key]}")
    assert (
        ratio > 0.95
    )  # dejenere üretici koruması; tezde eşik yok (P11 ile kıyas raporlanır)
