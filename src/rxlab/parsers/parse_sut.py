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

from rxlab.contracts.ek4a import Ek4aRow, Ek4aTable
from rxlab.contracts.ek4d import Ek4dTable, IcdRow, Node
from rxlab.contracts.ek4e import Ek4eManual, Ek4eRow, Ek4eTable
from rxlab.contracts.table_meta import TableMeta
from rxlab.parsers.parse_ilaclardb import strength_mg

ROOT = Path(__file__).resolve().parents[3]
EK4D_DOCX = ROOT / "sources" / "sut" / "ek4d.docx"
SUT_ZIP = (
    ROOT / "sources" / "sut" / "2026.10.02-Degisiklik-Teblig-Islenmis-Guncel-2013-SUT.zip"
)
_EK4_DIR = "2026.10.02-Değişiklik Tebliği İşlenmiş Güncel 2013 SUT/EK-4 LİSTELERİ/"
EK4E_MEMBER = (
    _EK4_DIR
    + "EK-4E SİSTEMİK ANTİMİKROBİK VE DİĞER İLAÇLARIN REÇETELEME KURALLARI LİSTESİ.docx"
)
EK4E_SHA256 = "6cafffd0278c99d119bd64f43ee2359b029c897bb2c66efde48e6c358cf33009"
EK4A_MEMBER = _EK4_DIR + "EK-4A BEDELİ ÖDENECEK İLAÇLAR LİSTESİ.xlsx"
EK4A_SHA256 = "927918fa6c7459c27bc01619722a9ee6f69cf6eb49ccb7d620534788b453935a"

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
# Why: "9.2.1. 6-Merkaptopürin" numarası 9.2.1'dir; devam eden rakam grubunu "." ya da boşluk ya da harf izlemeli
_SERIAL = re.compile(
    r"^(\d{1,2}(?:\.\s?\d{1,2}(?=[.\s]|[^\W\d_]))*)(?:\.\s*|\s+|(?=[^\W\d_]))(\S.*)"
)
_CHANGE_NOTE = re.compile(r"^(?:\(\s*(?:Ek|Değişik|Mülga)\s*:[^)]*\)\s*)+")
_EK_NOTE_AT_END = re.compile(r"\s*\(\s*Ek\s*:[^)]*\)\s*$")
_ICD_CODE = re.compile(r"[A-Z]\d{2}(?:\.\d{1,2})?(?:-[A-Z]\d{2}(?:\.\d{1,2})?)?")
_ICD_PARENTHESIS = re.compile(r"\(([A-Z]\d{2}(?:\.\d)?[^)]*)\)")
_ICD_PARENTHESIS_WIDE = re.compile(r"\([A-Z]\d{2}[^)]*\)")
_NAME_END = re.compile(r"\s*[\(*:]")
# shortcut: sezgisel anahtar sözcük listesi; 2.3'te elle doğrulanır
_DRUG_CLASS = re.compile(
    r"ilaçlar|preparat|ürünleri|analog|grubu|sıvılar|ajanlar|müstahzar|faktörler"
    r"|inhibitör|antibiyotik|steroid|analjezik|supressif|vitamin|hormon",
    re.IGNORECASE,
)
_NOTE_START = "1- Bu liste"


def icd_normalize(raw: str) -> str | None:
    """Boşluk, †/‡/* işareti ve sondaki (Ek: ...) notunu atar; ICD koduna dönmüyorsa None."""
    code = _EK_NOTE_AT_END.sub("", raw)
    code = re.sub(r"\s+", "", code).rstrip("†‡*")
    code = re.sub(r"-{2,}", "-", code)
    return code if _ICD_CODE.fullmatch(code) else None


def _text(item: ElementTree.Element, separator: str) -> str:
    return separator.join(t.text or "" for t in item.iter(f"{_W}t")).strip()


def _body(docx: Path) -> ElementTree.Element:
    with zipfile.ZipFile(docx) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
    body = root.find(f"{_W}body")
    if body is None:
        raise ValueError(f"{docx}: word/document.xml gövdesi yok")
    return body


def icd_rows(body: ElementTree.Element) -> list[IcdRow]:
    rows = []
    for tr in body.iter(f"{_W}tr"):
        cells = [_text(tc, " ") for tc in tr.iter(f"{_W}tc")]
        if not cells[0]:  # boş ayraç satırı
            continue
        code = icd_normalize(cells[0])
        rows.append(
            IcdRow(
                icd=code,
                icd_ham=[cells[0]] if code is None else [],
                ad=" ".join(h for h in cells[1:] if h),
            )
        )
    return rows


def _paragraphs(body: ElementTree.Element) -> list[str]:
    # Why: tablo dışı paragraflar; liste NOT bölümüne kadar sürer
    ps = [_text(p, "") for p in body.findall(f"{_W}p")]
    return ps[: next(i for i, p in enumerate(ps) if p.startswith(_NOTE_START))]


def tree(body: ElementTree.Element) -> list[Node]:
    raw = []
    for p in _paragraphs(body):
        m = _SERIAL.match(p)
        if m:
            raw.append(
                (m.group(1).replace(" ", ""), _CHANGE_NOTE.sub("", m.group(2)))
            )
    nodes: list[Node] = []
    for i, (no, text) in enumerate(raw):
        codes = [(h, icd_normalize(h)) for h in _ICD_PARENTHESIS.findall(text)]
        icd = [k for _, k in codes if k is not None]
        icd_raw = [h for h, k in codes if k is None]
        leaf = not (i + 1 < len(raw) and raw[i + 1][0].startswith(no + "."))
        ancestors = [
            a
            for a, (anc_no, anc_text) in enumerate(raw[:i])
            if no.startswith(anc_no + ".") and _ICD_PARENTHESIS.search(anc_text)
        ]
        disease = raw[ancestors[-1]][0] if ancestors else (no if codes else None)
        name = _NAME_END.split(text)[0].strip()
        nodes.append(
            Node(
                no=no,
                ad=name,
                icd=icd,
                icd_ham=icd_raw,
                yildiz="*" in _ICD_PARENTHESIS_WIDE.sub("", text),
                yaprak=leaf,
                hastalik=disease,
                sinif=bool(_DRUG_CLASS.search(name)),
            )
        )
    return _merge_blood_diseases(
        nodes, _section_icds(_paragraphs(body), "8.1", "8.2")
    )


def _section_icds(paragraphs: list[str], start: str, last: str) -> list[str]:
    """`bas` başlıklı paragraftan `son` başlıklı paragrafa kadar, numarasız alt başlıklar dahil bütün ICD kodları."""
    number = lambda p: m.group(1).replace(" ", "") if (m := _SERIAL.match(p)) else None
    i = next((i for i, p in enumerate(paragraphs) if number(p) == start), None)
    j = next((j for j, p in enumerate(paragraphs) if number(p) == last), None)
    if i is None or j is None:
        return []
    codes = (
        icd_normalize(h) for p in paragraphs[i:j] for h in _ICD_PARENTHESIS.findall(p)
    )
    return list(dict.fromkeys(k for k in codes if k is not None))


def _merge_blood_diseases(
    nodes: list[Node], union: list[str]
) -> list[Node]:
    """8.2 "Yalnızca bu hastalıkların tedavisine yönelik..." düğümüne 8.1 bölümündeki (numarasız alt başlıklar
    dahil) bütün ICD kodlarının birleşimini verir (K66, K67); ICD'siz 8.2.x yaprakları bu düğümün hastalığına bağlanır (K66).

    Why: SUT 8.2, 8.1 hastalıklarını gösterir ama ICD yazmaz; ICD'siz yaprak denetimde hep KURAL_EKSIK
    kalırdı. Kendi ICD'si olan 8.2.x yaprağı (Şelatörler) olduğu gibi kalır.
    """
    source = next((d for d in nodes if d.no == "8.1"), None)
    target = next((d for d in nodes if d.no == "8.2"), None)
    if source is None or target is None:
        return nodes
    result = []
    for d in nodes:
        if d is target:
            d = d.model_copy(update={"icd": union, "hastalik": target.no})
        elif d.no.startswith("8.2.") and d.hastalik is None:
            d = d.model_copy(update={"hastalik": target.no})
        result.append(d)
    return result


def read(docx: Path, rule_version_date: date) -> Ek4dTable:
    body = _body(docx)
    upper = TableMeta(
        tablo="ek4d",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/D (sources/sut/KAYNAK.txt); "
            "son değişiklik RG 29/08/2026-33355/20-a md., yürürlük 05/09/2026"
        ),
        kural_surum_tarihi=rule_version_date,
        gecerlilik_son=None,
    )
    return Ek4dTable(ust=upper, satirlar=icd_rows(body), dugumler=tree(body))


# --- EK-4/E (Kart 1.1.b) ---

_CHANGE_NOTE_ANYWHERE = re.compile(
    r"\(?\s*(?:Ek|EK|Değişik|Mülga)\s*:\s*RG[^()]*?Yürürlük\s*:\s*[\d/ ]+\)?"
)
_CODE = r"(?:KY|UH-P|EHU\*{0,2}|A\s*[-–]?\s*72|K-AB)"
_CODE_ROW = re.compile(rf"^({_CODE}(?:\s*,\s*{_CODE})*)\s*(?:\((.*)\))?\s*$", re.DOTALL)
_UNFLAGGED = re.compile(r"[\s();,.]+")
# Why: AÇIKLAMALAR paragraflarının başı; kod → tanım paragrafını bulur
_CODE_DEFINITION = {
    "KY": r"1\.\s*KY\s*:",
    "UH-P": r"2\.\s*UH-P\s*:",
    "EHU": r"4\.\s*EHU\s*\([^)]*\)\s*:",
    "EHU**": r"EHU\*\*\s*:",
    "A-72": r"5\.\s*A\s*[–-]\s*72\s*:",
    "APAT": r"6\.\s*APAT\s*:",
    "K-AB": r"8\.\s*K-AB[^:]*:",
}


def _zip_member(zip_path: Path, member: str, sha256: str) -> bytes:
    with zipfile.ZipFile(zip_path) as z:
        data = z.read(member)
    if hashlib.sha256(data).hexdigest() != sha256:
        raise ValueError(f"{member}: sha256 beklenenden farklı")
    return data


def _struck_through(run: ElementTree.Element) -> bool:
    flag = run.find(f"{_W}rPr/{_W}strike")
    return flag is not None and flag.get(f"{_W}val") not in ("0", "false")


def _cell_text(tc: ElementTree.Element) -> tuple[str, str]:
    """(ham, etkin): ham bütün metin, etkin üstü çizili metin ve değişiklik notları atılmış hâl."""
    raw, active = [], []
    for p in tc.iter(f"{_W}p"):
        for r in p.iter(f"{_W}r"):
            text = "".join(t.text or "" for t in r.iter(f"{_W}t"))
            raw.append(text)
            if not _struck_through(r):
                active.append(text)
        raw.append(" ")
        active.append(" ")
    plain = [" ".join("".join(k).split()) for k in (raw, active)]
    return plain[0], " ".join(_CHANGE_NOTE_ANYWHERE.sub(" ", plain[1]).split())


def _heading_level(text: str) -> int:
    if re.match(r"\d+\s*-", text):
        return 1
    return 2 if re.match(r"[A-Z]\)", text) else 3


def _codes_and_condition(rule: str) -> tuple[list[str], str | None] | None:
    m = _CODE_ROW.match(rule)
    if m is None:
        return None
    codes = [
        re.sub(r"A\s*[-–]?\s*72", "A-72", k.strip()) for k in m.group(1).split(",")
    ]
    return codes, (m.group(2) or "").strip() or None


def code_definitions(body: ElementTree.Element) -> dict[str, str]:
    """AÇIKLAMALAR paragraflarından kod tanımı alıntısı; üstü çizili paragraf atlanır."""
    definitions = {}
    for p in body.findall(f"{_W}p"):
        _, text = _cell_text(p)
        for code, pattern in _CODE_DEFINITION.items():
            m = re.match(pattern, text)
            if m:
                definitions[code] = text[m.end() :].strip()
    return definitions


def _ek4e_row(
    order: int, section: str, cells: list[tuple[str, str]], manual: Ek4eManual
) -> Ek4eRow:
    (raw_no, _), (raw_drug, active_drug), (raw_rule, rule) = cells
    no = re.match(r"\d+(?:\.\d+)?", raw_no)
    fields = {
        "sira": order,
        "bolum": section,
        "no": no.group() if no else "",
        "ilac": " ".join(_CHANGE_NOTE_ANYWHERE.sub(" ", raw_drug).split()),
        "ham_kural": raw_rule,
        "kural": rule,
        "gecerli": all(_UNFLAGGED.sub("", m) for m in (active_drug, rule)),
        "kodlar": [],
        "branslar": [],
        "rapor_gerekli": None,
        "ek_kosul": None,
        "serbest_metin": False,
        "devret": False,
        "yapilandirildi": None,
    }
    if not fields["gecerli"]:
        return Ek4eRow(**fields)
    code = _codes_and_condition(rule)
    if code is not None:
        fields["kodlar"], fields["ek_kosul"] = code
        return Ek4eRow(**fields)
    # Why: satır sırası sabit ZIP'e (sha256 doğrulu) bağlı; elle kayıt yoksa yapılandırma eksiktir, sessiz geçilmez
    if order not in manual.kurallar:
        raise ValueError(f"EK-4/E satır {order}: serbest metin elle yapılandırılmamış")
    record = manual.kurallar[order]
    if record.ilac != fields["ilac"]:
        raise ValueError(
            f"EK-4/E satır {order}: elle kayıt {record.ilac!r} için yazılmış, satır {fields['ilac']!r}"
        )
    fields.update(record.model_dump(exclude={"ilac"}))
    fields.update(serbest_metin=True, yapilandirildi=manual.yapilandirildi)
    return Ek4eRow(**fields)


def ek4e_rows(body: ElementTree.Element, manual: Ek4eManual) -> list[Ek4eRow]:
    rows: list[Ek4eRow] = []
    headings: dict[int, str] = {}
    order = 0

    def add_heading(text: str) -> None:
        text = " ".join(_CHANGE_NOTE_ANYWHERE.sub(" ", text).split())
        level = _heading_level(text)
        for d in [d for d in headings if d >= level]:
            del headings[d]
        headings[level] = text

    for node in body:
        if node.tag == f"{_W}p":
            raw, _ = _cell_text(node)
            if raw.startswith("AÇIKLAMALAR"):
                break
            if re.match(r"\d+\s*-\s*\S", raw):
                add_heading(raw)
        elif node.tag == f"{_W}tbl":
            for tr in node.iter(f"{_W}tr"):
                cells = [_cell_text(tc) for tc in tr.findall(f"{_W}tc")]
                raw_no = cells[0][0]
                if len(cells) < 3 or (
                    not cells[2][0] and not raw_no[:1].isdigit()
                ):
                    add_heading(" ".join(h[0] for h in cells if h[0]))
                else:
                    rows.append(
                        _ek4e_row(
                            order,
                            " / ".join(headings[d] for d in sorted(headings)),
                            cells,
                            manual,
                        )
                    )
                order += 1
    orphan = set(manual.kurallar) - {s.sira for s in rows if s.serbest_metin}
    if orphan:
        raise ValueError(
            f"EK-4/E: serbest metin satırı olmayan elle kayıtlar: {sorted(orphan)}"
        )
    return rows


def read_ek4e(zip_path: Path, manual: Ek4eManual, rule_version_date: date) -> Ek4eTable:
    data = _zip_member(zip_path, EK4E_MEMBER, EK4E_SHA256)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        body = ElementTree.fromstring(z.read("word/document.xml")).find(f"{_W}body")
    if body is None:
        raise ValueError("EK-4/E: word/document.xml gövdesi yok")
    upper = TableMeta(
        tablo="ek4e",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/E (sources/sut/KAYNAK.txt); "
            "son değişiklik atfı RG 29/08/2026-33355, yürürlük 05/09/2026"
        ),
        kural_surum_tarihi=rule_version_date,
        gecerlilik_son=None,
    )
    return Ek4eTable(
        ust=upper,
        kod_tanimlari=code_definitions(body),
        satirlar=ek4e_rows(body, manual),
    )


# --- EK-4/A (Kart 1.1.c) ---

_X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _xlsx_rows(xlsx: bytes) -> list[dict[str, str]]:
    """İlk sayfanın her satırı {sütun harfi: metin}; boş hücre yok. Sütun harfi sayfa düzenine bağlıdır."""
    with zipfile.ZipFile(io.BytesIO(xlsx)) as z:
        texts = [
            "".join(t.text or "" for t in si.iter(f"{_X}t"))
            for si in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).iter(
                f"{_X}si"
            )
        ]
        rows = []
        with z.open("xl/worksheets/sheet1.xml") as page:
            for _, item in ElementTree.iterparse(page):
                if item.tag != f"{_X}row":
                    continue
                row = {}
                for cell in item.iter(f"{_X}c"):
                    value = cell.find(f"{_X}v")
                    if value is not None and value.text is not None:
                        column = re.match(r"[A-Z]+", cell.get("r", "")).group()
                        row[column] = (
                            texts[int(value.text)]
                            if cell.get("t") == "s"
                            else value.text
                        )
                rows.append(row)
                item.clear()
    return rows


def _plain(text: str | None) -> str | None:
    return " ".join((text or "").split()) or None


def ek4a_rows(xlsx: bytes) -> tuple[list[Ek4aRow], int]:
    """(barkodlu satırlar, ham satır sayısı). Barkodlu: B sütunu rakamdan oluşur (başlık, majistral, dipnot atılır)."""
    raw = _xlsx_rows(xlsx)
    rows = []
    for h in raw:
        barcode = (h.get("B") or "").strip()
        if not barcode.isdigit():
            continue
        name = _plain(h.get("C")) or ""
        rows.append(
            Ek4aRow(
                kamu_no=h["A"].strip(),
                barkod=int(barcode),
                ad=name,
                guc_mg=strength_mg(name),
                eski_barkodlar=[int(b) for b in (h.get("D") or "").split()],
                giris=_plain(h.get("G")),
                aktiflenme=_plain(h.get("H")),
                pasiflenme=_plain(h.get("I")),
            )
        )
    return rows, len(raw)


def read_ek4a(zip_path: Path, rule_version_date: date) -> Ek4aTable:
    rows, _ = ek4a_rows(_zip_member(zip_path, EK4A_MEMBER, EK4A_SHA256))
    upper = TableMeta(
        tablo="ek4a",
        kaynak=(
            "SGK 02/10/2026 işlenmiş güncel 2013 SUT, EK-4/A (sources/sut/KAYNAK.txt); "
            "RG 02/10/2026-33388/6 md. (xlsx dipnotu): tarihsiz ilaçlar yayım tarihinde, "
            "giriş tarihi (*) olanlar 10/10/2026'da yürürlüğe girer"
        ),
        kural_surum_tarihi=rule_version_date,
        gecerlilik_son=None,
    )
    return Ek4aTable(ust=upper, satirlar=rows)


def _write(path: Path, model: BaseModel) -> None:
    path.write_text(
        json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    manual = Ek4eManual.model_validate_json(
        (ROOT / "rules" / "ek4e_manual.json").read_text(encoding="utf-8")
    )
    _write(ROOT / "rules" / "ek4e.json", read_ek4e(SUT_ZIP, manual, date(2026, 9, 5)))
    _write(ROOT / "rules" / "ek4a.json", read_ek4a(SUT_ZIP, date(2026, 10, 2)))
    table = read(EK4D_DOCX, date(2026, 9, 5))
    (ROOT / "rules" / "ek4d.json").write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
