"""KÜB PDF'lerini PyMuPDF ile sayfa sayfa metne çevirir ve "Etkin madde" adlarını ayrıştırır.

Yöntem pilotlar/kub/scripts/metin.py'den uyarlandı (kopya; pilot import edilmez).
Kullanım: python -m rxlab.parse.kub_metin <pdf_dizini> <txt_dizini>
"""

import json
import sys
import time
from pathlib import Path

import pymupdf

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


def metin_cikar_dizin(pdf_dizini, txt_dizini):
    """Dizindeki her PDF için metinliyse <ad>.txt yazar; `_ozet.json` yazıp özeti döndürür."""
    txt_dizini = Path(txt_dizini)
    txt_dizini.mkdir(parents=True, exist_ok=True)
    ozet = {"toplam": 0, "metinli": [], "taranmis": [], "hatali": []}
    for pdf in sorted(Path(pdf_dizini).glob("*.pdf")):
        ozet["toplam"] += 1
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


if __name__ == "__main__":
    t0 = time.monotonic()
    o = metin_cikar_dizin(sys.argv[1], sys.argv[2])
    print(
        {k: (len(v) if isinstance(v, list) else v) for k, v in o.items()},
        f"{time.monotonic() - t0:.1f} sn",
    )
