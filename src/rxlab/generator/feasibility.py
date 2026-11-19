"""Veri kümesi fizibilite ölçümü (Faz 10, 10.1): üretici gerçek tabanda neyi, ne kadar üretiyor.

Normal üretici ve 9 zor tür aynı tohum aralığından koşulur; etiket ve bulgu sayımı yalnız
`label_case` çıktısından gelir. Rapor, "Koşu bilgisi ve süre" bölümü (tarih, git commit, komut,
süre) hariç, aynı (tohum, kod, taban) için bayt bayt aynıdır.
"""

import argparse
import hashlib
import random
import re
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from math import ceil
from pathlib import Path

from rxlab.contracts.enums import CheckType, DecisionLabel
from rxlab.generator.hard_case import HardCaseType, generate_hard_case
from rxlab.generator.labeler import LabeledCase, is_problematic, label_case
from rxlab.generator.note_generator import (
    Case,
    GeneratorConfig,
    NoteStyle,
    generate_case,
    kub_drug_name,
)
from rxlab.generator.perturbation import _style_of
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase

ROOT = Path(__file__).resolve().parents[3]
KUB_FILE = ROOT / "rules" / "kub" / "kub.json"

# reports/karar7-test-kotasi.md §1 (296 etken, 2.000 tohum)
KARAR7_SHARES = {
    DecisionLabel.ASK: 32.7,
    DecisionLabel.WARN: 15.9,
    DecisionLabel.DEFER: 14.4,
    DecisionLabel.ADJUST_DOSE: 13.0,
    DecisionLabel.APPROVE: 11.5,
    DecisionLabel.CONTRAINDICATED: 9.9,
    DecisionLabel.REGULATORY_MISMATCH: 2.75,
}
# Kota hedefleri: (ad, kaynak ölçüt, hedef vaka); K170-1, K171
_LABEL_QUOTAS = (("test kotası (K171)", 357), ("SFT kotası (K170-1)", 86))
_FINDING_QUOTA = 100
# bulgu türü -> kotayı doldurabilecek zor tür (None: hard_case'te o bulguya ayrılmış tür yok)
_QUOTA_HARD_SOURCE = {
    CheckType.LAB: HardCaseType.LAB_NEAR_THRESHOLD,
    CheckType.ALLERGY: None,
    CheckType.INTERACTION: HardCaseType.INTERACTING_PAIR,
}
_NOISY_HITS = 10  # bu isabetin altındaki tahmin gürültülüdür
_RUN_INFO_TITLE = "## Koşu bilgisi ve süre"
_NO_HARD_SOURCE = "zor tür yok"
KARAR7_RANGE = range(900000, 902000)
_NUM = r"\d+(?:[.,]\d+)?"
_DOSE_FORMS = (  # `_drug_text` biçimleri; hepsi doz sayısıyla başlar, birleşik desende sıra önceliktir
    ("mg günde N kez", rf"{_NUM} mg günde \d kez"),
    ("gram (NxG gr, N*G gr/gün)", rf"\d[xX*]{_NUM} gr"),
    ("mg NxM", rf"{_NUM} mg \dx1"),
    ("sayı NxM (mg yok)", rf"{_NUM} \dx1"),
    ("yalnız doz mg", rf"{_NUM} mg\b(?! günde| \dx1)"),
)
_DOSE_FORM_PATTERN = re.compile(
    "|".join(f"(?P<f{i}>{p})" for i, (_, p) in enumerate(_DOSE_FORMS))
)


@dataclass(frozen=True)
class CaseStats:
    seed: int
    label: DecisionLabel
    kinds: frozenset[CheckType]  # eylem kümesi yalnız NO_ISSUE olmayan bulgu türleri
    style: NoteStyle
    note_text: str
    ingredients: frozenset[str]
    dose_forms: tuple[str, ...]
    drug_count: int


@dataclass
class Run:
    seed_range: range
    stats: list[CaseStats] = field(default_factory=list)
    errors: Counter = field(
        default_factory=Counter
    )  # değişkensiz hata anahtarı -> sayı
    seconds: float = 0.0

    @property
    def seeds(self) -> int:
        return len(self.seed_range)


def problem_kinds(labeled: LabeledCase) -> frozenset[CheckType]:
    return frozenset(f.check for f in labeled.tool_output.findings if is_problematic(f))


def _dose_forms(note_text: str) -> tuple[str, ...]:
    start = note_text.find("Rp/")
    if start < 0:
        return ()
    return tuple(
        _DOSE_FORMS[int(m.lastgroup[1:])][0]
        for m in _DOSE_FORM_PATTERN.finditer(note_text, start)
    )


def case_stats(
    seed: int, case: Case, rule_base: RuleBase, resolver: IdentityResolver
) -> CaseStats:
    labeled = label_case(case, rule_base)
    kub = rule_base.kub_ingredients()
    ingredients = {
        i
        for d in case.gold_reading.drugs
        for i in resolver.resolve(d).ingredients
        if i in kub
    }
    return CaseStats(
        seed,
        labeled.decision.label,
        problem_kinds(labeled),
        _style_of(case.note_text),
        case.note_text,
        frozenset(ingredients),
        _dose_forms(case.note_text),
        len(case.gold_reading.drugs),
    )


def error_key(error: ValueError) -> str:
    # Why: değişken kısımlar (etken adı öneki "x: ", sayılar, pydantic'in ilk satırdan sonrası) atılır, aynı hata tek anahtar olur
    return re.sub(r"\d+", "N", str(error).splitlines()[0].split(": ", 1)[-1])


def run_seeds(make_case, seeds: range, rule_base: RuleBase) -> Run:
    """`make_case(seed) -> Case`; yalnız üretim ValueError'ı (pydantic dahil) sayılır, etiketleme hatası yükselir."""
    run = Run(seeds)
    resolver = IdentityResolver(rule_base)
    start = time.perf_counter()
    for seed in seeds:
        try:
            case = make_case(seed)
        except ValueError as error:
            run.errors[error_key(error)] += 1
            continue
        run.stats.append(case_stats(seed, case, rule_base, resolver))
    run.seconds = time.perf_counter() - start
    return run


def run_normal(seeds: range, rule_base: RuleBase) -> Run:
    config = GeneratorConfig()
    return run_seeds(lambda s: generate_case(s, config, rule_base), seeds, rule_base)


def run_hard(kind: HardCaseType, seeds: range, rule_base: RuleBase) -> Run:
    config = GeneratorConfig()
    return run_seeds(
        lambda s: generate_hard_case(s, kind, config, rule_base), seeds, rule_base
    )


def nameless_ingredients(rule_base: RuleBase) -> list[str]:
    """`kub_drug_name` 20 denemede de None dönen etkenler.

    Her etken için ayrı tohumlu 20 deneme yapılır; `hard_case._drug` ise çağıranın paylaşımlı
    rng'siyle 20 kez dener, yani bu liste onun hata nedeninin yaklaşık bir göstergesidir."""
    resolver = IdentityResolver(rule_base)
    return [
        ingredient
        for ingredient in sorted(rule_base.kub_ingredients())
        if not any(
            kub_drug_name(
                ingredient, rule_base, resolver, random.Random(f"feas:{ingredient}:{i}")
            )
            for i in range(20)
        )
    ]


def expected_seeds(quota: int, hits: int, seeds: int) -> int | None:
    """Kotaya ulaşmak için beklenen tohum sayısı; hits == 0 ise ölçülemez (None)."""
    return ceil(quota * seeds / hits) if hits else None


# --- rapor ------------------------------------------------------------------------------------


def _pct(part: int, whole: int) -> str:
    return f"%{100 * part / whole:.2f}".replace(".", ",") if whole else "-"


def _table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def _karar7_comparison(run: Run, labels: Counter) -> str:
    seeds = run.seed_range
    if not (seeds.start <= KARAR7_RANGE.start and seeds.stop >= KARAR7_RANGE.stop):
        return "Karar7 aralığı (900000-901999) ölçülen aralığın dışında, kıyas yok."
    n = len(run.stats)
    rows = [
        [label.value, f"%{old:.2f}".replace(".", ","), _pct(labels[label], n),
         f"{100 * labels[label] / n - old:+.2f}".replace(".", ",")]
        for label, old in KARAR7_SHARES.items()
    ]  # fmt: skip
    extra = seeds.stop - KARAR7_RANGE.stop
    note = (
        f"Aynı aralık değil: ölçülen {seeds.start}-{seeds.stop - 1}, karar7'nin 2.000 tohumunu "
        f"kapsıyor, {extra} tohum fazla." if seeds != KARAR7_RANGE else "Aynı aralık."
    )  # fmt: skip
    return (
        f"Karar7 raporuyla karşılaştırma (karar7: 2.000 tohum, 900000-901999). {note} Fark puan:\n\n"
        + _table(["Etiket", "Karar7", "Şimdi", "Fark (puan)"], rows)
    )


def _label_section(run: Run) -> str:
    n = len(run.stats)
    labels = Counter(s.label for s in run.stats)
    rows = [
        [label.value, labels[label], _pct(labels[label], n)] for label in DecisionLabel
    ]
    return (
        f"## 1. Normal üretici: etiket dağılımı\n\n"
        f"Tohum {run.seeds}, hata {sum(run.errors.values())}"
        f"{' ' + str(dict(run.errors)) if run.errors else ''}, "
        f"vaka {n}, tekil note_text {len({s.note_text for s in run.stats})}.\n\n"
        + _table(["Etiket", "Vaka", "Pay"], rows)
        + "\n\n"
        + _karar7_comparison(run, labels)
    )


def _kinds_section(run: Run) -> str:
    n = len(run.stats)
    kinds = Counter(k for s in run.stats for k in s.kinds)
    rows = [[k.value, kinds[k], _pct(kinds[k], n)] for k in CheckType]
    return (
        "## 2. Sorunlu bulgu türü başına vaka payı (normal üretici)\n\n"
        "Sorunlu: bulgunun eylem kümesi yalnız NO_ISSUE değil. Bir vaka birden çok türde sayılır.\n\n"
        + _table(["Bulgu türü", "Vaka", "Pay"], rows)
        + "\n\nT1/T2/T3/alerji/EK-4 gruplaması: eşleme kodda yok "
        "(`docs/thesis/mapping.md` §2.3 yalnız `CheckType` adlarını çevirir; kodda yalnız "
        "`REGULATORY_CHECKS` = EK4D, EK4E vardır). Türler yukarıda olduğu gibi raporlandı."
    )


def _style_section(run: Run) -> str:
    labels = list(DecisionLabel)
    rows = []
    for style in NoteStyle:
        group = [s for s in run.stats if s.style is style]
        counts = Counter(s.label for s in group)
        rows.append([style.value, len(group), *(counts[label] for label in labels)])
    forms = Counter(f for s in run.stats for f in s.dose_forms)
    classified = sum(forms.values())
    total = sum(s.drug_count for s in run.stats)
    form_rows = [[name, c, _pct(c, total)] for name, c in sorted(forms.items())]
    form_rows.append(
        [
            "sınıflanamayan (dozsuz ya da desen dışı)",
            total - classified,
            _pct(total - classified, total),
        ]
    )
    return (
        "## 3. NoteStyle ve doz yazım biçimi (normal üretici)\n\n"
        "Stil, not metninden `perturbation._style_of` ile geri okunur (Case stili saklamaz).\n\n"
        + _table(["Stil", "Vaka", *(label.value for label in labels)], rows)
        + "\n\nDoz yazım biçimi (ilaç başına, `_drug_text` rng ile seçer; not metninden desenle sınıflandı; "
        f"pay paydası = sınıflanan + sınıflanamayan = {total} ilaç):\n\n"
        + _table(["Biçim", "İlaç", "Pay"], form_rows)
    )


def _ingredient_section(run: Run, rule_base: RuleBase) -> str:
    base = rule_base.kub_ingredients()
    seen = set().union(*(s.ingredients for s in run.stats)) if run.stats else set()
    nameless = nameless_ingredients(rule_base)
    return (
        "## 4. Etken kapsamı (normal üretici)\n\n"
        f"- Tabandaki etken: {len(base)}\n"
        f"- Vakalarda geçen tekil etken (efektif etken): {len(seen)}\n"
        f"- Hiç üretilmeyen etken: {len(base - seen)}\n"
        f"- `kub_drug_name` 20 denemede None dönen etken: {len(nameless)}: "
        f"{', '.join(nameless) or '-'}"
    )


def _hard_section(hard: dict[HardCaseType, Run]) -> str:
    rows = []
    for kind, run in hard.items():
        n, errors = len(run.stats), sum(run.errors.values())
        labels = Counter(s.label for s in run.stats)
        lab = sum(CheckType.LAB in s.kinds for s in run.stats)
        rows.append(
            [kind.value, run.seeds, errors, _pct(errors, run.seeds),
             "; ".join(f"{k} → {c}" for k, c in sorted(run.errors.items())) or "-",
             _pct(lab, n),
             *(labels[label] for label in DecisionLabel)]
        )  # fmt: skip
    return "## 5. Zor türler\n\n" + _table(
        ["Tür", "Tohum", "Hata", "Hata oranı", "Hata türü", "LAB payı (başarılı)",
         *(label.value for label in DecisionLabel)],
        rows,
    )  # fmt: skip


@dataclass(frozen=True)
class CostRow:
    target: str
    source: str
    quota: int
    hits: int | None  # None: kaynak yok
    seeds: int | None

    @property
    def expected(self) -> int | None:
        if self.hits is None or self.seeds is None:
            return None
        return expected_seeds(self.quota, self.hits, self.seeds)


def cost_rows(normal: Run, hard: dict[HardCaseType, Run]) -> list[CostRow]:
    labels = Counter(s.label for s in normal.stats)
    rows = [
        CostRow(f"REGULATORY_MISMATCH, {name}", "normal", quota,
                labels[DecisionLabel.REGULATORY_MISMATCH], normal.seeds)
        for name, quota in _LABEL_QUOTAS
    ]  # fmt: skip
    for check, hard_kind in _QUOTA_HARD_SOURCE.items():
        target = f"{check.value} bulgusu"
        count = sum(check in s.kinds for s in normal.stats)
        rows.append(CostRow(target, "normal", _FINDING_QUOTA, count, normal.seeds))
        if hard_kind is None:
            rows.append(CostRow(target, _NO_HARD_SOURCE, _FINDING_QUOTA, None, None))
            continue
        run = hard[hard_kind]
        count = sum(check in s.kinds for s in run.stats)
        rows.append(CostRow(target, hard_kind.value, _FINDING_QUOTA, count, run.seeds))
    return rows


def _expected_text(row: CostRow) -> str:
    if row.seeds is None:
        return _NO_HARD_SOURCE
    if row.expected is None:
        return f"ölçülemedi (0/{row.seeds})"
    noisy = " (gürültülü tahmin)" if row.hits < _NOISY_HITS else ""
    return f"{row.expected}{noisy}"


def _cost_section(rows: list[CostRow]) -> str:
    return (
        "## 6. Kota maliyeti (beklenen tohum)\n\n"
        "Beklenen tohum = hedef × tohum / isabet; isabet 0 ise ölçülemez. Zor türde oran "
        "hata veren tohumlar dahil tohum başınadır. Normal ve zor örneklem büyüklükleri farklıdır "
        f"(tabloda isabet/tohum yazılı); isabet < {_NOISY_HITS} ise tahmin gürültülüdür. "
        "Süre karşılığı \"Koşu bilgisi ve süre\" bölümünde.\n\n"
        + _table(
            ["Hedef", "Kaynak", "Hedef vaka", "İsabet / tohum", "Beklenen tohum"],
            [
                [r.target, r.source, r.quota,
                 "-" if r.seeds is None else f"{r.hits}/{r.seeds}", _expected_text(r)]
                for r in rows
            ],
        )
    )  # fmt: skip


def _fmt_duration(seconds: float) -> str:
    return f"{seconds / 60:.1f} dk" if seconds >= 120 else f"{seconds:.0f} sn"


def _per_seed(run: Run) -> float:
    return run.seconds / run.seeds if run.seeds else 0.0


def _run_info_section(
    normal: Run, hard: dict[HardCaseType, Run], rows: list[CostRow], run_info: str
) -> str:
    per_seed = {"normal": _per_seed(normal)}
    per_seed |= {k.value: _per_seed(r) for k, r in hard.items()}
    unit_rows = [["normal", normal.seeds, f"{per_seed['normal']:.3f}"]] + [
        [k.value, r.seeds, f"{per_seed[k.value]:.3f}"] for k, r in hard.items()
    ]
    cost = []
    for r in rows:
        if r.seeds is None:
            duration = _NO_HARD_SOURCE
        elif r.expected is None:
            duration = "ölçülemedi"
        else:
            duration = _fmt_duration(r.expected * per_seed[r.source])
        cost.append([r.target, r.source, duration])
    return (
        f"{_RUN_INFO_TITLE}\n\nBu bölüm koşudan koşuya değişir; rapordaki başka hiçbir sayı değişmez.\n\n"
        f"{run_info}\n\n"
        "Tohum başına ortalama (üretim + etiketleme + istatistik), sn:\n\n"
        + _table(["Kaynak", "Tohum", "sn/tohum"], unit_rows)
        + "\n\nKota için beklenen süre (beklenen tohum × sn/tohum):\n\n"
        + _table(["Hedef", "Kaynak", "Süre"], cost)
    )


def _git_head() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def build_report(
    normal: Run,
    hard: dict[HardCaseType, Run],
    rule_base: RuleBase,
    header: str,
    run_info: str,
) -> str:
    rows = cost_rows(normal, hard)
    sections = [
        header,
        _label_section(normal),
        _kinds_section(normal),
        _style_section(normal),
        _ingredient_section(normal, rule_base),
        _hard_section(hard),
        _cost_section(rows),
        _run_info_section(normal, hard, rows, run_info),
    ]
    return "\n\n".join(sections) + "\n"


def _header(start: int, count: int, hard_count: int) -> str:
    kub_hash = hashlib.sha256(KUB_FILE.read_bytes()).hexdigest()
    return (
        "# Veri kümesi fizibilite ölçümü (Faz 10, 10.1)\n\n"
        f"- Normal tohum aralığı: {start}-{start + count - 1} ({count}); "
        f"zor tür tohum aralığı: {start}-{start + hard_count - 1} ({hard_count}, tür başına)\n"
        f"- kub.json sha256: {kub_hash}\n"
        "- Ayar: varsayılan `GeneratorConfig`; gerçek taban (`rules/kub/kub.json`)"
    )


def _run_info() -> str:
    return (
        f"- Tarih: {date.today().isoformat()}\n"
        f"- Git commit: {_git_head()}\n"
        f"- Komut: `uv run python -m rxlab.generator.feasibility {' '.join(sys.argv[1:])}`"
    )


def load_real_rule_base() -> RuleBase:
    return RuleBase.load(
        ROOT / "rules",
        KUB_FILE,
        ROOT / "rules" / "drug_class_ingredient.json",
        ROOT / "data" / "drug_identity.json",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--hard-count", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rule_base = load_real_rule_base()
    normal = run_normal(range(args.start, args.start + args.count), rule_base)
    hard_seeds = range(args.start, args.start + args.hard_count)
    hard = {kind: run_hard(kind, hard_seeds, rule_base) for kind in HardCaseType}
    report = build_report(
        normal,
        hard,
        rule_base,
        _header(args.start, args.count, args.hard_count),
        _run_info(),
    )
    args.out.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
