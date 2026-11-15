"""SUT EK-4/D, EK-4/E (docx) ve EK-4/A (xlsx) → rules/ek4d.json, ek4e.json, ek4a.json (Kart 1.1.a-c).

Kullanım: bash scripts/ek4d_docx.sh && uv run python -m rxlab.parsers.parse_sut
EK-4/E ve EK-4/A doğrudan SUT ZIP'inden okunur (ZIP güvenilmez veri: açılmaz, yalnız bellekte ayrıştırılır).
"""

import hashlib
import io
import json
import re
import zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

from pydantic import BaseModel

from rxlab.contracts.ek4a import Ek4aSatiri, Ek4aTablosu
from rxlab.contracts.ek4d import Dugum, Ek4dTablosu, IcdSatiri
from rxlab.contracts.ek4e import Ek4eElle, Ek4eSatiri, Ek4eTablosu
from rxlab.contracts.table_meta import TabloUstVeri
from rxlab.parsers.parse_ilaclardb import guc_mg

KOK = Path(__file__).resolve().parents[3]
EK4D_DOCX = KOK / "sources" / "sut" / "ek4d.docx"
SUT_ZIP = (
    KOK / "sources" / "sut" / "2026.10.02-Degisiklik-Teblig-Islenmis-Guncel-2013-SUT.zip"
)
_EK4_DIZINI = "2026.10.02-Değişiklik Tebliği İşlenmiş Güncel 2013 SUT/EK-4 LİSTELERİ/"
EK4E_UYE = (
    _EK4_DIZINI
    + "EK-4E SİSTEMİK ANTİMİKROBİK VE DİĞER İLAÇLARIN REÇETELEME KURALLARI LİSTESİ.docx"
)
EK4E_SHA256 = "6cafffd0278c99d119bd64f43ee2359b029c897bb2c66efde48e6c358cf33009"
EK4A_UYE = _EK4_DIZINI + "EK-4A BEDELİ ÖDENECEK İLAÇLAR LİSTESİ.xlsx"
EK4A_SHA256 = "927918fa6c7459c27bc01619722a9ee6f69cf6eb49ccb7d620534788b453935a"

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
# Why: "9.2.1. 6-Merkaptopürin" numarası 9.2.1'dir; devam eden rakam grubunu "." ya da boşluk ya da harf izlemeli
_NUMARA = re.compile(
    r"^(\d{1,2}(?:\.\s?\d{1,2}(?=[.\s]|[^\W\d_]))*)(?:\.\s*|\s+|(?=[^\W\d_]))(\S.*)"
)
_DEGISIKLIK_NOTU = re.compile(r"^(?:\(\s*(?:Ek|Değişik|Mülga)\s*:[^)]*\)\s*)+")
_EK_NOTU_SONDA = re.compile(r"\s*\(\s*Ek\s*:[^)]*\)\s*$")
_ICD_KODU = re.compile(r"[A-Z]\d{2}(?:\.\d{1,2})?(?:-[A-Z]\d{2}(?:\.\d{1,2})?)?")
_ICD_PARANTEZ = re.compile(r"\(([A-Z]\d{2}(?:\.\d)?[^)]*)\)")
_ICD_PARANTEZ_GENIS = re.compile(r"\([A-Z]\d{2}[^)]*\)")
_AD_SONU = re.compile(r"\s*[\(*:]")
# shortcut: sezgisel anahtar sözcük listesi; 2.3'te elle doğrulanır
_SINIF = re.compile(
    r"ilaçlar|preparat|ürünleri|analog|grubu|sıvılar|ajanlar|müstahzar|faktörler"
    r"|inhibitör|antibiyotik|steroid|analjezik|supressif|vitamin|hormon",
    re.IGNORECASE,
)
_NOT_BASLANGICI = "1- Bu liste"


def icd_normallestir(ham: str) -> str | None:
    """Boşluk, †/‡/* işareti ve sondaki (Ek: ...) notunu atar; ICD koduna dönmüyorsa None."""
    kod = _EK_NOTU_SONDA.sub("", ham)
    kod = re.sub(r"\s+", "", kod).rstrip("†‡*")
    kod = re.sub(r"-{2,}", "-", kod)
    return kod if _ICD_KODU.fullmatch(kod) else None


def _metin(oge: ElementTree.Element, ayrac: str) -> str:
    return ayrac.join(t.text or "" for t in oge.iter(f"{_W}t")).strip()


def _govde(docx: Path) -> ElementTree.Element:
    with zipfile.ZipFile(docx) as z:
        kok = ElementTree.fromstring(z.read("word/document.xml"))
    govde = kok.find(f"{_W}body")
    if govde is None:
        raise ValueError(f"{docx}: word/document.xml gövdesi yok")
    return govde


def icd_satirlari(govde: ElementTree.Element) -> list[IcdSatiri]:
    satirlar = []
    for tr in govde.iter(f"{_W}tr"):
        hucreler = [_metin(tc, " ") for tc in tr.iter(f"{_W}tc")]
        if not hucreler[0]:  # boş ayraç satırı
            continue
        kod = icd_normallestir(hucreler[0])
        satirlar.append(
            IcdSatiri(
                icd=kod,
                icd_ham=[hucreler[0]] if kod is None else [],
                ad=" ".join(h for h in hucreler[1:] if h),
            )
        )
    return satirlar


def _paragraflar(govde: ElementTree.Element) -> list[str]:
    # Why: tablo dışı paragraflar; liste NOT bölümüne kadar sürer
    ps = [_metin(p, "") for p in govde.findall(f"{_W}p")]
    return ps[: next(i for i, p in enumerate(ps) if p.startswith(_NOT_BASLANGICI))]


def agac(govde: ElementTree.Element) -> list[Dugum]:
    ham = []
    for p in _paragraflar(govde):
        m = _NUMARA.match(p)
        if m:
            ham.append(
                (m.group(1).replace(" ", ""), _DEGISIKLIK_NOTU.sub("", m.group(2)))
            )
    dugumler: list[Dugum] = []
    for i, (no, metin) in enumerate(ham):
        kodlar = [(h, icd_normallestir(h)) for h in _ICD_PARANTEZ.findall(metin)]
        icd = [k for _, k in kodlar if k is not None]
        icd_ham = [h for h, k in kodlar if k is None]
        yaprak = not (i + 1 < len(ham) and ham[i + 1][0].startswith(no + "."))
        atalar = [
            a
            for a, (ano, ametin) in enumerate(ham[:i])
            if no.startswith(ano + ".") and _ICD_PARANTEZ.search(ametin)
        ]
        hastalik = ham[atalar[-1]][0] if atalar else (no if kodlar else None)
        ad = _AD_SONU.split(metin)[0].strip()
        dugumler.append(
            Dugum(
                no=no,
                ad=ad,
                icd=icd,
                icd_ham=icd_ham,
                yildiz="*" in _ICD_PARANTEZ_GENIS.sub("", metin),
                yaprak=yaprak,
                hastalik=hastalik,
                sinif=bool(_SINIF.search(ad)),
            )
        )
    return _kan_hastaliklari_birlestir(
        dugumler, _bolum_icdleri(_paragraflar(govde), "8.1", "8.2")
    )


def _bolum_icdleri(paragraflar: list[str], bas: str, son: str) -> list[str]:
    """`bas` başlıklı paragraftan `son` başlıklı paragrafa kadar, numarasız alt başlıklar dahil bütün ICD kodları."""
    numara = lambda p: m.group(1).replace(" ", "") if (m := _NUMARA.match(p)) else None
    i = next((i for i, p in enumerate(paragraflar) if numara(p) == bas), None)
    j = next((j for j, p in enumerate(paragraflar) if numara(p) == son), None)
    if i is None or j is None:
        return []
    kodlar = (
        icd_normallestir(h) for p in paragraflar[i:j] for h in _ICD_PARANTEZ.findall(p)
    )
    return list(dict.fromkeys(k for k in kodlar if k is not None))


def _kan_hastaliklari_birlestir(
    dugumler: list[Dugum], birlesim: list[str]
) -> list[Dugum]:
    """8.2 "Yalnızca bu hastalıkların tedavisine yönelik..." düğümüne 8.1 bölümündeki (numarasız alt başlıklar
    dahil) bütün ICD kodlarının birleşimini verir (K66, K67); ICD'siz 8.2.x yaprakları bu düğümün hastalığına bağlanır (K66).

    Why: SUT 8.2, 8.1 hastalıklarını gösterir ama ICD yazmaz; ICD'siz yaprak denetimde hep KURAL_EKSIK
    kalırdı. Kendi ICD'si olan 8.2.x yaprağı (Şelatörler) olduğu gibi kalır.
    """
    kaynak = next((d for d in dugumler if d.no == "8.1"), None)
    hedef = next((d for d in dugumler if d.no == "8.2"), None)
    if kaynak is None or hedef is None:
        return dugumler
    sonuc = []
    for d in dugumler:
        if d is hedef:
            d = d.model_copy(update={"icd": birlesim, "hastalik": hedef.no})
        elif d.no.startswith("8.2.") and d.hastalik is None:
            d = d.model_copy(update={"hastalik": hedef.no})
        sonuc.append(d)
    return sonuc


def oku(docx: Path, kural_surum_tarihi: date) -> Ek4dTablosu:
    govde = _govde(docx)
    ust = TabloUstVeri(
        tablo="ek4d",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/D (sources/sut/KAYNAK.txt); "
            "son değişiklik RG 29/08/2026-33355/20-a md., yürürlük 05/09/2026"
        ),
        kural_surum_tarihi=kural_surum_tarihi,
        gecerlilik_son=None,
    )
    return Ek4dTablosu(ust=ust, satirlar=icd_satirlari(govde), dugumler=agac(govde))


# --- EK-4/E (Kart 1.1.b) ---

_DEGISIKLIK_NOTU_HER_YERDE = re.compile(
    r"\(?\s*(?:Ek|EK|Değişik|Mülga)\s*:\s*RG[^()]*?Yürürlük\s*:\s*[\d/ ]+\)?"
)
_KOD = r"(?:KY|UH-P|EHU\*{0,2}|A\s*[-–]?\s*72|K-AB)"
_KOD_SATIRI = re.compile(rf"^({_KOD}(?:\s*,\s*{_KOD})*)\s*(?:\((.*)\))?\s*$", re.DOTALL)
_ISARETSIZ = re.compile(r"[\s();,.]+")
# Why: AÇIKLAMALAR paragraflarının başı; kod → tanım paragrafını bulur
_KOD_TANIMI = {
    "KY": r"1\.\s*KY\s*:",
    "UH-P": r"2\.\s*UH-P\s*:",
    "EHU": r"4\.\s*EHU\s*\([^)]*\)\s*:",
    "EHU**": r"EHU\*\*\s*:",
    "A-72": r"5\.\s*A\s*[–-]\s*72\s*:",
    "APAT": r"6\.\s*APAT\s*:",
    "K-AB": r"8\.\s*K-AB[^:]*:",
}


def _zip_uyesi(zip_yolu: Path, uye: str, sha256: str) -> bytes:
    with zipfile.ZipFile(zip_yolu) as z:
        veri = z.read(uye)
    if hashlib.sha256(veri).hexdigest() != sha256:
        raise ValueError(f"{uye}: sha256 beklenenden farklı")
    return veri


def _ustu_cizili(calisma: ElementTree.Element) -> bool:
    isaret = calisma.find(f"{_W}rPr/{_W}strike")
    return isaret is not None and isaret.get(f"{_W}val") not in ("0", "false")


def _hucre_metni(tc: ElementTree.Element) -> tuple[str, str]:
    """(ham, etkin): ham bütün metin, etkin üstü çizili metin ve değişiklik notları atılmış hâl."""
    ham, etkin = [], []
    for p in tc.iter(f"{_W}p"):
        for r in p.iter(f"{_W}r"):
            metin = "".join(t.text or "" for t in r.iter(f"{_W}t"))
            ham.append(metin)
            if not _ustu_cizili(r):
                etkin.append(metin)
        ham.append(" ")
        etkin.append(" ")
    sade = [" ".join("".join(k).split()) for k in (ham, etkin)]
    return sade[0], " ".join(_DEGISIKLIK_NOTU_HER_YERDE.sub(" ", sade[1]).split())


def _baslik_duzeyi(metin: str) -> int:
    if re.match(r"\d+\s*-", metin):
        return 1
    return 2 if re.match(r"[A-Z]\)", metin) else 3


def _kodlar_ve_kosul(kural: str) -> tuple[list[str], str | None] | None:
    m = _KOD_SATIRI.match(kural)
    if m is None:
        return None
    kodlar = [
        re.sub(r"A\s*[-–]?\s*72", "A-72", k.strip()) for k in m.group(1).split(",")
    ]
    return kodlar, (m.group(2) or "").strip() or None


def kod_tanimlari(govde: ElementTree.Element) -> dict[str, str]:
    """AÇIKLAMALAR paragraflarından kod tanımı alıntısı; üstü çizili paragraf atlanır."""
    tanimlar = {}
    for p in govde.findall(f"{_W}p"):
        _, metin = _hucre_metni(p)
        for kod, desen in _KOD_TANIMI.items():
            m = re.match(desen, metin)
            if m:
                tanimlar[kod] = metin[m.end() :].strip()
    return tanimlar


def _ek4e_satiri(
    sira: int, bolum: str, hucreler: list[tuple[str, str]], elle: Ek4eElle
) -> Ek4eSatiri:
    (ham_no, _), (ham_ilac, etkin_ilac), (ham_kural, kural) = hucreler
    no = re.match(r"\d+(?:\.\d+)?", ham_no)
    alanlar = {
        "sira": sira,
        "bolum": bolum,
        "no": no.group() if no else "",
        "ilac": " ".join(_DEGISIKLIK_NOTU_HER_YERDE.sub(" ", ham_ilac).split()),
        "ham_kural": ham_kural,
        "kural": kural,
        "gecerli": all(_ISARETSIZ.sub("", m) for m in (etkin_ilac, kural)),
        "kodlar": [],
        "branslar": [],
        "rapor_gerekli": None,
        "ek_kosul": None,
        "serbest_metin": False,
        "devret": False,
        "yapilandirildi": None,
    }
    if not alanlar["gecerli"]:
        return Ek4eSatiri(**alanlar)
    kod = _kodlar_ve_kosul(kural)
    if kod is not None:
        alanlar["kodlar"], alanlar["ek_kosul"] = kod
        return Ek4eSatiri(**alanlar)
    # Why: satır sırası sabit ZIP'e (sha256 doğrulu) bağlı; elle kayıt yoksa yapılandırma eksiktir, sessiz geçilmez
    if sira not in elle.kurallar:
        raise ValueError(f"EK-4/E satır {sira}: serbest metin elle yapılandırılmamış")
    kayit = elle.kurallar[sira]
    if kayit.ilac != alanlar["ilac"]:
        raise ValueError(
            f"EK-4/E satır {sira}: elle kayıt {kayit.ilac!r} için yazılmış, satır {alanlar['ilac']!r}"
        )
    alanlar.update(kayit.model_dump(exclude={"ilac"}))
    alanlar.update(serbest_metin=True, yapilandirildi=elle.yapilandirildi)
    return Ek4eSatiri(**alanlar)


def ek4e_satirlari(govde: ElementTree.Element, elle: Ek4eElle) -> list[Ek4eSatiri]:
    satirlar: list[Ek4eSatiri] = []
    basliklar: dict[int, str] = {}
    sira = 0

    def baslik_ekle(metin: str) -> None:
        metin = " ".join(_DEGISIKLIK_NOTU_HER_YERDE.sub(" ", metin).split())
        duzey = _baslik_duzeyi(metin)
        for d in [d for d in basliklar if d >= duzey]:
            del basliklar[d]
        basliklar[duzey] = metin

    for dugum in govde:
        if dugum.tag == f"{_W}p":
            ham, _ = _hucre_metni(dugum)
            if ham.startswith("AÇIKLAMALAR"):
                break
            if re.match(r"\d+\s*-\s*\S", ham):
                baslik_ekle(ham)
        elif dugum.tag == f"{_W}tbl":
            for tr in dugum.iter(f"{_W}tr"):
                hucreler = [_hucre_metni(tc) for tc in tr.findall(f"{_W}tc")]
                ham_no = hucreler[0][0]
                if len(hucreler) < 3 or (
                    not hucreler[2][0] and not ham_no[:1].isdigit()
                ):
                    baslik_ekle(" ".join(h[0] for h in hucreler if h[0]))
                else:
                    satirlar.append(
                        _ek4e_satiri(
                            sira,
                            " / ".join(basliklar[d] for d in sorted(basliklar)),
                            hucreler,
                            elle,
                        )
                    )
                sira += 1
    yetim = set(elle.kurallar) - {s.sira for s in satirlar if s.serbest_metin}
    if yetim:
        raise ValueError(
            f"EK-4/E: serbest metin satırı olmayan elle kayıtlar: {sorted(yetim)}"
        )
    return satirlar


def oku_ek4e(zip_yolu: Path, elle: Ek4eElle, kural_surum_tarihi: date) -> Ek4eTablosu:
    veri = _zip_uyesi(zip_yolu, EK4E_UYE, EK4E_SHA256)
    with zipfile.ZipFile(io.BytesIO(veri)) as z:
        govde = ElementTree.fromstring(z.read("word/document.xml")).find(f"{_W}body")
    if govde is None:
        raise ValueError("EK-4/E: word/document.xml gövdesi yok")
    ust = TabloUstVeri(
        tablo="ek4e",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/E (sources/sut/KAYNAK.txt); "
            "son değişiklik atfı RG 29/08/2026-33355, yürürlük 05/09/2026"
        ),
        kural_surum_tarihi=kural_surum_tarihi,
        gecerlilik_son=None,
    )
    return Ek4eTablosu(
        ust=ust,
        kod_tanimlari=kod_tanimlari(govde),
        satirlar=ek4e_satirlari(govde, elle),
    )


# --- EK-4/A (Kart 1.1.c) ---

_X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _xlsx_satirlari(xlsx: bytes) -> list[dict[str, str]]:
    """İlk sayfanın her satırı {sütun harfi: metin}; boş hücre yok. Sütun harfi sayfa düzenine bağlıdır."""
    with zipfile.ZipFile(io.BytesIO(xlsx)) as z:
        metinler = [
            "".join(t.text or "" for t in si.iter(f"{_X}t"))
            for si in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).iter(
                f"{_X}si"
            )
        ]
        satirlar = []
        with z.open("xl/worksheets/sheet1.xml") as sayfa:
            for _, oge in ElementTree.iterparse(sayfa):
                if oge.tag != f"{_X}row":
                    continue
                satir = {}
                for hucre in oge.iter(f"{_X}c"):
                    deger = hucre.find(f"{_X}v")
                    if deger is not None and deger.text is not None:
                        sutun = re.match(r"[A-Z]+", hucre.get("r", "")).group()
                        satir[sutun] = (
                            metinler[int(deger.text)]
                            if hucre.get("t") == "s"
                            else deger.text
                        )
                satirlar.append(satir)
                oge.clear()
    return satirlar


def _sade(metin: str | None) -> str | None:
    return " ".join((metin or "").split()) or None


def ek4a_satirlari(xlsx: bytes) -> tuple[list[Ek4aSatiri], int]:
    """(barkodlu satırlar, ham satır sayısı). Barkodlu: B sütunu rakamdan oluşur (başlık, majistral, dipnot atılır)."""
    ham = _xlsx_satirlari(xlsx)
    satirlar = []
    for h in ham:
        barkod = (h.get("B") or "").strip()
        if not barkod.isdigit():
            continue
        ad = _sade(h.get("C")) or ""
        satirlar.append(
            Ek4aSatiri(
                kamu_no=h["A"].strip(),
                barkod=int(barkod),
                ad=ad,
                guc_mg=guc_mg(ad),
                eski_barkodlar=[int(b) for b in (h.get("D") or "").split()],
                giris=_sade(h.get("G")),
                aktiflenme=_sade(h.get("H")),
                pasiflenme=_sade(h.get("I")),
            )
        )
    return satirlar, len(ham)


def oku_ek4a(zip_yolu: Path, kural_surum_tarihi: date) -> Ek4aTablosu:
    satirlar, _ = ek4a_satirlari(_zip_uyesi(zip_yolu, EK4A_UYE, EK4A_SHA256))
    ust = TabloUstVeri(
        tablo="ek4a",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/A (sources/sut/KAYNAK.txt); "
            "RG 02/10/2026-33388/6 md. (xlsx dipnotu): tarihsiz ilaçlar yayım tarihinde, "
            "giriş tarihi (*) olanlar 10/10/2026'da yürürlüğe girer"
        ),
        kural_surum_tarihi=kural_surum_tarihi,
        gecerlilik_son=None,
    )
    return Ek4aTablosu(ust=ust, satirlar=satirlar)


def _yaz(yol: Path, model: BaseModel) -> None:
    yol.write_text(
        json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    elle = Ek4eElle.model_validate_json(
        (KOK / "rules" / "ek4e_manual.json").read_text(encoding="utf-8")
    )
    _yaz(KOK / "rules" / "ek4e.json", oku_ek4e(SUT_ZIP, elle, date(2026, 9, 5)))
    _yaz(KOK / "rules" / "ek4a.json", oku_ek4a(SUT_ZIP, date(2026, 10, 2)))
    tablo = oku(EK4D_DOCX, date(2026, 9, 5))
    (KOK / "rules" / "ek4d.json").write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
