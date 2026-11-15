import pytest

from rxlab.contracts.eucast import MicBreakpoint
from rxlab.parsers.parse_eucast import XLSX, build_table, read

real_data = pytest.mark.skipif(
    not XLSX.exists(),
    # Takip: sources/ git dışı; CI'da xlsx yoksa bu testler atlanır. Yerelde (sources/eucast/ dolu) çalıştırılır.
    reason="sources/eucast git dışı; bkz. sources/eucast/KAYNAK.txt",
)

# (sayfa, satır, MIC mg/L, beklenen). S ≤ B, R > C sütunu; değerler v16.1 xlsx hücrelerinden elle okundu.
TEN_MIC = [
    (
        "Enterobacterales",
        82,
        0.5,
        "I",
    ),  # Ciprofloxacin (meningit dışı) B82=0.25, C82=0.5
    ("Enterobacterales", 86, 2, "R"),  # Levofloxacin B86=0.5, C86=1
    (
        "Enterobacterales",
        151,
        64,
        "S",
    ),  # Nitrofurantoin, idrar yolu, E. coli B151=C151=64
    ("Enterobacterales", 41, 2, "I"),  # Cefepime B41=1, C41=4
    ("Enterobacterales", 55, 0.5, "S"),  # Ceftriaxone (meningit dışı) B55=1, C55=2
    (
        "Enterobacterales",
        20,
        4,
        "I",
    ),  # Amoksisilin-klavulanat oral (idrar kaynaklı) B20=0.001 ölçek dışı, C20=8
    ("Enterobacterales", 155, 4, "R"),  # Trimetoprim, idrar yolu, E. coli B155=C155=2
    (
        "Staphylococcus",
        80,
        1,
        "I",
    ),  # Levofloxacin, S. aureus B80=0.001 ölçek dışı, C80=1
    ("S.pneumoniae", 15, 2, "R"),  # Amoksisilin oral B15=0.5, C15=1
    ("Enterococcus", 11, 4, "S"),  # Ampicillin iv B11=C11=4
]


@pytest.fixture(scope="module")
def rows():
    return {(s.sayfa, s.satir): s for s in read(XLSX)}


@real_data
@pytest.mark.parametrize("page, row, mic, expected", TEN_MIC)
def test_interpret_hand_picked_mic_returns_expected(
    rows, page, row, mic, expected
):
    assert rows[(page, row)].interpret(mic) == expected


@real_data
def test_read_footnoted_cell_returns_main_number(rows):
    # B13 "8" + üst simge "2": düz okuma "82" verirdi
    s = rows[("Enterobacterales", 13)]
    assert (s.s_en_fazla, s.s_dipnot) == (8.0, "2")


@real_data
def test_build_table_valid_until_k52_empty_in_current_table():
    assert build_table().ust.gecerlilik_son is None


def _limit(status, s=None, r=None):
    return MicBreakpoint(sayfa="x", satir=1, ad="x", antibiyotik="x", kapsam="", durum=status, s_en_fazla=s, r_den_buyuk=r,
                    s_ham="", r_ham="", s_dipnot="", r_dipnot="")  # fmt: skip


def test_interpret_s_equals_r_has_no_i():
    assert [_limit("sayisal", 64, 64).interpret(m) for m in (64, 65)] == ["S", "R"]


def test_interpret_non_numeric_case_raises_error():
    with pytest.raises(ValueError):
        _limit("ie").interpret(1)


def test_mic_breakpoint_status_field_inconsistent_validator_rejects():
    with pytest.raises(ValueError):
        _limit("sayisal")
    with pytest.raises(ValueError):
        _limit("ie", 1, 2)
