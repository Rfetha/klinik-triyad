import re

import pytest

pytestmark = pytest.mark.slow


def test_lora_target_only_language_model_linears():
    import torch
    import transformers
    from peft import get_peft_model

    from rxlab.selected_config import MODEL_CLASS, MODEL_ID
    from rxlab.training.train_sft import lora_config

    cfg = transformers.AutoConfig.from_pretrained(MODEL_ID)
    with torch.device("meta"):
        model = getattr(transformers, MODEL_CLASS)._from_config(cfg)
    peft_model = get_peft_model(model, lora_config())
    lora = [n for n, _ in peft_model.named_modules() if n.endswith(".lora_A")]
    assert sum(".visual." in n for n in lora) == 0
    assert sum("lm_head" in n for n in lora) == 0
    assert len(lora) > 0
    assert all(re.search(r"\.language_model\.layers\.\d+\.", n) for n in lora)
    # 18 DeltaNet × 5 + 6 tam dikkat × 4 + 24 MLP × 3
    assert len(lora) == 18 * 5 + 6 * 4 + 24 * 3
