"""Kart 1.7.g (K166): +200 etken için 50'lik parti kapsamı; yalnız seçim, kural değeri yok.

Kullanım: `python -m rxlab.parsers.kub_scope_batch k166a [k166b ...]` sırayla
rules/kub/scope_<ad>.json yazar; her parti onaylı tabanı ve önceki partileri hariç tutar.
"""

import json
import re
import sys

from rxlab.parsers.kub_scope_k153 import KUB, _item, _load

TARGET = 50
DATE = "2026-11-17"
# Why: K166: kural çıkarmayacak çözelti, elektrolit, vitamin/mineral takviyesi, kontrast madde
NO_RULE_ROOTS = frozenset(
    {
        "SODYUM KLORUR", "DEKSTROZ", "DEKSTROZ ANHIDRAT", "CINKO", "POTASYUM KLORUR",
        "SODYUM BIKARBONAT", "MAGNEZYUM SULFAT HEPTAHIDRAT", "KALSIYUM ASETAT",
        "MANNITOL", "FOLIK ASIT", "ASKORBIK ASIT", "NIKOTINIK ASIT", "BENFOTIAMIN",
        "DEMIR III HIDROKSIT POLIMALTOZ KOMPLEKSI", "FERRIK HIDROKSIT SUKROZ KOMPLEKSI",
        "GADOBUTROL", "GADOTERAT", "IYOHEKSOL", "IOHEKSOL", "IOVERSOL", "IOPROMID",
        "IOMEPROL",
        # biyolojik ama K123 ATC önekinde yok (B03XA) ya da yazım farklı (IMMUNGLOBULINI)
        "DARBEPOETIN ALFA", "METOKSI POLIETILEN GLIKOL-EPOETIN BETA", "INSAN NORMAL IMMUNGLOBULINI",
    }
)  # fmt: skip
# shortcut: elle derlenmiş liste (başka partideki/onaylı tabandaki etkenin tuz ya da yazım kopyası), tuz adı
# normalizasyonu yok; yeni parti yeni kopya üretirse buraya eklenir.
DUPLICATE_SALT_ROOTS = frozenset(
    {"KLOPIDOGREL BISULFAT", "SUNITINIB", "ESSITALOPRAM OKZALAT"}
)
# Why: K75 tek etken; kombinasyon ürünü kökü ayırıcı taşır (K165 ayırıcıları)
_COMBINATION = re.compile(r",|\+|/|- | VE ")


def _skip_reason(r, primary, textless):
    if r["excluded_biologic"]:
        return "biologic"
    if r["root"] in NO_RULE_ROOTS:
        return "no_rule_expected"
    if r["root"] in DUPLICATE_SALT_ROOTS:
        return "duplicate_salt"
    if _COMBINATION.search(r["root"]):
        return "combination"
    if r["root"] in textless:
        return "textless"
    if r["root"] not in primary:
        return "no_primary"
    return None


def build(name, target, exclude):
    primary = {r["root"]: r["doc_id"] for r in _load(KUB / "primary.json")["roots"]}
    textless = {r["root"] for r in _load(KUB / "textless.json")["roots"]}
    roots = sorted(_load(KUB / "scope.json")["roots"], key=lambda r: r["rank"])
    counts = {r["root"]: r["product_count"] for r in roots}
    candidates = [
        r for r in roots if not r["invalid_root"] and r["root"] not in exclude
    ]
    # Why: sık liste önce (K162), tükenince kalan kökler rank sırasıyla (K119 vekili)
    queue = [(r, "frequent") for r in candidates if r["in_frequent_list"]] + [
        (r, "rank_fill") for r in candidates if not r["in_frequent_list"]
    ]
    items, skipped = [], []
    for r, reason in queue:
        if len(items) >= target:
            break
        skip = _skip_reason(r, primary, textless)
        if not skip:
            item = _item(r["root"], reason, [primary[r["root"]]], counts, textless)
            skip = "textless" if item.get("textless") else None
        if skip:
            skipped.append({"etken": r["root"], "neden": skip, "rank": r["rank"]})
        else:
            items.append(item)
    meta = {
        "karar": "K166",
        "parti": name,
        "tarih": DATE,
        "kurallar": [
            "onaylı tabandaki (rules/kub/onayli/_sources.json) ve önceki partilerdeki etkenler hariç",
            "scope.json in_frequent_list kökleri rank sırasıyla; tükenince kalan kökler (rank_fill) rank sırasıyla",
            "biyolojik, NO_RULE_ROOTS, kombinasyon, metinsiz ve esas KÜB'ü olmayan kökler atlanır; skipped'a yazılır",
        ],
        "skipped": skipped,
    }
    return {"meta": meta, "items": items}


if __name__ == "__main__":
    taken = set(_load(KUB / "onayli" / "_sources.json"))
    for name in sys.argv[1:]:
        scope = build(name, TARGET, taken)
        taken |= {i["etken"] for i in scope["items"]}
        (KUB / f"scope_{name}.json").write_text(
            json.dumps(scope, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
