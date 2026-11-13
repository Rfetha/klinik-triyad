"""SUT EK-4/D (docx) → kural/ek4d.json (Kart 1.1.a).

Kullanım: bash betikler/ek4d_docx.sh && uv run python -m rxlab.parse.parse_sut
"""

import json
import re
import zipfile
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

from rxlab.sozlesme.ek4d import Dugum, Ek4dTablosu, IcdSatiri
from rxlab.sozlesme.kural_tablo import TabloUstVeri

KOK = Path(__file__).resolve().parents[3]
EK4D_DOCX = KOK / "kaynak" / "sut" / "ek4d.docx"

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
    return dugumler


def oku(docx: Path, kural_surum_tarihi: date) -> Ek4dTablosu:
    govde = _govde(docx)
    ust = TabloUstVeri(
        tablo="ek4d",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/D (kaynak/sut/KAYNAK.txt); "
            "son değişiklik RG 29/08/2026-33355/20-a md., yürürlük 05/09/2026"
        ),
        kural_surum_tarihi=kural_surum_tarihi,
        gecerlilik_son=None,
    )
    return Ek4dTablosu(ust=ust, satirlar=icd_satirlari(govde), dugumler=agac(govde))


def main() -> None:
    tablo = oku(EK4D_DOCX, date(2026, 9, 5))
    (KOK / "kural" / "ek4d.json").write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
