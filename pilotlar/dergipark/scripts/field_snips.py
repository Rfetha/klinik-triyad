"""Keyword-in-context snippets (dose / renal / demographics) to support manual field coding.
Usage: python -I -X utf8 field_snips.py <txt_file> [max_per_field=6]"""
import re, sys
from pathlib import Path

FIELDS = {
    "doz": r"\d+(?:[.,]\d+)?\s?(?:mg|mcg|µg|μg|gr|g|ünite|IU|U)\b(?:\s?/\s?(?:gün|kg|saat|day|h))?|\btablet|\bkutu",
    "bobrek": r"kreatin[iı]n|creatinine|\beGFR|\bGFR|klirens|clearance|\bCrCl|\bBUN\b|\büre\b|\burea\b",
    "yas_cins": r"\d+\s?(?:yaşında|yaş|-year-old|year old|years old)|\berkek\b|\bkadın\b|\bbayan\b|\bmale\b|\bfemale\b",
    "kilo": r"\d+(?:[.,]\d+)?\s?kg\b(?!\s?/)|kilo(?:su)?\b|vücut ağırlığı|body weight",
}
TR = re.compile(r"\b(ve|bir|ile|için|olarak|hasta|olan|bu|da|de)\b", re.I)
EN = re.compile(r"\b(and|the|with|for|was|patient|of|is|in)\b", re.I)

text = Path(sys.argv[1]).read_text(encoding="utf8")
n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
flat = re.sub(r"\s+", " ", text)
print(f"chars={len(flat)} tr_words={len(TR.findall(flat))} en_words={len(EN.findall(flat))}")
for name, pat in FIELDS.items():
    hits = [m for m in re.finditer(pat, flat, re.I)]
    print(f"-- {name}: {len(hits)} hits")
    seen = 0
    last = -999
    for m in hits:
        if m.start() - last < 120:
            continue
        last = m.start()
        print("   ", flat[max(0, m.start() - 90): m.end() + 70])
        seen += 1
        if seen >= n:
            break
