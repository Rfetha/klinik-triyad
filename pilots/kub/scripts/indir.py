"""Seçili KÜB'leri HF katalogundaki TİTCK linkinden indirir; deneme sayısını manifest.json'a yazar.
Kullanım: python -I -X utf8 indir.py <documents.parquet> <pdf_dizini> <manifest.json> [secim.json]"""
import json, subprocess, sys, pandas as pd

SECIM = {  # ilaç -> doc_id listesi (2 farklı firma; dabigatranda ikinci firma yok)
    'metformin': ['342ded9d0e221b1e', '4001415818f0c5f1'],
    'dabigatran': ['d4c3140179acb4b9', '5bd83410dd4df479'],
    'gabapentin': ['5d29ff6457f67300', None],
    'ibuprofen': ['a8468ca7d015bf59', 'ed4eacc211abfcb2'],
    'spironolakton': ['21c7af3d57526547', '7828cad9b8a8a870'],
}
parquet, pdf_dir, out = sys.argv[1:4]
d = pd.read_parquet(parquet).set_index('doc_id')
if len(sys.argv) > 4:  # hold-out seti: ayrı seçim dosyası
    SECIM = json.load(open(sys.argv[4], encoding='utf-8'))
else:
    SECIM['gabapentin'][1] = d[d.titck_name.str.startswith('NEURONTIN 300')].index[0]
manifest = []
for ilac, ids in SECIM.items():
    for doc_id in ids:
        r = d.loc[doc_id]
        dosya = f'{pdf_dir}/{ilac}_{doc_id}.pdf'
        for deneme in range(1, 4):
            # Why: Windows schannel CRL sunucusuna ulaşamıyor (CRYPT_E_REVOCATION_OFFLINE); --ssl-no-revoke şart.
            p = subprocess.run(['curl', '-s', '--ssl-no-revoke', '-m', '90', '-A', 'Mozilla/5.0', '-o', dosya,
                                '-w', '%{http_code}', r.kub_url], capture_output=True, text=True)
            ok = p.stdout == '200' and open(dosya, 'rb').read(5) == b'%PDF-'
            if ok:
                break
        manifest.append(dict(ilac=ilac, doc_id=doc_id, urun=r.titck_name, firma=r.titck_firm,
                             kub_tarihi=r.kub_date, url=r.kub_url, http=p.stdout, deneme=deneme, indi=ok, dosya=dosya))
        print(ilac, r.titck_name, p.stdout, deneme, ok)
json.dump(manifest, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
