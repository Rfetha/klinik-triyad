"""Wider license/copyright keyword sweep (HTML visible text + PDF text) for manual coding.
Usage: python -I -X utf8 license_wide.py <html_dir> <txt_dir> <ids comma>"""
import html as H, re, sys
from pathlib import Path

PAT = re.compile(r"lisans|licen[cs]|telif|copyright|©|creativecommons|açık erişim|open access", re.I)


def visible(raw):
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", raw)))


for i in sys.argv[3].split(","):
    print("==", i)
    for label, p, f in (("HTML", Path(sys.argv[1]) / f"{i}.html", visible), ("PDF ", Path(sys.argv[2]) / f"{i}.txt", lambda t: re.sub(r"\s+", " ", t))):
        if not p.exists():
            print("  ", label, "yok"); continue
        t = f(p.read_text(encoding="utf8", errors="replace"))
        seen = set()
        for m in PAT.finditer(t):
            s = t[max(0, m.start() - 80): m.end() + 80]
            k = s[60:120]
            if k in seen: continue
            seen.add(k)
            print("  ", label, s)
            if len(seen) >= 6: break
