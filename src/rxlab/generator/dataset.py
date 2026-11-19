"""Küme üretimi (Faz 10): etiket kotalı, bulgu asgarili, reddetmeli örnekleme.

Örnekleme tohumları sırayla tarar; her tohum en çok bir kez kullanılır. Bir aday ancak etiket
kotasında yer varsa kabul edilir. Bulgu asgarisi karşılanmamışsa (öncelik evresi) yalnız
karşılanmamış bir bulgu türü taşıyan aday kabul edilir: asgariler kotanın sonuna kalıp
kalan boş yerlere sığmamazlık yaşanmasın. Doğrulayıcı ve etiketleyici davranışı değişmez (K110).
"""

import random
import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from rxlab.contracts.enums import CheckType, DecisionLabel
from rxlab.generator.feasibility import error_key, problem_kinds
from rxlab.generator.labeler import LabeledCase, label_case
from rxlab.generator.note_generator import Case
from rxlab.tools.rule_base import RuleBase

# Why: K37 sırası; kota kalanı bu sırayla ilk etiketlere +1 verilir
LABEL_ORDER = (
    DecisionLabel.CONTRAINDICATED,
    DecisionLabel.ADJUST_DOSE,
    DecisionLabel.WARN,
    DecisionLabel.APPROVE,
    DecisionLabel.REGULATORY_MISMATCH,
    DecisionLabel.ASK,
    DecisionLabel.DEFER,
)

REJECT_LABEL_FULL = "etiket kotası dolu"
REJECT_DUPLICATE_NOTE = "tekrar eden not metni"
REJECT_MINIMUM_PRIORITY = "bulgu asgarisi önceliği"
REJECT_PRODUCTION = "üretim"


@dataclass(frozen=True)
class Member:
    """Bir adayın tek vakası; ek yazım grubunda kaynak ve varyantları ayrı Member'dır."""

    case_type: str
    case: Case
    source_seed: int | None


@dataclass(frozen=True)
class Subset:
    """Alt küme: `make(seed)` aday grubunu (bir ya da daha çok Member) üretir.

    `fills` verilirse o bulgu türünün asgarisi karşılanmayana dek bu alt küme öncelikle çekilir."""

    name: str
    target: int
    make: Callable[[int], list[Member]]
    fills: CheckType | None = None


@dataclass(frozen=True)
class Sampled:
    seed: int
    subset: str
    member: Member
    labeled: LabeledCase
    kinds: frozenset[CheckType]


@dataclass
class SamplingStats:
    scanned: int = 0
    accepted: int = 0
    rejected: Counter = field(default_factory=Counter)  # neden -> aday sayısı
    seconds: float = 0.0  # dosya içeriğine girmez


def label_quotas(size: int) -> dict[DecisionLabel, int]:
    """size // 7; kalan LABEL_ORDER sırasıyla ilk etiketlere +1 (600 → 86×5 + 85×2)."""
    base, extra = divmod(size, len(LABEL_ORDER))
    return {label: base + (i < extra) for i, label in enumerate(LABEL_ORDER)}


def _pick_subset(
    seed: int,
    subsets: Sequence[Subset],
    taken: Counter,
    unmet: set[CheckType],
) -> Subset:
    for s in subsets:
        if s.fills in unmet:
            return s
    deficits = [max(s.target - taken[s.name], 0) for s in subsets]
    weights = deficits if any(deficits) else [max(s.target, 1) for s in subsets]
    return random.Random(f"subset:{seed}").choices(subsets, weights)[0]


def sample_quota(
    seeds: range,
    subsets: Sequence[Subset],
    label_quota: dict[DecisionLabel, int],
    minimums: dict[CheckType, int],
    rule_base: RuleBase,
) -> tuple[list[Sampled], SamplingStats]:
    """Aynı girdi → aynı çıktı. Alt küme seçimi tohumdan deterministiktir (açığa orantılı).

    Aday grubu bütün olarak kabul ya da red. Üretim ValueError'ı tohumu atlatır ve nedenine göre
    sayılır; etiketleme hatası yükselir. Aralık kota ya da asgariyi doldurmadan biterse ValueError."""
    room, have, taken = Counter(label_quota), Counter(), Counter()
    seen_notes: set[str] = set()
    out: list[Sampled] = []
    stats = SamplingStats()
    start = time.perf_counter()
    for seed in seeds:
        if not sum(room.values()):
            break
        unmet = {k for k, m in minimums.items() if have[k] < m}
        stats.scanned += 1
        subset = _pick_subset(seed, subsets, taken, unmet)
        try:
            members = subset.make(seed)
        except ValueError as error:
            stats.rejected[f"{REJECT_PRODUCTION}: {error_key(error)}"] += 1
            continue
        labeled = [label_case(m.case, rule_base) for m in members]
        kinds = [problem_kinds(lc) for lc in labeled]
        reason = _reject_reason(members, labeled, kinds, room, seen_notes, unmet)
        if reason:
            stats.rejected[reason] += 1
            continue
        for m, lc, k in zip(members, labeled, kinds, strict=True):
            room[lc.decision.label] -= 1
            have.update(k)
            seen_notes.add(m.case.note_text)
            out.append(Sampled(seed, subset.name, m, lc, k))
        taken[subset.name] += len(members)
        stats.accepted += len(members)
    stats.seconds = time.perf_counter() - start
    _require_complete(room, minimums, have)
    return out, stats


def _reject_reason(members, labeled, kinds, room, seen_notes, unmet) -> str | None:
    need = Counter(lc.decision.label for lc in labeled)
    if any(room[label] < n for label, n in need.items()):
        return REJECT_LABEL_FULL
    notes = [m.case.note_text for m in members]
    if len(set(notes)) < len(notes) or seen_notes.intersection(notes):
        return REJECT_DUPLICATE_NOTE
    if unmet and not any(unmet & k for k in kinds):
        return REJECT_MINIMUM_PRIORITY
    return None


def _require_complete(room: Counter, minimums, have: Counter) -> None:
    missing = [f"{label}: {n}" for label, n in room.items() if n > 0]
    missing += [
        f"bulgu {kind}: {m - have[kind]}"
        for kind, m in minimums.items()
        if have[kind] < m
    ]
    if missing:
        raise ValueError(f"tohum aralığı bitti, eksik: {', '.join(missing)}")
