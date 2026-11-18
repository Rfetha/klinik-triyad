"""Kart 1.7.g (K153): kapsamdaki etkenlerin onaylı KÜB kuralını `rules/kub/onayli/`'ya yazar.

Kaynak: ön-dolum belgesi (`on_dolum/_packets.json`'da varsa), yoksa altın belge; ikisi de yoksa hata.
Kaynak dosyalar yalnız okunur. Kullanım: `python -m rxlab.parsers.kub_approved build [--out-dir D]`.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from rxlab.contracts.kub import KubRule, KubTable
from rxlab.contracts.table_meta import TableMeta
from rxlab.text import normalize_name

ROOT = Path(__file__).resolve().parents[3]
SCOPE = ROOT / "rules/kub/scope_k153.json"
PRIMARY = ROOT / "rules/kub/primary.json"
ON_DOLUM = ROOT / "rules/kub/on_dolum"
SCOPE_K162 = ROOT / "rules/kub/scope_k162.json"
ON_DOLUM_K162 = ROOT / "rules/kub/on_dolum_k162"
# Why: K166 partileri onaydan geçtikçe eklenir (a, b, ...); henüz birleştirilmeyenler listede yok
K166_PARTIES = ("k166a", "k166b", "k166c", "k166d")
GOLD = ROOT / "data/gold/human_gold_25.json"
OUT_DIR = ROOT / "rules/kub/onayli"
KUB_FILE = ROOT / "rules/kub/kub.json"


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _hash(document_id: str) -> str:
    return document_id.rsplit("_", 1)[-1]


def select_sources(
    scope, primary, on_dolum_dir: Path, gold, label="on_dolum"
) -> dict[str, tuple[str, str]]:
    """etken → (kaynak, document_id); kaynak `label` (ön-dolum) ya da 'gold'. Bulunamayan etkende ValueError."""
    root_doc = {r["root"]: r["doc_id"] for r in primary["roots"]}
    packets = {
        _hash(p["document_id"]): p["document_id"]
        for p in _load(on_dolum_dir / "_packets.json")
    }
    golds = {_hash(k): k for k in gold["documents"]}
    chosen, missing = {}, []
    for item in scope["items"]:
        etken = item["etken"]
        doc_id = item.get("doc_id_override") or root_doc.get(etken)  # K169-1
        key = _hash(doc_id) if doc_id else None  # K162 doc_id'leri "titck_" önekli
        if key in packets:
            chosen[etken] = (label, packets[key])
        elif key in golds:
            chosen[etken] = ("gold", golds[key])
        else:
            missing.append(f"{etken} (doc_id={doc_id})")
    if missing:
        raise ValueError("kaynak bulunamadı: " + ", ".join(missing))
    return chosen


def _collect(scope_path, primary_path, on_dolum_dir, gold, label):
    """Bir kapsamın (etken → ham kural, etken → (kaynak, doc_id), farklar) üçlüsü."""
    sources = select_sources(
        _load(scope_path), _load(primary_path), on_dolum_dir, gold, label
    )
    rules, diffs = {}, {}
    for etken, (kind, doc_id) in sources.items():
        raw = (
            gold["documents"][doc_id]
            if kind == "gold"
            else _load(on_dolum_dir / f"{doc_id}.json")
        )
        if normalize_name(raw["active_ingredient"]) != normalize_name(etken):
            diffs[etken] = raw["active_ingredient"]
            raw = {**raw, "active_ingredient": etken}  # K159 (2): kapsam etkeni yazılır
        KubRule.model_validate(raw)
        rules[etken] = raw
    return rules, sources, diffs


def _write(out_dir: Path, rules, sources):
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.json"):
        old.unlink()
    for etken, raw in rules.items():
        slug = "_".join(normalize_name(etken).split())
        (out_dir / f"{slug}.json").write_text(
            json.dumps(raw, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
    index = {e: {"source": k, "document_id": d} for e, (k, d) in sources.items()}
    (out_dir / "_sources.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    return index


def build(
    out_dir: Path,
    scope_path=SCOPE,
    primary_path=PRIMARY,
    on_dolum_dir=ON_DOLUM,
    gold_path=GOLD,
    label="on_dolum",
):
    """out_dir'i yeniden üretir; her kural KubRule'dan geçer. Döner: (etken → kaynak, kaynakta active_ingredient'ı farklı olanlar: etken → kaynak adı)."""
    rules, sources, diffs = _collect(
        scope_path, primary_path, on_dolum_dir, _load(gold_path), label
    )
    return _write(out_dir, rules, sources), diffs


def build_all(out_dir: Path, primary_path=PRIMARY, gold_path=GOLD):
    """K153, K162 ve K166 kapsamlarını tek dizine yazar; etken iki kapsamda geçerse ValueError."""
    gold = _load(gold_path)
    rules, sources, diffs = {}, {}, {}
    scopes = [
        (SCOPE, ON_DOLUM, "on_dolum"),
        (SCOPE_K162, ON_DOLUM_K162, "on_dolum_k162"),
        *(
            (
                ROOT / f"rules/kub/scope_{p}.json",
                ROOT / f"rules/kub/on_dolum_{p}",
                f"on_dolum_{p}",
            )
            for p in K166_PARTIES
        ),
    ]
    for scope, on_dolum, label in scopes:
        r, s, d = _collect(scope, primary_path, on_dolum, gold, label)
        if dup := rules.keys() & r.keys():
            raise ValueError(f"etken iki kapsamda: {sorted(dup)}")
        rules |= r
        sources |= s
        diffs |= d
    return _write(out_dir, rules, sources), diffs


def merge(approved_dir: Path = OUT_DIR, gold_path: Path = GOLD) -> KubTable:
    """Onaylı dizini tek KubTable'a birleştirir (RuleBase.load kub_file biçimi).

    Meta (K52): sürüm tarihi onaylı altının tarihidir (kural onayı K153 aynı gün); KÜB'lerin
    kendi tarihi kural alanında null'dır, uydurulmaz. valid_until güncel tabloda boş.
    """
    meta = _load(gold_path)["meta"]
    rules = [
        KubRule.model_validate(_load(f))
        for f in sorted(approved_dir.glob("*.json"))
        if not f.name.startswith("_")
    ]
    return KubTable(
        meta=TableMeta(
            table="KÜB",
            source=f"rules/kub/onayli/ ({len(rules)} etken; K153, K159, K162, K166); sürüm tarihi altın meta'sından",
            rule_version_date=meta["rule_version_date"],
            valid_until=None,
        ),
        rules=rules,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="kub_approved")
    parser.add_argument("command", choices=["build", "merge"])
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args(argv)
    if args.command == "merge":
        table = merge(args.out_dir)
        KUB_FILE.write_text(table.model_dump_json(indent=1) + "\n", encoding="utf-8")
        print(f"{len(table.rules)} kural -> {KUB_FILE}")
        return 0
    index, diffs = build_all(args.out_dir)
    counts = Counter(v["source"] for v in index.values())
    print(
        f"kaynak: {dict(counts)}; dosya: {len(index)} (+ _sources.json) -> {args.out_dir}"
    )
    for etken, ai in diffs.items():
        print(f"FARK active_ingredient: scope={etken!r} kaynak={ai!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
