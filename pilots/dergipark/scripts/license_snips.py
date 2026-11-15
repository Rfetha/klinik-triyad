"""Print license-related snippets from saved HTML/PDF text for manual license coding.
Usage: python -I -X utf8 license_snips.py <html_dir> <txt_dir>"""
import html as H, re, sys
from pathlib import Path

PAT = re.compile(r".{0,90}(creativecommons\.org/[a-z]+/[a-z\-]+/\d\.\d|Creative Commons|CC[ -]?BY[\w\- .]{0,12}|"
                 r"Atıf[- ]Gayri|GayriTicari|Gayri Ticari|Türetilemez|Atıf 4\.0|Attribution[\w\- ]{0,40}).{0,60}", re.I | re.S)


def snips(text):
    out = []
    for m in PAT.finditer(text):
        s = re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", m.group(0)))).strip()
        out.append(s[-170:])
    return sorted(set(out))[:5]


for h in sorted(Path(sys.argv[1]).glob("*.html")):
    t = Path(sys.argv[2]) / (h.stem + ".txt")
    print("==", h.stem)
    for s in snips(h.read_text(encoding="utf8", errors="replace")):
        print("  HTML:", s)
    if t.exists():
        for s in snips(t.read_text(encoding="utf8")):
            print("  PDF :", s)
