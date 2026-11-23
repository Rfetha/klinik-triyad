import json
from pathlib import Path

import pytest

from rxlab.selected_config import DECISION_THINKING, READING_THINKING, Thinking
from rxlab.training.sft_data import SftExample, build_examples, load_records, render

DATA = Path(__file__).resolve().parents[2] / "data" / "sft" / "v2" / "sft_v2_1200.jsonl"


@pytest.fixture(scope="module")
def records() -> list[dict]:
    return load_records(DATA)


@pytest.fixture(scope="module")
def examples(records, real_rule_base) -> list[SftExample]:
    return build_examples(records, real_rule_base)


def test_build_examples_real_data_gives_1200_reading_and_1200_decision(examples):
    assert len(examples) == 2400
    assert sum(e.kind == "reading" for e in examples) == 1200
    assert sum(e.kind == "decision" for e in examples) == 1200


def test_build_examples_thinking_follows_selected_config(examples):
    assert {e.thinking for e in examples if e.kind == "reading"} == {READING_THINKING}
    assert {e.thinking for e in examples if e.kind == "decision"} == {DECISION_THINKING}
    assert READING_THINKING is Thinking.OFF and DECISION_THINKING is Thinking.ON


def test_build_examples_corrupted_label_raises_value_error(records, real_rule_base):
    bad = dict(records[0])
    bad["decision_label"] = "NOT_A_LABEL"
    with pytest.raises(ValueError, match=str(bad["seed"])):
        build_examples([bad], real_rule_base)


def test_build_examples_twice_gives_same_bytes(records, real_rule_base):
    def dump():
        return json.dumps(
            [e.__dict__ for e in build_examples(records[:50], real_rule_base)],
            ensure_ascii=False,
            default=str,
        )

    assert dump() == dump()


class FakeTokenizer:
    eos_token = "<|im_end|>"

    def apply_chat_template(
        self, messages, tokenize, add_generation_prompt, enable_thinking
    ):
        assert not tokenize and add_generation_prompt
        return "P" + ("<think>\n" if enable_thinking else "<think>\n\n</think>\n\n")


def test_render_decision_completion_continues_open_think_block():
    ex = SftExample(
        "decision", [], "<think>X</think>\n[AKSIYON: SOR]", Thinking.ON, 1, "t"
    )
    r = render(ex, FakeTokenizer())
    assert r["prompt"].endswith("<think>\n")
    assert r["completion"] == "X\n</think>\n\n[AKSIYON: SOR]<|im_end|>"


def test_render_reading_completion_is_target_plus_eos():
    ex = SftExample("reading", [], '{"a": 1}', Thinking.OFF, 1, "t")
    r = render(ex, FakeTokenizer())
    assert r["prompt"].endswith("</think>\n\n")
    assert r["completion"] == '{"a": 1}<|im_end|>'
