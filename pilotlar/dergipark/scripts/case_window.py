"""Print the case-presentation window + all renal/weight hits, for manual coding.
Usage: python -I -X utf8 case_window.py <txt_file> [window_chars=2200]"""
import re, sys
from pathlib import Path

flat = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(encoding="utf8"))
w = int(sys.argv[2]) if len(sys.argv) > 2 else 2200
AGE = r"yaşında|year-old|year old|years old|aylık|günlük (?:kız|erkek)"
HEAD = re.compile(r"(OLGU SUNUMU|OLGU|Olgu Sunumu|Olgu|VAKA SUNUMU|VAKA|Vaka Sunumu|Vaka|CASE PRESENTATION|"
                  r"Case Presentation|CASE REPORT|Case Report|CASE|Case)\s*[:\-–]?\s+\S{0,40}\s?(?:\S+\s){0,6}?(?=\S*\s?(?:" + AGE + "))")
m = HEAD.search(flat, 1200) or HEAD.search(flat)
ages = [a.start() for a in re.finditer(AGE, flat)]
start = m.start() if m else (ages[1] - 150 if len(ages) > 1 else (ages[0] - 150 if ages else 0))
print(f"[chars={len(flat)} start={start}]")
print(flat[max(0, start): start + w])
for name, pat in {"BOBREK": r"kreatin[iı]n(?! ?(?:fosfo|kinaz))|creatinine(?! ?(?:phospho|kinase))|\beGFR|\bGFR|klirens|clearance|\bCrCl|\bBUN\b|\büre\b",
                  "KILO": r"\d+(?:[.,]\d+)?\s?kg\b(?!\s?/)|vücut ağırlığı|body weight|\bkilo"}.items():
    hits = [mm.start() for mm in re.finditer(pat, flat, re.I)]
    print(f"-- {name} ({len(hits)}):", " || ".join(flat[max(0, h - 50): h + 60] for h in hits[:8]))
