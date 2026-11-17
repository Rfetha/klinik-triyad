"""Seçilen modelin zorunlu ayarları, tek doğruluk kaynağı (R19, K53). Sessiz tuzaklar: tez §3.7."""

from enum import StrEnum


class Thinking(StrEnum):
    ON = "on"
    OFF = "off"


MODEL_ID = "Qwen/Qwen3.5-2B"  # K45, §3.7
MODEL_CLASS = (
    "Qwen3_5ForConditionalGeneration"  # §3.7 ayar 2: bütün aşamalar bu sınıfla yükler
)

READING_THINKING = Thinking.OFF  # K53: 1. çağrı (okuma) kapalı
DECISION_THINKING = Thinking.ON  # K53 + §3.7 ayar 1: 2. çağrı (karar) açık
THINK_LIMIT_TOKENS = 250  # K53, §3.4: <think> ≤ 250 token

VLLM_LANGUAGE_MODEL_ONLY = True  # §3.7 ayar 4
VLLM_GPU_MEMORY_UTILIZATION = 0.5  # §3.7 ayar 4: bellek payı %50
VLLM_ENABLE_SLEEP_MODE = True  # §3.7 ayar 4: uyku modu
VLLM_MAX_MODEL_LEN = 2048  # §3.7 ayar 4: en fazla 2.048 token bağlam
