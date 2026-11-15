import sys, re, pathlib
# usage: kes.py <txtfile> [ctx]  -> prints section 4.2..4.5 start, keyword lines with context
p = pathlib.Path(sys.argv[1]); ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 3
t = p.read_text(encoding='utf-8', errors='replace')
L = t.splitlines()
def find(pat, start=0):
    for i in range(start, len(L)):
        if re.match(pat, L[i].strip()): return i
    return None
s = find(r'^4\.2\.?\s*Pozoloji', ) or find(r'^4\.2\.?\s*') or 0
e = find(r'^4\.5\.?\s*Di', s) or find(r'^4\.6\.?\s*', s) or min(len(L), s + 600)
kw = re.compile(r'b[öo]br[eе]k|renal|kreatinin|klirens|GFR|CrCl|CLcr|Cl\s*cr|diyaliz|ml/d|mL/d|ml/min|hemodiyaliz|nefro|üremi|glomerül|proteinüri', re.I)
print(f'## {p.stem}  4.2@{s} 4.5@{e} total {len(L)}')
show = set()
for i in range(s, e):
    if kw.search(L[i]):
        show.update(range(max(s, i-ctx), min(e, i+ctx+1)))
last = -2
for i in sorted(show):
    if i != last + 1: print('  ...')
    print(f'{i:5d}| {L[i]}')
    last = i
