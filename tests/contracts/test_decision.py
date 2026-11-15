import pytest

from rxlab.contracts.decision import FormatError, parse_decision
from rxlab.contracts.enums import DecisionLabel

# Why: tez §3.5'teki çok bulgulu örnek, aynen
TEZ_COKLU = (
    "[AKSIYON: DOZ_DÜZELT]\n"
    "[GEREKÇE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer "
    "NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan "
    "alınır (MEVZUAT_UYUMSUZ)]"
)
SOR_ORNEGI = (
    "<think>\nKilo yok; CrCl 24-71 bant sınırını aşıyor.\n</think>\n\n"
    "[AKSIYON: SOR]\n"
    "[GEREKÇE: KÜB §4.2: CrCl 24-71 mL/dk, bant sınırı 30]\n"
    "[LAB: ]\n"
    "[EKSİK: kilo]"
)


def test_karar_tez_cok_bulgulu_ornegi_ayristirilir():
    karar = parse_decision(TEZ_COKLU)
    assert karar.aksiyon is DecisionLabel.DOZ_DUZELT
    assert karar.gerekce.startswith("KÜB §4.2")
    assert (karar.lab, karar.eksik, karar.dusunme) == ("", "", None)


def test_karar_dusunme_ve_eksik_alan_ayristirilir():
    karar = parse_decision(SOR_ORNEGI)
    assert karar.aksiyon is DecisionLabel.SOR
    assert karar.eksik == "kilo"
    assert karar.dusunme == "Kilo yok; CrCl 24-71 bant sınırını aşıyor."


@pytest.mark.parametrize(
    ("metin", "tur"),
    [
        (SOR_ORNEGI.replace("\n[EKSİK: kilo]", ""), "EKSIK_GEREKLI"),
        ("[AKSIYON: ONAY]\n[GEREKÇE: x]", "AKSIYON_GECERSIZ"),
        ("[GEREKÇE: x]\n[AKSIYON: ONAYLA]", "SIRA_HATALI"),
        ("[AKSIYON: ONAYLA]", "SIRA_HATALI"),
        ("<think> kapanmayan düşünce", "DUSUNME_KAPANMADI"),
        ("[AKSIYON: ONAYLA]\n[GEREKÇE: x]\nfazladan metin", "SATIR_GECERSIZ"),
        ("[AKSIYON: ONAYLA]\n[GEREKÇE: ]", "GEREKCE_BOS"),
    ],
)
def test_karar_bicim_hatasi_turuyle_reddedilir(metin, tur):
    with pytest.raises(FormatError) as hata:
        parse_decision(metin)
    assert hata.value.tur == tur
