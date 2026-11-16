"""ÇK.4 duman testi: ML yığını kurulu ve GPU görünür (model eğitmez, indirmez)."""

from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

CKPT = Path(__file__).resolve().parents[1] / "ckpt"


def test_ml_environment_pinned_versions_match_rule_8():
    import causal_conv1d
    import peft
    import transformers
    import trl
    import vllm

    assert transformers.__version__ == "5.22.2"
    assert trl.__version__.startswith("1.16")
    assert vllm.__version__.startswith("0.33")
    assert peft.__version__ == "0.19.1"
    assert causal_conv1d.__version__ == "1.7.0"


def test_ml_environment_cuda_tensor_op_runs_on_gpu():
    import torch

    if not torch.cuda.is_available():
        pytest.skip("CUDA GPU görünmüyor")
    x = torch.ones(8, 8, device="cuda")
    assert (x @ x).sum().item() == 8 * 8 * 8


def test_ml_environment_local_hf_checkpoint_loads_tokenizer():
    from transformers import AutoTokenizer

    dirs = [p.parent for p in CKPT.glob("*/tokenizer.json")]
    if not dirs:
        pytest.skip(
            "ckpt/ altında HF checkpoint yok (yalnız GGUF); ÇK.4 sonrası indirilince koşar"
        )
    assert (
        len(
            AutoTokenizer.from_pretrained(dirs[0])(
                "Hasta metformin kullanıyor."
            ).input_ids
        )
        > 0
    )
