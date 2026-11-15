import io
import json
import zipfile
from datetime import date

import pytest

from rxlab.parsers.parse_sut import KOK, SUT_ZIP, ek4a_satirlari, oku_ek4a

_NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
gercek_veri = pytest.mark.skipif(
    not SUT_ZIP.exists(), reason="sources/sut git dışı (sources/README.md)"
)


def _xlsx(satirlar: list[dict[str, str]]) -> bytes:
    metinler: list[str] = []
    xml_satirlari = []
    for no, satir in enumerate(satirlar, 1):
        hucreler = []
        for sutun, deger in satir.items():
            metinler.append(deger)
            hucreler.append(f'<c r="{sutun}{no}" t="s"><v>{len(metinler) - 1}</v></c>')
        xml_satirlari.append(f'<row r="{no}">{"".join(hucreler)}</row>')
    sayfa = (
        f"<worksheet {_NS}><sheetData>{''.join(xml_satirlari)}</sheetData></worksheet>"
    )
    ss = "".join(f"<si><t>{m}</t></si>" for m in metinler)
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w") as z:
        z.writestr("xl/sharedStrings.xml", f"<sst {_NS}>{ss}</sst>")
        z.writestr("xl/worksheets/sheet1.xml", sayfa)
    return tampon.getvalue()


def test_ek4a_satirlari_yalniz_barkodlu_satirlari_alir_ham_sayiyi_verir():
    xlsx = _xlsx(
        [
            {"A": "BEDELİ ÖDENECEK İLAÇLAR LİSTESİ (EK-4/A)"},
            {"A": "Kamu No", "B": "Güncel Barkod", "C": "İlaç Adı"},
            {
                "A": "A1",
                "B": "8699543030029",
                "C": "BETANORM MR 30 MG\n60 TB",
                "D": "111 222",
                "G": "39584",
            },
            {"C": "ZZZ MAJISTRAL ILAC"},
            {"A": "RG-02/10/2026- 33388/ 6 md. Yürürlük:"},
        ]
    )
    satirlar, ham = ek4a_satirlari(xlsx)
    assert ham == 5
    (s,) = satirlar
    assert (s.kamu_no, s.barkod, s.ad, s.guc_mg) == (
        "A1",
        8699543030029,
        "BETANORM MR 30 MG 60 TB",
        30.0,
    )
    assert (s.eski_barkodlar, s.giris, s.aktiflenme) == ([111, 222], "39584", None)


@gercek_veri
def test_oku_ek4a_gercek_sayilar_ve_ilaclardb_eslesmesi_pilotla_ayni():
    t = oku_ek4a(SUT_ZIP, date(2026, 10, 2))
    assert len(t.satirlar) == 8183
    assert len({s.barkod for s in t.satirlar}) == 8183
    kimlik = json.loads(
        (KOK / "rules" / "archive" / "drug_ilaclardb_raw.json").read_text(encoding="utf-8")
    )
    kayitli = {u["barkod"] for u in kimlik["urunler"]}
    assert sum(s.barkod in kayitli for s in t.satirlar) == 6515


@gercek_veri
def test_oku_ek4a_kural_ek4a_json_ile_ayni():
    t = oku_ek4a(SUT_ZIP, date(2026, 10, 2))
    kayit = json.loads((KOK / "rules" / "ek4a.json").read_text(encoding="utf-8"))
    assert t.model_dump(mode="json") == kayit
