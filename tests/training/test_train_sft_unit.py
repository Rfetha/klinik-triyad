import numpy as np
import pytest
from safetensors.numpy import save_file

from rxlab.training.train_sft import (
    SFT_MAX_LENGTH,
    check_lengths,
    checkpoint_resume_step,
    merge_resume_config,
    verify_adapter_keys,
)

PREFIX = "base_model.model.model.language_model.layers.0.mlp.gate_proj"


class _Ex:
    def __init__(self, seed):
        self.seed = seed


class _Tok:
    """Boşlukla bölen sahte tokenizer: token = kelime."""

    def __call__(self, text):
        return {"input_ids": text.split()}


def _lengths(prompt, completion):
    return check_lengths(
        [_Ex(1)], [{"prompt": prompt, "completion": completion}], _Tok()
    )


def test_check_lengths_within_limit_returns_counts():
    assert _lengths("a b ", "c d e") == [5]


def test_check_lengths_over_limit_raises():
    with pytest.raises(ValueError, match="kesilen 1"):
        _lengths("a ", " ".join("x" * (SFT_MAX_LENGTH + 1)))


def test_check_lengths_broken_prefix_raises():
    class Merge(_Tok):
        def __call__(self, text):
            # prompt+completion birleşince son prompt token'ı değişir
            return {"input_ids": text.replace("b c", "bc").split()}

    with pytest.raises(ValueError, match="önek değil 1"):
        check_lengths([_Ex(7)], [{"prompt": "a b ", "completion": "c"}], Merge())


class _Model:
    def __init__(self, names):
        self._names = names

    def named_parameters(self):
        return [(n, None) for n in self._names]


def _adapter(tmp_path, keys):
    save_file(
        {k: np.zeros(1, dtype=np.float32) for k in keys},
        tmp_path / "adapter_model.safetensors",
    )


def test_verify_adapter_keys_matching_returns_count(tmp_path):
    keys = [f"{PREFIX}.lora_A.weight", f"{PREFIX}.lora_B.weight"]
    _adapter(tmp_path, keys)
    assert (
        verify_adapter_keys(
            tmp_path, _Model([k.replace(".weight", ".default.weight") for k in keys])
        )
        == 2
    )


def test_verify_adapter_keys_mismatch_raises(tmp_path):
    _adapter(tmp_path, [f"{PREFIX}.lora_A.weight"])
    model = _Model(
        [f"{PREFIX}.lora_A.default.weight", f"{PREFIX}.lora_B.default.weight"]
    )
    with pytest.raises(ValueError, match="tutmuyor"):
        verify_adapter_keys(tmp_path, model)


@pytest.mark.parametrize(
    "key",
    [
        "base_model.model.model.visual.blocks.0.attn.qkv.lora_A.weight",
        "base_model.model.language_model.layers.0.mlp.gate_proj.lora_A.weight",
    ],
)
def test_verify_adapter_keys_wrong_prefix_raises(tmp_path, key):
    _adapter(tmp_path, [key])
    model = _Model([key.replace(".weight", ".default.weight")])
    with pytest.raises(ValueError, match="başlamıyor"):
        verify_adapter_keys(tmp_path, model)


def _cfg(**args):
    base = {
        "learning_rate": 2e-4,
        "per_device_train_batch_size": 4,
        "gradient_accumulation_steps": 2,
        "seed": 42,
        "max_length": 3072,
        "max_steps": -1,
        "save_steps": 25,
    }
    return {
        "args": {**base, **args},
        "lora": {"r": 16},
        "data_sha256": "abc",
        "git_head": "h",
    }


_ENTRY = {"git_head": "h2", "git_dirty": False, "time": "t"}


def test_merge_resume_config_same_config_appends_resume_entry():
    merged = merge_resume_config(_cfg(), _cfg(), _ENTRY)
    assert merged["resumes"] == [_ENTRY]
    again = merge_resume_config(merged, _cfg(), _ENTRY)
    assert again["resumes"] == [_ENTRY, _ENTRY]


def test_merge_resume_config_different_lr_raises():
    with pytest.raises(ValueError, match="learning_rate"):
        merge_resume_config(_cfg(), _cfg(learning_rate=1e-4), _ENTRY)


def test_merge_resume_config_different_data_sha_raises():
    new = {**_cfg(), "data_sha256": "xyz"}
    with pytest.raises(ValueError, match="data_sha256"):
        merge_resume_config(_cfg(), new, _ENTRY)


def test_checkpoint_resume_step_checkpoint_without_resume_raises(tmp_path):
    (tmp_path / "checkpoint-25").mkdir()
    with pytest.raises(ValueError, match="--resume"):
        checkpoint_resume_step(tmp_path, resume=False)


def test_checkpoint_resume_step_resume_without_checkpoint_raises(tmp_path):
    with pytest.raises(ValueError, match="checkpoint yok"):
        checkpoint_resume_step(tmp_path, resume=True)


def test_checkpoint_resume_step_resume_returns_latest_step(tmp_path):
    for n in (25, 100, 50):
        (tmp_path / f"checkpoint-{n}").mkdir()
    assert checkpoint_resume_step(tmp_path, resume=True) == 100


def test_checkpoint_resume_step_fresh_run_returns_none(tmp_path):
    assert checkpoint_resume_step(tmp_path / "yok", resume=False) is None
