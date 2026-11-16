"""K64 örneklemi: KÜB'üne ulaşılan "tutarlı" ürünlerden 100'lük rastgele örneklem ve "KÜB farklı" listesi.

Kullanım: `uv run python -m rxlab.parsers.kub_sampling` -> reports/2.8-kub-sampling.{json,md}.
Evren: KÜB öncesi "tutarlı" ürünlerden kendi KÜB'üne ulaşılanlar (K64'ün "tutarlı ürünlerden" evreninden dardır).
"""

import json
import math
import random
import sys
from pathlib import Path

from rxlab.parsers.drug_consistency import (
    _titck_ingredients,
    ingredient_dictionary,
    verdict,
)
from rxlab.parsers.kub_evidence import KubSource
from rxlab.parsers.titck_match import titck_index

SEED = 20261114
SIZE = 100
Z = 1.96  # %95 Wilson

# Elle sınıflama (tur 5: "KÜB farklı" 18 ürünün Bölüm 2 metniyle okunması), barkod -> sınıf.
GENUINE_ERROR, PARSER, NORMALIZATION = (
    "real_ingredient_error",
    "parser_error",
    "normalization",
)
MANUAL_CLASS = {
    8697927091604: GENUINE_ERROR,  # AIRCOMB: levosetirizin / desloratadin
    8699680092218: GENUINE_ERROR,  # FAMTREC: KÜB ibuprofen+famotidin
    8699591090112: GENUINE_ERROR,  # ASEKET: parasetamol+kafein / parasetamol+deksketoprofen
    8697927094261: GENUINE_ERROR,  # DEXPADU
    8699570570147: GENUINE_ERROR,  # A-FERIN PLUS
    8699593950209: PARSER,  # BYANNLI: cümle artığı
    8682983334048: PARSER,  # CONTRA-K: "granül"
    8681026050969: PARSER,  # DROSPERA: "biri"
    8697621220638: PARSER,  # PICOPREP: "hafif magnezyum oksit" -> "hafif oksit"
    8699828090670: NORMALIZATION,  # DECAVIT: genel ad
    8699262090649: NORMALIZATION,  # IRDAPIN: KÜB yazım hatası "amlodopin"
    8699552090489: NORMALIZATION,  # COVERSYL PLUS: tert-butilamin
    8699228090096: NORMALIZATION,  # SEVIKAR: medoksomil
    8699525098238: NORMALIZATION,  # REVOPAG: olamin / seskietanolamin
    8699525096791: NORMALIZATION,  # REVOPAG
    8699552010630: NORMALIZATION,  # COVERAM: arjinin
    8697637750143: NORMALIZATION,  # TURKTIPSAN: epinefrin / adrenalin
    8699559210040: NORMALIZATION,  # PURINOL: hippurat / anhidrometilensitrat
}
# Aday işaretleri (inceleme tur 6 bulgu 4); elle sınıflama DEĞİL, yalnız okunacak liste.
CANDIDATE_ATC = {
    "N02BE51": "kafein kalıbı (parasetamol+kafein)",
    "R03DC53": "levosetirizin / desloratadin",
}
CANDIDATE_NAME = (
    "AXIVOL PLUS",
    "DOPADEX SR",
    "ARTROPAN",
    "CAFERGOT",
    "IBUCOLD C",
    "COLDAWAY C",
    "FOSEMAZON",
    "TESROJECT",
)


def wilson(k: int, n: int) -> tuple[float, float]:
    p = k / n
    denominator = 1 + Z**2 / n
    center = (p + Z**2 / (2 * n)) / denominator
    half_width = Z * math.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / denominator
    return center - half_width, center + half_width


def _candidate(product: dict) -> str:
    name = " ".join(product["name"].split())
    reasons = [CANDIDATE_ATC[product["atc"]]] if product["atc"] in CANDIDATE_ATC else []
    reasons += [f"tek tek sayılan ({o})" for o in CANDIDATE_NAME if name.startswith(o)]
    return "; ".join(reasons)


def generate() -> dict:
    identity = json.loads(
        Path("rules/archive/drug_ilaclardb_raw.json").read_text(encoding="utf-8")
    )
    who = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))
    names = who["names"]
    items = json.loads(
        Path("sources/kub/titck_liste/liste.json").read_text(encoding="utf-8")
    )["data"]
    index, dictionary = titck_index(items), ingredient_dictionary(names)
    kub_dir = Path("sources/kub")
    kub = KubSource(
        [
            kub_dir / f"{a}.json"
            for a in ("manifest", "manifest_guncel", "manifest_elle")
        ],
        kub_dir / "txt",
    )
    consistent = 0
    universe = []
    for u in identity["products"]:
        if not u["ingredients"] or len(u["atc"]) != 7 or u["atc"] not in names:
            continue
        titck, step = _titck_ingredients(u["name"], index)
        consistency_class, _, evidence = verdict(
            u["ingredients"], names[u["atc"]], titck, step, dictionary
        )
        if consistency_class != "consistent":
            continue
        consistent += 1
        k = kub.evidence(u["name"], u["ingredients"], index)
        if k.status != "unreachable":
            universe.append((u, evidence, k))
    universe.sort(key=lambda x: x[0]["barcode"])
    reached = len(universe)

    def row(u, evidence, k, consistency_class):
        return {
            "barcode": u["barcode"],
            "name": " ".join(u["name"].split()),
            "atc": u["atc"],
            "ilaclardb_ingredients": u["ingredients"],
            "evidence": evidence,
            "kub_set": k.set,
            "result": k.status,
            "manual_class": consistency_class,
        }

    sample = random.Random(SEED).sample(universe, SIZE)
    example_rows = [
        row(
            u,
            kub_count,
            k,
            MANUAL_CLASS.get(
                u["barcode"],
                "" if k.status != "out_of_evidence" else "out_of_measurement",
            ),
        )
        for u, kub_count, k in sample
    ]
    different = [
        {**row(u, kub_count, k, ""), "candidate": _candidate(u)}
        for u, kub_count, k in universe
        if k.status == "different"
    ]
    result_count: dict[str, int] = {}
    for s in example_rows:
        result_count[s["result"]] = result_count.get(s["result"], 0) + 1
    universe_count: dict[str, int] = {}
    for _, _, k in universe:
        universe_count[k.status] = universe_count.get(k.status, 0) + 1
    genuine = sum(1 for s in example_rows if s["manual_class"] == GENUINE_ERROR)
    decision_given = result_count.get("equal", 0) + result_count.get("different", 0)
    return {
        "seed": SEED,
        "consistent_universe": consistent,
        "kub_reached": reached,
        "kub_reached_status": universe_count,
        "sample_result": result_count,
        "real_errors": genuine,
        "wilson_100": wilson(genuine, SIZE),
        "decided": decision_given,
        "wilson_decided": wilson(genuine, decision_given),
        "sample": example_rows,
        "kub_different": different,
    }


def _pct(x: float) -> str:
    return f"%{x * 100:.1f}".replace(".", ",")


def _cell(x) -> str:
    return (", ".join(x) if isinstance(x, list) else str(x)).replace("|", "/")


def _table(rows: list[dict], columns: list[str]) -> str:
    output = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    output += ["| " + " | ".join(_cell(s[c]) for c in columns) + " |" for s in rows]
    return "\n".join(output)


def write_md(o: dict) -> str:
    g, n = o["real_errors"], o["decided"]
    a1, a2 = o["wilson_100"], o["wilson_decided"]
    candidates = [s for s in o["kub_different"] if s["candidate"]]
    return f"""# 2.8 K64 KÜB örneklemi

Üretim: `uv run python -m rxlab.parsers.kub_sampling` (tohum {o["seed"]}). Veri: `reports/2.8-kub-sampling.json`.

## Kapsam uyarısı

K64 örneklemi "tutarlı ürünlerden" istiyordu. Bu örneklem **yalnız KÜB'üne ulaşılan alt evrenden**
({o["kub_reached"]} ürün) çekildi; ulaşılamayan {o["consistent_universe"] - o["kub_reached"]} tutarlı ürüne
genelleme **yapılmaz**. Aşağıdaki oranlar yalnız bu alt evren içindir.

## Yöntem

- Evren: KÜB öncesi "tutarlı" {o["consistent_universe"]} ürün; kendi KÜB'üne ulaşılan {o["kub_reached"]}
  (durumlar: {o["kub_reached_status"]}).
- Örneklem: barkoda göre sıralı {o["kub_reached"]} ürün üzerinde `random.Random({o["seed"]}).sample(..., {SIZE})`.
- Örneklem sonucu: {o["sample_result"]}.
- Elle sınıflama: "KÜB farklı" ürünlerin KÜB Bölüm 2 metniyle okunması (gerçek yanlış / ayrıştırıcı /
  normalleştirme). "eşit" ürünler elle okunmadı; "kanıt dışı" ürünler ölçüm dışıdır.
- Gerçek yanlış "tutarlı": {g}/{SIZE} = {_pct(g / SIZE)}, Wilson %95 [{_pct(a1[0])}; {_pct(a1[1])}].
  Yalnız karar verilen {n} üzerinden (eşit + farklı): {g}/{n} = {_pct(g / n)}, [{_pct(a2[0])}; {_pct(a2[1])}].

## 100 ürünlük örneklem

{_table(o["sample"], ["barcode", "name", "atc", "ilaclardb_ingredients", "kub_set", "result", "manual_class"])}

## "Tutarlı ama KÜB farklı" ürünler ({len(o["kub_different"])})

`candidate` sütunu elle sınıflama **değildir**: incelemenin (tur 6, bulgu 4) saptadığı kalıplara uyan ya da
tek tek sayılan ürünleri okunmak üzere işaretler ({len(candidates)} aday). Boş satırlar incelenmemiştir.

{_table(o["kub_different"], ["barcode", "name", "atc", "ilaclardb_ingredients", "kub_set", "candidate"])}
"""


if __name__ == "__main__":
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "reports")
    o = generate()
    (output / "2.8-kub-sampling.json").write_text(
        json.dumps(o, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (output / "2.8-kub-sampling.md").write_text(write_md(o), encoding="utf-8")
    print(o["kub_reached_status"], o["sample_result"], o["real_errors"])
