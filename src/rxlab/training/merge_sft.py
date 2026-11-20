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
# Ağırlıklar tabandan türetilir (mtp.* ve F32 tensörler dahil): ckpt0 GGUF'uyla aynı yapı (block_count 25,
# nextn 1); `--no-mtp` ile gerekmezdi, llama-server MTP'yi yalnız spekülatif kod çözmede yükler.
_SKIP_COPY = (".", "model.safetensors", "README.md", "LICENSE")


def target_weights(adapter_keys: set[str]) -> set[str]:
    """Adaptör anahtarlarından (`base_model.model.<modül>.lora_A.weight`) LoRA hedef ağırlık adları (`<modül>.weight`)."""
    return {
        k.removeprefix("base_model.model.").rsplit(".lora_", 1)[0] + ".weight"
        for k in adapter_keys
    }


def _tensor_files(files: list[Path]) -> dict[str, Path]:
    from safetensors import safe_open

    owner: dict[str, Path] = {}
    for f in files:
        with safe_open(f, "pt") as st:
            owner |= dict.fromkeys(st.keys(), f)
    return owner


def check_merge_effect(
    base_files: list[Path], out_files: list[Path], targets: set[str]
) -> None:
    """Anahtar kümesi taban ile aynı (`lora_` yok); hedef tensörler tabandan farklı, diğerleri dtype/shape/bit dahil aynı."""
    import torch
    from safetensors import safe_open

    base, out = _tensor_files(base_files), _tensor_files(out_files)
    if set(out) != set(base) or any("lora_" in k for k in out):
        raise ValueError(
            f"anahtarlar tabanla uyuşmuyor: fazla {sorted(set(out) - set(base))[:3]}, "
            f"eksik {sorted(set(base) - set(out))[:3]}"
        )
    if missing := sorted(targets - set(base)):
        raise ValueError(f"hedef ağırlık tabanda yok: {missing[:3]}")
    bad = []
    for key in base:
        with safe_open(base[key], "pt") as sb, safe_open(out[key], "pt") as so:
            b, o = sb.get_tensor(key), so.get_tensor(key)
        same = b.dtype == o.dtype and b.shape == o.shape and torch.equal(b, o)
        if (
            (key in targets) == same
            or key in targets
            and (b.dtype != o.dtype or b.shape != o.shape)
        ):  # hedef değişmemiş ya da hedef dışı değişmiş
            bad.append(key)
    if bad:
        raise ValueError(
            f"birleştirme etkisi beklenenden farklı: {len(bad)} tensör, ör. {bad[:3]}"
        )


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


def _write_weights(
    base_files: list[Path], merged: dict, targets: set[str], out: Path
) -> None:
    """Taban tensörlerinin hepsi özgün dtype'ıyla yazılır; yalnız hedefler birleştirilmiş değerle değişir (mtp.*, F32 dahil)."""
    from safetensors import safe_open
    from safetensors.torch import save_file

    tensors = {}
    for f in base_files:
        with safe_open(f, "pt") as st:
            for k in st.keys():  # noqa: SIM118 safe_open yinelenemez
                t = st.get_tensor(k)
                tensors[k] = merged[k].to(t.dtype).contiguous() if k in targets else t
    save_file(tensors, out / "model.safetensors", metadata={"format": "pt"})


def merge(adapter: Path, out: Path) -> None:
    from huggingface_hub import snapshot_download
    from peft import PeftModel
    from safetensors import safe_open
    from transformers import AutoTokenizer

    if out.exists() and any(out.iterdir()):
        raise ValueError(
            f"çıkış klasörü boş değil, yeniden yazmayı reddediyorum: {out}"
        )
    snapshot = Path(snapshot_download(MODEL_ID, local_files_only=True))
    base_files = sorted(snapshot.glob("*.safetensors"))
    model = PeftModel.from_pretrained(load_base_model(), adapter)
    # Why: birleştirmeden ÖNCE; sonra lora_ anahtarları silinir
    verify_adapter_keys(adapter, model)
    with safe_open(adapter / "adapter_model.safetensors", "pt") as st:
        keys = set(st.keys())
        if not any(st.get_tensor(k).abs().max() > 0 for k in keys if ".lora_B." in k):
            raise ValueError(
                "tüm lora_B sıfır: adaptör eğitilmemiş, birleştirmenin etkisi olmaz"
            )
    targets = target_weights(keys)
    merged = model.merge_and_unload().state_dict()
    out.mkdir(parents=True, exist_ok=True)
    _write_weights(base_files, merged, targets, out)
    copied = _copy_base_files(snapshot, out)
    tokenizer = AutoTokenizer.from_pretrained(snapshot)

    # Why: tabanda generation_config yok, config eos <|endoftext|>; SFT <|im_end|> ile bitirmeyi öğretti
    eos = [tokenizer.convert_tokens_to_ids(t) for t in ("<|im_end|>", "<|endoftext|>")]
    (out / "generation_config.json").write_text(
        json.dumps({"eos_token_id": eos, "pad_token_id": eos[1]}, indent=2)
    )
    try:
        check_merge_effect(base_files, [out / "model.safetensors"], targets)
    except ValueError as e:
        raise ValueError(f"{e}; {out} yarım/hatalı, silin") from e
    print(
        f"birleştirildi: {out} ({len(targets)} hedef tensör, taban dosyaları {copied}, eos {eos})"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--adapter", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    merge(a.adapter, a.out)
