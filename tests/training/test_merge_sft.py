import pytest
import torch
from safetensors.torch import save_file

from rxlab.training.merge_sft import (
    _copy_base_files,
    check_merge_effect,
    target_weights,
)


def _save(path, **tensors):
    save_file(tensors, path)
    return [path]


@pytest.fixture
def base(tmp_path):
    return _save(
        tmp_path / "base.safetensors",
        a=torch.ones(2, 2, dtype=torch.bfloat16),
        b=torch.ones(2, dtype=torch.float32),
    )


def _out(tmp_path, a, b):
    return _save(tmp_path / "out.safetensors", a=a, b=b)


def test_target_weights_adapter_keys_map_to_base_weight_names():
    keys = {
        "base_model.model.model.x.q_proj.lora_A.weight",
        "base_model.model.model.x.q_proj.lora_B.weight",
    }
    assert target_weights(keys) == {"model.x.q_proj.weight"}


def test_check_merge_effect_target_changed_others_identical_passes(base, tmp_path):
    out = _out(tmp_path, torch.zeros(2, 2, dtype=torch.bfloat16), torch.ones(2))
    check_merge_effect(base, out, {"a"})


def test_check_merge_effect_target_unchanged_raises(base, tmp_path):
    out = _out(tmp_path, torch.ones(2, 2, dtype=torch.bfloat16), torch.ones(2))
    with pytest.raises(ValueError, match="etkisi"):
        check_merge_effect(base, out, {"a"})


def test_check_merge_effect_non_target_changed_raises(base, tmp_path):
    out = _out(tmp_path, torch.zeros(2, 2, dtype=torch.bfloat16), torch.zeros(2))
    with pytest.raises(ValueError, match="etkisi"):
        check_merge_effect(base, out, {"a"})


def test_check_merge_effect_dtype_change_raises(base, tmp_path):
    out = _out(
        tmp_path,
        torch.zeros(2, 2, dtype=torch.bfloat16),
        torch.ones(2, dtype=torch.bfloat16),
    )
    with pytest.raises(ValueError, match="etkisi"):
        check_merge_effect(base, out, {"a"})


def test_check_merge_effect_shape_change_raises(base, tmp_path):
    out = _out(tmp_path, torch.zeros(3, 2, dtype=torch.bfloat16), torch.ones(2))
    with pytest.raises(ValueError, match="etkisi"):
        check_merge_effect(base, out, {"a"})


def test_check_merge_effect_extra_lora_key_raises(base, tmp_path):
    out = _save(
        tmp_path / "out.safetensors",
        a=torch.zeros(2, 2, dtype=torch.bfloat16),
        b=torch.ones(2),
        **{"a.lora_A.weight": torch.ones(1)},
    )
    with pytest.raises(ValueError, match="anahtar"):
        check_merge_effect(base, out, {"a"})


def test_copy_base_files_skips_dotfiles_weights_docs_and_index(tmp_path):
    snap, out = tmp_path / "snap", tmp_path / "out"
    snap.mkdir()
    out.mkdir()
    for n in (
        "config.json",
        "tokenizer.json",
        ".gitattributes",
        "README.md",
        "LICENSE",
        "model.safetensors-00001-of-00001.safetensors",
        "model.safetensors.index.json",
    ):
        (snap / n).write_text(n)
    assert sorted(_copy_base_files(snap, out)) == ["config.json", "tokenizer.json"]
    assert sorted(p.name for p in out.iterdir()) == ["config.json", "tokenizer.json"]
