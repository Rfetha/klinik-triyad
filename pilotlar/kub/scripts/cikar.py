"""KÜB metninden böbrek eşiklerini basit regex'le çıkarır ve elle okunan altın veriyle karşılaştırır.
Kullanım: python -I -X utf8 cikar.py <manifest.json> <altin.json> <cikti.json>"""
import json, re, sys

UNIT = r'm[lL]\s*/\s*d(?:a?k|akika)\w*'
CRCL = r'(?:CrC[lL]|kreatinin\s+kl[ei]rens\w*)'
GFR = r'(?:\bGFR\b|glomer\w*\s+filtrasyon\w*)'


def duzle(t):
    t = re.sub(r'<<<SAYFA \d+>>>|\n\s*\d+\s*/\s*\d+\s*\n', ' ', t)  # sayfa işareti + "4 / 16" altbilgisi
    t = re.sub(r'\s+', ' ', t)
    return re.sub(r'(?<=\d)\.(?=\d{3}(?!\d))', '', t)  # 3.000 mg -> 3000 mg


def kes(t, bas, son):
    a = re.search(bas, t, re.I)
    b = re.search(son, t[a.end():], re.I) if a else None
    return t[a.start(): a.end() + b.start()] if b else (t[a.start():] if a else '')


def mg(sayi, birim):
    return int(float(sayi.replace(',', '.')) * (1000 if birim == 'g' else 1))


def cikar(metin):
    t = duzle(metin)
    s42 = kes(t, r'4\.2\.?\s*Pozoloji', r'4\.3\.?\s*Kontrendikasyon')
    s43 = kes(t, r'4\.3\.?\s*Kontrendikasyon', r'4\.4\.?\s*Özel')
    s44 = kes(t, r'4\.4\.?\s*Özel', r'4\.5\.?\s*Diğer')
    r = {}

    # 1) Kontrendikasyon: §4.3 içinde "<N ml/dk"; yoksa §4.2'de "<N ... kontrendike"
    k = [int(x) for x in re.findall(r'<\s*(\d{2})\s*' + UNIT, s43)]
    k += [int(x) for x in re.findall(r'<\s*(\d{2})\b[^<]{0,60}?kontrendike', s42)]
    r['kontr'] = min(k) if k else None

    # 2) Doz tablosu satırları: "45-59 2000 mg", "50-79 600-1800", "≥80 900-3600", "<15c 150b-300"
    satir = re.compile(r'(?:(?<![\d.,])(\d{2})\s*-\s*(\d{2})(?!\d)|([<≥])\s*(\d{2})(?!\d))\s*[a-z]?\s+'
                       r'(?:\d{2,4}\s*[a-z]?\s*-\s*)?(\d{3,4})(?!\d)')
    rows = []
    for m in satir.finditer(s42):
        ust = int(m.group(2)) if m.group(2) else (999 if m.group(3) == '≥' else int(m.group(4)) - 1)
        rows.append((ust, int(m.group(5))))
    tablo_normal = max((x[1] for x in rows), default=None)
    azaltilmis = [x for x in rows if x[1] < tablo_normal] if rows else []
    r['azalt'] = max(x[0] for x in azaltilmis) + 1 if azaltilmis else None
    r['azalt_maks'] = sorted({x[1] for x in azaltilmis}, reverse=True)

    # 3) Düzyazı azaltım: "(CrCL 30-50 ml/dk) ... doz azaltılması / ... mg'a düşürülmesi"
    for m in re.finditer(r'(?:' + CRCL + '|' + GFR + r')\s*-?\s*\d{2}\s*-\s*(\d{2})\s*' + UNIT + r'(.{0,260})', s42):
        if re.search(r'doz\w*\s+azalt|düşürül', m.group(2)):
            r['azalt'] = r['azalt'] or int(m.group(1))
            r['azalt_maks'] += [int(x) for x in re.findall(r'(\d{3,4})\s*mg[’\']?[ae]\s+düşürül', m.group(2))]
            break

    # 4) Normal maks: "maksimum ... 3 g", "2400 mg'ı geçmemelidir"; yoksa tablonun en üst satırı
    n = [mg(a, b) for a, b in re.findall(r'[Mm]aksimum[^.]{0,60}?(?<![\d,])(\d{1,4}(?:,\d)?)\s*(mg|g)\b(?!\s*/\s*kg)', s42)]
    n += [int(x) for x in re.findall(r'(\d{3,4})\s*mg[’\']?[ıi]?\s+geçmemeli', s42)]
    r['normal'] = max(n) if n else tablo_normal

    # 5) Birim: eşiğin yanında hangi ölçü daha çok geçiyor; hiçbiri yoksa serum kreatinin
    bolge = s42 + s43
    c, g = len(re.findall(CRCL, bolge)), len(re.findall(GFR, bolge))
    r['birim'] = ('CrCl' if c > g else 'GFR') if c + g else (
        'SCr' if re.search(r'serum\s+kreatinin\w*\s*[≤<>]', s42 + s44) else None)
    return r


if __name__ == '__main__':
    manifest = json.load(open(sys.argv[1], encoding='utf-8'))
    altin = json.load(open(sys.argv[2], encoding='utf-8'))
    sonuc, dogru, toplam, dolu_dogru, dolu, belge_tam = [], 0, 0, 0, 0, 0
    for m in manifest:
        anahtar = f"{m['ilac']}_{m['doc_id']}"
        if m['katman'] == 'tarama':  # metin katmanı yok; OCR kurulu değil
            print(f"{m['urun'][:28]:28} ATLANDI (tarama, OCR gerekir)"); continue
        oto, el = cikar(open(m['txt'], encoding='utf-8').read()), altin[anahtar]
        alan = {f: (sorted(oto[f]) == sorted(el[f]) if f == 'azalt_maks' else oto[f] == el[f]) for f in oto}
        dogru += sum(alan.values()); toplam += len(alan); belge_tam += all(alan.values())
        dolu_alan = [f for f in oto if el[f] not in (None, [])]  # Why: ikisi de boşsa 'doğru' saymak oranı şişirir
        dolu += len(dolu_alan); dolu_dogru += sum(alan[f] for f in dolu_alan)
        sonuc.append(dict(anahtar=anahtar, urun=m['urun'], oto=oto, el={f: el[f] for f in oto}, alan_dogru=alan))
        print(f"{m['urun'][:28]:28} " + ' '.join(f"{f}={oto[f]}{'' if ok else '✗(el:' + str(el[f]) + ')'}" for f, ok in alan.items()))
    print(f'alan doğruluğu: {dogru}/{toplam} = {dogru / toplam:.0%} | dolu alanlarda: {dolu_dogru}/{dolu} = {dolu_dogru / dolu:.0%}'
          f' | boş alanlarda yanlış pozitif: {(toplam - dolu) - (dogru - dolu_dogru)}/{toplam - dolu} | tüm alanı doğru belge: {belge_tam}/{len(sonuc)}')
    json.dump(sonuc, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
