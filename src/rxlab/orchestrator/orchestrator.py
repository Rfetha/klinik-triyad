"""İki çağrılı akış: okuma (düşünme kapalı) → araçlar → karar (düşünme açık) → denetim (K53, K114)."""

from collections.abc import Sequence
from dataclasses import dataclass

from rxlab.contracts.decision import DecisionOutput
from rxlab.contracts.enums import DecisionLabel
from rxlab.contracts.reading import Reading, lists_at_limit
from rxlab.contracts.reading_schema import reading_schema
from rxlab.contracts.tool_output import ToolOutput
from rxlab.orchestrator.client import ModelClient, TruncatedOutput
from rxlab.orchestrator.decision_check import check_decision
from rxlab.orchestrator.decision_input import decision_messages
from rxlab.orchestrator.reading_input import READING_PROMPT, reading_messages
from rxlab.orchestrator.variant_check import VariantCheck, combine
from rxlab.orchestrator.variant_check import rewrites as variant_rewrites
from rxlab.selected_config import DECISION_THINKING, READING_THINKING
from rxlab.tools.rule_base import RuleBase
from rxlab.tools.tool_output import run_checks

__all__ = ["READING_MAX_TOKENS", "READING_PROMPT", "read_note", "reading_messages"]

# Why: Faz 4 üreticisinin 1.000 altın okuması (tohum 0-999) /tokenize ile ölçüldü. Sunucu
# JSON'u girintili yazıyor (indent=2); girintili ölçüm: ortanca 417, p95 673, en uzun 906
# belirteç (sıkı biçimde en uzun 532; 768 ham modelde kesildi). En uzun + ~%41 pay = 1280.
# Taşarsa istemci TruncatedOutput yükseltir.
READING_MAX_TOKENS = 1280


def read_note(client: ModelClient, note: str) -> Reading:
    """1. çağrı: notu okuma JSON'una döker; şemaya uymayan cevap ValidationError yükseltir.

    Sınırına ulaşan liste (K125) dilbilgisince kesilmiş olabilir: max_tokens gibi TruncatedOutput."""
    answer = client.complete(
        reading_messages(note),
        json_schema=reading_schema(note),
        thinking=READING_THINKING,
        max_tokens=READING_MAX_TOKENS,
    )
    reading = Reading.model_validate_json(answer)
    if full := lists_at_limit(reading):
        raise TruncatedOutput(f"liste sınırına ulaştı, kesilmiş olabilir: {full}")
    return reading


# Why: Faz 4 etiketleyicisinin karar hedefleri (düşünme dahil; 1.000 normal + 270 zor vaka,
# tohum 0-999 ve 9 tür x 30) /tokenize ile ölçüldü: ortalama 150, p95 277, en uzun 480 belirteç.
# En uzun + ~%60 pay = 768; en uzun istem 1585 (apply-template, düşünme açık) ile toplam
# 2353 < 4096 (slot başına n_ctx). Taşarsa istemci TruncatedOutput yükseltir.
DECISION_MAX_TOKENS = 768

# Why: ek yazımlar tohumla üretilir; sabit tohum aynı nota aynı ek yazımları verir (determinizm)
VARIANT_SEED = 0


@dataclass(frozen=True)
class FlowResult:
    """note: answer_ask (5.6) ve yeniden okuma için nottan ayrılamaz bilgi."""

    note: str
    reading: Reading
    tool_output: ToolOutput
    decision: DecisionOutput
    variant_labels: tuple[DecisionLabel, ...]
    label: DecisionLabel


class Orchestrator:
    def __init__(
        self,
        client: ModelClient,
        rule_base: RuleBase,
        variant_count: int = 2,
        variant_check: VariantCheck = VariantCheck.ON,
    ) -> None:
        self._client = client
        self._rule_base = rule_base
        self._variant_count = variant_count
        self._variant_check = variant_check

    def _single_pass(self, note: str) -> tuple[Reading, ToolOutput, DecisionOutput]:
        reading = read_note(self._client, note)
        tool_output = run_checks(reading, self._rule_base)
        answer = self._client.complete(
            decision_messages(reading, tool_output, self._rule_base),
            json_schema=None,
            thinking=DECISION_THINKING,
            max_tokens=DECISION_MAX_TOKENS,
        )
        return reading, tool_output, check_decision(answer, self._client)

    def run(self, note: str, rewrites: Sequence[str] | None = None) -> FlowResult:
        """Ana geçiş, sonra (yazım denetimi ON ise) her ek yazım için aynı geçiş; etiketler birleşir.

        `rewrites` verilmezse ek yazımlar ana okumadan üretilir: okuma hatası ek yazımlara
        geçer (değerlendirmede önbellekteki ek yazımlar verilir, tez §3.3). Hatalar yükselir."""
        reading, tool_output, decision = self._single_pass(note)
        variant_labels: tuple[DecisionLabel, ...] = ()
        if self._variant_check is VariantCheck.ON:
            if rewrites is None:
                rewrites = variant_rewrites(
                    note, reading, self._variant_count, VARIANT_SEED, self._rule_base
                )
            variant_labels = tuple(self._single_pass(r)[2].decision for r in rewrites)
        return FlowResult(
            note,
            reading,
            tool_output,
            decision,
            variant_labels,
            combine([decision.decision, *variant_labels]),
        )

    def answer_ask(self, result: FlowResult, answer: str) -> FlowResult:
        """SOR sonucuna hekim cevabını "Ek bilgi:" satırı olarak ekler, akışı baştan çalıştırır.

        Tek tur; birden çok tur çağıranın işi. `rewrites=None`: eski notun ek yazımları yeni nota uymaz."""
        if result.label is not DecisionLabel.ASK:
            raise ValueError(
                f"answer_ask yalnız SOR sonucuna uygulanır: {result.label}"
            )
        return self.run(f"{result.note}\nEk bilgi: {answer}")
