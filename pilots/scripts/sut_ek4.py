# SUT ZIP'ten EK-4A (xlsx) ve EK-4E (docx) çıkarıp satır/kural sayar. Yalnız zipfile + regex.
import zipfile, re, sys, io, collections
z = zipfile.ZipFile(sys.argv[1])
names = {n.split('/')[-1][:6]: n for n in z.namelist() if 'EK-4 L' in n and 'MÜLGA' not in n}

def docx_rows(data):
    x = zipfile.ZipFile(io.BytesIO(data)).read('word/document.xml').decode('utf-8')
    rows = []
    for tr in re.findall(r'<w:tr[ >].*?</w:tr>', x, re.S):
        cells = [''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', tc)).strip()
                 for tc in re.findall(r'<w:tc>.*?</w:tc>', tr, re.S)]
        rows.append(cells)
    return rows

def xlsx_rows(data, limit=None):
    x = zipfile.ZipFile(io.BytesIO(data))
    ss = [''.join(re.findall(r'<t[^>]*>([^<]*)</t>', si)) for si in
          re.findall(r'<si>.*?</si>', x.read('xl/sharedStrings.xml').decode('utf-8'), re.S)]
    sheet = x.read('xl/worksheets/sheet1.xml').decode('utf-8')
    rows = []
    for r in re.findall(r'<row[^>]*>(.*?)</row>', sheet, re.S):
        cells = {}
        for ref, attrs, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', r, re.S):
            m = re.search(r'<v>(.*?)</v>', v or '')
            if not m: continue
            cells[ref] = ss[int(m.group(1))] if 't="s"' in attrs else m.group(1)
        rows.append(cells)
    return rows

e = docx_rows(z.read(names['EK-4E ']))
print('EK-4E tablo satırı:', len(e))
print('başlık:', e[0][:6])
for r in e[1:4]: print('  örnek:', [c[:60] for c in r[:6]])
widths = collections.Counter(len(r) for r in e); print('sütun sayısı dağılımı:', dict(widths))
kod = collections.Counter()
for r in e[1:]:
    for c in r:
        for k in re.findall(r'\b[A-Z]{1,3}\d{1,3}\b', c): kod[k] += 1
print('EK-4E kural kodu benzeri en sık:', kod.most_common(8))

a = xlsx_rows(z.read(names['EK-4A ']))
print('\nEK-4A satır:', len(a))
for r in a[:4]: print('  ', dict(list(r.items())[:8]))
import json
json.dump({'ek4e': e, 'ek4a': a}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
