import sys, fitz
doc = fitz.open(sys.argv[1])
n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
out = "\n".join(doc[i].get_text() for i in range(min(n, len(doc))))
sys.stdout.reconfigure(encoding="utf-8")
print(out[: int(sys.argv[3]) if len(sys.argv) > 3 else 20000])
