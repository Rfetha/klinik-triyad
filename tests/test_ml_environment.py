"""ÇK.4 duman testi: ML yığını kurulu ve GPU görünür (model eğitmez, indirmez)."""

import os
from pathlib import Path

import pytest

pytestmark = pytest.mark.slow

CKPT = Path(__file__).resolve().parents[1] / "ckpt"


def test_ml_environment_pinned_versions_match_rule_8():
    import causal_conv1d
    import fla
    import peft
    import transformers
    import trl
    import vllm

    assert transformers.__version__ == "5.22.2"
    assert trl.__version__.startswith("1.16")
    assert vllm.__version__.startswith("0.33")
    assert peft.__version__ == "0.19.1"
    assert causal_conv1d.__version__ == "1.7.0"
    assert fla.__version__ == "0.6.0"


def _resolved_implementation(decorated):
    # Why: hub_kernels.py:1018-1033 seçilen uygulamayı `wrapped` kapanışında `implementation`
    # adıyla tutar (fla bulunamazsa `torch_function`'a düşer, satır 1002-1004). Ek sarmalayıcı
    # olursa `__wrapped__` zinciri (functools.wraps, satır 1028) izlenir.
    fn = decorated
    while fn is not None:
        if "implementation" in fn.__code__.co_freevars:
            return fn.__closure__[
                fn.__code__.co_freevars.index("implementation")
            ].cell_contents
        fn = getattr(fn, "__wrapped__", None)
    raise AssertionError("kapanışta `implementation` bulunamadı")


def test_ml_environment_qwen3_5_gdn_functions_resolve_to_fla_not_torch_reference():
    from transformers.models.qwen3_5 import modeling_qwen3_5 as m

    # modeling_qwen3_5.py:286 (chunk) ve :423 (recurrent) `use_kernel_func_from_hub_with_fallback(..., "fla")`
    for decorated in (
        m.torch_chunk_gated_delta_rule,
        m.torch_recurrent_gated_delta_rule,
    ):
        impl = _resolved_implementation(decorated)
        assert impl is not decorated.__wrapped__, decorated.__name__
        assert impl.__module__.startswith("fla."), impl.__module__


def test_ml_environment_cuda_tensor_op_runs_on_gpu():
    import torch

    if not torch.cuda.is_available():
        # RXLAB_GPU=1 GPU beklendiğini söyler; görünmüyorsa atlama, başarısız ol
        assert os.environ.get("RXLAB_GPU") != "1", "RXLAB_GPU=1 ama CUDA GPU görünmüyor"
        pytest.skip("CUDA GPU görünmüyor")
    assert torch.__version__ == "2.14.0+cu130"
    assert torch.version.cuda == "13.0"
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
