"""Özarda 2014 Table 5 ve Table 6 metni → rules/ozarda.json (Kart 1.1.g).

Girdi: sources/ozarda/tablo{5_s1830,6_s1831}.txt (ozarda2014.pdf'ten pypdf layout
çıkarımı; bkz. sources/ozarda/KAYNAK.txt). Kullanım: uv run python -m rxlab.parsers.parse_ozarda
"""

import json
import re
from datetime import date
from pathlib import Path

from rxlab.contracts.ozarda import OzardaRange, OzardaTable, OzardaTest
from rxlab.contracts.table_meta import TableMeta

KOK = Path(__file__).resolve().parents[3]
KAYNAK_DIZINI = KOK / "sources" / "ozarda"
TABLO5 = KAYNAK_DIZINI / "tablo5_s1830.txt"
TABLO6 = KAYNAK_DIZINI / "tablo6_s1831.txt"
KODLAR = [
    "TP",
    "ALB",
    "UN",
    "CRE",
    "UA",
    "GLU",
    "TC",
    "TG",
    "HDL-C",
    "LDL-C",
    "Na",
    "K",
    "Cl",
    "Ca",
    "IP",
    "Mg",
    "TBil",
    "DBil",
    "AST",
    "ALT",
    "GGT",
    "LDH",
    "ALP",
    "CK",
    "AMY",
]
_SAYI = re.compile(r"\d+(?:\.\d+)?$")
_YAS5 = re.compile(r"\d\d–\d\d$")
# Why: sütun hizası layout metninde değişir; üçlü, UL değerinin başlangıç sütunundan
# sınıflanır (E+K ≈105, E ≈154, K ≈218; başlık sütunları 78/147/193).
_UL_E, _UL_K = 130, 190


def _tokenlar(satir: str) -> list[tuple[int, str]]:
    return [(m.start(), m.group()) for m in re.finditer(r"\S+", satir)]


def _kod(token: str) -> str | None:
    # Why: GLU, TC, TG, HDL-C, LDL-C sonuna CDL dipnot harfi "a" yapışık gelir; Table 5'te
    # "LDLCa" gibi tiresiz yazılır
    for aday in (token, token.removesuffix("a")):
        for kod in KODLAR:
            if aday in (kod, kod.replace("-", "")):
                return kod
    return None


def _sayfa(metin: str) -> int:
    return int(re.search(r"\b(18\d\d)\b", metin.split("\n", 1)[0]).group(1))


def _cinsiyet_ul(ul_sutunu: int) -> str:
    return "E+K" if ul_sutunu < _UL_E else "E" if ul_sutunu < _UL_K else "K"


def _araliklar6(metin: str) -> dict[str, tuple[str, list[OzardaRange], list[str]]]:
    sayfa, sonuc, kod = _sayfa(metin), {}, None
    govde = metin.split("\n")
    basla = next(i for i, s in enumerate(govde) if s.strip().startswith("years")) + 1
    for satir in govde[basla:]:
        if satir.startswith("LL, lower limit"):
            break
        tok = _tokenlar(satir)
        if not tok:
            continue
        if tok[0][0] < 5:
            kod, birim = _kod(tok[0][1]), tok[1][1]
            sonuc[kod] = (birim, [], [])
            tok = tok[2:]
        yas = "".join(t for s, t in tok if s < 50) or None
        # Why: üretici sütunu RI sütunlarıyla yatayda çakışır; üretici önerisi hep sayı
        # olmayan bir token ("a–b", "<", "(M,") ile başlar, ondan sonrası önerinin parçasıdır
        govde_tok = [(s, t) for s, t in tok if s >= 50]
        kesim = next(
            (i for i, (_, t) in enumerate(govde_tok) if not _SAYI.match(t)), None
        )
        sayilar = [(s, float(t)) for s, t in govde_tok[:kesim]]
        assert len(sayilar) % 3 == 0, satir
        for i in range(0, len(sayilar), 3):
            (_, alt), (_, _), (ul_s, ust) = sayilar[i : i + 3]
            sonuc[kod][1].append(
                OzardaRange(
                    cinsiyet=_cinsiyet_ul(ul_s), yas=yas, alt=alt, ust=ust,
                    tablo="Table 6", sayfa=sayfa,
                )
            )  # fmt: skip
        if kesim is not None:
            sonuc[kod][2].append(" ".join(t for _, t in govde_tok[kesim:]))
    return sonuc


def _araliklar5(metin: str) -> dict[str, list[OzardaRange]]:
    sayfa, sonuc, kod = _sayfa(metin), {}, None
    for satir in metin.split("\n"):
        tok = [t for _, t in _tokenlar(satir)]
        if not tok:
            continue
        if _kod(tok[0]) and len(tok) > 2 and _YAS5.match(tok[2]):
            kod = _kod(tok[0])
            sonuc[kod] = []
            tok = tok[2:]
        if not (tok and _YAS5.match(tok[0])):
            continue
        yas, sayilar = tok[0], [float(t) for t in tok[1:] if _SAYI.match(t)]
        assert len(sayilar) == 12, satir
        for sira, cinsiyet in enumerate(("E+K", "E", "K")):
            _, alt, _, ust = sayilar[4 * sira : 4 * sira + 4]  # n, LL, Me, UL
            sonuc[kod].append(
                OzardaRange(
                    cinsiyet=cinsiyet, yas=yas, alt=alt, ust=ust,
                    tablo="Table 5", sayfa=sayfa,
                )
            )  # fmt: skip
    return sonuc


def oku(tablo5: Path, tablo6: Path) -> OzardaTable:
    t6 = _araliklar6(tablo6.read_text(encoding="utf-8"))
    t5 = _araliklar5(tablo5.read_text(encoding="utf-8"))
    assert sorted(t6) == sorted(KODLAR), list(t6)
    testler = [
        OzardaTest(
            kod=kod, birim=birim, araliklar=ar + t5.get(kod, []),
            uretici_onerisi_ham=oneri,
        )
        for kod, (birim, ar, oneri) in t6.items()
    ]  # fmt: skip
    ust = TableMeta(
        tablo="ozarda",
        kaynak=(
            "Ozarda Y ve ark., Clin Chem Lab Med 2014;52(12):1823-33, "
            "DOI 10.1515/cclm-2014-0228; sources/ozarda/KAYNAK.txt"
        ),
        # makalenin "previously published online August 15, 2014" tarihi
        kural_surum_tarihi=date(2014, 8, 15),
        gecerlilik_son=None,
    )
    return OzardaTable(ust=ust, testler=testler)


def main() -> None:
    tablo = oku(TABLO5, TABLO6)
    (KOK / "rules" / "ozarda.json").write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
