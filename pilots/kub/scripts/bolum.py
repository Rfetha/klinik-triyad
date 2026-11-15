"""KÜB metninden §4.2 başından §4.5 başına kadar olan bölgeyi keser (pozoloji + kontrendikasyon + uyarılar).
Kullanım: python -I -X utf8 bolum.py <txt> [anahtar_regex]  -> bölgeyi ya da eşleşen satırları basar."""
import re, sys

def bolge(metin):
    # Why: başlıklar "4.2. Pozoloji ve uygulama şekli" / "4.2 Pozoloji" biçiminde; içindekiler yok, ilk eşleşme yeterli.
    bas = re.search(r'^\s*4\.2\.?\s*Pozoloji', metin, re.M | re.I)
    son = re.search(r'^\s*4\.5\.?\s*Di[ğg]er', metin, re.M | re.I)
    return metin[bas.start(): son.start() if son else None] if bas else ''

if __name__ == '__main__':
    m = bolge(open(sys.argv[1], encoding='utf-8').read())
    if len(sys.argv) > 2:
        for i, s in enumerate(m.splitlines()):
            if re.search(sys.argv[2], s, re.I):
                print(i, s)
    else:
        print(m)
