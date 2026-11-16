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

from rxlab.parsers.kub_targets import SALT, normalize

# Why: 2818 PDF'in sayfa başı karakter dağılımı iki modlu: 107 dosya 0, sonra 28,9 (7 sayfalık
# taramanın 3 sayfasındaki etiket), sonraki 146. 29-146 arası her eşik aynı sonucu verir; 50 seçildi.
SCAN_THRESHOLD_CHARS_PER_PAGE = 50


def _read_text(path):
    """('with_text'|'scanned'|'broken', sayfa_metinleri, ayrıntı). Onarılmış (kesik) PDF hatalı sayılır."""
    try:
        with pymupdf.open(path) as doc:
            if doc.is_repaired or len(doc) == 0:
                return "broken", [], "truncated or repaired PDF"
            pages = [p.get_text() for p in doc]
    except pymupdf.FileDataError as e:  # boş dosya da bu sınıftan (EmptyFileError)
        return "broken", [], str(e)
    char = sum(len(s.strip()) for s in pages)
    if char / len(pages) < SCAN_THRESHOLD_CHARS_PER_PAGE:
        return "scanned", [], ""
    return "with_text", pages, ""


def _previous_txt_names(txt_dir):
    """Önceki koşunun `_summary.json`un with_text listesindeki PDF'lerin txt adları (hattın ürettiği dosyalar)."""
    try:
        previous = json.loads((txt_dir / "_summary.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()
    return {f"{Path(name).stem}.txt" for name in previous.get("with_text", [])}


def extract_text_dir(pdf_dir, txt_dir):
    """Dizindeki her PDF için metinliyse <ad>.txt yazar; `_summary.json` yazıp özeti döndürür.

    Koşu başında yalnız hattın önceki koşuda ürettiği ve bu koşuda PDF'i olan txt'ler silinir (eski metin
    özetle çelişmesin); elle konmuş dosyaya dokunulmaz. Sembolik bağlı PDF okunmaz, broken listesine girer."""
    txt_dir = Path(txt_dir)
    txt_dir.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(p for p in Path(pdf_dir).iterdir() if p.suffix.lower() == ".pdf")
    old = _previous_txt_names(txt_dir) | {f"{p.stem}.txt" for p in pdfs}
    for name in old:
        (txt_dir / name).unlink(
            missing_ok=True
        )  # bağsa bağın kendisi silinir, hedefi değil
    summary = {"total": 0, "with_text": [], "scanned": [], "broken": []}
    for pdf in pdfs:
        summary["total"] += 1
        if pdf.is_symlink():
            summary["broken"].append(
                {"file": pdf.name, "reason": "symlink not followed"}
            )
            continue
        status, pages, detail = _read_text(pdf)
        if status == "broken":
            summary["broken"].append({"file": pdf.name, "reason": detail})
            continue
        summary[status].append(pdf.name)
        if status == "with_text":
            (txt_dir / f"{pdf.stem}.txt").write_text(
                "\n".join(f"<<<SAYFA {i + 1}>>>\n{s}" for i, s in enumerate(pages)),
                encoding="utf-8",
            )
    (txt_dir / "_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return summary


@dataclass(frozen=True)
class ActiveIngredientNotFound:
    reason: str


@dataclass(frozen=True)
class ActiveIngredientOutOfEvidence:
    """Ad ayrıştırması bu sınıfta güvenilmez; adlar bilgi içindir, tutarlılık kanıtı sayılmaz."""

    reason: str
    names: list[str]


# 1:1 harf eşlemesi: indeks korunur. Đ/đ, OCR'da İ yerine çıkan karakterdir.
_FOLD = str.maketrans("İIıÎîĐđŞşÇçĞğÖöÜü", "iiiiiiissccggoouu")
_SECTION2 = re.compile(
    r"kal\w?ta\w{1,3}f\W{1,6}(?:\w{0,2}e\W+)?kan\w{1,6}f", re.IGNORECASE
)
_ACTIVE = re.compile(r"etk[ie]n\s+madde", re.IGNORECASE)
_BLOCK_END = re.compile(r"yard\S{0,3}c\S?\s+madde|3\.?\s*farmas", re.IGNORECASE)
# Why: "Yardımcı madde" başlığı metinden düşmüşse ("Etkin madde: ... / (ler): ...") yetim "(ler):" bloğu bitirir
_ORPHAN_LABEL = re.compile(r"\n\s*\(ler\)\s*:")
_LABEL_DISTANCE = 400
_NO_HEADING_DISTANCE = 6000
_UNIT = (
    r"(?:mg|mcg|µg|μg|ug|kg|g|gram|ml|l|iu|i\.u\.|ıu|ie|i\.e\.|iü|i\.ü\.|ü|%|mmol|meq|"
    r"mikrogram|miligram|mikrokuri|mci|mbq|gbq|milyon|mıu|miu)"
)
_AMOUNT = re.compile(rf"\d[\d.,]*\s*{_UNIT}(?![a-zçğıöşü])", re.IGNORECASE)
# Why: segment başı/içi bu kelimeler adın değil cümle iskeletinin parçasıdır.
_SKELETON = frozenset(
    "her bir etkin madde maddeler olarak icin icerir icerisinde icermektedir "  # noqa: SIM905
    "tablet flakon ampul kapsul sase olcek siringa kalem doz dozunda de da cozelti cozeltide "
    "suspansiyon enjektor steril cozucu toplam sulandirildiginda adi miktari excess "
    "flakonda flakonu icinde tablette kapsulde ampulde "
    "surup surubun olcekte sonrasinda sonra basina elde edilir edildiginde edildikten "
    "ml mg mcg ise rekonstitue seyreltme nominal muhtevasi edilen sunlari yaklasik bulunmaktadir bulunur".split()
)
# Why: "Flakon B:" kit biçiminde ikinci kap tampon/çözücüdür; etkin madde ilk kaptadır (korpusta tek belge)
_SECOND_CAP = re.compile(r"(?i:flakon)\s*[B-Z]\s*:")
# Why: cümle sonu nokta (önünde küçük harf ya da ")", ardında büyük harf); "I.U." ve "2,5" bölünmez
_VERB = re.compile(
    r"i[çc]er(?:ir|mektedir)|bulun(?:ur|maktad[ıi]r)|ta[şs][ıi]r", re.IGNORECASE
)
_VERB_CONTAINS = re.compile(r"i[çc]er(?:ir|mektedir)", re.IGNORECASE)
_SENTENCE_END = re.compile(r"(?<=[a-zçğıöşü)])\.\s+(?=[A-ZÇĞİÖŞÜ])")
_EK_SALT = frozenset(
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
_COFORMER_ACID = re.compile(r"(?<=\w) fumarik asit$")
# Takma ad: klavulanat -> klavulanik asit. Kaynak: WHO INN "clavulanic acid" (Türkçe: klavulanik asit);
# ilaclardb hem "Klavulanik Asit" hem "Potasyum Klavulanat" yazar, KÜB'ler iki biçimi de kullanır.
# Önek eşleşir: OCR/yan sözcük artıkları ("klavulanat syloid", "um klavulanat" - "potas yum" kırığı) ad olmaz.
_CLAVULANATE = re.compile(r"^(?:um )?klavul[ao]n(?:at|ik)\b.*$")


# Kanıt dışı işaretleri (Etkin madde bloğunda, harf katlamalı metinde aranır). Ölçüt KÜB metnindeki
# belirgin ifadelerdir; ürün adı ya da tahmin yok.
_OUT_OF_EVIDENCE_FLAG = (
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
_OUT_OF_EVIDENCE_ATC = {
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
_SOURCE_PARENTHESIS = re.compile(r"elde|üretil|kaynak", re.IGNORECASE)


def _fold(s):
    return s.translate(_FOLD).lower()


def _first_sentence(block):
    """İlk miktardan sonra, fiille biten bir cümlenin ardından gelen açıklama cümlelerini keser.

    Sonraki cümle de "içerir" diyorsa (beyaz/pembe tablet) kardeş cümledir, kesilmez; açıklama
    cümleleri (seyreltme, güç, kaynak, "... bulunmaktadır") ad üretmesin diye atılır."""
    amount = _AMOUNT.search(block)
    if not amount:
        return block
    bounds = list(_SENTENCE_END.finditer(block, amount.end()))
    for bound, following in zip(bounds, [*bounds[1:], None]):
        ending = block[: bound.start()]
        next_sentence = block[bound.end() : following.start() if following else None]
        if _VERB.search(ending) and not _VERB_CONTAINS.search(next_sentence):
            return ending
    return block


def _lower(s):
    # Why: KÜB metinleri latince ilaç adlarını ASCII "I" ile yazar (Indometazin, Demir III, IgG);
    # Türkçe kuralı (I -> ı) "ındometazin", "demir ııı" üretir. Kaynakta küçük "ı" varsa korunur.
    # rxlab.text.normalize_name kullanılamaz: rakamı atar ("vitamin d3") ve ç/ö/ü'yü ASCII'ye katlar.
    return s.replace("İ", "i").replace("I", "i").lower()


def _is_skeleton(term):
    return _fold(term) in _SKELETON or term.startswith("/")  # "/ml": birim artığı


def _clean_name(part):
    """Tek bir segment parçasından etkin madde adı (tuz ve rakamsız uç ayrılır) ya da None."""
    # "500 mg imipeneme eşdeğer 542,5 mg imipenem monohidrat": eşdeğer'den önceki ifade çekim ekli addır.
    part = re.split(r"e[şs]\s*de[ğg]er\w*", part, flags=re.IGNORECASE)[-1]
    part = re.sub(r"^\s*miktarda\b", "", part)
    terms = [re.sub(r"[’'].*$", "", k.strip("*.,;:-’'")) for k in part.split()]
    terms = [k for k in terms if k and not re.fullmatch(r"\d*H2O", k)]
    if not terms or terms[-1].lower() in (
        "içerir",
        "içermektedir",
        "bulunur",
        "bulunmaktadır",
    ):
        terms = terms[:-1]
    # Cümle iskeleti kelimelerinden (Her, Adı, Miktarı...) sonraki uç parça addır.
    while terms and any(_is_skeleton(k) for k in terms):
        terms = terms[[_is_skeleton(k) for k in terms].index(True) + 1 :]
    while len(terms) > 1 and re.match(r"[%\d]", terms[0]):
        terms = terms[1:]
    if not terms:
        return None
    body = [k for k in terms if normalize(k) not in SALT | _EK_SALT]
    # Hepsi tuz sözcüğüyse ("sodyum klorür") ad kendisidir; yalnız "tuzu" ad değildir.
    body = body or [k for k in terms if normalize(k) not in ("TUZ", "TUZU")]
    if not body:
        return None
    body = [body[0]] + [k for k in body[1:] if k != terms[0]]
    name = _lower(" ".join(body))
    name = _COFORMER_ACID.sub("", name)
    name = _CLAVULANATE.sub("klavulanik asit", name)
    return name if len(name) >= 3 and not re.fullmatch(r"[\d.,]+", name) else None


def _raw_block(text):
    """(blok, etiketli) ya da ActiveIngredientNotFound: Bölüm 2 "Etkin madde" bloğu, "Yardımcı madde"ye kadar."""
    fold = _fold(text)
    b2 = _SECTION2.search(fold)
    if b2:
        e = _ACTIVE.search(fold, b2.end(), b2.end() + _LABEL_DISTANCE)
        start = (
            e.end() if e else b2.end()
        )  # etiket yoksa tüm Bölüm 2 gövdesi (düşük güven)
    else:
        # Bozuk başlıkta (OCR) etiket KÜB'ün başında aranır; Bölüm 2 en başta gelir.
        e = _ACTIVE.search(fold, 0, _NO_HEADING_DISTANCE)
        if not e:
            return ActiveIngredientNotFound(
                "Bölüm 2 başlığı ve Etkin madde etiketi yok"
            )
        start = e.end()
    last = _BLOCK_END.search(fold, start)
    orphan = _ORPHAN_LABEL.search(
        fold, start + len(fold[start:]) - len(fold[start:].lstrip()) + 1
    )
    endpoint = min((m.start() for m in (last, orphan) if m), default=start + 1500)
    return text[start:endpoint], bool(e)


def _extract_names(block, labeled):
    if not labeled and (first := re.search(r"\bi[çc]erir", block, re.IGNORECASE)):
        block = block[
            : first.end()
        ]  # etiketsiz bloğun ilk cümlesi ("Her flakon 100 mg X içerir")
    block = _first_sentence(_SECOND_CAP.split(block)[0])
    block = re.sub(r"^\s*(?:\(ler\)|ler)?\s*:?", "", block)
    block = re.sub(r"[.…_]{3,}|[…\uf000-\uf0ff•−–]+", " ", block)
    block = re.sub(
        r"\bVitamin\s+\S+\s*\(([^()]+)\)",
        lambda m: m[0] if _SOURCE_PARENTHESIS.search(m[1]) else m[1],
        block,
        flags=re.IGNORECASE,
    )
    while (new := re.sub(r"\([^()]*\)", " ", block)) != block:
        block = new
    block = re.sub(r"[()]", " ", block)  # eşsiz kalan parantez (kesilmiş blok, OCR)
    names = []
    for segment in _AMOUNT.split(re.sub(r"\s+", " ", block)):
        for part in re.split(r"[:;,+]| ve | ile ", segment):
            name = _clean_name(part)
            if name and name not in names:
                names.append(name)
    return names


def _out_of_evidence_reason(text, block):
    """Kanıt dışı sınıfın gerekçesi ya da None. Önce bloktaki metin işareti, sonra KÜB'ün kendi ATC kodu."""
    fold = _fold(block)
    for pattern, reason in _OUT_OF_EVIDENCE_FLAG:
        if pattern.search(fold):
            return reason
    if atc := _ATC.search(text):
        code = re.sub(
            r"(?<=^[A-Z])O|(?<=^[A-Z]\d)O",
            "0",
            atc.group(1).upper(),
        )
        for prefix, reason in _OUT_OF_EVIDENCE_ATC.items():
            if code.startswith(prefix):
                return f"ATC {code}: {reason}"
    return None


def kub_active_ingredients(
    text: str,
) -> list[str] | ActiveIngredientOutOfEvidence | ActiveIngredientNotFound:
    """KÜB metninin Bölüm 2 "Etkin madde" bloğundan etkin madde adlarını (tuz/eşdeğer ayrılmış) çıkarır.

    Bulamazsa boş liste değil ActiveIngredientNotFound döner (K64: sessiz boş liste yok). Aşı, biyolojik,
    plazma ürünü, bitkisel ve parenteral beslenme belgelerinde adlar ActiveIngredientOutOfEvidence içinde gelir:
    ölçümde bu sınıfın doğruluğu %10 idi, ad kanıt olarak kullanılmaz."""
    raw = _raw_block(text)
    if isinstance(raw, ActiveIngredientNotFound):
        return raw
    block, labeled = raw
    names = _extract_names(block, labeled)
    if reason := _out_of_evidence_reason(text, block):
        return ActiveIngredientOutOfEvidence(reason, names)
    return names or ActiveIngredientNotFound("Etkin madde bloğundan ad çıkmadı")


def is_suspicious(names: list[str]) -> bool:
    """Ad listesi gürültü taşıyor olabilir mi: bir ad 4 kelimeden uzun ya da hem "/" hem rakam içeriyor."""
    return any(len(a.split()) > 4 or ("/" in a and re.search(r"\d", a)) for a in names)


if __name__ == "__main__":
    t0 = time.monotonic()
    o = extract_text_dir(sys.argv[1], sys.argv[2])
    print(
        {k: (len(v) if isinstance(v, list) else v) for k, v in o.items()},
        f"{time.monotonic() - t0:.1f} sn",
    )
