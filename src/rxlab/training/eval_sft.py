"""SFT değerlendirmesi (Kart 1.4 / Faz 6.4): doğrulama kümesinde okuma ve karar ölçümü.

Kullanım: uv run --group ml python -m rxlab.training.eval_sft --adapter runs/<koşu>/adapter
          [--data data/dogrulama/v1/dogrulama_400.jsonl] [--limit N] [--device cuda] [--batch-size 8] [--out-dir reports/egitim]
          HF yolu (varsayılan, --engine hf). Deneme: --engine llama --llama-url http://127.0.0.1:8080 --gguf <bf16.gguf>
          [--adapter <bilgi için>] — llama-server /completion, istemler HF ile aynı render + token dizisi.
Yan etki: `<out-dir>/sft_rapor.json` ve `sft_rapor.md` yazar. Test kümelerine (test_id/test_ood) dokunmaz.

Saf kısım (puanlama, toplama) transformers import etmez; model yükleme/üretim `generate_all`'dadır.
Karar istemi altın okumadan kurulur (SFT biçimi); uçtan uca zincir Faz 11'de.
"""

import argparse
import hashlib
import json
import os
import time
from collections import Counter
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path
from statistics import mean

import httpx
import jsonschema
from pydantic import ValidationError

from rxlab.contracts.decision import FormatError, parse_decision
from rxlab.contracts.reading import DrugReading, Reading, lists_at_limit
from rxlab.contracts.reading_schema import reading_schema
from rxlab.orchestrator.orchestrator import DECISION_MAX_TOKENS, READING_MAX_TOKENS
from rxlab.selected_config import MODEL_ID, THINK_LIMIT_TOKENS
from rxlab.text import normalize_name
from rxlab.tools.identity import IdentityResolver
from rxlab.training.kernels import block_fla, require_reference_gdn
from rxlab.training.sft_data import SftExample, build_examples, load_records, render

ROOT = Path(__file__).resolve().parents[3]
FIELDS = list(Reading.model_fields)
STOP_TOKENS = ["<|im_end|>", "<|endoftext|>"]
LLAMA_TIMEOUT_S = 600.0


class Engine(StrEnum):
    HF = "hf"
    LLAMA = "llama"


def _canon(value):
    """Listeler her düzeyde sırasız karşılaştırılır (sıralı kanonik biçim)."""
    if isinstance(value, list):
        return sorted(
            (_canon(v) for v in value), key=lambda v: json.dumps(v, sort_keys=True)
        )
    if isinstance(value, dict):
        return {k: _canon(v) for k, v in value.items()}
    return value


def _daily_dose(drug: DrugReading) -> float | None:
    if drug.dose_mg is None or drug.times_per_day is None:
        return None
    return drug.dose_mg * drug.times_per_day


def score_drugs(gold: list[DrugReading], model: list[DrugReading], resolver) -> dict:
    """Altın ilaç başına: ad karşılığı var mı, etken eşleşmesi, günlük doz eşleşmesi.

    Etken anahtarı: çözümlenen etken kümesi; çözümlenemezse normalleştirilmiş ad. Doz, aynı
    anahtarlı model ilaçlarından herhangi birinin günlük dozu (doz_mg × kez_gun) altınla eşitse tutar.
    """

    def key(d: DrugReading):
        ingredients = resolver.resolve(d).ingredients
        return ingredients or (normalize_name(d.name),)

    model_names = {normalize_name(d.name) for d in model}
    model_by_key: dict[tuple, list[DrugReading]] = {}
    for d in model:
        model_by_key.setdefault(key(d), []).append(d)
    present = ingredient = dose = 0
    for g in gold:
        present += normalize_name(g.name) in model_names
        same = model_by_key.get(key(g), [])
        ingredient += bool(same)
        dose += any(_daily_dose(m) == _daily_dose(g) for m in same)
    return {
        "gold": len(gold),
        "present": present,
        "ingredient": ingredient,
        "dose": dose,
    }


def score_reading(output: str, truncated: bool, record: dict, resolver) -> dict:
    status, model = "ok", None
    try:
        raw = json.loads(output)
    except json.JSONDecodeError:
        raw, status = None, "json_error"
    if raw is not None:
        try:
            jsonschema.validate(raw, reading_schema(record["note_text"]))
            model = Reading.model_validate(raw)
        except (jsonschema.ValidationError, ValidationError):
            status = "schema_error"
    if truncated:
        status, model = "truncated", None
    gold = Reading.model_validate(record["gold_reading"])
    at_limit = lists_at_limit(model) if model else []
    if model is None:
        fields = dict.fromkeys(FIELDS, False)
        drugs = {"gold": len(gold.drugs), "present": 0, "ingredient": 0, "dose": 0}
    else:
        g = gold.model_dump(mode="json", by_alias=False)
        m = model.model_dump(mode="json", by_alias=False)
        fields = {f: _canon(g[f]) == _canon(m[f]) for f in FIELDS}
        drugs = score_drugs(gold.drugs, model.drugs, resolver)
    return {
        "seed": record["seed"],
        "case_type": record["case_type"],
        "status": status,
        "lists_at_limit": at_limit,
        "fields": fields,
        "all_fields": all(fields.values()),
        "drugs": drugs,
        "gold": record["gold_reading"],
        "output": output,
    }


def split_think(text: str) -> tuple[str, str]:
    """`<think>`ten sonrası metin → (düşünme, cevap); `</think>` yoksa (metin, "")."""
    think, _, answer = text.removeprefix("<think>").partition("</think>")
    return think, answer


def score_decision(
    output: str,
    truncated: bool,
    n_generated: int,
    record: dict,
    count_tokens: Callable[[str], int],
) -> dict:
    """`output` istemin `<think>\\n`'inin devamıdır; çıkarım istemcisi gibi `<think>` öne eklenir."""
    text = "<think>" + output
    gold_label = record["decision_label"]
    pred, error = None, None
    try:
        pred = parse_decision(text).decision.value
    except FormatError as e:
        error = e.kind
    think, answer = split_think(text)
    return {
        "seed": record["seed"],
        "case_type": record["case_type"],
        "gold_label": gold_label,
        "pred_label": pred,
        "format_error": None if truncated else error,
        "truncated": truncated,
        "correct": pred == gold_label and not truncated,
        "total_tokens": n_generated,
        "think_tokens": count_tokens(think.strip()),
        "answer_tokens": count_tokens(answer.strip()) if answer else None,
        "gold_target": record["decision_target"],
        "output": output,
    }


def summarize_reading(results: list[dict]) -> dict:
    n = len(results)
    drugs = {
        k: sum(r["drugs"][k] for r in results)
        for k in ("gold", "present", "ingredient", "dose")
    }
    return {
        "n": n,
        "ok": sum(r["status"] == "ok" for r in results),
        "json_error": sum(r["status"] == "json_error" for r in results),
        "schema_error": sum(r["status"] == "schema_error" for r in results),
        "truncated": sum(r["status"] == "truncated" for r in results),
        "lists_at_limit": sum(bool(r["lists_at_limit"]) for r in results),
        "field_accuracy": {f: sum(r["fields"][f] for r in results) / n for f in FIELDS},
        "all_fields_correct": sum(r["all_fields"] for r in results),
        "drugs": {
            **drugs,
            "present_rate": drugs["present"] / drugs["gold"],
            "ingredient_rate": drugs["ingredient"] / drugs["gold"],
            "dose_rate": drugs["dose"] / drugs["gold"],
        },
    }


def summarize_decision(
    results: list[dict], gold_answer_tokens: list[int], gold_total_tokens: list[int]
) -> dict:
    n = len(results)
    labels = sorted({r["gold_label"] for r in results})
    matrix: dict[str, Counter] = {label: Counter() for label in labels}
    for r in results:
        col = (
            "TRUNCATED"
            if r["truncated"]
            else r["pred_label"] or f"FORMAT:{r['format_error']}"
        )
        matrix[r["gold_label"]][col] += 1
    thinks = [r["think_tokens"] for r in results]
    totals = [r["total_tokens"] for r in results]
    answers = [r["answer_tokens"] for r in results if r["answer_tokens"] is not None]
    return {
        "n": n,
        "correct": sum(r["correct"] for r in results),
        "accuracy": sum(r["correct"] for r in results) / n,
        "per_label": {
            label: {
                "n": sum(matrix[label].values()),
                "accuracy": matrix[label][label] / sum(matrix[label].values()),
            }
            for label in labels
        },
        "confusion": {label: dict(c) for label, c in matrix.items()},
        "format_errors": dict(
            Counter(
                r["format_error"] for r in results if r["format_error"]
            )  # kesilenler hariç
        ),
        "truncated": sum(r["truncated"] for r in results),
        "think_tokens": {
            "mean": mean(thinks) if thinks else None,
            "max": max(thinks, default=None),
            f"within_{THINK_LIMIT_TOKENS}": (
                sum(t <= THINK_LIMIT_TOKENS for t in thinks) / n
            ),
        },
        "answer_tokens_mean": mean(answers) if answers else None,
        "gold_answer_tokens_mean": mean(gold_answer_tokens),
        "total_tokens_mean": mean(totals),
        "gold_total_tokens_mean": mean(gold_total_tokens),
    }


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def cache_key(
    adapter: Path | None,
    data: Path,
    batch_size: int | None,
    *,
    engine: Engine = Engine.HF,
    gguf_sha256: str | None = None,
) -> dict:
    """Önbellek satırı anahtarı: başka adaptör/veri/token sınırı/parti boyutu/motor koşusunun satırı karışmasın.

    hf: eski anahtar BİREBİR (mevcut önbellekler geçerli kalır; `engine` alanı yok = hf).
    llama: `engine`, `gguf_sha256` (adaptör yerine); `adapter` ve `batch_size` anahtarda YOK, çünkü
    üretimi etkilemez (adaptör GGUF'a birleşmiş, istekler sıralı); raporda batch_size null yazılır.
    """
    base = {
        "data_sha256": file_sha256(data),
        "max_new_tokens": [READING_MAX_TOKENS, DECISION_MAX_TOKENS],
    }
    if engine is Engine.LLAMA:
        return {"engine": "llama", "gguf_sha256": gguf_sha256, **base}
    return {
        "adapter": str(adapter.resolve()),
        "batch_size": batch_size,
        **base,
    }


def case_key(kind: str, seed: int, case_type: str) -> tuple[str, int, str]:
    # Why: seed tekil değil; ek yazım varyantları kaynak vakanın tohumunu taşır, (seed, case_type) tekildir
    return (kind, seed, case_type)


def load_cache(
    path: Path, key: dict
) -> dict[tuple[str, int, str], tuple[str, bool, int]]:
    """(kind, seed, case_type) → (metin, kesildi, token). Anahtar uyuşmazlığı ve eski biçim ValueError;
    yarım SON satır atlanır; aynı anahtar tekrarlanırsa SON satır kazanır."""
    if not path.exists():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    cached = {}
    for n, line in enumerate(lines):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            if n < len(lines) - 1:
                raise
            print(f"önbellek: yarım son satır atlandı ({path})", flush=True)
            continue
        if row["key"] != key:
            raise ValueError(f"önbellek başka koşuya ait (satır {n + 1}): {path}")
        if "case_type" not in row:
            raise ValueError(
                f"önbellek eski biçimde (case_type yok, satır {n + 1}): yeniden üret ya da taşı: {path}"
            )
        cached[case_key(row["kind"], row["seed"], row["case_type"])] = (
            row["text"],
            row["truncated"],
            row["n_tokens"],
        )
    return cached


def append_cache(f, key: dict, rows: list[dict]) -> None:
    for row in rows:
        f.write(json.dumps({"key": key, **row}, ensure_ascii=False) + "\n")
    f.flush()
    os.fsync(f.fileno())


def generate_split(run: Callable[[list], list], chunk: list, stats: Counter) -> list:
    """`run(chunk)` bellek yetmezse (OOM) parti ikiye bölünüp yarılar sırayla yeniden denenir (K190); sıra korunur.
    Tek örnekte OOM yükselir. Her bölünme `stats["oom_splits"]`e sayılır."""
    import torch

    try:
        return run(chunk)
    except torch.OutOfMemoryError:
        if len(chunk) == 1:
            raise
    # Why: except bloğu bitmeden istisnanın traceback'i run çerçevelerini (KV önbelleği) canlı tutar; bölme dışarıda
    torch.cuda.empty_cache()
    stats["oom_splits"] += 1
    mid = len(chunk) // 2
    return generate_split(run, chunk[:mid], stats) + generate_split(
        run, chunk[mid:], stats
    )


def generate_all(
    adapter: Path,
    device: str,
    batch_size: int,
    examples: list[SftExample],
    cache: Path,
    key: dict,
    stats: Counter,
):
    """Her örnek için (üretilen metin, kesildi mi, üretilen token sayısı; EOS hariç); açgözlü, sol dolgulu toplu üretim.
    OOM bölünmeleri `stats["oom_splits"]`e yazılır."""
    import torch
    from peft import PeftModel
    from transformers import AutoTokenizer

    from rxlab.training.train_sft import load_base_model, verify_adapter_keys

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, padding_side="left")
    cached = load_cache(cache, key)
    done = [case_key(ex.kind, ex.seed, ex.case_type) in cached for ex in examples]
    print(f"önbellekte {sum(done)}/{len(examples)} üretim", flush=True)
    prompts = [render(ex, tokenizer)["prompt"] for ex in examples]
    if all(done):
        return [
            cached[case_key(ex.kind, ex.seed, ex.case_type)] for ex in examples
        ], tokenizer
    base = load_base_model()
    model = PeftModel.from_pretrained(base, str(adapter))
    # R19: eksik/fazla LoRA anahtarı = ValueError (peft yüklemede fazla anahtarı bildirmez)
    verify_adapter_keys(adapter, model)
    model = model.merge_and_unload().to(device).eval()

    max_new = {"reading": READING_MAX_TOKENS, "decision": DECISION_MAX_TOKENS}
    stop = tokenizer.convert_tokens_to_ids(["<|im_end|>", "<|endoftext|>"])
    out: list[tuple[str, bool, int] | None] = [
        cached.get(case_key(ex.kind, ex.seed, ex.case_type)) for ex in examples
    ]
    cache.parent.mkdir(parents=True, exist_ok=True)
    f = cache.open("a", encoding="utf-8")
    # Why: aynı türü bir arada gruplamak max_new_tokens'ı sabit tutar; uzunluğa göre sıralamak dolguyu azaltır
    for kind in ("reading", "decision"):
        idx = sorted(
            (i for i, ex in enumerate(examples) if ex.kind == kind and not done[i]),
            key=lambda i: len(prompts[i]),
        )
        for s in range(0, len(idx), batch_size):
            chunk = idx[s : s + batch_size]

            def run(part: list[int], kind=kind) -> list[list[int]]:
                enc = tokenizer(
                    [prompts[i] for i in part], return_tensors="pt", padding=True
                ).to(device)
                with torch.no_grad():
                    gen = model.generate(
                        **enc,
                        do_sample=False,
                        max_new_tokens=max_new[kind],
                        eos_token_id=stop,
                        pad_token_id=tokenizer.pad_token_id,
                    )
                return gen[:, enc["input_ids"].shape[1] :].tolist()

            for i, row in zip(chunk, generate_split(run, chunk, stats), strict=True):
                cut = next((k for k, t in enumerate(row) if t in stop), None)
                ids = row if cut is None else row[:cut]
                out[i] = (
                    tokenizer.decode(ids, skip_special_tokens=False),
                    cut is None,
                    len(ids),
                )
            append_cache(
                f,
                key,
                [
                    {
                        "kind": kind,
                        "seed": examples[i].seed,
                        "case_type": examples[i].case_type,
                        "text": out[i][0],
                        "truncated": out[i][1],
                        "n_tokens": out[i][2],
                    }
                    for i in chunk
                ],
            )
            print(f"{kind} {min(s + batch_size, len(idx))}/{len(idx)}", flush=True)
    f.close()
    return out, tokenizer


def complete_tokens(
    client: httpx.Client, prompt_ids: list[int], n_predict: int, stop: list[int]
) -> tuple[list[int], bool]:
    """llama-server `/completion`: (üretilen token kimlikleri EOS hariç, kesildi mi); açgözlü, HTTP hatası yükselir.

    Kaynak (tools/server, rxlab-llama.cpp): `tokens` yalnız `return_tokens` ile dolar ve EOS token'ını da
    içerir (server-context.cpp:2143 process_token, EOS kontrolü :2254 `llama_vocab_is_eog`; Qwen'de
    `<|im_end|>` ve `<|endoftext|>` EOG kümesinde: src/llama-vocab.cpp:3272-3279). `stop_type`:
    "eos" | "limit" (server-task.cpp:243); `truncated` alanı yalnız İSTEM kırpılması demek, bu yüzden
    kesilme `stop_type == "limit"` (n_predict ya da bağlam tükenmesi) alınır. Metin çağıranda HF
    tokenizer ile `skip_special_tokens=False` çözülür: içerik alanındaki özel-token yazımına bağımlı değil.
    `cache_prompt: false`: önceki isteğin KV'sinden devam sonucu sayısal olarak değiştirebilir.
    """
    response = client.post(
        "/completion",
        json={
            "prompt": prompt_ids,
            "temperature": 0,
            "n_predict": n_predict,
            "cache_prompt": False,
            "return_tokens": True,
            "stream": False,
        },
    )
    response.raise_for_status()
    body = response.json()
    tokens, stop_type = body["tokens"], body["stop_type"]
    if stop_type == "limit":
        return tokens, True
    if stop_type != "eos" or not tokens or tokens[-1] not in stop:
        raise ValueError(
            f"beklenmeyen llama-server durumu: stop_type={stop_type!r}, son token={tokens[-1:]}"
        )
    return tokens[:-1], False


def generate_llama(
    client: httpx.Client,
    examples: list[SftExample],
    cache: Path,
    key: dict,
):
    """`generate_all` ile aynı dönüş; istekler sıralı (tek istek uçuşta). Önbellek satırı her istekte yazılır."""
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    cached = load_cache(cache, key)
    max_new = {"reading": READING_MAX_TOKENS, "decision": DECISION_MAX_TOKENS}
    stop = tokenizer.convert_tokens_to_ids(STOP_TOKENS)
    out = []
    cache.parent.mkdir(parents=True, exist_ok=True)
    with cache.open("a", encoding="utf-8") as f:
        for n, ex in enumerate(examples, 1):
            ck = case_key(ex.kind, ex.seed, ex.case_type)
            if ck not in cached:
                ids = tokenizer(render(ex, tokenizer)["prompt"])["input_ids"]
                gen, cut = complete_tokens(client, ids, max_new[ex.kind], stop)
                cached[ck] = (
                    tokenizer.decode(gen, skip_special_tokens=False),
                    cut,
                    len(gen),
                )
                row = {
                    "kind": ex.kind,
                    "seed": ex.seed,
                    "case_type": ex.case_type,
                    "text": cached[ck][0],
                    "truncated": cut,
                    "n_tokens": len(gen),
                }
                append_cache(f, key, [row])
                print(f"{n}/{len(examples)}", flush=True)
            out.append(cached[ck])
    return out, tokenizer


# Pilot (P16): eski tek çağrı biçimi, yalnız böbrek; yan yana yalnız bağlam için.
P16 = "P16 pilot: 600 örnek, 40 vaka, 32/40 doğru, kesilme 0, ortalama 63,9 token (eski tek çağrı biçimi, yalnız böbrek)"


def render_md(report: dict) -> str:
    r, d = report["reading"], report["decision"]
    fa = "\n".join(f"| {f} | {v:.3f} |" for f, v in r["field_accuracy"].items())
    pl = "\n".join(
        f"| {k} | {v['n']} | {v['accuracy']:.3f} | {json.dumps(d['confusion'][k], ensure_ascii=False)} |"
        for k, v in d["per_label"].items()
    )
    dr, t = r["drugs"], d["think_tokens"]
    return f"""# SFT değerlendirme raporu

Motor: {report["engine"]} · adaptör: `{report["adapter"]}` · GGUF: `{report["gguf"]}` · veri: `{report["data"]}` · vaka: {report["n_cases"]} · süre: {report["seconds"]} sn · OOM bölünmesi: {report["oom_splits"]} · GDN yolu: {report["gdn_path"] or "yok (llama.cpp)"}
Test kümeleri (test_id/test_ood) kullanılmadı. Tezde geçme eşiği yok. Bilinen (K179, docs/decisions.md): test kümelerinde 6 vakanın (ID 2, OOD 4) altın karar hedefi 768 token'dan uzun (Faz 11).
Not: HF serbest üretim; llama-server json_schema dilbilgisi yok, JSON/şema hata oranı üretim akışından kötü olabilir.
{P16}.

## Okuma (düşünme KAPALI, max {READING_MAX_TOKENS} token)
- Geçerli: {r["ok"]}/{r["n"]} · JSON hatası {r["json_error"]} · şema hatası {r["schema_error"]} · kesilme {r["truncated"]} · liste sınırında {r["lists_at_limit"]}
- Tamamen doğru (bütün alanlar eşit): {r["all_fields_correct"]}/{r["n"]}
- İlaç ({dr["gold"]} altın ilaç): ad karşılığı {dr["present_rate"]:.3f} · etken {dr["ingredient_rate"]:.3f} · günlük doz {dr["dose_rate"]:.3f}

| Alan | Tam eşleşme |
|---|---|
{fa}

## Karar (düşünme AÇIK, altın okumadan istem, max {DECISION_MAX_TOKENS} token)
- Doğruluk: {d["correct"]}/{d["n"]} ({d["accuracy"]:.3f}) · kesilme {d["truncated"]} · biçim hataları {json.dumps(d["format_errors"])}
- think token (kapanmamış/kesilen dahil): ort {t["mean"]} · en fazla {t["max"]} · <= {THINK_LIMIT_TOKENS} oranı (n={d["n"]} üzerinden) {t[f"within_{THINK_LIMIT_TOKENS}"]}
- Toplam üretim token (düşünme + cevap; P16'nın 63,9'u bu ölçüde): model ort {d["total_tokens_mean"]} · altın hedef ort {d["gold_total_tokens_mean"]}
- Cevap token ortalaması: model {d["answer_tokens_mean"]} · altın hedef {d["gold_answer_tokens_mean"]}

| Etiket | n | Doğruluk | Dağılım |
|---|---|---|---|
{pl}
"""


def main(
    adapter: Path,
    data: Path,
    limit: int | None,
    device: str,
    batch_size: int,
    out_dir: Path,
    cache: Path,
    *,
    engine: Engine = Engine.HF,
    llama_url: str | None = None,
    gguf: Path | None = None,
    transport: httpx.BaseTransport | None = None,
):
    from rxlab.tools.rule_base import RuleBase

    # K191: değerlendirme referans PyTorch GDN yolunda (eğitim fla). Why: seçim transformers'ın Qwen3.5
    # modülü import edilirken yapılır; main başı en erken nokta ve modül import'una dokunmadığı için
    # eval_sft'i import eden testler fla'yı kaybetmez. Doğrulama üretimden ÖNCE: yol yanlışsa
    # fla yolundan üretilmiş satırlar önbelleğe yazılmaz.
    # llama motorunda GDN'i llama.cpp çekirdeği koşar; fla/referans yolu kavramı yok (gdn_path null).
    gdn_path = None
    if engine is Engine.HF:
        block_fla()
        gdn_path = require_reference_gdn()
    t0 = time.time()
    rule_base = RuleBase.load(
        ROOT / "rules",
        ROOT / "rules" / "kub" / "kub.json",
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )
    records = load_records(data)[:limit]
    if bad := {r["split"] for r in records} - {"dogrulama", "sft"}:
        raise ValueError(
            f"yalnız doğrulama ve eğitim (sft) kümesi değerlendirilir; split: {bad}"
        )
    examples = build_examples(records, rule_base)
    stats: Counter = Counter()
    gguf_sha256 = None
    if engine is Engine.LLAMA:
        gguf_sha256 = file_sha256(gguf)
        key = cache_key(adapter, data, None, engine=engine, gguf_sha256=gguf_sha256)
        with httpx.Client(
            base_url=llama_url, timeout=LLAMA_TIMEOUT_S, transport=transport
        ) as client:
            generated, tokenizer = generate_llama(client, examples, cache, key)
    else:
        generated, tokenizer = generate_all(
            adapter,
            device,
            batch_size,
            examples,
            cache,
            cache_key(adapter, data, batch_size),
            stats,
        )
    resolver = IdentityResolver(rule_base)

    def count(s: str) -> int:
        return len(tokenizer(s, add_special_tokens=False)["input_ids"])

    reading, decision = [], []
    for i, rec in enumerate(records):
        text, trunc, _ = generated[2 * i]
        reading.append(score_reading(text, trunc, rec, resolver))
        text, trunc, n_tokens = generated[2 * i + 1]
        decision.append(score_decision(text, trunc, n_tokens, rec, count))
    gold_tokens = [count(split_think(r["decision_target"])[1].strip()) for r in records]
    gold_totals = [count(r["decision_target"].removeprefix("<think>")) for r in records]
    shown = None
    if adapter is not None:
        try:
            shown = str(adapter.resolve().relative_to(ROOT))
        except ValueError:
            shown = str(adapter)
    report = {
        "engine": engine.value,
        "adapter": shown,
        "gguf": str(gguf) if gguf else None,
        "gguf_sha256": gguf_sha256,
        "batch_size": batch_size if engine is Engine.HF else None,
        "data": str(data),
        "n_cases": len(records),
        "seconds": round(time.time() - t0, 1),
        "oom_splits": stats["oom_splits"],
        "gdn_path": gdn_path,
        "reading": summarize_reading(reading),
        "decision": summarize_decision(decision, gold_tokens, gold_totals),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "sft_rapor.md").write_text(render_md(report), encoding="utf-8")
    full = {**report, "reading_cases": reading, "decision_cases": decision}
    (out_dir / "sft_rapor.json").write_text(
        json.dumps(full, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(render_md(report))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--engine", type=Engine, choices=list(Engine), default=Engine.HF)
    p.add_argument(
        "--adapter",
        type=Path,
        help="hf: zorunlu (yüklenir); llama: yalnız rapor için (GGUF'a birleşmiş adaptör)",
    )
    p.add_argument("--llama-url", help="llama: zorunlu, ör. http://127.0.0.1:8080")
    p.add_argument(
        "--gguf", type=Path, help="llama: zorunlu (sha256 önbellek anahtarına girer)"
    )
    p.add_argument(
        "--data",
        type=Path,
        default=ROOT / "data" / "dogrulama" / "v1" / "dogrulama_400.jsonl",
    )
    p.add_argument("--limit", type=int)
    p.add_argument("--device", default="cuda")
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument(
        "--cache",
        type=Path,
        help="varsayılan: hf <adapter>/../eval_cache.jsonl; llama <gguf>.eval_cache.jsonl",
    )
    p.add_argument("--out-dir", type=Path, default=ROOT / "reports" / "egitim")
    ns = p.parse_args(argv)
    required = {Engine.HF: ["adapter"], Engine.LLAMA: ["llama_url", "gguf"]}
    if missing := [n for n in required[ns.engine] if getattr(ns, n) is None]:
        p.error(
            f"--engine {ns.engine} için zorunlu: "
            + ", ".join(f"--{n.replace('_', '-')}" for n in missing)
        )
    return ns


if __name__ == "__main__":
    ns = parse_args()
    if ns.engine is Engine.LLAMA:
        cache = ns.cache or ns.gguf.with_name(ns.gguf.name + ".eval_cache.jsonl")
    else:
        cache = ns.cache or ns.adapter.resolve().parent / "eval_cache.jsonl"
    main(
        ns.adapter,
        ns.data,
        ns.limit,
        ns.device,
        ns.batch_size,
        ns.out_dir,
        cache,
        engine=ns.engine,
        llama_url=ns.llama_url,
        gguf=ns.gguf,
    )
