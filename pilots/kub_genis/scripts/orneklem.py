"""HF TİTCK kataloğunun büyüklüğünü sayar, ürünleri adındaki farmasötik forma göre yola ayırır ve
seed=42 ile 40 sistemik tekil etken madde seçer (her biri için en güncel tarihli sistemik KÜB).
Kullanım: python -I -X utf8 orneklem.py <documents.parquet> <secim.json> <katalog_sayim.json>"""
import json, random, re, sys, unicodedata
import pandas as pd


def norm(s):
    s = (s or '').replace('İ', 'I').replace('ı', 'i').upper()
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s).strip()


# Why: TİTCK ürün adında form her zaman var ("... GÖZ DAMLASI", "... FİLM KAPLI TABLET"); ayrı yol alanı yok.
# Önce hariç tutma, sonra dahil etme: "VAJINAL TABLET" hariç, "AGIZDA DAGILAN TABLET" dahil.
HARIC = {
    'goz': r'\bGOZ\b|OFTALM',
    'deri/topikal': r'\bKREM|\bPOMAD|\bMERHEM|\bJEL\b|\bJELI\b|LOSYON|SAMPUAN|TOPIKAL|DERMAL|KUTANOZ|HARICEN|\bKOPUK|PUDRA|\bOJE\b|FLASTER|TRANSDERMAL|\bBANT\b|EMPLASTR|KOLODYON|POMAT|\bTTS\b|\bCILT',
    'kulak/burun/agiz': r'\bKULAK|\bBURUN|NAZAL|GARGARA|AGIZ (?:ICI|SPREY|GARGARA|BAKIM|YIKAMA)|\bDIS\b|PASTIL',
    'inhaler/sprey': r'INHALA|INHALER|HALER\b|AEROSOL|NEBUL|\bSPREY|\bSPRAY',
    'vajinal/rektal': r'VAJINAL|\bOVUL|REKTAL|SUPP?OZITU|LAVMAN|ENEMA',
    'diger yerel': r'PERITON|DIYALIZ|IRRIGASYON|\bMESANE|INTRAVEZIKAL|INTRAVITREAL|INTRAOKULER',
}
DAHIL = (r'TABLET|KAPSUL|DRAJE|SURUP|\bORAL\b|\bSASE|GRANUL|EFERVESAN|ENJEKS|ENJEKTABL|ENJEKTOR|INFUZYON|'
         r'\bAMPUL|FLAKON|SIRINGA|\bKALEM|LIYOFILIZE|\bI\.?V\.?\b|\bI\.?M\.?\b|\bS\.?C\.?\b|KARTUS|PELLET|SUSPANSIYON|'
         r'\bTOZ\b|\bTOZU\b|COZELTI|SOLUSYON|EMULSIYON|DAMLA|ELIKSIR|KONSANTRE|\bTB\b|TABLE|TABET|\bFILM\b|INJECTION|PEN\b|MIKROKURE|RADYOFARMASOTIK|JENERATOR')
TUZ = set('''HIDROKLORUR HCL HIDROKLORID DIHIDROKLORUR HIDROBROMUR SODYUM POTASYUM KALSIYUM MAGNEZYUM LITYUM
MALEAT FUMARAT HEMIFUMARAT TARTARAT BITARTARAT HIDROJEN SUKSINAT BESILAT BEZILAT MESILAT METANSULFONAT SULFAT FOSFAT
ASETAT SITRAT MONOHIDRAT DIHIDRAT TRIHIDRAT TETRAHIDRAT SESKIHIDRAT HEMIHIDRAT HEPTAHIDRAT HIDRAT ANHIDR ANHIDRUS
BROMUR KLORUR IYODUR TOSILAT TOSILAT LAKTAT GLUKONAT KARBONAT BIKARBONAT OKSALAT NITRAT DISODYUM TRISODYUM MEGLUMIN
DIMEGLUMIN TROMETAMOL ARJININ LIZIN ERBUMIN TERT-BUTILAMIN KALIUM MONOSODYUM SILEKSETIL MEDOKSOMIL PROPIONAT
DIPROPIYONAT VALERAT BENZOAT PAMOAT EMBONAT ESILAT IZETIONAT LAURIL OLAMIN DIETILAMIN'''.split())


def kok(ai):
    """Tuz/hidrat kelimelerini atıp molekül kökünü verir; hepsi tuz kelimesiyse (SODYUM KLORUR) dizgenin kendisi."""
    kelime = [w for w in re.split(r'[\s()]+', ai) if w and w not in TUZ]
    return ' '.join(kelime) or ai


# Why: "IM/IV/REKTAL ENJEKSIYON", "I.M./I.V./INTRAOKULER" gibi çok yollu parenteral ürünler sistemik sayılır.
PARENTERAL = r'\bI\.?V\b|\bI\.?M\b|\bS\.?C\b|INTRAVENOZ|INTRAMUSKULER|SUBKUTAN'


def yol(ad):
    if re.search(PARENTERAL, ad):
        return 'sistemik'
    for k, p in HARIC.items():
        if re.search(p, ad):
            return k
    return 'sistemik' if re.search(DAHIL, ad) else 'belirsiz'


d = pd.read_parquet(sys.argv[1])
d['ai'] = d.active_ingredient.map(norm)
d['ad'] = d.titck_name.map(norm)
d['kombine'] = d.ai.str.contains(r'[,+/;&]| VE | ILE | - ', regex=True)
d['kok'] = d.ai.map(kok)
d['yol'] = d.ad.map(yol)
url = d[d.kub_url.notna()]
tek = url[~url.kombine]

say = dict(
    urun=len(d), kub_url_dolu=int(d.kub_url.notna().sum()), tekil_kub_url=int(d.kub_url.nunique()),
    etken_dizgesi_ham=int(d.active_ingredient.nunique()), etken_dizgesi_norm=int(d.ai.nunique()),
    etken_dizgesi_norm_kombine=int(url[url.kombine].ai.nunique()),
    tekil_madde_norm=int(tek.ai.nunique()), tekil_madde_kok=int(tek.kok.nunique()),
    urun_yol=d.yol.value_counts().to_dict(),
)
# Etken madde başına yol: en az bir sistemik ürünü varsa sistemik; yoksa ürünlerinin baskın yolu
kok_yol = tek.groupby('kok').yol.agg(lambda s: 'sistemik' if (s == 'sistemik').any() else s.mode().iloc[0])
say['kok_yol'] = kok_yol.value_counts().to_dict()
say['haric_kok_ornek'] = {k: sorted(kok_yol[kok_yol == k].index)[:15] for k in kok_yol.unique() if k != 'sistemik'}
sist = sorted(kok_yol[kok_yol == 'sistemik'].index)
say['evren_sistemik_kok'] = len(sist)
say['kombine_sistemik_dizge'] = int(url[url.kombine & (url.yol == 'sistemik')].ai.nunique())

secilen = random.Random(42).sample(sist, 40)
secim = []
for k in secilen:
    r = tek[(tek.kok == k) & (tek.yol == 'sistemik')].sort_values(['kub_date', 'doc_id'], ascending=[False, True]).iloc[0]
    secim.append(dict(kok=k, doc_id=r.doc_id, urun=r.titck_name, etken=r.active_ingredient, firma=r.titck_firm,
                      kub_tarihi=r.kub_date, url=r.kub_url, hf_kub_chars=None if pd.isna(r.kub_chars) else int(r.kub_chars),
                      urun_sayisi=int((tek.kok == k).sum())))
    print(f"{k[:30]:30} {r.kub_date} {r.titck_name[:50]}")
json.dump(secim, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(say, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in say.items() if k != 'haric_kok_ornek'}, ensure_ascii=False, indent=1))
