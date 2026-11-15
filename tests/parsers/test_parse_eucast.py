import pytest

from rxlab.contracts.eucast import MicBreakpoint
from rxlab.parsers.parse_eucast import XLSX, oku, tablo_uret

gercek_veri = pytest.mark.skipif(
    not XLSX.exists(),
    # Takip: sources/ git dışı; CI'da xlsx yoksa bu testler atlanır. Yerelde (sources/eucast/ dolu) çalıştırılır.
    reason="sources/eucast git dışı; bkz. sources/eucast/KAYNAK.txt",
)

# (sayfa, satır, MIC mg/L, beklenen). S ≤ B, R > C sütunu; değerler v16.1 xlsx hücrelerinden elle okundu.
ON_MIC = [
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
def satirlar():
    return {(s.sayfa, s.satir): s for s in oku(XLSX)}


@gercek_veri
@pytest.mark.parametrize("sayfa, satir, mic, beklenen", ON_MIC)
def test_sinif_elle_secilen_mic_beklenen_dondurur(
    satirlar, sayfa, satir, mic, beklenen
):
    assert satirlar[(sayfa, satir)].interpret(mic) == beklenen


@gercek_veri
def test_oku_dipnotlu_hucre_ana_sayiyi_dondurur(satirlar):
    # B13 "8" + üst simge "2": düz okuma "82" verirdi
    s = satirlar[("Enterobacterales", 13)]
    assert (s.s_en_fazla, s.s_dipnot) == (8.0, "2")


@gercek_veri
def test_tablo_uret_gecerlilik_son_k52_guncel_tabloda_bostur():
    assert tablo_uret().ust.gecerlilik_son is None


def _sinir(durum, s=None, r=None):
    return MicBreakpoint(sayfa="x", satir=1, ad="x", antibiyotik="x", kapsam="", durum=durum, s_en_fazla=s, r_den_buyuk=r,
                    s_ham="", r_ham="", s_dipnot="", r_dipnot="")  # fmt: skip


def test_sinif_s_esittir_r_ise_i_yoktur():
    assert [_sinir("sayisal", 64, 64).interpret(m) for m in (64, 65)] == ["S", "R"]


def test_sinif_sayisal_olmayan_durum_hata_verir():
    with pytest.raises(ValueError):
        _sinir("ie").interpret(1)


def test_micsinir_durum_alan_tutarsizsa_dogrulayici_reddeder():
    with pytest.raises(ValueError):
        _sinir("sayisal")
    with pytest.raises(ValueError):
        _sinir("ie", 1, 2)
