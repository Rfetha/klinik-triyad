from rxlab import selected_config as cfg
from rxlab.orchestrator import decision_check, orchestrator


def test_selected_config_values_match_thesis_3_7_and_k53():
    assert cfg.MODEL_ID == "Qwen/Qwen3.5-2B"
    assert cfg.MODEL_CLASS == "Qwen3_5ForConditionalGeneration"
    assert cfg.READING_THINKING is cfg.Thinking.OFF
    assert cfg.DECISION_THINKING is cfg.Thinking.ON
    assert cfg.THINK_LIMIT_TOKENS == 250
    assert cfg.VLLM_LANGUAGE_MODEL_ONLY is True
    assert cfg.VLLM_GPU_MEMORY_UTILIZATION == 0.5
    assert cfg.VLLM_ENABLE_SLEEP_MODE is True
    assert cfg.VLLM_MAX_MODEL_LEN == 2048


def test_orchestrator_uses_selected_config_constants():
    assert orchestrator.READING_THINKING is cfg.READING_THINKING
    assert orchestrator.DECISION_THINKING is cfg.DECISION_THINKING
    assert decision_check.THINK_LIMIT_TOKENS is cfg.THINK_LIMIT_TOKENS
