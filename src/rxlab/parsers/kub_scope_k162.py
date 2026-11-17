"""Kart 1.7.g (K162): +50 etkenlik taban genişletme kapsamı; yalnız seçim, kural değeri yok.

Kullanım: `python -m rxlab.parsers.kub_scope_k162` rules/kub/scope_k162.json'u yazar.
"""

import json

from rxlab.parsers.kub_scope_k153 import KUB, _item, _load

OUT = KUB / "scope_k162.json"
TARGET = 50
DATE = "2026-11-17"
# Why: kullanıcı kararı: kural çıkarmayacak infüzyon çözeltisi / takviye kökleri kapsam dışı
NO_RULE_ROOTS = frozenset({"SODYUM KLORUR", "DEKSTROZ", "CINKO"})


def build():
    primary = {r["root"]: r["doc_id"] for r in _load(KUB / "primary.json")["roots"]}
    approved = set(_load(KUB / "onayli" / "_sources.json"))
    textless = {r["root"] for r in _load(KUB / "textless.json")["roots"]}
    scope_roots = sorted(_load(KUB / "scope.json")["roots"], key=lambda r: r["rank"])
    counts = {r["root"]: r["product_count"] for r in scope_roots}
    items, skipped = [], []
    for r in scope_roots:
        if len(items) >= TARGET:
            break
        root = r["root"]
        if not r["in_frequent_list"] or r["invalid_root"] or root in approved:
            continue
        # Why: kombinasyon ve biyolojikler sık listeye girmez (K123); yine de kök esas KÜB'ü
        # ya da metni yoksa sessiz geçilmez, nedeniyle meta'ya yazılır.
        if r["excluded_biologic"]:
            reason = "biologic"
        elif root in NO_RULE_ROOTS:
            reason = "no_rule_expected"
        elif root in textless:
            reason = "textless"
        elif root not in primary:
            reason = "no_primary"
        else:
            item = _item(root, "frequent", [primary[root]], counts, textless)
            if item.get("textless"):
                reason = "textless"
            else:
                items.append(item)
                continue
        skipped.append({"etken": root, "neden": reason, "rank": r["rank"]})
    meta = {
        "karar": "K162",
        "tarih": DATE,
        "kurallar": [
            "onaylı tabandaki etkenler (rules/kub/onayli/_sources.json) hariç",
            "scope.json in_frequent_list kökleri rank (product_count azalan) sırasıyla +50'ye",
            "kural çıkarmayacak çözelti/takviye (NO_RULE_ROOTS), biyolojik, metinsiz (textless) ve esas KÜB'ü olmayan kökler atlanır; skipped'a yazılır",
        ],
        "skipped": skipped,
    }
    return {"meta": meta, "items": items}


if __name__ == "__main__":
    OUT.write_text(
        json.dumps(build(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
