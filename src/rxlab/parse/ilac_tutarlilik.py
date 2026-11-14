"""ilaclardb ürünlerinde etken adı ile ATC kodunun WHO adını karşılaştırır (K60).

Karşılaştırma jeton kümesi üzerindedir: WHO adındaki her içerik jetonu, ürünün etken
adlarındaki bir jetonla (harf denklikleri uygulanmış biçimde) eşleşmelidir. Tek etkenli ve
kombinasyon ürünlerinde aynı kural işler; kombinasyonda eksik jeton `kismi_eslesme` (belirsiz) verir.
Kullanım: python -I -m rxlab.parse.ilac_tutarlilik [ilac_kimlik.json] [atc_who.json] [cikti.json]
"""

import json
import re
import sys
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

from rxlab.metin import normalize_ad
from rxlab.sozlesme.ilac_tutarlilik import IlacTutarlilikTablosu, UrunSonucu
from rxlab.sozlesme.kural_tablo import TabloUstVeri

# Türkçe-İngilizce yazım denklikleri; sırayla uygulanır. Her satır testle sabitlenir.
HARF_DENKLIKLERI = (
    (r"ph", "f"),
    (r"th", "t"),
    (r"ch", "k"),
    (r"c(?=[eiy])", "s"),  # asetat ↔ acetate
    (r"c", "k"),  # kandesartan ↔ candesartan
    (r"x", "ks"),  # deferasiroks ↔ deferasirox
    (r"q", "k"),
    (r"y", "i"),  # sodyum ↔ sodium
    (r"w", "v"),
    (r"z", "s"),  # kortizon ↔ cortisone
    (r"(.)\1", r"\1"),  # çift harf: amoksisilin ↔ amoxicillin
    (r"(?<=...)e$", ""),  # sonda -in ↔ -ine, -ol ↔ -ole, -id ↔ -ide
)

# Tuz/hidrat/yapı sözcükleri; iki dilde de atılır (kanonik biçimleriyle)
_TUZ_HAM = [
    "hidroklorur",
    "hydrochloride",
    "hcl",
    "klorur",
    "chloride",
    "sodyum",
    "sodium",
    "potasyum",
    "potassium",
    "kalsiyum",
    "calcium",
    "magnezyum",
    "magnesium",
    "asetat",
    "acetate",
    "fumarat",
    "fumarate",
    "tartarat",
    "tartrate",
    "sitrat",
    "citrate",
    "sulfat",
    "sulphate",
    "sulfate",
    "besilat",
    "besylate",
    "maleat",
    "maleate",
    "mesilat",
    "mesylate",
    "bromur",
    "bromide",
    "fosfat",
    "phosphate",
    "monohidrat",
    "monohydrate",
    "dihidrat",
    "dihydrate",
    "susuz",
    "anhydrous",
    "hidrobromur",
    "hydrobromide",
    "disodyum",
    "disodium",
    "propionat",
    "propionate",
    "valerat",
    "valerate",
    "sukkinat",
    "succinate",
    "nitrat",
    "nitrate",
    "ksinafoat",
    "xinafoate",
    "dipropionat",
    "dipropionate",
    "tuz",
    "salt",
    "acid",
    "asit",
    "medicinal",
]
# İngilizce bağlaç ve genel sözcükler (WHO kombinasyon adları)
_DURAK_HAM = [
    "and",
    "with",
    "in",
    "of",
    "for",
    "the",
    "other",
    "combinations",
    "combination",
    "preparations",
    "plain",
]

# WHO adı etken değil ATC grubu adıysa karşılaştırma anlamsız (belirsiz, who_adi_grup)
GRUP_SOZCUKLERI = frozenset(
    [
        "various",
        "preparations",
        "salt",
        "salts",
        "laxatives",
        "silicones",
        "derivatives",
        "multienzymes",
        "emulsions",
        "inhibitors",
        "natural",
        "plastic",
        "ring",
    ]
)

# Aynı etkenin Türkçe/WHO adı farklıysa (yazım denkliğiyle kapanmayan); iki yanda uygulanır.
# Her satır ilaclardb'de görülen bir yanlış alarmdan gelir.
SINONIMLER = (
    (r"valproat", "valproic"),
    (r"hiyosin n butil\w*", "butylscopolamine"),
    (r"asetil salisilik", "acetylsalicylic"),
    (r"kolistimetat", "colistin"),
    (r"nitrogliserin", "glyceryl trinitrate"),
    (r"glyceryl trinitrate", "nitroglycerin"),
    (r"penisilin", "benzylpenicillin"),
    (r"epoetin", "erythropoietin"),
    (r"aktif komur", "charcoal"),
    (r"metilen mavisi", "methylthioninium"),
    (r"hidroksiure", "hydroxycarbamide"),
    (r"gliserin", "glycerol"),
    (r"fusidat", "fusidic"),
    (r"metilergonovin", "methylergometrine"),
    (r"triiodotironin", "liothyronine"),
    (r"hbs antikoru", "hepatitis immunoglobulin"),
    (r"\bure\b", "carbamide"),
)

EN_YAKIN_ESIK = 0.8


def kanonik(sozcuk: str) -> str:
    for desen, yerine in HARF_DENKLIKLERI:
        sozcuk = re.sub(desen, yerine, sozcuk)
    return sozcuk


_ATILAN = frozenset(kanonik(s) for s in _TUZ_HAM + _DURAK_HAM)


def jetonlar(metin: str) -> set[str]:
    ad = normalize_ad(metin)
    for desen, yerine in SINONIMLER:
        ad = re.sub(desen, yerine, ad)
    return {k for s in ad.split() if (k := kanonik(s)) not in _ATILAN}


def siniflandir(etkenler: list[str], who_adi: str) -> tuple[str, str]:
    """(sinif, neden). sinif: tutarli | tutarsiz | belirsiz."""
    if GRUP_SOZCUKLERI & set(normalize_ad(who_adi).split()):
        return "belirsiz", "who_adi_grup"
    who = jetonlar(who_adi)
    urun = set().union(*(jetonlar(e) for e in etkenler))
    if not who:
        return "belirsiz", "who_adi_bos"
    tam = {w for w in who if w in urun}
    yakin = {
        w
        for w in who - tam
        if any(SequenceMatcher(None, w, u).ratio() >= EN_YAKIN_ESIK for u in urun)
    }
    if tam == who:
        return "tutarli", ""
    if tam | yakin == who:
        return "belirsiz", "yakin_eslesme"
    if tam or yakin:
        return "belirsiz", "kismi_eslesme"
    return "tutarsiz", "hic_eslesme"


def denetle(
    kimlik: dict, who: dict, bugun: date | None = None
) -> IlacTutarlilikTablosu:
    adlar = who["adlar"]
    sayim = {"tutarli": 0, "tutarsiz": 0, "belirsiz": 0, "denetlenmedi": 0}
    nedenler: dict[str, int] = {}
    liste: dict[str, list[UrunSonucu]] = {"tutarsiz": [], "belirsiz": []}
    for u in kimlik["urunler"]:
        if not u["etkenler"]:
            red = "etken_yok"
        elif len(u["atc"]) != 7:
            red = "atc_7_karakter_degil"
        elif u["atc"] not in adlar:
            red = "who_adi_yok"
        else:
            red = None
        if red:
            sayim["denetlenmedi"] += 1
            nedenler[red] = nedenler.get(red, 0) + 1
            continue
        sinif, neden = siniflandir(u["etkenler"], adlar[u["atc"]])
        sayim[sinif] += 1
        if sinif != "tutarli":
            liste[sinif].append(
                UrunSonucu(
                    barkod=u["barkod"], ad=u["ad"], atc=u["atc"], etkenler=u["etkenler"],
                    who_adi=adlar[u["atc"]], neden=neden,
                )
            )  # fmt: skip
    ust = TabloUstVeri(
        tablo="ilac_tutarlilik",
        kaynak="ilac_kimlik.json ↔ atc_who.json (WHO ATC/DDD Index)",
        kural_surum_tarihi=bugun or date.today(),
        gecerlilik_son=None,
    )
    return IlacTutarlilikTablosu(
        ust=ust, sayim=sayim, denetlenmedi_nedenleri=nedenler, **liste
    )


if __name__ == "__main__":
    k, w, c = (sys.argv[1:] + [None] * 3)[:3]
    k, w, c = (
        k or "kural/ilac_kimlik.json",
        w or "kural/atc_who.json",
        c or "kural/ilac_tutarlilik.json",
    )
    t = denetle(
        json.loads(Path(k).read_text(encoding="utf-8")),
        json.loads(Path(w).read_text(encoding="utf-8")),
    )
    Path(c).write_text(
        json.dumps(t.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(t.sayim, t.denetlenmedi_nedenleri)
