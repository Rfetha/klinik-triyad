"""Elle okuma için: her KÜB'ün §4.2, §4.3, §4.4 bölümlerinden böbrekle ilgili cümleleri bölüm etiketiyle döker;
ayrıca belge başına karakter/kelime sayar (korpus ölçümü, manifest'e yazılır).
Kullanım: python -I -X utf8 bobrek_cumle.py <manifest.json> <cikti.txt>"""
import json, re, sys

ANAHTAR = r'b[öo]brek|renal|kreatinin|klirens|klerens|\bGFR|CrC[lL]|ClCr|diyaliz|nefro|m[lL]\s*/\s*d(?:a?k|akika)'
BASLIK = {'4.2': r'4\.2\.?\s*Pozoloji', '4.3': r'4\.3\.?\s*Kontrendikasyon', '4.4': r'4\.4\.?\s*Özel', '4.5': r'4\.5\.?\s*Di[ğg]er'}


def bolumler(t):
    # Why: içindekiler yok ama başlık metin içinde de anılabiliyor ("bkz. 4.4 Özel ..."); satır başı + ilk eşleşme.
    yer = {k: re.search(r'(?m)^\s*' + p, t, re.I) for k, p in BASLIK.items()}
    yer = {k: m.start() for k, m in yer.items() if m}
    sira = sorted(yer.items(), key=lambda x: x[1])
    return {k: t[a: (sira[i + 1][1] if i + 1 < len(sira) else len(t))] for i, (k, a) in enumerate(sira) if k != '4.5'}


manifest = json.load(open(sys.argv[1], encoding='utf-8'))
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    for m in manifest:
        t = open(m['txt'], encoding='utf-8').read()
        govde = re.sub(r'<<<SAYFA \d+>>>', ' ', t)
        m['kelime'], m['karakter_ham'] = len(govde.split()), len(govde)
        f.write(f"\n######## {m['ilac']} | {m['urun']} | KÜB {m['kub_tarihi']} | {m['katman']}\n")
        if m['katman'] == 'tarama':
            continue
        b = bolumler(t)
        f.write(f"bulunan bölümler: {list(b)} | uzunluk: { {k: len(v) for k, v in b.items()} }\n")
        for k, v in b.items():
            v = re.sub(r'\s+', ' ', re.sub(r'<<<SAYFA \d+>>>', ' ', v))
            for c in re.split(r'(?<=[.;:])\s+(?=[A-ZÇĞİÖŞÜ•\-–(])', v):
                if re.search(ANAHTAR, c, re.I):
                    f.write(f'  [{k}] {c[:700]}\n')
json.dump(manifest, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(sum(m['kelime'] for m in manifest), 'kelime;', sum(m['karakter_ham'] for m in manifest), 'karakter')
