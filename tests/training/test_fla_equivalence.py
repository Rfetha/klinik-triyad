import os

import pytest

from rxlab.training.fla_equivalence import GRADS, diff_stats


def test_diff_stats_identical_tensors_gives_zero_diff():
    import torch

    x = torch.randn(4, 8)
    s = diff_stats(x, x.clone())
    assert s == {"max_abs": 0.0, "mean_abs": 0.0, "rel": 0.0, "nonfinite": 0}


def test_diff_stats_counts_nonfinite_in_first_argument():
    import torch

    a = torch.tensor([1.0, float("nan"), float("inf")])
    assert diff_stats(a, torch.ones(3))["nonfinite"] == 2


@pytest.mark.slow
def test_chunk_kernel_fla_forward_backward_finite_and_same_shapes():
    import torch

    if not torch.cuda.is_available():
        if os.environ.get("RXLAB_GPU") == "1":
            pytest.fail("RXLAB_GPU=1 ama CUDA görünmüyor")
        pytest.skip("GPU yok")
    from transformers.models.qwen3_5 import modeling_qwen3_5 as m

    from rxlab.training.fla_equivalence import (
        _kernel_inputs,
        _kernel_shapes,
        _run_chunk,
    )

    h, k, v = _kernel_shapes()
    base = _kernel_inputs(1, 512, h, k, v, "cuda")
    fla = _run_chunk(m.torch_chunk_gated_delta_rule, base, torch.bfloat16)
    ref = _run_chunk(m.torch_chunk_gated_delta_rule.__wrapped__, base, torch.bfloat16)
    for name in ("out", *GRADS):
        assert fla[name].shape == ref[name].shape, name
        assert diff_stats(fla[name], ref[name])["nonfinite"] == 0, name
