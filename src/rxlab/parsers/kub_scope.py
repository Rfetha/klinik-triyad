"""Faz 9.1 (Kart 1.7.a, K119, K123): KÜB kural çıkarma kapsamı, sık ilaç listesi ve sıklık örneklemi.

Kullanım: `python -m rxlab.parsers.kub_scope build|check`; `build` rules/kub/scope.json'u yazar, `check` yeniden üretip birebir karşılaştırır
(frequency_sample.json donuk: K126).
sources/ güvenilmez veridir; yalnız okunur.
"""

import json
import random
import re
import sys
from pathlib import Path

from rxlab.parsers.kub_targets import (
    COMBINATION,
    load_root_overrides,
    normalize,
    path,
    root,
    route_match,
)

ROOT = Path(__file__).resolve().parents[3]
KUB = ROOT / "sources" / "kub"
SCOPE_PATH = ROOT / "rules" / "kub" / "scope.json"
SAMPLE_PATH = ROOT / "rules" / "kub" / "frequency_sample.json"

# Why: K123 (1): kesim N değil eşik; biyolojik ayıklamadan önce 272 kök.
FREQUENT_MIN_PRODUCTS = 12
# Why: K123 (4): listeden 40 kök, tohum 42 (P10 kalıbı: önce sıralı, sonra örneklem).
SAMPLE_SIZE = 40
SAMPLE_SEED = 42
# Why: K119: kapsam 2.772 idi; K129/K130 kök ve yol düzeltmeleriyle 2.754 = 1.681 sistemik kök + 1.073 kombinasyon; ayıklananlar DEVRET olmaz.
SCOPE_TOTAL = 2754
# Why: K123 (2): "küçük molekül" ATC ile ayıklanır; bu 9 biyolojik grup koordinatör önerisidir.
BIOLOGIC_ATC_PREFIXES = (
    "L01F",
    "L04AB",
    "L04AC",
    "L04AG",
    "J06",
    "J07",
    "A10A",
    "B05A",
    "B02BD",
    # Why: K124: interferonlar ve koloni uyarıcı faktörler, büyüme hormonu da biyolojiktir.
    "L03A",
    "H01AC",
)
# Why: K124: ilaç adı olmayan ya da bölünmüş kökler sık listeden çıkar; düzeltme Faz 9.9'da kanıtla yapılır.
INVALID_ROOTS = frozenset(
    {
        "KUBE BAKINIZ",
        "DIMETIL",
        "URE",
        "VITAMIN D3",
        "KOLEKALSIFEROL VITAMIN D3",
        "VITAMIN D3 KOLEKALSIFEROL",
        # Why: K129 (2): "KÜB'e bakınız" yazımları ve ilaç adı olmayan etken dizgeleri (9.34 incelemesi, 14 anahtar).
        "BKZ. KUB",
        "ICERIGE BAKINIZ",
        "KUB E BAKINIZ",
        "KUB ICERIGINE BAKINIZ",
        "KUB ICERIGINE BAKINIZ.",
        "KUB'E BAKINIZ",
        "KUB.E BAKINIZ",
        "AMINOASITLER (KUB&APOS;E BAKINIZ)",
        "BIRDEN COK ETKIN MADDE ICERDIGINDEN KUB&APOS;E BAKINIZ",
        "KUB&APOS;E BAKINIZ",
        "KUB&APOS;E BAKINIZ.",
        "KUBE BAKINIZ&APOS;",
        "KT ICERIGINE BAKINIZ",
        "HER BIR KAPSUL ETKIN MADDE OLARAK 4,5 MG TOPLAM RUSKOGENINLERE (EKSTRAKSIYON YONTEMI ILE ELDE EDILEN RUSKOGENIN/NEORUSKOGENIN KARISIMI) ESDEGER 225 MG TAVSAN MEMESI KOK VE RIZOMU (RUSCI RADIX ET RHIZOMA) KURU EKSTRESI (DER: 5-8,5:1) ICERIR.",
    }
)
# Why: KÜB başlığında "ATC kodu: M05 BA07" ve "ATC sınıfı: N02BA01" yazımları var; boşluklu kod birleştirilir.
# Harf kısmı büyük harfle sınırlı (re.I yalnız etikette), yoksa "M05 ve" gibi sözcükler koda karışır.
_KUB_ATC = re.compile(
    r"(?i:ATC\s*(?:kodu|sınıfı))\s*:?\s*([A-Z][\dO]{2}[ \t]?[A-Z][ \t]?[A-Z][ \t]?[\dO]{2})(?![\dA-Z])"
)
# Why: K123 kararının tarihi; üretim deterministik kalsın diye sabit.
SCOPE_DATE = "2026-11-16"

_MANIFESTS = ("", "_birlesik", "_tum", "_guncel", "_elle")


def _biologic_prefix(code):
    return next((p for p in BIOLOGIC_ATC_PREFIXES if code.startswith(p)), None)


def _atc_fields(codes):
    """(atc, atc_source, missing_reason, excluded_prefix, is_conflict). Tüm kodlar biyolojikse ayıklanır;
    bir kısmı biyolojikse çelişki sayılır, kök listede kalır ve raporlanır (sessiz seçim yok)."""
    if not codes:
        return (
            None,
            None,
            "ATC bulunamadı (kimlik tablosunda ve KÜB metninde yok)",
            None,
            False,
        )
    sorted_codes = sorted(codes)
    prefixes = [_biologic_prefix(c) for c in sorted_codes]
    sources = sorted(set(codes.values()))
    if all(prefixes):
        return sorted_codes, sources, None, prefixes[0], False
    return sorted_codes, sources, None, None, any(prefixes)


def build_scope(hedef, atc_by_root):
    """hedef: kub_targets çıktısı; atc_by_root: kök -> {ATC kodu: kaynak}. Saf; dosya okumaz."""
    ordered = sorted(hedef["root"], key=lambda r: (-r["product_count"], r["root"]))
    rows, excluded, conflicts = [], [], []
    for rank, r in enumerate(ordered, 1):
        atc, source, reason, prefix, conflict = _atc_fields(
            atc_by_root.get(r["root"], {})
        )
        row = {
            "root": r["root"],
            "product_count": r["product_count"],
            "atc": atc,
            "atc_source": source,
            "atc_missing_reason": reason,
            "doc_id": r["doc_id"],
            "invalid_root": r["root"] in INVALID_ROOTS,
            "in_frequent_list": r["product_count"] >= FREQUENT_MIN_PRODUCTS
            and prefix is None
            and r["root"] not in INVALID_ROOTS,
            "excluded_biologic": prefix,
            "rank": rank,
        }
        rows.append(row)
        if prefix and r["product_count"] >= FREQUENT_MIN_PRODUCTS:
            excluded.append({k: row[k] for k in ("root", "atc", "excluded_biologic")})
        if conflict:
            conflicts.append({"root": r["root"], "atc": atc})
    combos = sorted(
        hedef["combination"], key=lambda c: (-c["product_count"], c["combination"])
    )
    return {
        "meta": {
            "source": "sources/kub/hedef.json",
            "date": SCOPE_DATE,
            "decisions": ["K119", "K123"],
            "frequent_min_products": FREQUENT_MIN_PRODUCTS,
            "biologic_atc_prefixes": list(BIOLOGIC_ATC_PREFIXES),
            "note": "product_count sıklığın vekilidir (katalogdaki ürün sayısı), reçete sıklığı değil.",
        },
        "frequent_before_exclusion": sum(
            r["product_count"] >= FREQUENT_MIN_PRODUCTS for r in rows
        ),
        "invalid_roots": [r["root"] for r in rows if r["invalid_root"]],
        "frequent_count": sum(r["in_frequent_list"] for r in rows),
        "atc_null_count": sum(r["atc"] is None for r in rows),
        "roots": rows,
        "combinations": [
            {
                "combination": c["combination"],
                "product_count": c["product_count"],
                "doc_id": c["doc_id"],
                "combination_rank": i,
            }
            for i, c in enumerate(combos, 1)
        ],
        "excluded_biologic": excluded,
        "atc_conflicts": conflicts,
    }


def _newest_text_first(candidate):
    # Why: P10/kub_targets ile aynı sıra: en yeni tarih, eşitlikte en küçük doc_id; boş tarih en sonda.
    return (
        -int((candidate["kub_date"] or "0000-00-00").replace("-", "")),
        candidate["doc_id"],
    )


def select_sample(scope, candidates, txt_names, size=SAMPLE_SIZE):
    """Sık listeden sıralı kökler üzerinde Random(42).sample; her kök için en güncel metinli KÜB.
    candidates: kök -> [{doc_id, product, firm, kub_date, text_file}]; metinli = text_file in txt_names."""
    frequent = sorted(r["root"] for r in scope["roots"] if r["in_frequent_list"])
    target_of = {r["root"]: r["doc_id"] for r in scope["roots"]}
    rows = []
    for name in random.Random(SAMPLE_SEED).sample(frequent, size):
        with_text = [c for c in candidates.get(name, []) if c["text_file"] in txt_names]
        if not with_text:
            raise ValueError(f"{name}: metinli KÜB yok")
        best = min(with_text, key=_newest_text_first)
        rows.append(
            {
                "root": name,
                "doc_id": best["doc_id"],
                "product": best["product"],
                "firm": best["firm"],
                "kub_date": best["kub_date"],
                "text_file": f"sources/kub/txt/{best['text_file']}",
                "target_doc_id": target_of[name],
                "target_has_text": any(
                    c["doc_id"] == target_of[name] for c in with_text
                ),
                "class": None,
                "quote": None,
            }
        )
    return rows


def _load(name):
    return json.loads((KUB / name).read_text(encoding="utf-8"))


def _text_file_by_doc():
    files = {}
    for suffix in _MANIFESTS:
        for d in _load(f"manifest{suffix}.json")["downloaded"]:
            files.setdefault(d["doc_id"], Path(d["file"]).stem + ".txt")
    return files


def load_candidates(hedef, text_file_by_doc):
    """Kök -> indirilmiş sistemik tek etkenli KÜB'ler (hedef + hedef_tum; kök kub_targets.root ile yeniden türetilir)."""
    out, seen = {}, set()
    for r in hedef["root"] + _load("hedef_tum.json")["root"]:
        ai = normalize(r.get("active_ingredient"))
        if r["doc_id"] in seen or r["doc_id"] not in text_file_by_doc:
            continue
        if path(normalize(r["product"])) != "systemic" or COMBINATION.search(ai):
            continue
        seen.add(r["doc_id"])
        name = r["root"] if "product_count" in r else root(ai)
        out.setdefault(name, []).append(
            {
                "doc_id": r["doc_id"],
                "product": r["product"],
                "firm": r["firm"],
                "kub_date": r["kub_date"],
                "text_file": text_file_by_doc[r["doc_id"]],
            }
        )
    return out


def kub_text_atc(text):
    """KÜB metnindeki tam (7 karakter) ATC kodu; boşluklar atılır, OCR "O" rakama çevrilir; yoksa None."""
    m = _KUB_ATC.search(text)
    if not m:
        return None
    code = re.sub(r"\s", "", m.group(1).upper())
    return code[:3].replace("O", "0") + code[3:5] + code[5:].replace("O", "0")


def identity_atc_by_root(products, root_overrides=None):
    """Kök -> {ATC: "drug_identity"}: yalnız tutarlı, tek etkenli ve açıkça topikal/göz/inhaler olmayan ürünler ("uncertain" şekil kalır)."""
    out = {}
    for p in products:
        names = p["raw_ingredients"]
        if (
            len(names) == 1
            and p["atc"]
            and p["consistency_class"] == "consistent"
            and route_match(normalize(p["name"]))[0] in ("systemic", "uncertain")
        ):
            n = normalize(names[0])
            key = (root_overrides or {}).get(n, {}).get("root") or root(n)
            out.setdefault(key, {})[p["atc"]] = "drug_identity"
    return out


def load_atc_by_root(hedef, text_file_by_doc, root_overrides=None):
    """Önce hedef KÜB'ün kendi "ATC kodu" satırı (o belgenin etkeni); yoksa sistemik kimlik ürünleri."""
    identity = json.loads((ROOT / "data" / "drug_identity.json").read_text("utf-8"))
    out = identity_atc_by_root(identity["products"], root_overrides)
    for r in hedef["root"]:
        txt = KUB / "txt" / text_file_by_doc.get(r["doc_id"], "")
        if txt.is_file() and (code := kub_text_atc(txt.read_text(encoding="utf-8"))):
            out[r["root"]] = {code: "kub_text"}
    return out


def with_text_names():
    """Hattın kendi işareti: txt/_summary.json with_text listesi (PDF adı -> txt adı)."""
    summary = _load("txt/_summary.json")
    return {Path(n).stem + ".txt" for n in summary["with_text"]}


def build_all():
    hedef = _load("hedef.json")
    files = _text_file_by_doc()
    return build_scope(hedef, load_atc_by_root(hedef, files, load_root_overrides()))


def _dump(data):
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def main(argv):
    if len(argv) != 2 or argv[1] not in ("build", "check"):
        print(
            "Kullanım: python -m rxlab.parsers.kub_scope build|check", file=sys.stderr
        )
        return 2
    text = _dump(build_all())
    # Why: K126: frequency_sample.json DONUK; yeniden üretimi kapatıldı, build yazmaz, check karşılaştırmaz.
    # select_sample/load_candidates yalnız örneklemi yeniden açacak karar için duruyor.
    if argv[1] == "build":
        SCOPE_PATH.parent.mkdir(parents=True, exist_ok=True)
        SCOPE_PATH.write_text(text, encoding="utf-8")
        print(f"yazıldı: {SCOPE_PATH.name}")
        return 0
    stale = not SCOPE_PATH.exists() or SCOPE_PATH.read_text(encoding="utf-8") != text
    print("FARKLI: " + SCOPE_PATH.name if stale else "OK: scope.json birebir aynı")
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
