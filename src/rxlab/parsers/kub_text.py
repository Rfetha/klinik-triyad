"""KÜB PDF'lerini PyMuPDF ile sayfa sayfa metne çevirir ve "Etkin madde" adlarını ayrıştırır.

Yöntem pilots/kub/scripts/metin.py'den uyarlandı (kopya; pilot import edilmez).
Kullanım: python -m rxlab.parsers.kub_text <pdf_dizini> <txt_dizini>
"""

import json
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import pymupdf

from rxlab.parsers.kub_targets import TUZ, norm

# Why: 2818 PDF'in sayfa başı karakter dağılımı iki modlu: 107 dosya 0, sonra 28,9 (7 sayfalık
# taramanın 3 sayfasındaki etiket), sonraki 146. 29-146 arası her eşik aynı sonucu verir; 50 seçildi.
TARAMA_ESIGI_KARAKTER_SAYFA = 50


def _metni_oku(yol):
    """('metinli'|'taranmis'|'hatali', sayfa_metinleri, ayrıntı). Onarılmış (kesik) PDF hatalı sayılır."""
    try:
        with pymupdf.open(yol) as doc:
            if doc.is_repaired or len(doc) == 0:
                return "hatali", [], "kesik ya da onarılmış PDF"
            sayfalar = [p.get_text() for p in doc]
    except pymupdf.FileDataError as e:  # boş dosya da bu sınıftan (EmptyFileError)
        return "hatali", [], str(e)
    karakter = sum(len(s.strip()) for s in sayfalar)
    if karakter / len(sayfalar) < TARAMA_ESIGI_KARAKTER_SAYFA:
        return "taranmis", [], ""
    return "metinli", sayfalar, ""


def _onceki_txt_adlari(txt_dizini):
    """Önceki koşunun `_ozet.json`unda metinli görünen PDF'lerin txt adları (hattın ürettiği dosyalar)."""
    try:
        onceki = json.loads((txt_dizini / "_ozet.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()
    return {f"{Path(ad).stem}.txt" for ad in onceki.get("metinli", [])}


def metin_cikar_dizin(pdf_dizini, txt_dizini):
    """Dizindeki her PDF için metinliyse <ad>.txt yazar; `_ozet.json` yazıp özeti döndürür.

    Koşu başında yalnız hattın önceki koşuda ürettiği ve bu koşuda PDF'i olan txt'ler silinir (eski metin
    özetle çelişmesin); elle konmuş dosyaya dokunulmaz. Sembolik bağlı PDF okunmaz, hatalı listesine girer."""
    txt_dizini = Path(txt_dizini)
    txt_dizini.mkdir(parents=True, exist_ok=True)
    pdfler = sorted(p for p in Path(pdf_dizini).iterdir() if p.suffix.lower() == ".pdf")
    eski = _onceki_txt_adlari(txt_dizini) | {f"{p.stem}.txt" for p in pdfler}
    for ad in eski:
        (txt_dizini / ad).unlink(
            missing_ok=True
        )  # bağsa bağın kendisi silinir, hedefi değil
    ozet = {"toplam": 0, "metinli": [], "taranmis": [], "hatali": []}
    for pdf in pdfler:
        ozet["toplam"] += 1
        if pdf.is_symlink():
            ozet["hatali"].append({"dosya": pdf.name, "neden": "sembolik bağ izlenmez"})
            continue
        durum, sayfalar, ayrinti = _metni_oku(pdf)
        if durum == "hatali":
            ozet["hatali"].append({"dosya": pdf.name, "neden": ayrinti})
            continue
        ozet[durum].append(pdf.name)
        if durum == "metinli":
            (txt_dizini / f"{pdf.stem}.txt").write_text(
                "\n".join(f"<<<SAYFA {i + 1}>>>\n{s}" for i, s in enumerate(sayfalar)),
                encoding="utf-8",
            )
    (txt_dizini / "_ozet.json").write_text(
        json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return ozet


@dataclass(frozen=True)
class EtkinMaddeBulunamadi:
    neden: str


@dataclass(frozen=True)
class EtkinMaddeKanitDisi:
    """Ad ayrıştırması bu sınıfta güvenilmez; adlar bilgi içindir, tutarlılık kanıtı sayılmaz."""

    neden: str
    adlar: list[str]


# 1:1 harf eşlemesi: indeks korunur. Đ/đ, OCR'da İ yerine çıkan karakterdir.
_KATLA = str.maketrans("İIıÎîĐđŞşÇçĞğÖöÜü", "iiiiiiissccggoouu")
_BOLUM2 = re.compile(
    r"kal\w?ta\w{1,3}f\W{1,6}(?:\w{0,2}e\W+)?kan\w{1,6}f", re.IGNORECASE
)
_ETKIN = re.compile(r"etk[ie]n\s+madde", re.IGNORECASE)
_BLOK_SONU = re.compile(r"yard\S{0,3}c\S?\s+madde|3\.?\s*farmas", re.IGNORECASE)
# Why: "Yardımcı madde" başlığı metinden düşmüşse ("Etkin madde: ... / (ler): ...") yetim "(ler):" bloğu bitirir
_YETIM_ETIKET = re.compile(r"\n\s*\(ler\)\s*:")
_ETIKET_MESAFE = 400
_BASLIK_YOK_MESAFE = 6000
_BIRIM = (
    r"(?:mg|mcg|µg|μg|ug|kg|g|gram|ml|l|iu|i\.u\.|ıu|ie|i\.e\.|iü|i\.ü\.|ü|%|mmol|meq|"
    r"mikrogram|miligram|mikrokuri|mci|mbq|gbq|milyon|mıu|miu)"
)
_MIKTAR = re.compile(rf"\d[\d.,]*\s*{_BIRIM}(?![a-zçğıöşü])", re.IGNORECASE)
# Why: segment başı/içi bu kelimeler adın değil cümle iskeletinin parçasıdır.
_ISKELET = frozenset(
    "her bir etkin madde maddeler olarak icin icerir icerisinde icermektedir "  # noqa: SIM905
    "tablet flakon ampul kapsul sase olcek siringa kalem doz dozunda de da cozelti cozeltide "
    "suspansiyon enjektor steril cozucu toplam sulandirildiginda adi miktari excess "
    "flakonda flakonu icinde tablette kapsulde ampulde "
    "surup surubun olcekte sonrasinda sonra basina elde edilir edildiginde edildikten "
    "ml mg mcg ise rekonstitue seyreltme nominal muhtevasi edilen sunlari yaklasik bulunmaktadir bulunur".split()
)
# Why: "Flakon B:" kit biçiminde ikinci kap tampon/çözücüdür; etkin madde ilk kaptadır (korpusta tek belge)
_IKINCI_KAP = re.compile(r"(?i:flakon)\s*[B-Z]\s*:")
# Why: cümle sonu nokta (önünde küçük harf ya da ")", ardında büyük harf); "I.U." ve "2,5" bölünmez
_FIIL = re.compile(
    r"i[çc]er(?:ir|mektedir)|bulun(?:ur|maktad[ıi]r)|ta[şs][ıi]r", re.IGNORECASE
)
_FIIL_ICERIR = re.compile(r"i[çc]er(?:ir|mektedir)", re.IGNORECASE)
_CUMLE_SONU = re.compile(r"(?<=[a-zçğıöşü)])\.\s+(?=[A-ZÇĞİÖŞÜ])")
_EK_TUZ = frozenset(
    {
        "MONONITRAT",
        "HCI",
        "HEKZAHIDRAT",
        "HIDRATE",
        "DIBAZIK",
        "MONOBAZIK",
        "TUZ",
        "TUZU",
    }
)
# Why: "Siponimod fumarik asit" bir ortak kristaldir (siponimod fumaric acid, EMA); koformer asit ad değildir.
# Yalnız önünde başka ad varken atılır; "pentetik asit", "sitrik asit" etkin madde olarak kalır.
_KOFORMER_ASIT = re.compile(r"(?<=\w) fumarik asit$")
# Takma ad: klavulanat -> klavulanik asit. Kaynak: WHO INN "clavulanic acid" (Türkçe: klavulanik asit);
# ilaclardb hem "Klavulanik Asit" hem "Potasyum Klavulanat" yazar, KÜB'ler iki biçimi de kullanır.
# Önek eşleşir: OCR/yan sözcük artıkları ("klavulanat syloid", "um klavulanat" - "potas yum" kırığı) ad olmaz.
_KLAVULANAT = re.compile(r"^(?:um )?klavul[ao]n(?:at|ik)\b.*$")


# Kanıt dışı işaretleri (Etkin madde bloğunda, harf katlamalı metinde aranır). Ölçüt KÜB metnindeki
# belirgin ifadelerdir; ürün adı ya da tahmin yok.
_KANIT_DISI_ISARET = (
    (
        re.compile(r"\basi\b|\basisi\b|\bvirus"),
        "aşı (aşı/virüs ifadesi)",
    ),
    (
        re.compile(r"rekombinant|monoklonal|biyobenzer|dna teknolojisi"),
        "biyolojik ürün (rekombinant/monoklonal)",
    ),
    (
        re.compile(r"insan plazma|plazma kaynakli|plazmasindan|immunoglobulin"),
        "plazma ürünü (insan plazması/immünoglobulin)",
    ),
    (re.compile(r"ekstre|ekstrak"), "bitkisel ürün (ekstre)"),
    # ATC satırı olmayan aşı/serum/lizat belgeleri (tur 2 incelemesi; "immünglobülin" yazımı dahil)
    (
        re.compile(r"\b(?:toksoid|lizat|lysat|antiserum|antikuduz)"),
        "aşı/serum/bakteri lizatı",
    ),
    (re.compile(r"\bimm?unglobulin"), "plazma ürünü (immünoglobulin)"),
    (re.compile(r"parenteral beslen"), "parenteral beslenme çözeltisi"),
)
# KÜB 5.1 "ATC kodu" satırı; ön ekler WHO ATC dizininden (WHO Collaborating Centre for Drug Statistics
# Methodology, atcddd.fhi.no): J07 Vaccines, J06 Immune sera and immunoglobulins, B05BA Solutions for
# parenteral nutrition, B05AA Blood substitutes and plasma protein fractions, B02BD Blood coagulation factors,
# V09 Diagnostic radiopharmaceuticals, V10 Therapeutic radiopharmaceuticals.
# Why: taranmış KÜB'lerde OCR "J06" yerine "JO6" yazar; [O0] kabul edilip 0'a çevrilir.
_ATC = re.compile(r"ATC\s*kodu\s*:?\s*([A-Z][\dO]{2}[A-Z]{0,2}\d{0,2})", re.IGNORECASE)
_KANIT_DISI_ATC = {
    "J07": "aşı",
    "J06": "bağışıklık serumu/immünoglobulin",
    "B05BA": "parenteral beslenme çözeltisi",
    "B05AA": "kan ikamesi/plazma protein fraksiyonu",
    "B02BD": "kan pıhtılaşma faktörü",
    # Not: istekte sayılmayan ek sınıf; radyofarmasötik KÜB'lerinde "kalibrasyon saatinde", "kev" gibi
    # cümle artıkları ad oluyor (V09 belgelerinin yaklaşık yarısı).
    "V09": "tanısal radyofarmasötik",
    "V10": "tedavi edici radyofarmasötik",
    # Biyolojik sınıflar (tur 6, inceleme koşulu b); WHO ATC dizini sınıf adları. Küçük molekül içeren
    # sınıflar (B03XA roksadustat, B06AC ikatibant, L04AA mikofenolat, G03GB klomifen) yalnız biyolojik
    # üyelerin koduyla ya da hiç alınmadı; fazla işaret güvenli yöndedir (kanıt eksikliği), eksik işaret değil.
    "B06AC01": "C1-esteraz inhibitörü (insan plazması)",
    "B02BB": "fibrinojen",
    "B02BC": "doku yapıştırıcısı (fibrinojen/trombin)",
    "L03AB": "interferon",
    "H01AB": "tirotropin",
    "G03GA": "gonadotropin",
    "A16AB": "enzim (enzim replasman tedavisi)",
    "B01AD": "enzim (fibrinolitik)",
    "B03XA01": "eritropoetin",
    "B03XA02": "darbepoetin",
    "B03XA03": "metoksi polietilen glikol-epoetin beta",
    "B03XA06": "lüspatersept",
    "A10A": "insülin",
    "L01F": "monoklonal antikor",
    "L04AA04": "antitimosit immünoglobulin",
    "L04AB": "TNF-alfa inhibitörü (biyolojik)",
    "L04AC": "interlökin inhibitörü (biyolojik)",
    "L04AG": "monoklonal antikor",
}


# "Vitamin B1 (Tiamin HCl)" parantezi eş addır; "Vitamin D3 (koyun yününden elde edilir)" kaynak notudur.
_KAYNAK_PARANTEZ = re.compile(r"elde|üretil|kaynak", re.IGNORECASE)


def _katla(s):
    return s.translate(_KATLA).lower()


def _ilk_cumle(blok):
    """İlk miktardan sonra, fiille biten bir cümlenin ardından gelen açıklama cümlelerini keser.

    Sonraki cümle de "içerir" diyorsa (beyaz/pembe tablet) kardeş cümledir, kesilmez; açıklama
    cümleleri (seyreltme, güç, kaynak, "... bulunmaktadır") ad üretmesin diye atılır."""
    miktar = _MIKTAR.search(blok)
    if not miktar:
        return blok
    sinirlar = list(_CUMLE_SONU.finditer(blok, miktar.end()))
    for sinir, sonraki in zip(sinirlar, [*sinirlar[1:], None]):
        biten = blok[: sinir.start()]
        sonraki_cumle = blok[sinir.end() : sonraki.start() if sonraki else None]
        if _FIIL.search(biten) and not _FIIL_ICERIR.search(sonraki_cumle):
            return biten
    return blok


def _kucuk(s):
    # Why: KÜB metinleri latince ilaç adlarını ASCII "I" ile yazar (Indometazin, Demir III, IgG);
    # Türkçe kuralı (I -> ı) "ındometazin", "demir ııı" üretir. Kaynakta küçük "ı" varsa korunur.
    # rxlab.text.normalize_ad kullanılamaz: rakamı atar ("vitamin d3") ve ç/ö/ü'yü ASCII'ye katlar.
    return s.replace("İ", "i").replace("I", "i").lower()


def _iskelet_mi(kelime):
    return _katla(kelime) in _ISKELET or kelime.startswith("/")  # "/ml": birim artığı


def _adi_temizle(parca):
    """Tek bir segment parçasından etkin madde adı (tuz ve rakamsız uç ayrılır) ya da None."""
    # "500 mg imipeneme eşdeğer 542,5 mg imipenem monohidrat": eşdeğer'den önceki ifade çekim ekli addır.
    parca = re.split(r"e[şs]\s*de[ğg]er\w*", parca, flags=re.IGNORECASE)[-1]
    parca = re.sub(r"^\s*miktarda\b", "", parca)
    kelimeler = [re.sub(r"[’'].*$", "", k.strip("*.,;:-’'")) for k in parca.split()]
    kelimeler = [k for k in kelimeler if k and not re.fullmatch(r"\d*H2O", k)]
    if not kelimeler or kelimeler[-1].lower() in (
        "içerir",
        "içermektedir",
        "bulunur",
        "bulunmaktadır",
    ):
        kelimeler = kelimeler[:-1]
    # Cümle iskeleti kelimelerinden (Her, Adı, Miktarı...) sonraki uç parça addır.
    while kelimeler and any(_iskelet_mi(k) for k in kelimeler):
        kelimeler = kelimeler[[_iskelet_mi(k) for k in kelimeler].index(True) + 1 :]
    while len(kelimeler) > 1 and re.match(r"[%\d]", kelimeler[0]):
        kelimeler = kelimeler[1:]
    if not kelimeler:
        return None
    govde = [k for k in kelimeler if norm(k) not in TUZ | _EK_TUZ]
    # Hepsi tuz sözcüğüyse ("sodyum klorür") ad kendisidir; yalnız "tuzu" ad değildir.
    govde = govde or [k for k in kelimeler if norm(k) not in ("TUZ", "TUZU")]
    if not govde:
        return None
    govde = [govde[0]] + [k for k in govde[1:] if k != kelimeler[0]]
    ad = _kucuk(" ".join(govde))
    ad = _KOFORMER_ASIT.sub("", ad)
    ad = _KLAVULANAT.sub("klavulanik asit", ad)
    return ad if len(ad) >= 3 and not re.fullmatch(r"[\d.,]+", ad) else None


def _ham_blok(metin):
    """(blok, etiketli) ya da EtkinMaddeBulunamadi: Bölüm 2 "Etkin madde" bloğu, "Yardımcı madde"ye kadar."""
    katli = _katla(metin)
    b2 = _BOLUM2.search(katli)
    if b2:
        e = _ETKIN.search(katli, b2.end(), b2.end() + _ETIKET_MESAFE)
        bas = (
            e.end() if e else b2.end()
        )  # etiket yoksa tüm Bölüm 2 gövdesi (düşük güven)
    else:
        # Bozuk başlıkta (OCR) etiket KÜB'ün başında aranır; Bölüm 2 en başta gelir.
        e = _ETKIN.search(katli, 0, _BASLIK_YOK_MESAFE)
        if not e:
            return EtkinMaddeBulunamadi("Bölüm 2 başlığı ve Etkin madde etiketi yok")
        bas = e.end()
    son = _BLOK_SONU.search(katli, bas)
    yetim = _YETIM_ETIKET.search(
        katli, bas + len(katli[bas:]) - len(katli[bas:].lstrip()) + 1
    )
    uc = min((m.start() for m in (son, yetim) if m), default=bas + 1500)
    return metin[bas:uc], bool(e)


def _adlari_ayikla(blok, etiketli):
    if not etiketli and (ilk := re.search(r"\bi[çc]erir", blok, re.IGNORECASE)):
        blok = blok[
            : ilk.end()
        ]  # etiketsiz bloğun ilk cümlesi ("Her flakon 100 mg X içerir")
    blok = _ilk_cumle(_IKINCI_KAP.split(blok)[0])
    blok = re.sub(r"^\s*(?:\(ler\)|ler)?\s*:?", "", blok)
    blok = re.sub(r"[.…_]{3,}|[…\uf000-\uf0ff•−–]+", " ", blok)
    blok = re.sub(
        r"\bVitamin\s+\S+\s*\(([^()]+)\)",
        lambda m: m[0] if _KAYNAK_PARANTEZ.search(m[1]) else m[1],
        blok,
        flags=re.IGNORECASE,
    )
    while (yeni := re.sub(r"\([^()]*\)", " ", blok)) != blok:
        blok = yeni
    blok = re.sub(r"[()]", " ", blok)  # eşsiz kalan parantez (kesilmiş blok, OCR)
    adlar = []
    for segment in _MIKTAR.split(re.sub(r"\s+", " ", blok)):
        for parca in re.split(r"[:;,+]| ve | ile ", segment):
            ad = _adi_temizle(parca)
            if ad and ad not in adlar:
                adlar.append(ad)
    return adlar


def _kanit_disi_nedeni(metin, blok):
    """Kanıt dışı sınıfın gerekçesi ya da None. Önce bloktaki metin işareti, sonra KÜB'ün kendi ATC kodu."""
    katli = _katla(blok)
    for desen, neden in _KANIT_DISI_ISARET:
        if desen.search(katli):
            return neden
    if atc := _ATC.search(metin):
        kod = re.sub(
            r"(?<=^[A-Z])O|(?<=^[A-Z]\d)O",
            "0",
            atc.group(1).upper(),
        )
        for onek, neden in _KANIT_DISI_ATC.items():
            if kod.startswith(onek):
                return f"ATC {kod}: {neden}"
    return None


def kub_etkin_maddeler(
    metin: str,
) -> list[str] | EtkinMaddeKanitDisi | EtkinMaddeBulunamadi:
    """KÜB metninin Bölüm 2 "Etkin madde" bloğundan etkin madde adlarını (tuz/eşdeğer ayrılmış) çıkarır.

    Bulamazsa boş liste değil EtkinMaddeBulunamadi döner (K64: sessiz boş liste yok). Aşı, biyolojik,
    plazma ürünü, bitkisel ve parenteral beslenme belgelerinde adlar EtkinMaddeKanitDisi içinde gelir:
    ölçümde bu sınıfın doğruluğu %10 idi, ad kanıt olarak kullanılmaz."""
    ham = _ham_blok(metin)
    if isinstance(ham, EtkinMaddeBulunamadi):
        return ham
    blok, etiketli = ham
    adlar = _adlari_ayikla(blok, etiketli)
    if neden := _kanit_disi_nedeni(metin, blok):
        return EtkinMaddeKanitDisi(neden, adlar)
    return adlar or EtkinMaddeBulunamadi("Etkin madde bloğundan ad çıkmadı")


def supheli_mi(adlar: list[str]) -> bool:
    """Ad listesi gürültü taşıyor olabilir mi: bir ad 4 kelimeden uzun ya da hem "/" hem rakam içeriyor."""
    return any(len(a.split()) > 4 or ("/" in a and re.search(r"\d", a)) for a in adlar)


if __name__ == "__main__":
    t0 = time.monotonic()
    o = metin_cikar_dizin(sys.argv[1], sys.argv[2])
    print(
        {k: (len(v) if isinstance(v, list) else v) for k, v in o.items()},
        f"{time.monotonic() - t0:.1f} sn",
    )
