"""SFT örnek kurucu (Kart 1.4 / Faz 6.3a): data/sft/v*/sft_*.jsonl → kayıt başına bir okuma + bir karar örneği.

Saf kısım (`build_examples`) transformers import etmez; şablonlama (`render`) tokenizer'ı
argüman alır. Karar örneğinin araç çıktısı altın okumadan `run_checks` ile yeniden üretilir ve
doğrulayıcı etiketi kayıttaki `decision_label` ile eşleşmezse ValueError verilir (sessiz atlama yok).
"""

import json
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from rxlab.contracts.reading import Reading
from rxlab.orchestrator.decision_input import decision_messages
from rxlab.orchestrator.reading_input import reading_messages
from rxlab.selected_config import DECISION_THINKING, READING_THINKING, Thinking
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.tool_output import run_checks
from rxlab.verifier.verifier import decide

Kind = Literal["reading", "decision"]

_DECISION_TARGET = re.compile(r"<think>(.*?)</think>\n(.*)", re.DOTALL)


@dataclass(frozen=True)
class SftExample:
    kind: Kind
    messages: list[dict[str, str]]
    target: str
    thinking: Thinking
    seed: int
    case_type: str


def load_records(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _decision_example(record: dict, rule_base: RuleBase) -> SftExample:
    reading = Reading.model_validate(record["gold_reading"])
    tool_output = run_checks(reading, rule_base)
    label = decide(tool_output.findings).label.value
    if label != record["decision_label"]:
        raise ValueError(
            f"etiket uyuşmazlığı: tohum {record['seed']}, kayıt {record['decision_label']}, "
            f"doğrulayıcı {label}"
        )
    return SftExample(
        "decision",
        decision_messages(reading, tool_output, rule_base),
        record["decision_target"],
        DECISION_THINKING,
        record["seed"],
        record["case_type"],
    )


def build_examples(records: list[dict], rule_base: RuleBase) -> list[SftExample]:
    """Kayıt başına [okuma, karar]; deterministik, kayıt sırası korunur."""
    examples: list[SftExample] = []
    for r in records:
        examples.append(
            SftExample(
                "reading",
                reading_messages(r["note_text"]),
                r["reading_target"],
                READING_THINKING,
                r["seed"],
                r["case_type"],
            )
        )
        examples.append(_decision_example(r, rule_base))
    return examples


def render(example: SftExample, tokenizer) -> dict[str, str]:
    """Örnek → {"prompt", "completion"}; completion şablonun asistan biçimine uyar, tek EOS ile biter.

    Why: Qwen3.5 şablonu üretim istemine `<think>\\n` (ON) ya da boş düşünme bloğu (OFF) ekler;
    karar hedefindeki düşünme bu yüzden completion'ın başına taşınır.
    """
    prompt = tokenizer.apply_chat_template(
        example.messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=example.thinking is Thinking.ON,
    )
    if example.kind == "decision":
        m = _DECISION_TARGET.fullmatch(example.target)
        if m is None:
            raise ValueError(
                f"karar hedefi <think>…</think>\\n… biçiminde değil: {example.seed}"
            )
        body = f"{m[1]}\n</think>\n\n{m[2]}"
    else:
        body = example.target
    return {"prompt": prompt, "completion": body + tokenizer.eos_token}


def _stats(counts: list[int]) -> str:
    p95 = sorted(counts)[int(0.95 * (len(counts) - 1))]
    return f"n={len(counts)} ort={statistics.mean(counts):.1f} p95={p95} en_fazla={max(counts)}"


def main(jsonl: Path) -> None:
    from transformers import AutoTokenizer

    from rxlab.selected_config import MODEL_ID

    root = Path(__file__).resolve().parents[3]
    rule_base = RuleBase.load(
        root / "rules",
        root / "rules" / "kub" / "kub.json",
        root / "rules" / "drug_class_ingredient.json",
        root / "data" / "drug_identity.json",
    )
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    by_kind: dict[str, list[int]] = {"reading": [], "decision": []}
    for ex in build_examples(load_records(jsonl), rule_base):
        r = render(ex, tokenizer)
        by_kind[ex.kind].append(
            len(tokenizer(r["prompt"] + r["completion"])["input_ids"])
        )
    for kind, counts in by_kind.items():
        print(f"{kind}: {_stats(counts)}")
    print(f"genel en fazla: {max(max(c) for c in by_kind.values())}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
