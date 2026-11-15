import pytest

from rxlab.parsers.parse_ozarda import CODES, TABLE5, TABLE6, read

gercek_veri = pytest.mark.skipif(
    not (TABLE5.exists() and TABLE6.exists()),
    reason="sources/ozarda git dışı; bkz. sources/ozarda/KAYNAK.txt",
)


@pytest.fixture(scope="module")
def tests():
    return {t.kod: t for t in read(TABLE5, TABLE6).testler}


def _t6(test):
    return {
        (a.cinsiyet, a.yas): (a.alt, a.ust)
        for a in test.araliklar
        if a.tablo == "Table 6"
    }


@gercek_veri
def test_oku_yirmi_bes_test_dondurur(tests):
    assert sorted(tests) == sorted(CODES)
    assert len(tests) == 25


@gercek_veri
@pytest.mark.parametrize(
    ("code", "unit", "beklenen"),
    [
        ("K", "mmol/L", {("E+K", None): (3.7, 4.9)}),
        ("Na", "mmol/L", {("E+K", None): (137.0, 144.0)}),
        ("ALT", "U/L", {("E", None): (9.0, 57.0), ("K", None): (7.0, 28.0)}),
        ("AST", "U/L", {("E", None): (13.0, 30.0), ("K", None): (11.0, 25.0)}),
        ("CRE", "μmol/L", {("E", None): (59.0, 92.0), ("K", None): (50.0, 71.0)}),
    ],
)
def test_oku_cekirdek_testler_tablo_degerleriyle_birebir(tests, code, unit, beklenen):
    assert tests[code].birim == unit
    assert _t6(tests[code]) == beklenen
    assert {a.sayfa for a in tests[code].araliklar} == {1831}


@gercek_veri
def test_oku_yasa_bagli_yedi_test_tablo5ten_gelir(tests):
    yasli = {
        k for k, t in tests.items() if any(a.tablo == "Table 5" for a in t.araliklar)
    }
    assert yasli == {"ALB", "UN", "GLU", "TC", "TG", "LDL-C", "ALP"}
    alp = [a for a in tests["ALP"].araliklar if a.tablo == "Table 5"]
    assert len(alp) == 15 and {a.sayfa for a in alp} == {1830}
    assert next(a for a in alp if (a.cinsiyet, a.yas) == ("K", "50–59")).ust == 132.0
