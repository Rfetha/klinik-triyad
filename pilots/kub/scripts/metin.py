"""Her PDF için metin katmanını çıkarır; sayfa başı karakter ve görüntü sayısıyla metin/tarama kararı verir.
Kullanım: python -I -X utf8 metin.py <manifest.json> <txt_dizini>"""
import json, sys, fitz

manifest = json.load(open(sys.argv[1], encoding='utf-8'))
for m in manifest:
    doc = fitz.open(m['dosya'])
    sayfalar = [p.get_text() for p in doc]
    karakter = [len(s.strip()) for s in sayfalar]
    goruntu = sum(len(p.get_images()) for p in doc)
    bos = sum(1 for k in karakter if k < 50)
    m.update(sayfa=len(doc), karakter=sum(karakter), bos_sayfa=bos, goruntu=goruntu,
             katman='metin' if bos == 0 else ('karışık' if bos < len(doc) else 'tarama'))
    m['txt'] = f"{sys.argv[2]}/{m['ilac']}_{m['doc_id']}.txt"
    open(m['txt'], 'w', encoding='utf-8').write('\n'.join(f'<<<SAYFA {i+1}>>>\n{s}' for i, s in enumerate(sayfalar)))
    print(f"{m['urun'][:32]:32} sayfa={m['sayfa']:3} kar={m['karakter']:6} bos={bos} img={goruntu} -> {m['katman']}")
json.dump(manifest, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
