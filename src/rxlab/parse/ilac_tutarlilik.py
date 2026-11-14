"""ilaclardb ürünlerinde etken adı ile ATC kodunun WHO adını karşılaştırır (K60).

Karşılaştırma jeton kümesi üzerindedir: WHO adındaki her içerik jetonu, ürünün etken
adlarındaki bir jetonla (harf denklikleri uygulanmış biçimde) eşleşmelidir. Tek etkenli ve
kombinasyon ürünlerinde aynı kural işler; kombinasyonda eksik jeton `kismi_eslesme` (belirsiz) verir.
Kullanım: python -I -m rxlab.parse.ilac_tutarlilik [ilac_kimlik.json] [atc_who.json] [titck liste.json] [cikti.json]
"""

import json
import re
import sys
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

from rxlab.metin import normalize_ad
from rxlab.parse.titck_esle import titck_etken, titck_indeksi
from rxlab.sozlesme.ilac_tutarlilik import IlacTutarlilikTablosu, UrunSonucu
from rxlab.sozlesme.kural_tablo import TabloUstVeri

# Türkçe-İngilizce yazım denklikleri; sırayla uygulanır. Her satır testle sabitlenir.
HARF_DENKLIKLERI = (
    (r"ph", "f"),
    (r"th", "t"),
    (r"ch", "k"),
    (r"c(?=[eiy])", "s"),  # asetat ↔ acetate
    (r"que", "ke"),  # ketiapin ↔ quetiapine
    (r"c", "k"),  # kandesartan ↔ candesartan
    (r"x", "ks"),  # deferasiroks ↔ deferasirox
    (r"q", "k"),
    (r"y", "i"),  # sodyum ↔ sodium
    (r"w", "v"),
    (r"j", "g"),  # rasajilin ↔ rasagiline
    (r"z", "s"),  # kortizon ↔ cortisone
    (r"(?<=or)ur$", "id"),  # klorür ↔ chloride
    (r"(?<=dron)(at|ik|ic)$", ""),  # alendronat ↔ alendronic acid
    (r"(?<=n)i(?=um$)", ""),  # lantanyum ↔ lanthanum, alüminyum ↔ aluminium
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
    "trihidrat",
    "heptahidrat",
    "hemihidrat",
    "anhidr",
    "anhidrus",
    "dihidroklorur",
    "furoat",
    "furoate",
    "aksetil",
    "axetil",
    "olamin",
    "olamine",
    "trometamol",
    "tromethamine",
    "sileksetil",
    "cilexetil",
    "malat",
    "malate",
    "undekanoat",
    "undecanoate",
    "proksetil",
    "proxetil",
    "tosilat",
    "tosylate",
    "etabonat",
    "etabonate",
    "hipurat",
    "hippurate",
    "asetonid",
    "acetonide",
    "hidrojen",
    "hydrogen",
    "dimaleat",
    "karbonat",
    "carbonate",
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
    "excl",
    "incl",
    "psycholeptics",
    # WHO tanımlayıcı sözcükleri
    "human",
    "normal",
    "coagulation",
    "intravascular",
    "extravascular",
    "adm",
    "herba",
    "vit",
    "solution",
    "solusyonu",
    "acids",
    "purified",
    "antigen",
    "inactivated",
    "whole",
    "live",
    "attenuated",
    "levorotatory",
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
    (r"kolsisin", "colchicine"),  # ş ↔ ch: kanonik ikisini birleştirmez
    (r"tiyokolsikosid", "thiocolchicoside"),
    (r"hiyosin n butil\w*", "butylscopolamine"),
    (r"asetil salisilik", "acetylsalicylic"),
    (r"kolistimetat", "colistin"),
    (r"nitrogliserin", "glyceryl trinitrate"),
    (r"glyceryl trinitrate", "nitroglycerin"),
    (r"benzatin penisilin( g)?", "benzathine benzylpenicillin"),
    (r"penisilin g", "benzylpenicillin"),
    (r"penisilin v", "phenoxymethylpenicillin"),
    (r"epoetin", "erythropoietin"),
    (r"aktif komur", "charcoal"),
    (r"metilen mavisi", "methylthioninium"),
    (r"hidroksiure", "hydroxycarbamide"),
    (r"gliserin", "glycerol"),
    (r"fusidat", "fusidic"),
    (r"metilergonovin", "methylergometrine"),
    (r"triiodotironin", "liothyronine"),
    (r"hbs antikoru", "hepatitis b immunoglobulin"),
    (r"\bure\b", "carbamide"),
    (r"(beta lactamase|decarboxylase) inhibitors?", "diuretics"),  # ortak sınıfı
    (r"faktor", "factor"),
    (r"etinil\s*estradiol", "ethinylestradiol"),
    (r"tocopherol vit e|vitamin e|alfa tokoferol", "tocopherol"),
    (r"dem\w+ iii", "ferric oxide"),
    (r"cinko", "zinc"),
    (r"metil prednisolon", "methylprednisolone"),
    (r"psodoefedrin", "pseudoephedrine"),
    (r"povidon iyo\w*", "povidone iodine"),
    (r"gumus", "silver"),
)

# WHO'nun kombinasyon ortağını adıyla vermeyen sınıf sözcükleri ("losartan and diuretics"):
# ürün adında ek bir etken varsa karşılanmış sayılır, yoksa tek etkenli ürün kombinasyon ATC'si taşır
_SINIF_HAM = [
    "diuretics",
    "thiazides",
    "antiinfectives",
    "antibiotics",
    "antiseptics",
    "analgesics",
    "estrogen",
]
# Tuz değil etkenin biçimini değiştiren sözcükler: ürün adında olup WHO adında yoksa uyum olmaz
_NITELEYICI_HAM = ("benzathine", "procaine")

# Yakın eşleşme yalnız "belirsiz" sonucudur, hiçbir yerde kanıt sayılmaz (dapagliflozin/empagliflozin 0,85)
EN_YAKIN_ESIK = 0.8


def kanonik(sozcuk: str) -> str:
    for desen, yerine in HARF_DENKLIKLERI:
        sozcuk = re.sub(desen, yerine, sozcuk)
    return sozcuk


SINIF_ORTAGI = frozenset(kanonik(s) for s in _SINIF_HAM)
NITELEYICILER = frozenset(kanonik(s) for s in _NITELEYICI_HAM)
_DURAK = frozenset(kanonik(s) for s in _DURAK_HAM)
_ATILAN = frozenset(kanonik(s) for s in _TUZ_HAM + _DURAK_HAM)


_KATLA = str.maketrans("ıçğöşü", "icgosu")


def jetonlar(metin: str) -> set[str]:
    # Why: sinonimler normalize_ad'dan ÖNCE işler; normalize_ad "g" gibi tek harf birimleri
    # atar ("Penisilin G" → "penisilin")
    ad = re.sub(r"[\W_]+", " ", metin.replace("İ", "i").replace("I", "ı").lower())
    ad = ad.translate(_KATLA)
    for desen, yerine in SINONIMLER:
        ad = re.sub(desen, yerine, ad)
    sozcukler = [kanonik(s) for s in normalize_ad(ad).split()]
    icerik = {k for k in sozcukler if k not in _ATILAN}
    # Why: ad tuz sözcüklerinden ibaretse ("sodyum klorür") sözcükler adın kendisidir
    return icerik or {k for k in sozcukler if k not in _DURAK}


def _tek_madde(who_adi: str) -> bool:
    return not re.search(r" and |,|combination|/|various|\bwith\b", who_adi)


# Madde adı olmayan tanımlayıcılar (vitamin D3, kompleksi...)
_TANIMLAYICI = frozenset(
    kanonik(s) for s in ["vitamin", "vitamini", "vit", "kompleks", "kompleksi", "tip"]
)


def madde_sozlugu(adlar: dict[str, str]) -> frozenset[str]:
    """Tek maddeli WHO adlarındaki içerik jetonları (ürün etkenindeki fazla madde adını tanımak için)."""
    sozluk = frozenset().union(
        *(jetonlar(ad) for ad in adlar.values() if _tek_madde(ad))
    )
    return sozluk - _TANIMLAYICI


def siniflandir(
    etkenler: list[str], who_adi: str, sozluk: frozenset[str] = frozenset()
) -> tuple[str, str]:
    """(sinif, neden). sinif: tutarli | tutarsiz | belirsiz.

    `sozluk` verilirse: tek maddeli WHO adına karşı üründe sözlükte geçen fazladan madde adı
    (insulin lispro ↔ "insulin") kısmi eşleşmedir.
    """
    if GRUP_SOZCUKLERI & set(normalize_ad(who_adi).split()):
        return "belirsiz", "who_adi_grup"
    who = jetonlar(who_adi)
    urun = set().union(*(jetonlar(e) for e in etkenler))
    if not who:
        return "belirsiz", "who_adi_grup"
    sinif = who & SINIF_ORTAGI
    who -= sinif
    if not who:
        return "belirsiz", "who_adi_grup"
    tam = {w for w in who if w in urun}
    yakin = {
        w
        for w in who - tam
        if any(SequenceMatcher(None, w, u).ratio() >= EN_YAKIN_ESIK for u in urun)
    }
    if tam == who and sinif and not urun - tam - SINIF_ORTAGI:
        return (
            "belirsiz",
            "kismi_eslesme",
        )  # ortak adı yok: tek etken, kombinasyon ATC'si
    if tam == who and urun & NITELEYICILER - who:
        return "belirsiz", "kismi_eslesme"
    if tam == who and not sinif and _tek_madde(who_adi) and (urun - who) & sozluk:
        return "belirsiz", "kismi_eslesme"
    if tam == who:
        return "tutarli", ""
    if tam | yakin == who:
        return "belirsiz", "yakin_eslesme"
    if tam or yakin:
        return "belirsiz", "kismi_eslesme"
    return "tutarsiz", "hic_eslesme"


def _uyumlu(sonuc: tuple[str, str]) -> bool:
    # Why: yakın yazım kanıt değildir; dapagliflozin/empagliflozin gibi farklı etkenler benzer
    return sonuc[0] == "tutarli"


def karar(
    etkenler: list[str],
    who_adi: str,
    titck: list[str] | None,
    adim: str | None = None,
    sozluk: frozenset[str] = frozenset(),
) -> tuple[str, str, str]:
    """(sinif, neden, kanit). sinif: tutarli | tutarsiz | belirsiz | denetim_disi.

    WHO adı birincil kanıt. TİTCK etkin maddesi (varsa) ikinci kanıttır: ilaclardb etkeniyle
    uyumluysa ürünün bilinen etkenleri iki kaynağın birleşimidir ve WHO adı onunla
    karşılaştırılır (eşanlamlı, sınıf sözcüğü farkları kapanır); çelişiyorsa etken yanlıştır.
    `adim` TİTCK eşlemesinin adımıdır; "marka" zayıf kanıttır, tek başına karar vermez.
    """
    sinif, neden = siniflandir(etkenler, who_adi, sozluk)
    if sinif == "tutarli":
        return sinif, "", "who"
    if not titck:
        if neden == "who_adi_grup":
            return "denetim_disi", neden, "yok"
        return sinif, neden, "who"
    if adim == "marka" and sinif == "tutarsiz":
        return sinif, neden, "who"
    sonuc = _titck_ile_karar(etkenler, who_adi, titck, sinif, neden, sozluk)
    if adim == "marka" and sonuc[0] in ("tutarli", "tutarsiz", "denetim_disi"):
        return "belirsiz", "titck_yalniz_marka_eslemesi", "titck"
    return sonuc


def _titck_ile_karar(
    etkenler: list[str],
    who_adi: str,
    titck: list[str],
    sinif: str,
    neden: str,
    sozluk: frozenset[str],
) -> tuple[str, str, str]:
    etken_titck = siniflandir(etkenler, ", ".join(titck))
    if etken_titck[0] == "tutarsiz":
        if sinif == "tutarsiz" or neden == "who_adi_grup":
            return "tutarsiz", "etken_titck_ile_celisiyor", "titck"
        return sinif, neden, "who"
    if neden == "who_adi_grup":
        # Why: grup adı ATC'yi doğrulamaz; yalnız ilaclardb ile TİTCK'in uyuştuğunu söyler
        if _uyumlu(etken_titck):
            return "denetim_disi", "who_adi_grup_titck_uyumlu", "titck"
        return "belirsiz", "titck_kismi_eslesme", "titck"
    birlesim = siniflandir(etkenler + titck, who_adi, sozluk)
    if _uyumlu(birlesim):
        return "tutarli", "", "titck"
    if birlesim[0] == "tutarsiz" and _uyumlu(etken_titck):
        return "tutarsiz", "atc_etken_titck_ile_celisiyor", "titck"
    return birlesim[0], birlesim[1], "titck"


def _titck_etkenler(ad: str, indeks: dict | None) -> tuple[list[str], str]:
    eslesme = titck_etken(ad, indeks) if indeks else None
    if not eslesme:
        return [], ""
    return re.split(r"\s*[+/;]\s*", eslesme[0]), eslesme[1]


def denetle(
    kimlik: dict, who: dict, titck_liste: list[dict], bugun: date | None = None
) -> IlacTutarlilikTablosu:
    adlar = who["adlar"]
    indeks = titck_indeksi(titck_liste)
    sozluk = madde_sozlugu(adlar)
    sayim = dict.fromkeys(
        ("tutarli", "tutarsiz", "belirsiz", "denetim_disi", "denetlenmedi"), 0
    )
    nedenler: dict[str, int] = {}
    tutarli_kanit: dict[str, int] = {}
    liste: dict[str, list[UrunSonucu]] = {
        "tutarsiz": [], "belirsiz": [], "denetim_disi": []
    }  # fmt: skip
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
        titck, adim = _titck_etkenler(u["ad"], indeks)
        sinif, neden, kanit = karar(u["etkenler"], adlar[u["atc"]], titck, adim, sozluk)
        sayim[sinif] += 1
        if sinif == "tutarli":
            anahtar = "who" if kanit == "who" else f"titck:{adim}"
            tutarli_kanit[anahtar] = tutarli_kanit.get(anahtar, 0) + 1
        if sinif != "tutarli":
            liste[sinif].append(
                UrunSonucu(
                    barkod=u["barkod"], ad=u["ad"], atc=u["atc"], etkenler=u["etkenler"],
                    who_adi=adlar[u["atc"]], neden=neden, kanit=kanit, titck_etken=titck, titck_adim=adim,
                )
            )  # fmt: skip
    ust = TabloUstVeri(
        tablo="ilac_tutarlilik",
        kaynak="ilac_kimlik.json ↔ atc_who.json (WHO ATC/DDD Index) ↔ TİTCK KÜB listesi",
        kural_surum_tarihi=bugun or date.today(),
        gecerlilik_son=None,
    )
    return IlacTutarlilikTablosu(
        ust=ust,
        sayim=sayim,
        denetlenmedi_nedenleri=nedenler,
        tutarli_kanit=tutarli_kanit,
        **liste,
    )


if __name__ == "__main__":
    k, w, t, c = (sys.argv[1:] + [None] * 4)[:4]
    k, w, t, c = (
        k or "kural/ilac_kimlik.json",
        w or "kural/atc_who.json",
        t or "kaynak/kub/titck_liste/liste.json",
        c or "kural/ilac_tutarlilik.json",
    )
    tablo = denetle(
        json.loads(Path(k).read_text(encoding="utf-8")),
        json.loads(Path(w).read_text(encoding="utf-8")),
        json.loads(Path(t).read_text(encoding="utf-8"))["data"],
    )
    Path(c).write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(tablo.sayim, tablo.denetlenmedi_nedenleri)
