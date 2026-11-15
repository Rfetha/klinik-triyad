import pytest

from rxlab.parsers.parse_ozarda import CODES, TABLE5, TABLE6, read

real_data = pytest.mark.skipif(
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


@real_data
def test_read_returns_twenty_five_tests(tests):
    assert sorted(tests) == sorted(CODES)
    assert len(tests) == 25


@real_data
@pytest.mark.parametrize(
    ("code", "unit", "expected"),
    [
        ("K", "mmol/L", {("E+K", None): (3.7, 4.9)}),
        ("Na", "mmol/L", {("E+K", None): (137.0, 144.0)}),
        ("ALT", "U/L", {("E", None): (9.0, 57.0), ("K", None): (7.0, 28.0)}),
        ("AST", "U/L", {("E", None): (13.0, 30.0), ("K", None): (11.0, 25.0)}),
        ("CRE", "μmol/L", {("E", None): (59.0, 92.0), ("K", None): (50.0, 71.0)}),
    ],
)
def test_read_core_tests_match_table_values_exactly(tests, code, unit, expected):
    assert tests[code].birim == unit
    assert _t6(tests[code]) == expected
    assert {a.sayfa for a in tests[code].araliklar} == {1831}


@real_data
def test_read_seven_age_dependent_tests_come_from_table5(tests):
    elderly = {
        k for k, t in tests.items() if any(a.tablo == "Table 5" for a in t.araliklar)
    }
    assert elderly == {"ALB", "UN", "GLU", "TC", "TG", "LDL-C", "ALP"}
    alp = [a for a in tests["ALP"].araliklar if a.tablo == "Table 5"]
    assert len(alp) == 15 and {a.sayfa for a in alp} == {1830}
    assert next(a for a in alp if (a.cinsiyet, a.yas) == ("K", "50–59")).ust == 132.0
