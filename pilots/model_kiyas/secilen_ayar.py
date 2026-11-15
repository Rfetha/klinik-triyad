"""Qwen3.5 için pilot betiklerine dokunmadan iki ayar; ikisi de tezde Qwen seçilirse kalıcı gerekecek.

1. Üretim istemi varsayılanda düşünmeyi kapatır (<think>\\n\\n</think>) → enable_thinking=True.
2. Model görsel sınıf olarak paketli: SFTTrainer adaptörü Qwen3_5ForConditionalGeneration anahtarlarıyla
   (model.language_model.layers...) kaydeder; AutoModelForCausalLM metin sınıfını yükler, anahtarlar tutmaz ve
   PEFT yalnız uyarıp SFT'yi sessizce atlar → GRPO tarafı da aynı görsel sınıfla yüklenir.

Kullanım: python qwen_ayar.py <betik.py> <betiğin argümanları...>
"""
import os, runpy, sys

from transformers import AutoModelForCausalLM, PreTrainedTokenizerBase, ProcessorMixin, Qwen3_5ForConditionalGeneration


def _dusunme_acik(orig):
    def sar(self, *a, **kw):
        kw.setdefault("enable_thinking", True)
        return orig(self, *a, **kw)
    return sar


# Why: SFT değerlendirmesi tokenizer'la, TRL GRPO ise görsel modelin işlemcisiyle (Qwen3VLProcessor) istem kuruyor; ikisi ayrı sınıf.
for k in (PreTrainedTokenizerBase, ProcessorMixin):
    k.apply_chat_template = _dusunme_acik(k.apply_chat_template)
# Why: modül özniteliğini değiştirmek tutmuyor (transformers'ın lazy import'u orijinali geri veriyor); sınıfın metodu yönlendirilir.
# ponytail: süreç genelinde AutoModelForCausalLM'i etkiler; yalnız tek modelli Qwen koşuları için.
AutoModelForCausalLM.from_pretrained = classmethod(lambda cls, *a, **kw: Qwen3_5ForConditionalGeneration.from_pretrained(*a, **kw))
script, sys.argv = sys.argv[1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
runpy.run_path(script, run_name="__main__")
