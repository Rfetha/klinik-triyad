"""HF katalogundan ilaç başına tek etken maddeli KÜB'leri firma bazında listeler."""
import sys, unicodedata, pandas as pd

def norm(s):
    s = (s or '').replace('İ', 'I').replace('ı', 'i').upper()
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))

d = pd.read_parquet(sys.argv[1])
d['ai'] = d.active_ingredient.map(norm)
d['nm'] = d.titck_name.map(norm)
pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 55); pd.set_option('display.max_rows', 300)
for ing in sys.argv[2:]:
    m = d[(d.ai.str.contains(ing) | d.nm.str.contains(ing)) & ~d.ai.str.contains(r'[,+/]|VE ', regex=True) & d.kub_url.notna()]
    m = m.sort_values('kub_date', ascending=False)
    print('==', ing, len(m), 'firma:', m.titck_firm.map(norm).str[:20].nunique())
    print(m[['doc_id', 'titck_name', 'titck_firm', 'kub_date']].to_string())
