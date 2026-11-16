"""Faz 9.3+9.4 (Kart 1.7.b-c, K8, K70, K120): kök başına esas KÜB seçimi ve metinsiz KÜB listesi.

Kullanım: `python -m rxlab.parsers.kub_primary build|check`; `build` rules/kub/{primary,textless,conflicts}.json
yazar, `check` yeniden üretip birebir karşılaştırır. sources/ güvenilmez veridir; yalnız okunur.
"""

import json
import sys
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from rxlab.parsers.kub_targets import COMBINATION, normalize, path, root

ROOT = Path(__file__).resolve().parents[3]
KUB = ROOT / "sources" / "kub"
OUT_DIR = ROOT / "rules" / "kub"
# Why: üretim deterministik kalsın diye kararın tarihi sabit (kub_scope ile aynı kalıp).
DATE = "2026-11-16"
_MANIFESTS = ("", "_birlesik", "_tum", "_guncel", "_elle")


class TextState(StrEnum):
    TEXT = "text"
    SCANNED = "scanned"
    TRUNCATED = "truncated"
    NOT_PDF = "not_pdf"
    MISSING = "missing"


class Reason(StrEnum):
    TARGET = "target"
    NEWER_OTHER_DOC = "newer_other_doc"
    TARGET_TEXTLESS_OTHER_DOC = "target_textless_other_doc"


@dataclass(frozen=True)
class Doc:
    root: str
    doc_id: str
    firm: str
    product: str
    kub_date: str | None
    state: TextState
    is_target: bool


@dataclass(frozen=True)
class Primary:
    root: str
    doc_id: str
    kub_date: str | None
    firm: str
    product: str
    reason: Reason
    candidates: int
    target_doc_id: str | None


@dataclass(frozen=True)
class Textless:
    root: str
    reason: TextState
    doc_ids: tuple[str, ...]


def _order(doc):
    # Kural: en yeni kub_date; eşitlikte hedef; sonra doc_id alfabetik. Tarihsiz aday en sona gider.
    date = int((doc.kub_date or "0000-00-00").replace("-", ""))
    return (-date, not doc.is_target, doc.doc_id)


def choose_primary(docs):
    """Bir kökün tüm adayları -> Primary (yalnız metinli adaylardan) ya da hiç metinli yoksa Textless."""
    target = next((d for d in docs if d.is_target), None)
    texts = sorted((d for d in docs if d.state is TextState.TEXT), key=_order)
    if not texts:
        reason = (target or min(docs, key=lambda d: d.doc_id)).state
        return Textless(docs[0].root, reason, tuple(sorted(d.doc_id for d in docs)))
    best = texts[0]
    if best.is_target:
        reason = Reason.TARGET
    elif target is not None and target.state is not TextState.TEXT:
        reason = Reason.TARGET_TEXTLESS_OTHER_DOC
    else:
        reason = Reason.NEWER_OTHER_DOC
    return Primary(
        best.root,
        best.doc_id,
        best.kub_date,
        best.firm,
        best.product,
        reason,
        len(texts),
        target.doc_id if target else None,
    )


def _rows(items, combinations, build):
    """Kök ve kombinasyon bölümlerini ayırır; kombinasyon satırında anahtar adı `combination`."""
    out = {"roots": [], "combinations": []}
    for item in sorted(items, key=lambda i: i.root):
        row = build(item)
        if item.root in combinations:
            out["combinations"].append({"combination": row.pop("root"), **row})
        else:
            out["roots"].append(row)
    return out


def _primary_row(p):
    return {**p.__dict__, "reason": p.reason.value}


def _textless_row(t):
    return {"root": t.root, "reason": t.reason.value, "doc_ids": list(t.doc_ids)}


def build_files(docs, combinations, meta=None):
    by_root = {}
    for d in docs:
        by_root.setdefault(d.root, []).append(d)
    chosen = [choose_primary(v) for v in by_root.values()]
    primaries = [c for c in chosen if isinstance(c, Primary)]
    textless = [c for c in chosen if isinstance(c, Textless)]
    conflicts = []
    for pr in sorted(primaries, key=lambda c: c.root):
        texts = sorted(
            (d for d in by_root[pr.root] if d.state is TextState.TEXT), key=_order
        )
        if len({d.firm for d in texts}) > 1:
            conflicts.append(
                {
                    "root": pr.root,
                    "primary_doc_id": pr.doc_id,
                    "candidates": [
                        {"doc_id": d.doc_id, "firm": d.firm, "kub_date": d.kub_date}
                        for d in sorted(texts, key=lambda d: d.doc_id)
                    ],
                    "differences": None,
                }
            )
    meta = {
        **(meta or {}),
        "date": DATE,
        "decisions": ["K8", "K70", "K120"],
    }
    textless_rows = _rows(textless, combinations, _textless_row)
    conflict_rows = _rows(
        [_Keyed(c["root"], c) for c in conflicts], combinations, lambda k: dict(k.row)
    )
    reasons = {}
    for pr in primaries:
        reasons[pr.reason.value] = reasons.get(pr.reason.value, 0) + 1
    return {
        "primary": {
            "meta": {**meta, "reason_counts": dict(sorted(reasons.items()))},
            **_rows(primaries, combinations, _primary_row),
        },
        "textless": {
            "meta": {
                **meta,
                "note": "DEVRET (K120): metinli aday yok; OCR yapılmaz.",
            },
            "count": len(textless),
            **textless_rows,
        },
        "conflicts": {
            "meta": {
                **meta,
                "note": "İskelet: metinli birden çok firma KÜB'ü olan kökler. `differences` kural çıkarımından (9.5) sonra doldurulur.",
            },
            **conflict_rows,
        },
    }


@dataclass(frozen=True)
class _Keyed:
    root: str
    row: dict


def _load(name):
    return json.loads((KUB / name).read_text(encoding="utf-8"))


def _text_states():
    """doc_id -> TextState: metin hattının `_summary.json` işareti ile manifest `downloaded`/`failed`."""
    summary = _load("txt/_summary.json")
    by_file = {n: TextState.TEXT for n in summary["with_text"]}
    by_file |= {n: TextState.SCANNED for n in summary["scanned"]}
    by_file |= {b["file"]: TextState.TRUNCATED for b in summary["broken"]}
    states = {}
    for suffix in _MANIFESTS:
        manifest = _load(f"manifest{suffix}.json")
        for d in manifest["downloaded"]:
            states.setdefault(d["doc_id"], by_file.get(d["file"], TextState.MISSING))
        for f in manifest["failed"]:
            kind = (
                TextState.NOT_PDF if f["reason"] == "not a PDF" else TextState.MISSING
            )
            states.setdefault(f["doc_id"], kind)
    return states


def load_docs():
    """Aday kaynakları: hedef (K70), hedef_tum (katalogun kalanı), hedef_guncel (yeni KÜB), hedef_elle.
    Anahtar: tek etkende kub_targets.root, kombinasyonda normalize(etken). (docs, kombinasyon anahtarları)."""
    hedef = _load("hedef.json")
    target_ids = {r["doc_id"] for r in hedef["root"] + hedef["combination"]}
    states = _text_states()
    scope_keys = {
        r.get("root") or r["combination"] for r in hedef["root"] + hedef["combination"]
    }
    docs, combinations, seen = [], set(), set()
    sources = [
        hedef["root"] + hedef["combination"],
        _load("hedef_tum.json")["root"],
        *(
            _load(f"hedef_{n}.json")[k]
            for n in ("guncel", "elle")
            for k in ("root", "combination")
        ),
    ]
    for r in (r for rows in sources for r in rows):
        ai = normalize(r["active_ingredient"])
        if r["doc_id"] in seen or path(normalize(r["product"])) != "systemic":
            continue
        seen.add(r["doc_id"])
        is_combination = bool(COMBINATION.search(ai))
        # Why: hedef_tum'daki `root` alanı kub_targets.root ile uyumsuz; yalnız hedef, güncel ve elle satırlarının anahtarı güvenilir.
        trusted = r.get("combination") or r.get("root") if "route" in r else None
        key = trusted or (ai if is_combination else root(ai))
        if key not in scope_keys:
            continue  # Why: kapsam K70'in 2.772 hedefidir; hedefi olmayan kök (ör. yalnız topikal) alınmaz.
        if is_combination:
            combinations.add(key)
        docs.append(
            Doc(
                key,
                r["doc_id"],
                r["firm"],
                r["product"],
                r["kub_date"],
                states.get(r["doc_id"], TextState.MISSING),
                r["doc_id"] in target_ids,
            )
        )
    return (
        docs,
        combinations,
        {
            "source": "sources/kub/{hedef,hedef_tum,hedef_guncel,hedef_elle}.json + manifest*.json + txt/_summary.json"
        },
    )


def build_all():
    docs, combinations, meta = load_docs()
    return build_files(docs, combinations, meta)


def _dump(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def main(argv):
    if len(argv) != 2 or argv[1] not in ("build", "check"):
        print(
            "Kullanım: python -m rxlab.parsers.kub_primary build|check", file=sys.stderr
        )
        return 2
    files = {OUT_DIR / f"{n}.json": _dump(d) for n, d in build_all().items()}
    if argv[1] == "build":
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for p, text in files.items():
            p.write_text(text, encoding="utf-8")
        print("yazıldı: " + ", ".join(p.name for p in files))
        return 0
    stale = [
        p.name
        for p, text in files.items()
        if not p.exists() or p.read_text(encoding="utf-8") != text
    ]
    print("FARKLI: " + ", ".join(stale) if stale else "OK: üç dosya birebir aynı")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
