# P20 — Model seçimi kıyası (2026-11-11)

Dosya adlarında model adı yok; roller:

| Rol | Model | Dosya öneki/eki |
|---|---|---|
| `secilen` | `Qwen/Qwen3.5-2B` | `sft_secilen.*`, `grpo_secilen.*`, `vllm_secilen.*`, `secilen_ayar.py` |
| `elenen` | `LiquidAI/LFM3-1.7B` | `sft_elenen.*`, `grpo_elenen.*`, `vllm_elenen.*`, `elenen_zincir.sh` |

`../pilot/` altında yalnız seçilen modelin ölçümleri var: `p1_secilen.*` (P1 ham model), `p13_secilen.*` (P13 lab okuma).

- `*_dusunmesiz.*`: düşünme kapalı kalmış geçersiz koşular (tanı için saklı).

Koşturma (WSL, `~/code/kiyas_venv`): `bash calistir.sh <secilen|elenen> <sft|grpo|vllm>`; vLLM bellek payı `VLLM_ORAN` (varsayılan 0.55; 12 GB'ta 0.5).
`secilen_ayar.py`: seçilen modelin iki zorunlu ayarı (düşünme açık; görsel sınıfla yükleme). CPU ölçümü: `gguf_cevir.sh` + `bench.sh` (`bench.log`).
