import json
import zipfile
from collections import Counter
from datetime import date
from xml.etree import ElementTree

import pytest

from rxlab.contracts.ek4e import Ek4eManual, Ek4eManualRule
from rxlab.parsers.parse_sut import (
    KOK,
    SUT_ZIP,
    _zip_uyesi,
    ek4e_satirlari,
    oku_ek4e,
)

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
gercek_veri = pytest.mark.skipif(
    not SUT_ZIP.exists(), reason="sources/sut git dışı (sources/README.md)"
)
ELLE_BOS = Ek4eManual(yapilandirildi=None, kurallar={})


def _calisma(metin, cizili=False):
    rpr = "<w:rPr><w:strike/></w:rPr>" if cizili else ""
    return f"<w:r>{rpr}<w:t>{metin}</w:t></w:r>"


def _hucre(*calismalar):
    return f"<w:tc><w:p>{''.join(calismalar)}</w:p></w:tc>"


def _govde(*govde_ogeleri):
    return ElementTree.fromstring(f"<w:body {_W}>{''.join(govde_ogeleri)}</w:body>")


def _tablo(*satirlar):
    return (
        "<w:tbl>" + "".join(f"<w:tr>{''.join(s)}</w:tr>" for s in satirlar) + "</w:tbl>"
    )


def _duz(no, ilac, kural):
    return [_hucre(_calisma(no)), _hucre(_calisma(ilac)), _hucre(_calisma(kural))]


def test_ek4e_satirlari_kod_satiri_kodlari_ve_parantezli_kosulu_ayirir():
    govde = _govde(
        _tablo(
            ["<w:tc><w:p><w:r><w:t>1-BETALAKTAM</w:t></w:r></w:p></w:tc>"],
            ["<w:tc><w:p><w:r><w:t>A) Penisilinler</w:t></w:r></w:p></w:tc>"],
            _duz("7", "Mezlosilin", "UH-P, A 72"),
            _duz("4", "Ertapenem", "EHU (1x1 dozda)"),
        )
    )
    a, b = ek4e_satirlari(govde, ELLE_BOS)
    assert (a.bolum, a.no, a.ilac) == (
        "1-BETALAKTAM / A) Penisilinler",
        "7",
        "Mezlosilin",
    )
    assert (a.kodlar, a.ek_kosul, a.serbest_metin) == (["UH-P", "A-72"], None, False)
    assert (b.kodlar, b.ek_kosul) == (["EHU"], "1x1 dozda")


def test_ek4e_satirlari_ustu_cizili_satir_gecersiz_olur():
    govde = _govde(
        _tablo(
            [
                _hucre(_calisma("6", True)),
                _hucre(_calisma("Kolistin", True)),
                _hucre(_calisma("KY", True)),
            ],
            _duz("6", "Kolistin", "EHU"),
        )
    )
    eski, yeni = ek4e_satirlari(govde, ELLE_BOS)
    assert (eski.gecerli, eski.kodlar, eski.ham_kural) == (False, [], "KY")
    assert (yeni.gecerli, yeni.kodlar) == (True, ["EHU"])


def test_ek4e_satirlari_kismen_cizili_hucrede_cizili_metin_ve_degisiklik_notu_atilir():
    kural = _hucre(
        _calisma("UH-P, ", True),
        _calisma("(Mülga: RG-25/08/2022-31934/59-a md. Yürürlük:03/09/2022) A 72"),
    )
    govde = _govde(
        _tablo([_hucre(_calisma("8")), _hucre(_calisma("Seftriakson")), kural])
    )
    (satir,) = ek4e_satirlari(govde, ELLE_BOS)
    assert (satir.kural, satir.kodlar, satir.gecerli) == ("A 72", ["A-72"], True)
    assert "Mülga" in satir.ham_kural


def test_ek4e_satirlari_elle_kaydi_olmayan_serbest_metin_hata_verir():
    govde = _govde(_tablo(_duz("1", "X", "Madde 4.2.23 esaslarına göre")))
    with pytest.raises(ValueError, match="satır 0"):
        ek4e_satirlari(govde, ELLE_BOS)


def test_ek4e_satirlari_serbest_metin_elle_alanlari_ve_onay_tarihini_alir():
    govde = _govde(_tablo(_duz("1", "X", "Göz hastalıkları uzman hekimi reçete eder.")))
    elle = Ek4eManual(
        yapilandirildi=date(2026, 11, 20),
        kurallar={
            0: Ek4eManualRule(
                ilac="X",
                kodlar=[],
                branslar=["göz hastalıkları"],
                rapor_gerekli=None,
                ek_kosul=None,
                devret=False,
            )
        },
    )
    (satir,) = ek4e_satirlari(govde, elle)
    assert (satir.serbest_metin, satir.branslar, satir.yapilandirildi) == (
        True,
        ["göz hastalıkları"],
        date(2026, 11, 20),
    )


def test_zip_uyesi_sha256_uyusmazsa_hata_verir(tmp_path):
    yol = tmp_path / "s.zip"
    with zipfile.ZipFile(yol, "w") as z:
        z.writestr("a.txt", "x")
    with pytest.raises(ValueError, match="sha256"):
        _zip_uyesi(yol, "a.txt", "0" * 64)


@gercek_veri
def test_oku_ek4e_gercek_sayilar_pilotla_aciklanir():
    elle = Ek4eManual.model_validate_json(
        (KOK / "rules" / "ek4e_manual.json").read_text(encoding="utf-8")
    )
    t = oku_ek4e(SUT_ZIP, elle, date(2026, 9, 5))
    gecerli = [s for s in t.satirlar if s.gecerli]
    assert (len(t.satirlar), len(gecerli)) == (
        273,
        233,
    )  # pilot 274 = + 'A) Antistafilokokal' başlığı
    assert sum(s.serbest_metin for s in gecerli) == 78
    ham = Counter(s.ham_kural for s in t.satirlar)
    assert (ham["KY"], ham["UH-P"], ham["EHU"], ham["UH-P, A 72"]) == (78, 36, 29, 15)
    assert (Counter(k for s in gecerli for k in s.kodlar)["KY"]) == 79
    assert set(t.kod_tanimlari) == {"KY", "UH-P", "EHU", "A-72", "APAT", "K-AB"}


@gercek_veri
def test_oku_ek4e_kural_ek4e_json_ile_ayni():
    elle = Ek4eManual.model_validate_json(
        (KOK / "rules" / "ek4e_manual.json").read_text(encoding="utf-8")
    )
    t = oku_ek4e(SUT_ZIP, elle, date(2026, 9, 5))
    kayit = json.loads((KOK / "rules" / "ek4e.json").read_text(encoding="utf-8"))
    assert t.model_dump(mode="json") == kayit


def _elle_x(ilac, sira=0):
    return Ek4eManual(
        yapilandirildi=None,
        kurallar={
            sira: Ek4eManualRule(
                ilac=ilac,
                kodlar=[],
                branslar=[],
                rapor_gerekli=None,
                ek_kosul=None,
                devret=True,
            )
        },
    )


def test_ek4e_satirlari_elle_kayit_baska_ilac_icin_yazilmissa_hata_verir():
    govde = _govde(_tablo(_duz("1", "X", "Madde 4.2.23 esaslarına göre")))
    with pytest.raises(ValueError, match="satır 0.*'Y'"):
        ek4e_satirlari(govde, _elle_x("Y"))


def test_ek4e_satirlari_serbest_metin_satiri_olmayan_elle_kayit_hata_verir():
    govde = _govde(_tablo(_duz("1", "X", "KY")))
    with pytest.raises(ValueError, match=r"yetim|olmayan elle kayıtlar: \[0\]"):
        ek4e_satirlari(govde, _elle_x("X"))
