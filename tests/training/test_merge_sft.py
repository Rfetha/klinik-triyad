import pytest

from rxlab.training.merge_sft import check_weight_keys


def test_check_weight_keys_same_set_passes():
    check_weight_keys({"a", "b"}, {"a", "b"})


def test_check_weight_keys_lora_key_raises():
    with pytest.raises(ValueError, match="lora"):
        check_weight_keys({"a", "a.lora_A.weight"}, {"a"})


def test_check_weight_keys_missing_key_raises():
    with pytest.raises(ValueError, match="eksik"):
        check_weight_keys({"a"}, {"a", "b"})
