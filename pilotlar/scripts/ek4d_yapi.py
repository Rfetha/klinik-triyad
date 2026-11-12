# EK-4/D ağacı: numaralı satırlar → düğüm; ICD'si olan en yakın ata = hastalık; yaprak = ilaç/sınıf. ilaclardb ile eşler.
import zipfile, re, sys, json, collections
x = zipfile.ZipFile(sys.argv[1]).read('word/document.xml').decode('utf-8')
body = re.sub(r'<w:tbl>.*?</w:tbl>', '', x, flags=re.S)
ps = [''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p)).strip() for p in re.findall(r'<w:p[ >].*?</w:p>', body, re.S)]
ps = ps[:next(i for i, p in enumerate(ps) if p.startswith('1- Bu liste'))]
num = re.compile(r'^(\d{1,2}(?:\.\s?\d{1,2})*)[.)]?\s+(\D.*)')
icd = re.compile(r'\(([A-Z]\d{2}(?:\.\d)?[^)]*)\)')
nodes = []
for p in ps:
    m = num.match(re.sub(r'^(\d+)\.\s+(\d+)\.\s', r'\1.\2. ', p))
    if m: nodes.append({'no': m.group(1).replace(' ', ''), 'txt': m.group(2), 'icd': icd.findall(m.group(2)), 'yildiz': '*' in m.group(2)})
for i, n in enumerate(nodes):
    n['yaprak'] = not (i + 1 < len(nodes) and nodes[i + 1]['no'].startswith(n['no'] + '.'))
    anc = [a for a in nodes[:i] if n['no'].startswith(a['no'] + '.') and a['icd']]
    n['hastalik'] = anc[-1]['no'] if anc else (n['no'] if n['icd'] else None)
    n['ad'] = re.split(r'\s*[\(*:]', n['txt'])[0].strip()
sinif = re.compile(r'ilaçlar|preparat|ürünleri|analog|grubu|sıvılar|ajanlar|müstahzar|faktörler|inhibitör|antibiyotik|steroid|analjezik|supressif|vitamin|hormon', re.I)
leaves = [n for n in nodes if n['yaprak'] and not n['icd']]
spec = [n for n in leaves if not sinif.search(n['ad'])]
dis = {n['no'] for n in nodes if n['icd']}
print('düğüm:', len(nodes), '| ICD taşıyan hastalık düğümü:', len(dis), '| ilaç yaprağı:', len(leaves),
      '| hastalığa bağlanan yaprak:', sum(bool(n['hastalik']) for n in leaves))
print('etken madde yaprağı:', len(spec), '| sınıf yaprağı:', len(leaves) - len(spec), '| (*) endikasyon uyumu aranan:', sum(n['yildiz'] for n in leaves))
db = json.load(open(sys.argv[2], encoding='utf-8'))
norm = lambda s: re.sub(r'[^a-z]', '', s.lower().translate(str.maketrans('çğıöşüâîc', 'cgiosuaik')))
etken = {norm(r['İlaç Bilgisi'].get('Active_Ingredient') or '') for r in db}
key = lambda n: norm(n['ad'])[:6]
hit = [n for n in spec if len(key(n)) >= 5 and any(e.startswith(key(n)) or key(n) in e for e in etken)]
print('ilaclardb etken madde ile eşleşen:', len(hit), '/', len(spec))
for no in sorted(dis, key=lambda s: [int(t) for t in s.split('.')])[:8]:
    d = next(n for n in nodes if n['no'] == no); print('  ', no, d['ad'][:40], d['icd'][:3], '→', [n['ad'] for n in leaves if n['hastalik'] == no][:4])
json.dump(nodes, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False)
