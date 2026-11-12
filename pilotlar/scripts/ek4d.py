# EK-4/D docx tablolarından ICD-10 ↔ etken madde eşlemesini çıkarır, sayar.
import zipfile, re, sys, json, collections
x = zipfile.ZipFile(sys.argv[1]).read('word/document.xml').decode('utf-8')
rows = []
for tr in re.findall(r'<w:tr[ >].*?</w:tr>', x, re.S):
    rows.append([' '.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', tc)).strip()
                 for tc in re.findall(r'<w:tc>.*?</w:tc>', tr, re.S)])
print('tablo satırı:', len(rows), '| sütun dağılımı:', dict(collections.Counter(map(len, rows))))
for r in rows[:12]: print('  ', [c[:70] for c in r])
icd = re.compile(r'\b[A-Z]\d{2}(?:\.\d{1,2})?\b')
with_icd = [r for r in rows if any(icd.search(c) for c in r)]
codes = collections.Counter(k for r in with_icd for c in r for k in icd.findall(c))
print('ICD kodu geçen satır:', len(with_icd), '| tekil ICD kodu:', len(codes))
print('en sık:', codes.most_common(10))
json.dump(rows, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
