"""EUCAST v16.1 sınır değer xlsx'i → kural/eucast.json (Kart 1.1.i).

Girdi: kaynak/eucast/v_16.1_Breakpoint_Tables.xlsx (bkz. kaynak/eucast/KAYNAK.txt).
Kullanım: uv run python -m rxlab.parse.parse_eucast
"""

import json
import re
import warnings
from datetime import date
from pathlib import Path

import openpyxl

from rxlab.sozlesme.eucast import EucastTablosu, MicSinir
from rxlab.sozlesme.kural_tablo import TabloUstVeri

KOK = Path(__file__).resolve().parents[3]
XLSX = KOK / "kaynak" / "eucast" / "v_16.1_Breakpoint_Tables.xlsx"
_SAYI = re.compile(r"\d+(?:\.\d+)?$")
_PARANTEZ = re.compile(r"\((\d+(?:\.\d+)?)\)$")
_YOK = {"-", "NA", "IP"}
_AD = re.compile(r"^(.*?)(?=\s+(?:iv|oral)\b|\s*\(|,|$)(.*)$")
# Why: bu sayfalarda S ≤ / R > sütunu yok (PK/PD sınırları)
_ATLANAN_SAYFALAR = {"PK PD breakpoints", "PK PD cutoffs"}


def _hucre(deger) -> tuple[str, str]:
    """(ana metin, dipnot). Why: dipnot numarası hücrede üst simge parçadır; düz okumada
    "8"+"2" → "82" olur (sayısal hücrelerin yarısı dipnotlu), bu yüzden rich_text=True."""
    if deger is None:
        return "", ""
    if isinstance(deger, (int, float)):
        return str(deger), ""
    if isinstance(deger, str):
        return deger.strip(), ""
    ana = "".join(p for p in deger if isinstance(p, str))
    ana += "".join(
        p.text
        for p in deger
        if not isinstance(p, str) and p.font.vertAlign != "superscript"
    )
    ust = "".join(
        p.text
        for p in deger
        if not isinstance(p, str) and p.font.vertAlign == "superscript"
    )
    return ana.strip(), ust.strip()


def _durum(s: str, r: str):
    """(durum, S, R). S ve R hücresi v16.1'de hep aynı sınıftadır; değilse hata (sessiz geçmez)."""
    if _SAYI.match(s) and _SAYI.match(r):
        return "sayisal", float(s), float(r)
    ps, pr = _PARANTEZ.match(s), _PARANTEZ.match(r)
    if ps and pr:
        return "parantez", float(ps[1]), float(pr[1])
    if s == r == "IE":
        return "ie", None, None
    if s.startswith("Note") and r.startswith("Note"):
        return "not", None, None
    if s in _YOK and r in _YOK:
        return "yok", None, None
    raise ValueError(f"tanınmayan MIC hücresi: {s!r} / {r!r}")


def oku(xlsx: Path) -> list[MicSinir]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # DrawingML uyarısı: şekiller zaten okunmaz
        kitap = openpyxl.load_workbook(xlsx, rich_text=True)
    cikti = []
    for sayfa in kitap.worksheets:
        if sayfa.title in _ATLANAN_SAYFALAR:
            continue
        mic_blogunda = False
        for satir in range(1, sayfa.max_row + 1):
            ad, _ = _hucre(sayfa.cell(satir, 1).value)
            s, sd = _hucre(sayfa.cell(satir, 2).value)
            r, rd = _hucre(sayfa.cell(satir, 3).value)
            if "MIC breakpoints" in s:
                mic_blogunda = True
                continue
            if not (mic_blogunda and ad and s and r) or s.startswith("S ≤"):
                continue
            if "mic.eucast.org" in s:  # anaerop sayfalarındaki bağlantı satırları
                continue
            durum, s_sayi, r_sayi = _durum(s, r)
            ad = " ".join(ad.split())
            antibiyotik, kapsam = _AD.match(ad).groups()
            cikti.append(
                MicSinir(
                    sayfa=sayfa.title.strip(), satir=satir, ad=ad,
                    antibiyotik=antibiyotik, kapsam=kapsam.strip(),
                    durum=durum, s_en_fazla=s_sayi, r_den_buyuk=r_sayi,
                    s_ham=s, r_ham=r, s_dipnot=sd, r_dipnot=rd,
                )
            )  # fmt: skip
    return cikti


def tablo_uret(xlsx: Path = XLSX) -> EucastTablosu:
    ust = TabloUstVeri(
        tablo="eucast",
        kaynak="EUCAST Breakpoint Tables v16.1 (K46); kaynak/eucast/KAYNAK.txt",
        kural_surum_tarihi=date(2026, 6, 24),
        gecerlilik_son=date(2026, 12, 31),
    )
    return EucastTablosu(ust=ust, siniri=oku(xlsx))


def main() -> None:
    tablo = tablo_uret()
    (KOK / "kural" / "eucast.json").write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
