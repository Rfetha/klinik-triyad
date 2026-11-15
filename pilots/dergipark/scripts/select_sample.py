"""Manual title-level relevance tags (ilaç advers olayı/toksisitesi olgusu) + seeded random sample.
Usage: python -I -X utf8 select_sample.py <candidates.json> <pool.json> <sample.json> [n=30]"""
import json, random, sys
from pathlib import Path

# Title substrings judged by hand from the DergiPark candidate list (casefolded match).
RELEVANT = [
    "toxic epidermal necrolysis induced by allopurinol", "dress syndrome after allopurinol",
    "ten case due to allopurinol", "antibiyotik alerjisine bağlı çoklu organ", "streptomisinin tedavisine",
    "dabigatran kullanımına", "digitalis toksisitesine", "goksi̇n i̇ntoksi̇yonu", "rectus sheath hematoma",
    "warfarine bağlı gelişen cilt nekrozu", "gabapentine bağlı atriyoventriküler", "pregabalin kötüye",
    "lityuma bağlı nefrojenik", "atorvastatin ve fenofibrat", "gemfi̇brozi̇l", "metformin zehirlenmesinde sürekli",
    "öldürücü kolşisin", "verapamil ve kolşisin", "kekemelikte lityuma", "hemodi̇yali̇ze cevap vermeyen",
    "kardi̇yak arrest", "lityum kullanımına bağlı gelişen akne", "lityum ve kontrolsüz", "tek i̇laç-üç",
    "pedal ödem", "phenylephrine triggered", "terapöti̇k aralığin altindaki", "parotis hiperplazisi",
    "aripiprazol enjeksiyonu", "akut böbrek hasarı olgusunda metformin", "böbrek nakil hastasında metformin",
    "hayati tehlike oluşturacak", "laktik asidoz ve akut pankreatit", "metformin intoksikasyonuna sekonder",
    "metformin i̇lişkili laktik asidoz; bir olgu", "tek doz metformin", "diklofenak ve parasetamol",
    "kounis syndrome", "non-steroid anti-i̇nflmatuvar", "pregabali̇n", "red neck sendromu", "red man sendromu",
    "metoklopramid kullanımı sonrası", "venlafaxin zehirlenmesinde", "lapatinib", "nöroleptik malign sendromda",
]
BORDERLINE = [
    "bariatrik cerrahi sonrasında lityum", "metformin intoxications requiring", "intihar amaçlı yuksek doz metformin",
    "synovial sarcoma following etanercept", "vancomycin and linezolid", "dissekan özofagus", "rabdomiyolize bağlı akut",
]
DUPLICATES = ["lethal colchicine intoxication", "multiorgan failure due to non-steroid"]  # EN twin of a TR record


def fold(s):
    return s.casefold().replace("̇", "")  # Why: casefold("İ") leaves a combining dot


def tag(title):
    t = fold(title)
    if any(fold(s) in t for s in DUPLICATES):
        return "kopya"
    if any(fold(s) in t for s in RELEVANT):
        return "ilgili"
    if any(fold(s) in t for s in BORDERLINE):
        return "sınırda"
    return "ilgisiz"


def main(cand_p, pool_p, sample_p, n="30"):
    cands = [c for c in json.loads(Path(cand_p).read_text(encoding="utf8")) if c["is_dergipark"]]
    for c in cands:
        c["relevance"] = tag(c["title"])
    pool = sorted((c for c in cands if c["relevance"] == "ilgili"), key=lambda c: c["title"])
    Path(pool_p).write_text(json.dumps(cands, ensure_ascii=False, indent=1), encoding="utf8")
    sample = random.Random(20261029).sample(pool, int(n))
    Path(sample_p).write_text(json.dumps(sample, ensure_ascii=False, indent=1), encoding="utf8")
    from collections import Counter
    print(Counter(c["relevance"] for c in cands), "pool", len(pool))
    for s in sample:
        print(s["dergipark_urls"][:2], "|", s["title"][:80])


if __name__ == "__main__":
    main(*sys.argv[1:])
