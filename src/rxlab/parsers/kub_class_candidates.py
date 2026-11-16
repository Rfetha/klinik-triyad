"""Esas KÜB'lerin §4.5 metinlerinde sınıfla verilen etkileşim ifadelerini sayar (Kart 1.7.e, K35).

Yalnız parse ve sayım: sınıf üyeliği kararları aday JSON'dadır. Taslak kural dosyaları okunmaz (K24).
Kullanım: python -I -m rxlab.parsers.kub_class_candidates <primary.json> <txt_dizini> <çıktı.json>
"""

import json
import re
import sys
from pathlib import Path

_PAGE = re.compile(r"<<<SAYFA (\d+)>>>")
_HEADING_TAIL = r"\.?\s*(?:[A-ZÇĞİÖŞÜ]|(?i:di[ğg]er)|$)"
_START = re.compile(rf"^\s*4\.5{_HEADING_TAIL}")
# Why: §4.5'ten sonraki her bölüm başlığı keser; "4.5.)." ya da "4.5 mg" çapraz atıfı başlık sayılmaz
_END = re.compile(rf"^\s*(?:4\.[6-9]|5\.[1-3]){_HEADING_TAIL}")
_FOLD = str.maketrans("ıçğöşü", "icgosu")
_QUOTE_RADIUS = 80

# Why: kalıplar katlanmış (küçük harf, ASCII) metinde aranır; sözcük sonu esnek (çekim ekleri).
_LEXICON: dict[str, str] = {
    "güçlü CYP3A4 inhibitörleri": r"guclu(?: bir)?\s+cyp\s?3a\d?(?:/\d)?\s+inhibitor",
    "CYP3A4 inhibitörleri": r"cyp\s?3a\d?(?:/\d)?\s+inhibitor",
    "güçlü CYP3A4 indükleyicileri": r"guclu(?: bir)?\s+cyp\s?3a\d?(?:/\d)?\s+indukleyici",
    "CYP3A4 indükleyicileri": r"cyp\s?3a\d?(?:/\d)?\s+indukleyici",
    "güçlü CYP2D6 inhibitörleri": r"guclu(?: bir)?\s+cyp\s?2d6\s+inhibitor",
    "CYP2D6 inhibitörleri": r"cyp\s?2d6\s+inhibitor",
    "CYP2C8 inhibitörleri": r"cyp\s?2c8\s+inhibitor",
    "CYP2C9 inhibitörleri": r"cyp\s?2c9\s+inhibitor",
    "CYP2C19 inhibitörleri": r"cyp\s?2c19\s+inhibitor",
    "güçlü CYP1A2 inhibitörleri": r"guclu(?: bir)?\s+cyp\s?1a2\s+inhibitor",
    "CYP1A2 inhibitörleri": r"cyp\s?1a2\s+inhibitor",
    "CYP1A2 indükleyicileri": r"cyp\s?1a2\s+indukleyici",
    "H1 reseptör antagonistleri": r"h1[\s\-]*(?:reseptor\s+)?(?:antagonist|blokor)",
    "P-gp inhibitörleri": r"p[\s\-]?gp(?:\s+ve\s+bcrp)?\s+inhibitor|p[\s\-]glikoprotein\s+inhibitor",
    "trisiklik antidepresanlar": r"trisiklik\w*(?:\s+ve\s+tetrasiklik)?\s+antidepresan",
    "MAO inhibitörleri": r"mao[\s\-]*[ab]?\s*inhibitor|monoamin\s+oksidaz\s+inhibitor",
    "SSRI": r"(?:selektif|secici)\s+serotonin\s+geri[\s\-]*alim\s+inhibitor|\bssri",
    "SNRI": r"serotonin[\s\-]+norepinefrin\s+geri[\s\-]*alim\s+inhibitor|\bsnri",
    "ADE inhibitörleri": r"\bade\s+inhibitor|\bace\s+inhibitor|anjiyotensin\s+donusturucu\s+enzim",
    "anjiyotensin II reseptör blokerleri": r"anjiyotensin\s+(?:ii\s+)?(?:reseptor\s+)?(?:antagonist|blokor)",
    "kalsiyum kanal blokerleri": r"kalsiyum\s+(?:kanal\s+)?(?:blokor|antagonist)",
    "beta blokerler": r"beta[\s\-]*(?:adrenerjik\s+)?(?:reseptor\s+)?blokor|beta[\s\-]*adrenerjik\s+antagonist",
    "alfa blokerler": r"alfa[\s\-]*(?:adrenerjik\s+)?(?:reseptor\s+)?blokor",
    "potasyum tutucu diüretikler": r"potasyum\s+tutucu",
    "tiyazid diüretikler": r"ti[yz]?azid\w*\s+(?:grubu\s+)?diuretik",
    "kıvrım diüretikleri": r"kivrim\s+diuretik",
    "diüretikler": r"diuretik",
    "proton pompası inhibitörleri": r"proton\s+pompa\w*\s+inhibitor|\bppi\b",
    "H2 reseptör antagonistleri": r"h2[\s\-]*(?:reseptor\s+)?(?:antagonist|blokor)",
    "oral antikoagülanlar": r"antikoagulan",
    "K vitamini antagonistleri": r"(?:vitamin\s+k|k\s+vitamini)\s+antagonist|kumarin\w*\s+antikoagulan",
    "proteaz inhibitörleri": r"proteaz\s+inhibitor",
    "NSAİİ": r"nsai|non[\s\-]?steroid\w*\s+anti[\s\-]?inflamatuar|steroid\s+olmayan\s+anti",
    "COX-2 inhibitörleri": r"cox[\s\-]?2\s+inhibitor|siklooksijenaz[\s\-]*2",
    "statinler": r"hmg[\s\-]?coa|statin",
    "makrolid antibiyotikler": r"makrolid",
    "kinolonlar": r"kinolon",
    "aminoglikozidler": r"aminoglikozid",
    "azol antifungaller": r"azol\w*\s+antifungal|antifungal\w*\s+azol|azol\s+grubu",
    "antibiyotikler": r"antibiyotik",
    "antiaritmikler": r"anti\s?aritmik",
    "sınıf Ia antiaritmikler": r"sinif\s+(?:ia|i\s?a)\b[^.]{0,20}?antiaritmik",
    "sınıf III antiaritmikler": r"sinif\s+(?:ia\s+ve\s+|ia,\s*)?iii\s+antiaritmik",
    "kortikosteroidler": r"kortikosteroid|glukokortikoid",
    "benzodiazepinler": r"benzodiazepin",
    "opioidler": r"opioid|opiat",
    "antiepileptikler": r"antiepileptik|antikonvulsan",
    "tirozin kinaz inhibitörleri": r"tirozin\s+kinaz\s+inhibitor",
    "PDE5 inhibitörleri": r"pde[\s\-]?5|fosfodiesteraz\s*5?\s+inhibitor",
    "karbonik anhidraz inhibitörleri": r"karbonik\s+anhidraz\s+inhibitor",
    "dopamin agonistleri": r"dopamin\s+agonist",
    "5-HT3 antagonistleri": r"5[\s\-]?ht\s?3\s+(?:reseptor\s+)?antagonist",
    "GLP-1 agonistleri": r"glp[\s\-]?1\s+(?:reseptor\s+)?agonist",
    "mTOR inhibitörleri": r"mtor\s+inhibitor",
    "nöromüsküler blokerler": r"noromuskuler\s+blokor",
    "antidepresanlar": r"antidepresan",
    "QT uzatan ilaçlar": r"qt\s+\w*\s*uzat|qt\s+uzama|torsades",
    "serotonerjik ilaçlar": r"serotonerjik|serotonin\s+sendrom",
    "antikolinerjikler": r"antikolinerjik",
    "SSS depresanları": r"merkezi\s+sinir\s+sistemi\s+depresan|\bsss\s+depresan",
    "antihipertansifler": r"antihipertansif",
    "antidiyabetikler": r"antidiyabetik|hipoglisemik\s+ajan|oral\s+antidiyabetik",
    "sülfonilüreler": r"sulfonilure",
    "nefrotoksik ilaçlar": r"nefrotoksik",
    "hepatotoksik ilaçlar": r"hepatotoksik",
    "antiasitler": r"antiasit",
    "fibratlar": r"fibrat",
}


def _fold(text):
    return text.replace("İ", "i").lower().translate(_FOLD)


def class_key(text):
    """Sınıf anahtarı: normalize_name gibi ama rakam korunur (K138: CYP3A4 ≠ CYP1A2, H1 ≠ H2)."""
    return " ".join(re.findall(r"[^\W_]+", _fold(text)))


LEXICON = {class_key(name): re.compile(p) for name, p in _LEXICON.items()}
DISPLAY_NAME = {class_key(name): name for name in _LEXICON}


def _clean(text):
    # Why: PDF "İ"yi "I" + U+0307 (birleşik nokta) verebilir; kaldırılmazsa kalıplar kaçar
    return re.sub(r"\s+", " ", text.replace("̇", ""))


def section_45(text):
    """[(sayfa, metin)]: yalnız §4.5 satırları, sayfa başına birleşik; başlık yoksa boş."""
    parts = _PAGE.split(text)
    inside, result = False, []
    for page, body in zip(parts[1::2], parts[2::2], strict=True):
        kept = []
        for line in body.splitlines():
            if _START.match(line):
                inside = True
            elif _END.match(line):
                inside = False
            if inside:
                kept.append(line)
        if kept:
            result.append((int(page), _clean(" ".join(kept))))
    return result


def class_hits(pages):
    """{sınıf anahtarı: (sayfa, alıntı)}: belgede ilk geçiş; anahtar normalize_name ile yazılır."""
    hits = {}
    for page, text in pages:
        folded = _fold(text)
        for key, pattern in LEXICON.items():
            if key not in hits and (m := pattern.search(folded)):
                lo, hi = max(m.start() - _QUOTE_RADIUS, 0), m.end() + _QUOTE_RADIUS
                hits[key] = (page, text[lo:hi])
    return hits


def class_forms(pages):
    """{sınıf anahtarı: {çekimli yüzey anahtarları}}: kanonik anahtardan farklı yazımlar (takma ad adayı)."""
    forms = {}
    for _, text in pages:
        folded = _fold(text)
        for key, pattern in LEXICON.items():
            for m in pattern.finditer(folded):
                end = m.end() + len(re.match(r"\w*", folded[m.end() :]).group())
                surface = class_key(text[m.start() : end])
                if surface != key:
                    forms.setdefault(key, set()).add(surface)
    return forms


def primary_docs(primary_path, txt_dir):
    """{doc_id: txt yolu}: primary.json'daki geçerli esas KÜB'ler (kök + kombinasyon), metni olanlar."""
    data = json.loads(Path(primary_path).read_text(encoding="utf-8"))
    ids = {
        r["doc_id"]
        for r in data["roots"] + data["combinations"]
        if not r["invalid_root"]
    }
    found = {}
    for path in sorted(Path(txt_dir).glob("*.txt")):
        doc_id = path.stem.rsplit("_", 1)[-1]
        if doc_id in ids:
            found[doc_id] = path
    return found


def count_classes(docs, example_count=2):
    """{anahtar: {count, examples[{doc_id, page, quote}]}}; docs = primary_docs çıktısı."""
    result = {}
    for doc_id, path in docs.items():
        pages = section_45(path.read_text(encoding="utf-8"))
        for key, surfaces in class_forms(pages).items():
            forms = result.setdefault(key, {"count": 0, "examples": []}).setdefault(
                "forms", {}
            )
            for surface in surfaces:
                forms[surface] = forms.get(surface, 0) + 1
        for key, (page, quote) in class_hits(pages).items():
            entry = result.setdefault(key, {"count": 0, "examples": []})
            entry["count"] += 1
            if len(entry["examples"]) < example_count:
                entry["examples"].append(
                    {"doc_id": doc_id, "page": page, "quote": quote}
                )
    return result


def main(argv):
    docs = primary_docs(argv[1], argv[2])
    counts = count_classes(docs)
    ranked = dict(sorted(counts.items(), key=lambda kv: -kv[1]["count"]))
    with_section = sum(
        bool(section_45(p.read_text(encoding="utf-8"))) for p in docs.values()
    )
    out = {
        "docs_total": len(docs),
        "docs_with_section_45": with_section,
        "classes": ranked,
    }
    Path(argv[3]).write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
    )


if __name__ == "__main__":
    main(sys.argv)
