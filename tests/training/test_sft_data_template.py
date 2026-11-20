import pytest

from rxlab.selected_config import MODEL_ID
from rxlab.training.sft_data import build_examples, load_records, render
from tests.training.test_sft_data import DATA

pytestmark = pytest.mark.slow


@pytest.fixture(scope="module")
def tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(MODEL_ID)


def test_render_real_template_matches_full_chat_template_bytes(
    tokenizer, real_rule_base
):
    for ex in build_examples(load_records(DATA)[:20], real_rule_base):
        r = render(ex, tokenizer)
        full = tokenizer.apply_chat_template(
            [*ex.messages, {"role": "assistant", "content": ex.target}], tokenize=False
        )
        assert (r["prompt"] + r["completion"]).removesuffix(
            "<|im_end|>"
        ) + "<|im_end|>" == full.rstrip("\n"), ex.kind


def test_render_real_tokenizer_has_exactly_one_im_end(tokenizer, real_rule_base):
    for ex in build_examples(load_records(DATA)[:20], real_rule_base):
        r = render(ex, tokenizer)
        assert r["completion"].count("<|im_end|>") == 1
        assert r["completion"].endswith("<|im_end|>")
