"""Faz 9.3+9.4 (Kart 1.7.b-c, K8, K70, K120): kök başına esas KÜB seçimi ve metinsiz KÜB listesi.

Kullanım: `python -m rxlab.parsers.kub_primary build|check`; `build` rules/kub/{primary,textless,conflicts}.json
yazar, `check` yeniden üretip birebir karşılaştırır. sources/ güvenilmez veridir; yalnız okunur.
"""

import json
import sys
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path

from rxlab.parsers.kub_scope import INVALID_ROOTS
from rxlab.parsers.kub_targets import (
    COMBINATION,
    identify,
    load_root_overrides,
    load_route_overrides,
    normalize,
    root,
    route_of,
)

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
    group: str | None = (
        None  # kombinasyonda yazım varyantlarını birleştiren anahtar; yoksa root
    )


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


def combination_group(name):
    """Kombinasyonun bileşen kümesi: ayırıcıya göre böl, tuz sözcüklerini `root` ile at, sırala."""
    parts = (root(normalize(c)) for c in COMBINATION.split(normalize(name)))
    return " + ".join(sorted(p for p in parts if p))


def _split(rows, combinations):
    """Kök ve kombinasyon bölümlerini ayırır; kombinasyon satırında anahtar adı `combination`."""
    out = {"roots": [], "combinations": []}
    for row in sorted(rows, key=lambda r: r["root"]):
        if row["root"] in combinations:
            out["combinations"].append({"combination": row.pop("root"), **row})
        else:
            out["roots"].append(row)
    return out


def build_files(docs, combinations, meta=None):
    by_group = {}
    for d in docs:
        by_group.setdefault(d.group or d.root, []).append(d)
    primary_rows, textless_rows, conflict_rows, reasons = [], [], [], {}
    for group, pool in sorted(by_group.items()):
        targets = sorted((d for d in pool if d.is_target), key=lambda d: d.root)
        chosen = [
            choose_primary(
                [replace(d, root=t.root, is_target=d.doc_id == t.doc_id) for d in pool]
            )
            for t in targets
        ]
        for c in chosen:
            if isinstance(c, Textless):
                textless_rows.append(
                    {
                        "root": c.root,
                        "reason": c.reason.value,
                        "doc_ids": list(c.doc_ids),
                    }
                )
                continue
            reasons[c.reason.value] = reasons.get(c.reason.value, 0) + 1
            primary_rows.append(
                {
                    **c.__dict__,
                    "reason": c.reason.value,
                    "invalid_root": c.root in INVALID_ROOTS,
                    **({"group": group} if c.root in combinations else {}),
                }
            )
        texts = sorted((d for d in pool if d.state is TextState.TEXT), key=_order)
        first = next((c for c in chosen if isinstance(c, Primary)), None)
        if (
            first
            and not any(t.root in INVALID_ROOTS for t in targets)
            and len({d.firm for d in texts}) > 1
        ):
            conflict_rows.append(
                {
                    "root": first.root,
                    "targets": [t.root for t in targets],
                    "primary_doc_id": first.doc_id,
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
        "decisions": ["K8", "K65", "K70", "K120", "K124", "K129"],
    }
    return {
        "primary": {
            "meta": {
                **meta,
                "reason_counts": dict(sorted(reasons.items())),
                "note": "Kombinasyonda aday havuzu bileşen kümesi grubudur (`group`); satır yine K70 hedefi başınadır. `invalid_root`: K124/K129 listesi. Kombinasyon gruplamasında esterler aynı etken sayılır (K129 (3), K8); ester ve kuvvet farkı 9.5 çıkarımında çelişki olarak izlenir.",
            },
            **_split(primary_rows, combinations),
        },
        "textless": {
            "meta": {
                **meta,
                "note": "DEVRET (K120): metinli aday yok; OCR yapılmaz.",
            },
            "count": len(textless_rows),
            **_split(textless_rows, combinations),
        },
        "conflicts": {
            "meta": {
                **meta,
                "note": "İskelet: metinli birden çok firma KÜB'ü olan kök/gruplar (kombinasyonda grup başına tek satır, `targets` K70 yazımları). `differences` kural çıkarımından (9.5) sonra doldurulur. invalid_root kökler girmez.",
            },
            **_split(conflict_rows, combinations),
        },
    }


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
    root_overrides, route_overrides = load_root_overrides(), load_route_overrides()
    target_ids = {r["doc_id"] for r in hedef["root"] + hedef["combination"]}
    states = _text_states()
    scope_groups = {r["root"] for r in hedef["root"]} | {
        combination_group(r["combination"]) for r in hedef["combination"]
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
        if (
            r["doc_id"] in seen
            or route_of(r["doc_id"], normalize(r["product"]), route_overrides)
            != "systemic"
        ):
            continue
        seen.add(r["doc_id"])
        kind, derived_key = identify(ai, root_overrides)
        is_combination = kind == "combination"
        # Why: hedef_tum'daki `root` alanı kub_targets.root ile uyumsuz; yalnız hedef, güncel ve elle satırlarının anahtarı güvenilir.
        trusted = (r.get("combination") or r.get("root")) if "route" in r else None
        key = trusted or derived_key
        group = combination_group(key) if is_combination else key
        if group not in scope_groups:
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
                group,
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
