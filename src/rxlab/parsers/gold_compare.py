"""Kart 1.6.f: insan altın tablosunun böbrek alanları ile P18 ikinci okumasının uyum tablosu.

P18 ikinci okuması LLM okumasıdır (R9); çıktı doğruluk değil, uyum bilgisidir.
Kullanım: `uv run python -m rxlab.parsers.gold_compare [altın.json] [--out yol]`.
"""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from rxlab.contracts.kub import FindingAction, KubRule
from rxlab.parsers.gold_selection import OKUMA, OUT_DIR, SELECTION_PATH

DEFAULT_OUT = OUT_DIR / "p18_comparison.md"
FIELDS = ("tur", "kontr", "azalt", "azalt_maks", "normal", "birim")
COMPARED = FIELDS[1:]
BANNER = (
    "P18 ikinci okuması LLM okumasıdır (R9); bu tablo doğruluk değil, uyum bilgisidir. "
    "Eşleme K145: azalt = DOSE_LIMIT (yoksa WARN) bantlarının en büyük upper'ı; "
    "altın P18'den tam 1 büyükse 'yön farkı' (yarı açık bant, K140-7)."
)
EQUAL, DIFFERENT, DIRECTION, BOTH_EMPTY, UNCOMPARABLE, CONTEXT = (
    "eşit",
    "farklı",
    "yön farkı",
    "ikisi de boş",
    "karşılaştırılamaz",
    "bağlam",
)


@dataclass(frozen=True)
class Row:
    document_id: str
    field: str
    gold: object
    p18: object
    outcome: str
    note: str = ""


def _gold_values(rule: KubRule) -> tuple[dict, str]:
    """Altın değerleri ve (varsa) kontr hücresinin karşılaştırılamama notu."""
    contra = [b for b in rule.bands if b.action == FindingAction.CONTRAINDICATED]
    lower_none = [b for b in contra if b.lower is None]
    if len(lower_none) > 1:
        raise ValueError(
            f"{rule.active_ingredient}: birden çok alt-sınırsız CONTRAINDICATED bant"
        )
    note = ""
    if any(b.lower is not None for b in contra):
        note = "yukarı yönlü kontrendikasyon bandı var; P18'de karşılığı yok"
    limits = [b for b in rule.bands if b.action == FindingAction.DOSE_LIMIT]
    pool = limits or [b for b in rule.bands if b.action == FindingAction.WARN]
    uppers = [b.upper for b in pool if b.upper is not None]
    return {
        "kontr": lower_none[0].upper if lower_none else None,
        "azalt": max(uppers) if uppers else None,
        "azalt_maks": sorted((b.max_mg_per_day for b in limits), reverse=True),
        "normal": rule.normal_max_mg_per_day,
        "birim": rule.measure.value if rule.measure else None,
    }, note


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _normalize(field: str, value):
    """Karşılaştırma biçimi; eşlenemeyen tür için ValueError."""
    if field == "azalt_maks":
        if not isinstance(value, list) or not all(_is_num(v) for v in value):
            raise ValueError(value)
        return [float(v) for v in value]
    if field == "birim":
        if value is not None and not isinstance(value, str):
            raise ValueError(value)
        return value
    if value is not None and not _is_num(value):
        raise ValueError(value)
    return None if value is None else float(value)


def _outcome(field: str, gold, p18) -> str:
    try:
        g, p = _normalize(field, gold), _normalize(field, p18)
    except ValueError:
        return UNCOMPARABLE
    if g in (None, []) and p in (None, []):
        return BOTH_EMPTY
    if field in ("kontr", "azalt") and g is not None and p is not None and g == p + 1:
        return DIRECTION
    return EQUAL if g == p else DIFFERENT


def compare(gold: dict, p18: dict, ids: list[str]) -> list[Row]:
    rows = []
    for doc in ids:
        if doc not in gold or doc not in p18:
            where = "altın tabloda" if doc not in gold else "P18 okumasında"
            raise KeyError(f"{doc}: {where} yok")
        values, contra_note = _gold_values(gold[doc])
        reading = p18[doc]
        rows.append(Row(doc, "tur", None, reading.get("tur"), CONTEXT))
        for field in COMPARED:
            g, p = values[field], reading.get(field)
            if field == "kontr" and contra_note:
                rows.append(Row(doc, field, g, p, UNCOMPARABLE, contra_note))
            else:
                rows.append(Row(doc, field, g, p, _outcome(field, g, p)))
    return rows


def _cell(row: Row) -> str:
    if row.outcome in (EQUAL, BOTH_EMPTY):
        return f"{row.gold} ✓" if row.gold not in (None, []) else "-"
    show = lambda v: "-" if v is None else v
    return f"{show(row.gold)} / {show(row.p18)}"


def render_markdown(rows: list[Row]) -> str:
    docs = list(dict.fromkeys(r.document_id for r in rows))
    by = {(r.document_id, r.field): r for r in rows}
    lines = [
        BANNER,
        "",
        "Hücre: eşitse `değer ✓`, boşsa `-`, aksi halde `altın / P18`.",
        "",
        "| belge | " + " | ".join(FIELDS) + " |",
        "|" + "---|" * (len(FIELDS) + 1),
    ]
    for d in docs:
        cells = [by[(d, "tur")].p18 or "-"] + [_cell(by[(d, f)]) for f in COMPARED]
        lines.append(f"| {d} | " + " | ".join(str(c) for c in cells) + " |")
    lines += ["", "Alan başına sayılar:", ""]
    for f in COMPARED:
        n = {
            o: sum(1 for d in docs if by[(d, f)].outcome == o)
            for o in (EQUAL, DIFFERENT, DIRECTION, BOTH_EMPTY, UNCOMPARABLE)
        }
        lines.append(
            f"- {f}: eşit {n[EQUAL]}, farklı {n[DIFFERENT]}, yön farkı {n[DIRECTION]}, "
            f"ikisi de boş {n[BOTH_EMPTY]}, karşılaştırılamaz {n[UNCOMPARABLE]}"
        )
    notes = [f"- {r.document_id} {r.field}: {r.note}" for r in rows if r.note]
    if notes:
        lines += ["", "Notlar:", "", *notes]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "gold", nargs="?", type=Path, default=OUT_DIR / "human_gold_25.json"
    )
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    raw = json.loads(args.gold.read_text(encoding="utf-8"))["documents"]
    gold = {k: KubRule.model_validate(v) for k, v in raw.items()}
    sel = json.loads(SELECTION_PATH.read_text(encoding="utf-8"))
    ids = [e["document_id"] for e in sel["p18_documents"] + sel["random_documents"]]
    p18 = json.loads(OKUMA.read_text(encoding="utf-8"))
    md = render_markdown(compare(gold, p18, ids))
    args.out.write_text(md, encoding="utf-8")
    print(f"{args.out} yazıldı ({len(ids)} belge)")


if __name__ == "__main__":
    main()
