"""Küme üretimi (Faz 10): etiket kotalı, bulgu asgarili, reddetmeli örnekleme.

Örnekleme tohumları sırayla tarar; her tohum en çok bir kez kullanılır. Bir aday ancak etiket
kotasında yer varsa kabul edilir. Bulgu asgarisi karşılanmamışsa (öncelik evresi) yalnız
karşılanmamış bir bulgu türü taşıyan aday kabul edilir: asgariler kotanın sonuna kalıp
kalan boş yerlere sığmamazlık yaşanmasın. Doğrulayıcı ve etiketleyici davranışı değişmez (K110).
"""

import argparse
import hashlib
import json
import random
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path

import jsonschema

from rxlab.contracts.enums import CheckType, DecisionLabel
from rxlab.contracts.reading import Reading
from rxlab.contracts.reading_schema import reading_schema
from rxlab.generator.feasibility import (
    KUB_FILE,
    ROOT,
    error_key,
    load_real_rule_base,
    problem_kinds,
)
from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.labeler import (
    LabeledCase,
    decision_target,
    label_case,
    reading_target,
)
from rxlab.generator.note_generator import (
    Case,
    GeneratorConfig,
    NoteStyle,
    generate_case,
)
from rxlab.generator.perturbation import VariantKind, _style_of, make_variant
from rxlab.tools.identity import IdentityResolver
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

# Why: mühendislik sabiti, tezde belirtilmemiş; art arda bu kadar kabulsüz tohum = örnekleme ilerlemiyor
MAX_BARREN_SEEDS = 20_000
# Why: mühendislik sabiti, tezde belirtilmemiş (K178); evre 2'de bir alt küme art arda bu kadar adayı
# "etiket kotası dolu" nedeniyle reddedilirse hedefi o anki sayısına iner
TRIM_AFTER_LABEL_FULL = 200
PROGRESS_EVERY = 1_000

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
    labeled: LabeledCase | None = None  # üretici etiketlediyse yeniden etiketlenmez


@dataclass(frozen=True)
class Subset:
    """Alt küme: `make(seed, open_labels)` aday grubunu (bir ya da daha çok Member) üretir;
    `open_labels` odası kalan etiketlerdir (üretici boşuna iş yapmasın diye).

    `fills` verilirse o bulgu türünün asgarisi karşılanmayana dek bu alt küme öncelikle çekilir.
    `target` None = "kalan": alt küme kalan etiket kotasını doldurur (K176 evre 3)."""

    name: str
    target: int | None
    make: Callable[[int, frozenset[DecisionLabel]], list[Member]]
    fills: CheckType | None = None
    priority: int = 0  # evre 2'de küçük olan önce (K178: zor 0, ek yazım 1)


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
    # alt küme -> {target (None = kalan), taken, trimmed_at (kısılma anındaki sayı ya da None)}
    subsets: dict[str, dict] = field(default_factory=dict)


def label_quotas(size: int) -> dict[DecisionLabel, int]:
    """size // 7; kalan LABEL_ORDER sırasıyla ilk etiketlere +1 (600 → 86×5 + 85×2)."""
    base, extra = divmod(size, len(LABEL_ORDER))
    return {label: base + (i < extra) for i, label in enumerate(LABEL_ORDER)}


PHASE_MINIMUM, PHASE_TARGETS, PHASE_REMAINDER = "asgari", "hedefler", "kalan"


def _pick_subset(
    seed: int,
    subsets: Sequence[Subset],
    taken: Counter,
    targets: dict[str, int | None],
    unmet: set[CheckType],
) -> tuple[Subset, str]:
    """K176/K178 evreleri: (1) karşılanmamış asgariyi dolduran alt küme, yoksa kalan alt küme;
    (2) hedefi dolmamış alt kümeler, `priority` sırasıyla (zor, sonra ek yazım; kendi içinde açığa
    orantılı, tohumdan deterministik); (3) kalan alt küme. `targets` kısılmış hedeflerdir."""
    remainder = next((s for s in subsets if targets[s.name] is None), None)
    if unmet:
        fills = next((s for s in subsets if s.fills in unmet), None)
        if fills or remainder:
            return fills or remainder, PHASE_MINIMUM
    sized = [s for s in subsets if targets[s.name] is not None]
    deficit = {s.name: max(targets[s.name] - taken[s.name], 0) for s in sized}
    for tier in sorted({s.priority for s in sized}):
        group = [s for s in sized if s.priority == tier and deficit[s.name]]
        if group:
            weights = [deficit[s.name] for s in group]
            return random.Random(f"subset:{seed}").choices(group, weights)[
                0
            ], PHASE_TARGETS
    if remainder:
        return remainder, PHASE_REMAINDER
    weights = [max(targets[s.name], 1) for s in sized]
    return random.Random(f"subset:{seed}").choices(sized, weights)[0], PHASE_TARGETS


def sample_quota(
    seeds: range,
    subsets: Sequence[Subset],
    label_quota: dict[DecisionLabel, int],
    minimums: dict[CheckType, int],
    rule_base: RuleBase,
    progress: Callable[[str], None] | None = None,
) -> tuple[list[Sampled], SamplingStats]:
    """Aynı girdi → aynı çıktı. Alt küme seçimi evreli ve tohumdan deterministiktir (`_pick_subset`).

    Aday grubu bütün olarak kabul ya da red. Üretim ValueError'ı tohumu atlatır ve nedenine göre
    sayılır; etiketleme hatası yükselir. Aralık kota ya da asgariyi doldurmadan biterse ValueError."""
    room, have, taken = Counter(label_quota), Counter(), Counter()
    seen_notes: set[str] = set()
    out: list[Sampled] = []
    stats = SamplingStats()
    targets = {s.name: s.target for s in subsets}
    label_full_streak: Counter = Counter()
    trimmed: dict[str, int] = {}
    barren = 0
    start = time.perf_counter()
    for seed in seeds:
        if not sum(room.values()):
            break
        unmet = {k for k, m in minimums.items() if have[k] < m}
        if barren >= MAX_BARREN_SEEDS:
            raise ValueError(
                f"{barren} tohum art arda kabulsüz (kalan oda: {dict(room)}, "
                f"red nedenleri: {dict(stats.rejected)})"
            )
        barren += 1
        stats.scanned += 1
        open_labels = frozenset(k for k, v in room.items() if v > 0)
        subset, phase = _pick_subset(seed, subsets, taken, targets, unmet)
        if progress and stats.scanned % PROGRESS_EVERY == 0:
            progress(f"taranan {stats.scanned}, kabul {stats.accepted}, evre {phase}")
        try:
            members = subset.make(seed, open_labels)
        except ValueError as error:
            stats.rejected[f"{REJECT_PRODUCTION}: {error_key(error)}"] += 1
            continue
        labeled = [m.labeled or label_case(m.case, rule_base) for m in members]
        kinds = [problem_kinds(lc) for lc in labeled]
        reason = _reject_reason(members, labeled, kinds, room, seen_notes, unmet)
        if reason:
            stats.rejected[reason] += 1
            if reason == REJECT_LABEL_FULL and phase == PHASE_TARGETS:
                label_full_streak[subset.name] += 1
                if label_full_streak[subset.name] >= TRIM_AFTER_LABEL_FULL:
                    targets[subset.name] = trimmed[subset.name] = taken[subset.name]
            continue
        label_full_streak[subset.name] = 0
        for m, lc, k in zip(members, labeled, kinds, strict=True):
            room[lc.decision.label] -= 1
            have.update(k)
            seen_notes.add(m.case.note_text)
            out.append(Sampled(seed, subset.name, m, lc, k))
        taken[subset.name] += len(members)
        barren = 0
        stats.accepted += len(members)
    stats.seconds = time.perf_counter() - start
    stats.subsets = {
        s.name: {
            "target": s.target,
            "taken": taken[s.name],
            "trimmed_at": trimmed.get(s.name),
        }
        for s in subsets
    }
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


# --- tohum aralıkları ve küme tanımları ---------------------------------------------------

# Why: mühendislik sabiti, tezde belirtilmemiş; kümeler ayrık (§4.3)
SFT_SEEDS = range(1_000_000)
DOGRULAMA_SEEDS = range(1_000_000, 2_000_000)
# Why: K194; sft_ilk'in en büyük tohumu 3010, v2 ondan sonra başlar (sft_ilk ile kesişim 0)
SFT_V2_SEEDS = range(3011, SFT_SEEDS.stop)
GRPO_SEEDS = range(2_000_000, 3_000_000)  # yalnız sabit, dosya yok (K170-5)
TEST_ID_SEEDS = range(3_000_000, 4_000_000)
TEST_OOD_SEEDS = range(4_000_000, 5_000_000)
SEED_RANGES = {
    "sft": SFT_SEEDS,
    "dogrulama": DOGRULAMA_SEEDS,
    "grpo": GRPO_SEEDS,
    "test_id": TEST_ID_SEEDS,
    "test_ood": TEST_OOD_SEEDS,
}

DATASET_VERSION = "faz10-v1"
_VARIANT_TRIES = (
    8  # varyant türü başına en çok deneme (rng her seferinde farklı çıktı verir)
)
_TEST_MINIMUMS = {
    CheckType.LAB: 100,
    CheckType.ALLERGY: 100,
    CheckType.INTERACTION: 100,
}
_NO_TABLE = GeneratorConfig(excluded_styles=frozenset({NoteStyle.TABLE}))
_ONLY_TABLE = GeneratorConfig(
    excluded_styles=frozenset({NoteStyle.PLAIN, NoteStyle.UNITLESS})
)


class SubsetKind(StrEnum):
    NORMAL = "NORMAL"
    HARD = "HARD"
    VARIANT = "VARIANT"  # kaynak normal vaka + türü başına bir ek yazım


@dataclass(frozen=True)
class SubsetSpec:
    name: str
    kind: SubsetKind
    target: int | None  # None = kalan (K176)
    config: GeneratorConfig
    hard_kind: HardCaseType | None = None
    fills: CheckType | None = None


@dataclass(frozen=True)
class SplitSpec:
    name: str
    seeds: range
    size: int
    subsets: tuple[SubsetSpec, ...]
    minimums: dict[CheckType, int] = field(default_factory=dict)
    dataset_version: str = (
        DATASET_VERSION  # kayıt ve manifest değeri (K194: v2 "sft-v2")
    )


@dataclass(frozen=True)
class SplitResult:
    records: list[dict]
    stats: SamplingStats
    spec: SplitSpec


def _spread(total: int, parts: int) -> list[int]:
    base, extra = divmod(total, parts)
    return [base + (i < extra) for i in range(parts)]


def _hard_subsets(
    total: int, config: GeneratorConfig, fills_lab: bool
) -> list[SubsetSpec]:
    return [
        SubsetSpec(
            f"hard:{kind}",
            SubsetKind.HARD,
            n,
            config,
            kind,
            CheckType.LAB
            if fills_lab and kind is HardCaseType.LAB_NEAR_THRESHOLD
            else None,
        )
        for kind, n in zip(HardCaseType, _spread(total, len(HardCaseType)), strict=True)
    ]


def _train_like(
    name: str, seeds: range, size: int, dataset_version: str = DATASET_VERSION
) -> SplitSpec:
    hard = variant = round(size * 0.2)  # K174; kalan (~%60) normal
    subsets = (
        SubsetSpec("normal", SubsetKind.NORMAL, None, _NO_TABLE),
        *_hard_subsets(hard, _NO_TABLE, fills_lab=False),
        SubsetSpec("variant", SubsetKind.VARIANT, variant, _NO_TABLE),
    )
    return SplitSpec(name, seeds, size, subsets, dataset_version=dataset_version)


def _test_id() -> SplitSpec:
    lab = SubsetSpec(
        f"hard:{HardCaseType.LAB_NEAR_THRESHOLD}",
        SubsetKind.HARD,
        0,
        _NO_TABLE,
        HardCaseType.LAB_NEAR_THRESHOLD,
        CheckType.LAB,
    )
    normal = SubsetSpec("normal", SubsetKind.NORMAL, None, _NO_TABLE)
    return SplitSpec("test_id", TEST_ID_SEEDS, 2500, (normal, lab), _TEST_MINIMUMS)


def _test_ood() -> SplitSpec:
    default = GeneratorConfig()
    _, hard, variant = _spread(2500, 3)  # K175; üçüncüsü TABLE normal = kalan
    subsets = (
        SubsetSpec("table", SubsetKind.NORMAL, None, _ONLY_TABLE),
        *_hard_subsets(hard, default, fills_lab=True),
        SubsetSpec("variant", SubsetKind.VARIANT, variant, default),
    )
    return SplitSpec("test_ood", TEST_OOD_SEEDS, 2500, subsets, _TEST_MINIMUMS)


SPLITS = {
    "sft": _train_like("sft", SFT_SEEDS, 600),
    "sft_v2": _train_like("sft", SFT_V2_SEEDS, 1200, "sft-v2"),  # kayıtta split "sft"
    "dogrulama": _train_like("dogrulama", DOGRULAMA_SEEDS, 400),
    # K200: azami doz düzeltmesinden sonra aynı spec; kayıtta split "dogrulama"
    "dogrulama_v2": _train_like("dogrulama", DOGRULAMA_SEEDS, 400, "dogrulama-v2"),
    "test_id": _test_id(),
    "test_ood": _test_ood(),
}


# --- aday üretimi, kayıt, son kapı ---------------------------------------------------------


def _make_variants(
    seed: int,
    source: Case,
    config: GeneratorConfig,
    rule_base: RuleBase,
    resolver: IdentityResolver,
    open_labels: frozenset[DecisionLabel],
) -> list[Member]:
    """Kaynak + türü başına en çok bir varyant; karar (etiket, eksik) kaynakla aynı olmalı.

    # Why: variant_cases türü seçtirmez ve döndürmez; K175 "her türden bir" ve kayıt `variant:<TÜR>` ister"""
    labeled = label_case(source, rule_base)
    expected = labeled.decision
    members = [Member("variant_source", source, None, labeled)]
    if expected.label not in open_labels:
        return members  # grup zaten etiket kotasında reddedilir; varyant üretme
    seen = {source.note_text}
    for kind in VariantKind:
        rng = random.Random(f"variant:{seed}:{kind}")
        for _ in range(_VARIANT_TRIES):
            v = make_variant(source, kind, rng, rule_base, resolver, config)
            if v is None or v.note_text in seen:
                continue
            lv = label_case(v, rule_base)
            d = lv.decision
            if (d.label, d.missing) == (expected.label, expected.missing):
                seen.add(v.note_text)
                members.append(Member(f"variant:{kind}", v, seed, lv))
                break
    if len(members) == 1:
        raise ValueError(
            "ek yazım üretilemedi"
        )  # K177: varyantsız kaynak ek yazım sayılmaz
    return members


def _subset_maker(
    spec: SubsetSpec, rule_base: RuleBase
) -> Callable[[int, frozenset[DecisionLabel]], list[Member]]:
    config = spec.config
    resolver = IdentityResolver(rule_base)
    match spec.kind:
        case SubsetKind.NORMAL:
            return lambda seed, _open: [
                Member("normal", generate_case(seed, config, rule_base), None)
            ]
        case SubsetKind.HARD:
            kind = spec.hard_kind
            return lambda seed, _open: [
                Member(
                    f"hard:{kind}",
                    generate_hard_case(seed, kind, config, rule_base),
                    None,
                )
            ]
        case SubsetKind.VARIANT:
            return lambda seed, open_labels: _make_variants(
                seed,
                generate_case(seed, config, rule_base),
                config,
                rule_base,
                resolver,
                open_labels,
            )


def _record(spec: SplitSpec, s: Sampled) -> dict:
    case = s.member.case
    # Why: gold_reading, reading_target ile aynı (Türkçe takma adlı) JSON'dır
    gold = json.loads(case.gold_reading.model_dump_json())
    Reading.model_validate(gold)
    jsonschema.validate(gold, reading_schema(case.note_text))
    return {
        "split": spec.name,
        "dataset_version": spec.dataset_version,
        "seed": s.seed,
        "case_type": s.member.case_type,
        "source_seed": s.member.source_seed,
        "style": _style_of(case.note_text).value,
        "note_text": case.note_text,
        "gold_reading": gold,
        "decision_label": s.labeled.decision.label.value,
        "problem_kinds": sorted(k.value for k in s.kinds),
        "reading_target": reading_target(case),
        "decision_target": decision_target(s.labeled),
    }


def _check_gates(spec: SplitSpec, sampled: list[Sampled]) -> None:
    """Son kapı: dışlanan stil hiçbir kayıtta yok (K173; OOD tablo alt kümesinde bu yalnız TABLE
    demektir); ek yazım kaynağıyla aynı etiketi taşır (değişmezlik)."""
    excluded = {s.name: s.config.excluded_styles for s in spec.subsets}
    source_label: dict[int, DecisionLabel] = {}
    for s in sampled:
        style = _style_of(s.member.case.note_text)
        if style in excluded[s.subset]:
            raise ValueError(
                f"{spec.name}: tohum {s.seed} ({s.subset}) dışlanan stil {style} yazmış"
            )
        if s.member.case_type == "variant_source":
            source_label[s.seed] = s.labeled.decision.label
    for s in sampled:
        src = s.member.source_seed
        if src is not None and source_label.get(src) != s.labeled.decision.label:
            raise ValueError(
                f"{spec.name}: ek yazım (tohum {s.seed}) kaynağından farklı karar etiketi"
            )


def build_split(
    spec: SplitSpec,
    rule_base: RuleBase,
    progress: Callable[[str], None] | None = None,
) -> SplitResult:
    """Aynı (spec, taban) → aynı kayıtlar (süre hariç). Hata: kota/asgari doldurulamadı, kapı ihlali."""
    subsets = [
        Subset(
            s.name,
            s.target,
            _subset_maker(s, rule_base),
            s.fills,
            int(s.kind is SubsetKind.VARIANT),
        )
        for s in spec.subsets
    ]
    sampled, stats = sample_quota(
        spec.seeds, subsets, label_quotas(spec.size), spec.minimums, rule_base, progress
    )
    _check_gates(spec, sampled)
    return SplitResult([_record(spec, s) for s in sampled], stats, spec)


# --- yazım, manifest, CLI -------------------------------------------------------------------


def jsonl_bytes(records: list[dict]) -> bytes:
    lines = (json.dumps(r, sort_keys=True, ensure_ascii=False) for r in records)
    return ("\n".join(lines) + "\n").encode("utf-8")


def _git_head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def _spec_json(spec: SplitSpec) -> dict:
    return {
        "name": spec.name,
        "size": spec.size,
        "minimums": {str(k): v for k, v in spec.minimums.items()},
        "label_quota": {str(k): v for k, v in label_quotas(spec.size).items()},
        "subsets": [
            {
                "name": s.name,
                "kind": str(s.kind),
                "target": "kalan" if s.target is None else s.target,
                "fills": str(s.fills) if s.fills else None,
                "config": {
                    **{
                        k: v
                        for k, v in asdict(s.config).items()
                        if k != "excluded_styles"
                    },
                    "excluded_styles": sorted(str(x) for x in s.config.excluded_styles),
                },
            }
            for s in spec.subsets
        ],
    }


def build_manifest(
    split: str,
    spec: dict,
    file_bytes: bytes,
    rows: int,
    sampling: SamplingStats | None = None,
    seeds: range | None = None,
    dataset_version: str = DATASET_VERSION,
) -> dict:
    """K170-5 alanları; GRPO havuzu da aynı işlevle (spec = GRPO'nun kendi ayarı) yazılır."""
    seeds = seeds or SEED_RANGES[split]
    return {
        "split": split,
        "dataset_version": dataset_version,
        "seed_range": [seeds.start, seeds.stop],
        "git_commit": _git_head(),
        "kub_sha256": hashlib.sha256(KUB_FILE.read_bytes()).hexdigest(),
        "python_version": sys.version.split()[0],
        "rows": rows,
        "file_sha256": hashlib.sha256(file_bytes).hexdigest(),
        "spec": spec,
        "sampling": None
        if sampling is None
        else {
            "scanned": sampling.scanned,
            "accepted": sampling.accepted,
            "rejected": dict(sorted(sampling.rejected.items())),
            "subsets": {
                k: {**v, "target": "kalan" if v["target"] is None else v["target"]}
                for k, v in sampling.subsets.items()
            },
            "seconds": round(sampling.seconds, 1),  # dosya hash'ine girmez
        },
    }


def _manifest_path(out: Path) -> Path:
    return out.with_suffix(".manifest.json")


def refuse_existing(out: Path) -> None:
    for path in (out, _manifest_path(out)):
        if path.exists():
            raise FileExistsError(
                f"{path} var; üzerine yazılmaz (sil ya da başka yol ver)"
            )


def _write_atomic(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def write_split(result: SplitResult, out: Path) -> Path:
    """`out` JSONL'ini ve yanına `<ad>.manifest.json`'u yazar (önce JSONL; ikisi de tmp → rename);
    var olan dosyanın üzerine yazmaz. Manifest yolunu döndürür."""
    refuse_existing(out)
    data = jsonl_bytes(result.records)
    manifest = build_manifest(
        result.spec.name,
        _spec_json(result.spec),
        data,
        len(result.records),
        result.stats,
        result.spec.seeds,
        result.spec.dataset_version,
    )
    _write_atomic(out, data)
    path = _manifest_path(out)
    text = json.dumps(manifest, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    _write_atomic(path, text.encode("utf-8"))
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=sorted(SPLITS))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    refuse_existing(args.out)  # uzun üretimden önce
    result = build_split(SPLITS[args.split], load_real_rule_base(), print)
    manifest = write_split(result, args.out)
    print(f"{len(result.records)} satır -> {args.out}; manifest {manifest}")


if __name__ == "__main__":
    main()
