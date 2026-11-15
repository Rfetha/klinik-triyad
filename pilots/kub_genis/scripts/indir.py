"""secim.json'daki KÜB'leri sırayla indirir; süre (curl time_total), boyut ve deneme sayısını manifest'e yazar.
Manifest alanları kub/scripts/metin.py ve cikar.py ile uyumlu (ilac, doc_id, urun, dosya, katman...).
Kullanım: python -I -X utf8 indir.py <secim.json> <pdf_dizini> <manifest.json>"""
import json, os, re, subprocess, sys, time

secim, pdf_dir, out = sys.argv[1:4]
manifest = []
t0 = time.time()
for s in json.load(open(secim, encoding='utf-8')):
    ilac = re.sub(r'[^a-z0-9]+', '-', s['kok'].lower()).strip('-')[:30]
    dosya = f'{pdf_dir}/{ilac}_{s["doc_id"]}.pdf'
    for deneme in range(1, 4):
        # Why: Windows schannel CRL sunucusuna ulaşamıyor (CRYPT_E_REVOCATION_OFFLINE); --ssl-no-revoke şart.
        p = subprocess.run(['curl', '-s', '--ssl-no-revoke', '-m', '120', '-A', 'Mozilla/5.0', '-o', dosya,
                            '-w', '%{http_code} %{time_total} %{size_download}', s['url']], capture_output=True, text=True)
        http, sure, boyut = (p.stdout.split() + ['', '0', '0'])[:3]
        ok = http == '200' and os.path.exists(dosya) and open(dosya, 'rb').read(5) == b'%PDF-'
        if ok:
            break
    manifest.append(dict(s, ilac=ilac, http=http, deneme=deneme, indi=ok, sure_sn=float(sure), bayt=int(float(boyut)),
                         dosya=dosya))
    print(f'{ilac[:28]:28} {http} {float(sure):6.2f}s {int(float(boyut)) / 1e6:6.2f}MB deneme={deneme} ok={ok}')
print(f'duvar saati: {time.time() - t0:.1f}s')
json.dump(manifest, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
