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

ROOT = Path(__file__).resolve().parents[3]
SOURCE_DIR = ROOT / "sources" / "ozarda"
TABLE5 = SOURCE_DIR / "tablo5_s1830.txt"
TABLE6 = SOURCE_DIR / "tablo6_s1831.txt"
CODES = [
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
_NUMBER = re.compile(r"\d+(?:\.\d+)?$")
_AGE5 = re.compile(r"\d\d–\d\d$")
# Why: sütun hizası layout metninde değişir; üçlü, UL değerinin başlangıç sütunundan
# sınıflanır (E+K ≈105, E ≈154, K ≈218; başlık sütunları 78/147/193).
_UL_E, _UL_K = 130, 190


def _tokens(row: str) -> list[tuple[int, str]]:
    return [(m.start(), m.group()) for m in re.finditer(r"\S+", row)]


def _code(token: str) -> str | None:
    # Why: GLU, TC, TG, HDL-C, LDL-C sonuna CDL dipnot harfi "a" yapışık gelir; Table 5'te
    # "LDLCa" gibi tiresiz yazılır
    for candidate in (token, token.removesuffix("a")):
        for code in CODES:
            if candidate in (code, code.replace("-", "")):
                return code
    return None


def _page(text: str) -> int:
    return int(re.search(r"\b(18\d\d)\b", text.split("\n", 1)[0]).group(1))


def _sex_ul(ul_column: int) -> str:
    return "E+K" if ul_column < _UL_E else "E" if ul_column < _UL_K else "K"


def _araliklar6(text: str) -> dict[str, tuple[str, list[OzardaRange], list[str]]]:
    page, result, code = _page(text), {}, None
    body = text.split("\n")
    begin = next(i for i, s in enumerate(body) if s.strip().startswith("years")) + 1
    for row in body[begin:]:
        if row.startswith("LL, lower limit"):
            break
        toks = _tokens(row)
        if not toks:
            continue
        if toks[0][0] < 5:
            code, unit = _code(toks[0][1]), toks[1][1]
            result[code] = (unit, [], [])
            toks = toks[2:]
        age = "".join(t for s, t in toks if s < 50) or None
        # Why: üretici sütunu RI sütunlarıyla yatayda çakışır; üretici önerisi hep sayı
        # olmayan bir token ("a–b", "<", "(M,") ile başlar, ondan sonrası önerinin parçasıdır
        body_tokens = [(s, t) for s, t in toks if s >= 50]
        cut_index = next(
            (i for i, (_, t) in enumerate(body_tokens) if not _NUMBER.match(t)), None
        )
        numbers = [(s, float(t)) for s, t in body_tokens[:cut_index]]
        assert len(numbers) % 3 == 0, row
        for i in range(0, len(numbers), 3):
            (_, lower), (_, _), (ul_s, upper) = numbers[i : i + 3]
            result[code][1].append(
                OzardaRange(
                    cinsiyet=_sex_ul(ul_s), yas=age, alt=lower, ust=upper,
                    tablo="Table 6", sayfa=page,
                )
            )  # fmt: skip
        if cut_index is not None:
            result[code][2].append(" ".join(t for _, t in body_tokens[cut_index:]))
    return result


def _araliklar5(text: str) -> dict[str, list[OzardaRange]]:
    page, result, code = _page(text), {}, None
    for row in text.split("\n"):
        toks = [t for _, t in _tokens(row)]
        if not toks:
            continue
        if _code(toks[0]) and len(toks) > 2 and _AGE5.match(toks[2]):
            code = _code(toks[0])
            result[code] = []
            toks = toks[2:]
        if not (toks and _AGE5.match(toks[0])):
            continue
        age, numbers = toks[0], [float(t) for t in toks[1:] if _NUMBER.match(t)]
        assert len(numbers) == 12, row
        for order, sex in enumerate(("E+K", "E", "K")):
            _, lower, _, upper = numbers[4 * order : 4 * order + 4]  # n, LL, Me, UL
            result[code].append(
                OzardaRange(
                    cinsiyet=sex, yas=age, alt=lower, ust=upper,
                    tablo="Table 5", sayfa=page,
                )
            )  # fmt: skip
    return result


def read(table5: Path, table6: Path) -> OzardaTable:
    t6 = _araliklar6(table6.read_text(encoding="utf-8"))
    t5 = _araliklar5(table5.read_text(encoding="utf-8"))
    assert sorted(t6) == sorted(CODES), list(t6)
    tests = [
        OzardaTest(
            kod=code, birim=unit, araliklar=rng + t5.get(code, []),
            uretici_onerisi_ham=suggestion,
        )
        for code, (unit, rng, suggestion) in t6.items()
    ]  # fmt: skip
    upper = TableMeta(
        tablo="ozarda",
        kaynak=(
            "Ozarda Y ve ark., Clin Chem Lab Med 2014;52(12):1823-33, "
            "DOI 10.1515/cclm-2014-0228; sources/ozarda/KAYNAK.txt"
        ),
        # makalenin "previously published online August 15, 2014" tarihi
        kural_surum_tarihi=date(2014, 8, 15),
        gecerlilik_son=None,
    )
    return OzardaTable(ust=upper, testler=tests)


def main() -> None:
    table = read(TABLE5, TABLE6)
    (ROOT / "rules" / "ozarda.json").write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
