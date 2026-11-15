"""EUCAST v16.1 sınır değer xlsx'i → rules/eucast.json (Kart 1.1.i).

Girdi: sources/eucast/v_16.1_Breakpoint_Tables.xlsx (bkz. sources/eucast/KAYNAK.txt).
Kullanım: uv run python -m rxlab.parsers.parse_eucast
"""

import json
import re
import warnings
from datetime import date
from pathlib import Path

import openpyxl

from rxlab.contracts.eucast import EucastTable, MicBreakpoint
from rxlab.contracts.table_meta import TableMeta

ROOT = Path(__file__).resolve().parents[3]
XLSX = ROOT / "sources" / "eucast" / "v_16.1_Breakpoint_Tables.xlsx"
_NUMBER = re.compile(r"\d+(?:\.\d+)?$")
_PARENTHESIS = re.compile(r"\((\d+(?:\.\d+)?)\)$")
_NONE = {"-", "NA", "IP"}
_NAME = re.compile(r"^(.*?)(?=\s+(?:iv|oral)\b|\s*\(|,|$)(.*)$")
# Why: bu sayfalarda S ≤ / R > sütunu yok (PK/PD sınırları)
_SKIPPED_PAGES = {"PK PD breakpoints", "PK PD cutoffs"}


def _cell(value) -> tuple[str, str]:
    """(ana metin, dipnot). Why: dipnot numarası hücrede üst simge parçadır; düz okumada
    "8"+"2" → "82" olur (sayısal hücrelerin yarısı dipnotlu), bu yüzden rich_text=True."""
    if value is None:
        return "", ""
    if isinstance(value, (int, float)):
        return str(value), ""
    if isinstance(value, str):
        return value.strip(), ""
    base = "".join(p for p in value if isinstance(p, str))
    base += "".join(
        p.text
        for p in value
        if not isinstance(p, str) and p.font.vertAlign != "superscript"
    )
    meta = "".join(
        p.text
        for p in value
        if not isinstance(p, str) and p.font.vertAlign == "superscript"
    )
    return base.strip(), meta.strip()


def _status(s: str, r: str):
    """(durum, S, R). S ve R hücresi v16.1'de hep aynı sınıftadır; değilse hata (sessiz geçmez)."""
    if _NUMBER.match(s) and _NUMBER.match(r):
        return "sayisal", float(s), float(r)
    ps, pr = _PARENTHESIS.match(s), _PARENTHESIS.match(r)
    if ps and pr:
        return "parantez", float(ps[1]), float(pr[1])
    if s == r == "IE":
        return "ie", None, None
    if s.startswith("Note") and r.startswith("Note"):
        return "not", None, None
    if s in _NONE and r in _NONE:
        return "yok", None, None
    raise ValueError(f"tanınmayan MIC hücresi: {s!r} / {r!r}")


def read(xlsx: Path) -> list[MicBreakpoint]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # DrawingML uyarısı: şekiller zaten okunmaz
        workbook = openpyxl.load_workbook(xlsx, rich_text=True)
    output = []
    for page in workbook.worksheets:
        if page.title in _SKIPPED_PAGES:
            continue
        mic_in_block = False
        for row in range(1, page.max_row + 1):
            name, _ = _cell(page.cell(row, 1).value)
            s, s_note = _cell(page.cell(row, 2).value)
            r, r_note = _cell(page.cell(row, 3).value)
            if "MIC breakpoints" in s:
                mic_in_block = True
                continue
            if not (mic_in_block and name and s and r) or s.startswith("S ≤"):
                continue
            if "mic.eucast.org" in s:  # anaerop sayfalarındaki bağlantı satırları
                continue
            status, s_number, r_number = _status(s, r)
            name = " ".join(name.split())
            antibiotic, scope = _NAME.match(name).groups()
            output.append(
                MicBreakpoint(
                    sayfa=page.title.strip(), satir=row, ad=name,
                    antibiyotik=antibiotic, kapsam=scope.strip(),
                    durum=status, s_en_fazla=s_number, r_den_buyuk=r_number,
                    s_ham=s, r_ham=r, s_dipnot=s_note, r_dipnot=r_note,
                )
            )  # fmt: skip
    return output


def build_table(xlsx: Path = XLSX) -> EucastTable:
    meta = TableMeta(
        tablo="eucast",
        kaynak="EUCAST Breakpoint Tables v16.1 (K46); sources/eucast/KAYNAK.txt",
        kural_surum_tarihi=date(2026, 6, 24),
        gecerlilik_son=None,
    )
    return EucastTable(ust=meta, siniri=read(xlsx))


def main() -> None:
    table = build_table()
    (ROOT / "rules" / "eucast.json").write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
