"""Render PDF pages to PNG. Usage: python -I -X utf8 render.py <pdf> <out_dir> <pages comma, 1-based> [dpi=110]"""
import sys, fitz
from pathlib import Path
pdf, out, pages = sys.argv[1], Path(sys.argv[2]), [int(p) for p in sys.argv[3].split(",")]
dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 110
with fitz.open(pdf) as d:
    for p in pages:
        d[p - 1].get_pixmap(dpi=dpi).save(out / f"{Path(pdf).stem}_p{p}.png")
        print(out / f"{Path(pdf).stem}_p{p}.png")
