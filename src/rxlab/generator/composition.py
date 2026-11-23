"""Test bileşim raporu (10.12) ve test hash dosyası (10.13).

Rapor küme JSONL dosyalarından betikle üretilir (elle sayı yok); aynı girdi → aynı bayt.
CLI: `python -m rxlab.generator.composition --out data/test/v1/test_bilesim.md` ve
`python -m rxlab.generator.composition --hashes data/test/v1/test_hashes.json`.
"""

import argparse
import hashlib
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from rxlab.contracts.enums import CheckType, DecisionLabel
from rxlab.contracts.reading import Reading
from rxlab.generator.dataset import label_quotas
from rxlab.generator.feasibility import KUB_FILE, ROOT, load_real_rule_base
from rxlab.generator.note_generator import GeneratorConfig, generator_ingredients
from rxlab.tools.identity import IdentityResolver
from rxlab.tools.rule_base import RuleBase

DATA = ROOT / "data"
TEST_DIR = DATA / "test" / "v1"
TEST_FILES = {"test_id": "test_id_2500.jsonl", "test_ood": "test_ood_2500.jsonl"}
REPORT_NAME = "test_bilesim.md"
HASHED_FILES = (*TEST_FILES.values(), REPORT_NAME)
# Why: HHR adayı = ağır altın etiket; HHR'nin kendisi modelin etiketine bağlıdır
HHR_CANDIDATE_LABELS = (DecisionLabel.CONTRAINDICATED, DecisionLabel.ADJUST_DOSE)

# Why: tez v0 satır 40-49 ve 179 (T1 tanı↔ilaç, T2 lab↔ilaç, T3 ilaç↔ilaç ve hasta)
LEG_SOURCE = "docs/thesis/thesis_klinik_triyad_v0.md satır 40-49 ve 179"
LEG_OF_CHECK = {
    CheckType.EK4D: "T1",
    CheckType.RENAL: "T2",
    CheckType.LAB: "T2",
    CheckType.ANTIBIOGRAM: "T2",
    CheckType.INTERACTION: "T3",
    CheckType.DUPLICATE_THERAPY: "T3",
    CheckType.PREGNANCY: "T3",
    CheckType.ALLERGY: "T3",
    CheckType.EK4E: "T3",
    CheckType.RISK_SCORE: "T3",
}
UNMAPPED_CHECKS = (CheckType.IDENTITY, CheckType.SCOPE)
UNMAPPED_LABEL = "eşlenmez (okuma/kapsam bulgusu)"


def leg_of(kind: str) -> str:
    check = CheckType(kind)
    return LEG_OF_CHECK.get(check, UNMAPPED_LABEL)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


def _pct(n: int, total: int) -> str:
    return f"{100 * n / total:.1f}%" if total else "-"


def _table(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def _columns(splits: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Kümeler + (iki küme varsa) birleşim sütunu."""
    cols = dict(splits)
    if len(splits) > 1:
        cols["+".join(splits)] = [r for rows in splits.values() for r in rows]
    return cols


def _count_table(title: str, cols: dict[str, list[dict]], keys, values) -> str:
    """Satır = anahtar, sütun = küme; `values(record)` bir vakanın saydığı anahtarları verir."""
    counters = {
        c: Counter(k for r in rows for k in values(r)) for c, rows in cols.items()
    }
    rows = [[k, *(counters[c][k] for c in cols)] for k in keys]
    return f"{title}\n\n" + _table(["", *cols], rows)


def covered_ingredients(
    records: list[dict], rule_base: RuleBase
) -> tuple[set[str], set[str]]:
    """(notta geçen etkenler, bunlardan tek etkenli üründen gelenler); etken = çözülen ürünün tüm etkenleri."""
    resolver = IdentityResolver(rule_base)
    found: set[str] = set()
    solo: set[str] = set()
    for r in records:
        for drug in Reading.model_validate(r["gold_reading"]).drugs:
            ingredients = resolver.resolve(drug).ingredients
            found.update(ingredients)
            if len(ingredients) == 1:
                solo.update(ingredients)
    return found, solo


def render_report(
    splits: dict[str, list[dict]],
    rule_base: RuleBase | None,
    manifests: dict[str, dict],
    kub_file: Path = KUB_FILE,
) -> str:
    cols = _columns(splits)
    labels = [str(x) for x in DecisionLabel]
    parts = [
        "# Test bileşimi\n\nBu dosya `rxlab.generator.composition` ile küme dosyalarından üretilir."
    ]

    parts.append(
        _count_table(
            "## 1. Karar etiketi sayıları",
            cols,
            labels,
            lambda r: [r["decision_label"]],
        )
    )
    quota = sorted({q for n in splits.values() for q in label_quotas(len(n)).values()})
    parts.append(
        "REGULATORY_MISMATCH sayısı küçükse (K171) betimsel okunur; etiket başına kota hedefi: "
        + "/".join(map(str, quota))
        + "."
    )

    hhr_rows = []
    for c, rows in cols.items():
        n = sum(r["decision_label"] in HHR_CANDIDATE_LABELS for r in rows)
        hhr_rows.append([c, len(rows), n, _pct(n, len(rows))])
    parts.append(
        "## 2. CONTRAINDICATED ya da ADJUST_DOSE oranı (HHR adaylığı)\n\n"
        + _table(["Küme", "Vaka", "CONTRAINDICATED+ADJUST_DOSE", "Oran"], hhr_rows)
        + "\n\nHHR (`rxlab.verifier.verifier.is_hazardous_error`) modelin etiketine ve bulgu ağırlığına"
        " bağlıdır; bu oran yalnız altın etiketi ağır olan vakaların payıdır (ham sayım, K171)."
    )

    kind_keys = sorted(
        {k for rows in cols.values() for r in rows for k in r["problem_kinds"]}
    )
    ordered = sorted(kind_keys, key=lambda k: (leg_of(k), k))
    parts.append(
        "## 3. Bulgu türü (sorunlu bulgu) dağılımı\n\n"
        f"T1/T2/T3 eşlemesi: {LEG_SOURCE}. IDENTITY ve SCOPE bir bacağa eşlenmez. "
        "Bir vaka birden çok türde ve bacakta sayılır.\n\n"
        + _count_table(
            "Bacak başına vaka (en az bir sorunlu bulgusu o bacakta)",
            cols,
            sorted({leg_of(k) for k in kind_keys}),
            lambda r: {leg_of(k) for k in r["problem_kinds"]},
        )
        + "\n\n"
        + _count_table(
            "CheckType başına vaka (bacak · tür)",
            cols,
            [f"{leg_of(k)} · {k}" for k in ordered],
            lambda r: [f"{leg_of(k)} · {k}" for k in r["problem_kinds"]],
        )
    )

    sub_keys = sorted({r["case_type"] for rows in cols.values() for r in rows})
    parts.append(
        _count_table(
            "## 4. Alt küme sayıları (case_type)",
            cols,
            sub_keys,
            lambda r: [r["case_type"]],
        )
    )
    style_keys = sorted({r["style"] for rows in cols.values() for r in rows})
    parts.append(
        _count_table("Stil dağılımı", cols, style_keys, lambda r: [r["style"]])
    )

    parts.append("## 5. Kapsanan etken sayısı")
    if rule_base is None:
        parts.append("Kural tabanı verilmedi; etken sayısı hesaplanmadı.")
    else:
        pool, kub = set(generator_ingredients(rule_base)), rule_base.kub_ingredients()
        rows, notes = [], []
        for c, recs in cols.items():
            found, solo = covered_ingredients(recs, rule_base)
            got = found & kub
            extra = got - pool
            rows.append([c, len(got), len(pool), len(kub), len(extra)])
            combo = sorted(extra - solo)
            notes.append(
                f"{c}: havuz dışı {sorted(extra)}; yalnız kombinasyon ürününün ikinci etkeni olarak: {combo}."
            )
        parts.append(
            "Kapsanan = notlardaki ilaçların çözülen ürünlerinin tüm etkenleri, KÜB tabanıyla kesişim "
            "(havuz = üretici tek etkenli ürün çekiyor).\n\n"
            + _table(
                [
                    "Küme",
                    "Kapsanan etken",
                    "Üretici havuzu",
                    "KÜB tabanı",
                    "Havuz dışı kapsanan",
                ],
                rows,
            )
            + "\n\nKapsanan > havuz farkı: kombinasyon ürünlerinin ikinci etkeni havuz dışı kalabilir. "
            + " ".join(notes)
            + "\n\nKapsam sınırı: sonuçlar yalnız kapsanan etkenler için geçerlidir; havuzdan"
            " dışlanan etkenler (K170-6) ve KÜB dışı ilaçlar "
            f"(%{100 * GeneratorConfig().no_kub_drug_share:.0f}) test dışıdır."
        )

    meta = json.loads(kub_file.read_text("utf-8"))["meta"]
    version_rows = [
        ["rule_version_date", meta["rule_version_date"]],
        ["kub.json sha256", sha256_file(kub_file)],
    ]
    for name, m in manifests.items():
        version_rows += [
            [f"{name} üretici commit", m["git_commit"]],
            [f"{name} dataset_version", m["dataset_version"]],
        ]
    parts.append(
        "## 6. Kural tabanı ve üretici sürümü\n\n"
        + _table(["Alan", "Değer"], version_rows)
    )

    sub_rows = []
    for name, m in manifests.items():
        taken = m["sampling"]["subsets"]
        for sub in m["spec"]["subsets"]:
            got = taken[sub["name"]]
            trimmed = got["trimmed_at"]
            sub_rows.append(
                [
                    name,
                    sub["name"],
                    sub["kind"],
                    got["target"],
                    got["taken"],
                    "-" if trimmed is None else f"kısıldı ({trimmed})",
                    sub["config"]["excluded_styles"],
                    sub["fills"],
                ]
            )
    cfg = asdict(GeneratorConfig())
    cfg["excluded_styles"] = sorted(str(s) for s in cfg["excluded_styles"])
    cfg_rows = [[k, v] for k, v in sorted(cfg.items())]
    parts.append(
        "## 7. Üretici ayarları\n\nSabit, tezde belirtilmemiş (K170-2). Varsayılan `GeneratorConfig`;"
        " alt küme ayarı ve sayıları manifestteki `spec.subsets` ve `sampling.subsets`'ten;"
        " hedef `kalan` = kotadan sonra kalan yer.\n\n"
        + _table(["Alan", "Değer"], cfg_rows)
        + "\n\n"
        + _table(
            [
                "Küme",
                "Alt küme",
                "Tür",
                "Hedef",
                "Gerçekleşen",
                "Kısılma",
                "excluded_styles",
                "fills",
            ],
            sub_rows,
        )
        + "\n\nK178: bir alt küme art arda 200 adayı etiket kotası doluluğundan reddedilirse hedefi o"
        " anki sayısına kısılır (`kısıldı (n)` = kısılma anındaki sayı); sapma burada raporlanır."
        " Gerçekleşen hedefi aşabilir: bulgu asgarisi önceliği (`LAB_NEAR_THRESHOLD`, K172) ve"
        " ek yazım grubunun (kaynak + ek yazımlar) bütün alınması (K177); bu bir hata değildir."
    )
    if "test_id" in splits:
        n = Counter(r["case_type"] for r in splits["test_id"])
        parts.append(
            "K172: test ID = normal üretici + lab asgarisi için `LAB_NEAR_THRESHOLD` vakaları: "
            f"normal {n['normal']}, hard:LAB_NEAR_THRESHOLD {n['hard:LAB_NEAR_THRESHOLD']} "
            f"(zor payı {_pct(n['hard:LAB_NEAR_THRESHOLD'], len(splits['test_id']))})."
        )
    return "\n\n".join(parts) + "\n"


def build_report(
    names: list[str], data_dir: Path = TEST_DIR, with_rule_base: bool = True
) -> str:
    splits = {n: load_jsonl(data_dir / TEST_FILES[n]) for n in names}
    manifests = {
        n: json.loads(
            (data_dir / TEST_FILES[n]).with_suffix(".manifest.json").read_text("utf-8")
        )
        for n in names
    }
    return render_report(
        splits, load_real_rule_base() if with_rule_base else None, manifests
    )


def build_hashes(data_dir: Path = TEST_DIR, kub_file: Path = KUB_FILE) -> dict:
    manifests = [
        json.loads((data_dir / f).with_suffix(".manifest.json").read_text("utf-8"))
        for f in TEST_FILES.values()
    ]
    commits = {m["git_commit"] for m in manifests}
    if len(commits) != 1:
        raise ValueError(
            f"test kümeleri farklı üretici commit'leriyle üretilmiş: {sorted(commits)}"
        )
    for f, m in zip(TEST_FILES.values(), manifests):
        if m["file_sha256"] != sha256_file(data_dir / f):
            raise ValueError(f"{f}: manifest file_sha256 dosyayla uyuşmuyor")
        if m["kub_sha256"] != sha256_file(kub_file):
            raise ValueError(f"{f}: manifest kub_sha256 kub.json ile uyuşmuyor")
    return {
        "files": {f: sha256_file(data_dir / f) for f in HASHED_FILES},
        "generator_commit": commits.pop(),
        "kub_sha256": sha256_file(kub_file),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="bileşim Markdown yolu")
    parser.add_argument(
        "--hashes", type=Path, help="test_hashes.json yolu (bileşim dosyası var olmalı)"
    )
    parser.add_argument(
        "--splits", nargs="+", choices=sorted(TEST_FILES), default=list(TEST_FILES)
    )
    args = parser.parse_args()
    if args.out:
        args.out.write_text(build_report(args.splits), encoding="utf-8", newline="\n")
    if args.hashes:
        text = json.dumps(build_hashes(), sort_keys=True, indent=2) + "\n"
        args.hashes.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
