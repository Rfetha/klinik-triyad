"""SFT LoRA adaptörünü tabana birleştirir: ckpt1 HF klasörü (safetensors + tokenizer + GGUF dönüştürücü dosyaları).

Kullanım: uv run --group ml python -m rxlab.training.merge_sft --adapter runs/<koşu>/adapter --out ckpt/ckpt1
"""

import argparse
import filecmp
import json
import shutil
from pathlib import Path

from rxlab.selected_config import MODEL_ID
from rxlab.training.train_sft import load_base_model, verify_adapter_keys

# Why: SFT tokenizer'ı ve mimariyi değiştirmez; save_pretrained config/tokenizer'ı yeniden yazar
# (tokenizer_class=Qwen3_5Tokenizer, eski transformers'lı GGUF dönüştürücüsü tanımaz). Ağırlık dışı
# her dosya tabandan bayt bayt kopyalanır; ağırlık, dizin ve belge dosyaları kopyalanmaz.
_SKIP_COPY = (".", "model.safetensors", "README.md", "LICENSE")


def check_weight_keys(saved: set[str], base: set[str]) -> None:
    """Birleştirilmiş ağırlık anahtarları tabanınkiyle aynı ve `lora_` içermez; fark = ValueError."""
    lora = sorted(k for k in saved if "lora_" in k)
    if lora or saved != base:
        raise ValueError(
            f"birleştirilmiş anahtarlar tabanla uyuşmuyor: lora {lora[:3]}, "
            f"fazla {sorted(saved - base)[:3]}, eksik {sorted(base - saved)[:3]}"
        )


def _safetensors_keys(directory: Path) -> set[str]:
    from safetensors import safe_open

    keys: set[str] = set()
    for f in sorted(directory.glob("*.safetensors")):
        with safe_open(f, "np") as st:
            keys |= set(st.keys())
    return keys


def _copy_base_files(snapshot: Path, out: Path) -> list[str]:
    """Taban dosyalarını (üzerine yazarak) kopyalar; sonra bayt eşitliğini denetler, fark = ValueError."""
    names = [
        src.name
        for src in snapshot.iterdir()
        if not src.name.startswith(_SKIP_COPY) and not src.name.endswith(".index.json")
    ]
    for name in names:
        shutil.copyfile(snapshot / name, out / name)
    diff = [n for n in names if not filecmp.cmp(snapshot / n, out / n, shallow=False)]
    if diff:
        raise ValueError(f"taban dosyaları bayt bayt aynı değil: {diff}")
    return names


def _add_mtp_head(snapshot: Path, out: Path) -> int:
    """Tabandaki `mtp.*` tensörlerini (eğitilmedi) ekler: HF sınıfı bunları yüklemez, GGUF dönüştürücüsü
    config'deki mtp_num_hidden_layers yüzünden ister (ckpt0 GGUF'u 25 blok, nextn=1)."""
    from safetensors import safe_open
    from safetensors.torch import save_file

    tensors = {}
    for f in sorted(snapshot.glob("*.safetensors")):
        with safe_open(f, "pt") as st:
            tensors |= {k: st.get_tensor(k) for k in st.keys() if k.startswith("mtp.")}  # noqa: SIM118 safe_open yinelenemez
    # Why: dönüştürücü "model*.safetensors" ile arar; dizin dosyası varsa ona da girmelidir
    save_file(tensors, out / "model-mtp.safetensors", metadata={"format": "pt"})
    index = out / "model.safetensors.index.json"
    if index.exists():
        data = json.loads(index.read_text())
        data["weight_map"] |= dict.fromkeys(tensors, "model-mtp.safetensors")
        index.write_text(json.dumps(data, indent=2))
    return len(tensors)


def merge(adapter: Path, out: Path) -> None:
    from huggingface_hub import snapshot_download
    from peft import PeftModel
    from transformers import AutoTokenizer

    snapshot = Path(snapshot_download(MODEL_ID, local_files_only=True))
    model = PeftModel.from_pretrained(load_base_model(), adapter)
    verify_adapter_keys(
        adapter, model
    )  # Why: birleştirmeden ÖNCE; sonra lora_ anahtarları silinir
    model = model.merge_and_unload()
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out, safe_serialization=True)
    copied = _copy_base_files(snapshot, out)
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    n_mtp = _add_mtp_head(snapshot, out)

    # Why: tabanda generation_config yok, config eos <|endoftext|>; SFT <|im_end|> ile bitirmeyi öğretti
    eos = [tokenizer.convert_tokens_to_ids(t) for t in ("<|im_end|>", "<|endoftext|>")]
    (out / "generation_config.json").write_text(
        json.dumps({"eos_token_id": eos, "pad_token_id": eos[1]}, indent=2)
    )

    check_weight_keys(_safetensors_keys(out), _safetensors_keys(snapshot))
    print(
        f"birleştirildi: {out} (taban dosyaları {copied}, mtp tensörü {n_mtp}, eos {eos})"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--adapter", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    merge(a.adapter, a.out)
