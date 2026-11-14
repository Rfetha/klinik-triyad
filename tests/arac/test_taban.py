import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from rxlab.arac.cozum import Cozum
from rxlab.arac.taban import KuralTabani
from rxlab.sozlesme.arac_cikti import Aralik
from rxlab.sozlesme.ilac_duzeltme import IlacDuzeltme

KOK = Path(__file__).resolve().parents[2]

ZORUNLU = (
    "ilac_kimlik.json", "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
)  # fmt: skip
ORNEK_KUB = KOK / "sema" / "ornekler" / "kub.metformin.json"
ORNEK_SINIF = KOK / "sema" / "ornekler" / "sinif_etken.ornek.json"
UST = {
    "kaynak": "test", "kural_surum_tarihi": "2026-11-14", "gecerlilik_son": None,
}  # fmt: skip


@pytest.fixture
def kural_dizini(tmp_path):
    for ad in ZORUNLU:
        shutil.copy(KOK / "kural" / ad, tmp_path / ad)
    return tmp_path


def _yukle(dizin) -> KuralTabani:
    return KuralTabani.yukle(dizin, ORNEK_KUB, ORNEK_SINIF)


def _yaz_tutarsiz(dizin, barkodlar):
    belge = {
        "ust": {"tablo": "ilac_tutarlilik", **UST},
        "sayim": {"tutarli": 0, "tutarsiz": len(barkodlar), "belirsiz": 0, "denetlenmedi": 0},
        "denetlenmedi_nedenleri": {},
        "tutarsiz": [
            {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": ["Flurbiprofen"],
             "who_adi": "dapagliflozin", "neden": "hic_eslesme"}
            for b in barkodlar
        ],
        "belirsiz": [],
    }  # fmt: skip
    (dizin / "ilac_tutarlilik.json").write_text(json.dumps(belge), encoding="utf-8")


def _yaz_duzeltme(dizin, barkodlar):
    belge = {
        "ust": {"tablo": "ilac_duzeltme_elle", **UST},
        "onay_tarihi": "2026-11-14",
        "duzeltmeler": [
            {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": ["Dapagliflozin"],
             "gerekce": "test"}
            for b in barkodlar
        ],
    }  # fmt: skip
    (dizin / "ilac_duzeltme_elle.json").write_text(json.dumps(belge), encoding="utf-8")


def test_taban_ornek_kimlik_tablosu_yuklenir(taban_ornek, kimlik_tablosu):
    assert len(taban_ornek.ilac_kimlik.urunler) == len(kimlik_tablosu.urunler) > 7000


def test_kub_kurali_ornek_tabanda_metformin_bulunur(taban_ornek):
    assert taban_ornek.kub_kurali("metformin") is not None
    assert taban_ornek.kub_etkenleri() == frozenset({"metformin"})


def test_kub_kurali_bilinmeyen_etken_none_doner(taban_ornek):
    assert taban_ornek.kub_kurali("yok") is None


def test_ust_veriler_ek4d_atc_dahil_alti_tablo(taban_ornek):
    adlar = [u.tablo for u in taban_ornek.ust_veriler()]
    assert len(adlar) == 6
    assert taban_ornek.ek4d_atc.ust in taban_ornek.ust_veriler()


def test_yukle_duzeltme_dosyasi_yoksa_bos_tablo(kural_dizini):
    taban = _yukle(kural_dizini)
    assert taban.ilac_duzeltme.duzeltmeler == []
    assert taban.duzeltme(1) is None


def test_yukle_tutarlilik_dosyasi_yoksa_hicbir_barkod_onaysiz_degil(kural_dizini):
    assert not _yukle(kural_dizini).onaysiz_tutarsiz_mi(8680199597189)


def test_onaysiz_tutarsiz_mi_duzeltmesiz_tutarsiz_barkod_true(kural_dizini):
    _yaz_tutarsiz(kural_dizini, [111, 222])
    taban = _yukle(kural_dizini)
    assert taban.onaysiz_tutarsiz_mi(111) and taban.onaysiz_tutarsiz_mi(222)
    assert not taban.onaysiz_tutarsiz_mi(333)


def test_onaysiz_tutarsiz_mi_onayli_duzeltmesi_olan_false_ve_duzeltme_doner(
    kural_dizini,
):
    _yaz_tutarsiz(kural_dizini, [111, 222])
    _yaz_duzeltme(kural_dizini, [111])
    taban = _yukle(kural_dizini)
    assert not taban.onaysiz_tutarsiz_mi(111)
    assert taban.onaysiz_tutarsiz_mi(222)
    assert isinstance(taban.duzeltme(111), IlacDuzeltme)
    assert taban.duzeltme(111).atc == "A10BK01"
    assert taban.ilac_duzeltme.onay_tarihi == date(2026, 11, 14)


def test_taban_gercek_kural_dizininde_tutarsiz_listesi_okunur():
    taban = KuralTabani.yukle(KOK / "kural", ORNEK_KUB, ORNEK_SINIF)
    ham = json.loads((KOK / "kural" / "ilac_tutarlilik.json").read_text("utf-8"))
    ilk = ham["tutarsiz"][0]["barkod"]
    assert taban.onaysiz_tutarsiz_mi(ilk) == (taban.duzeltme(ilk) is None)


def test_cozum_kimlik_doz_ust_sonsuzsa_aralik_none():
    c = Cozum("Glifor", ("metformin",), "A10BA02", 0.0, float("inf"), ("doz_mg",), ())
    assert c.kimlik.gunluk_doz_mg is None and c.ad == "metformin"


def test_cozum_kimlik_doz_sonluysa_aralik_doner():
    c = Cozum("Glifor", ("metformin",), "A10BA02", 2000.0, 2000.0, (), ())
    assert c.kimlik.gunluk_doz_mg == Aralik.kesin(2000.0)
    assert c.kimlik.etken == "metformin"


def test_okuma_yap_verilmeyen_alan_none_ilaclar_okuma_olur(okuma_yap):
    okuma = okuma_yap(ilaclar=[("Glifor", 1000, 2)], yas=68)
    assert okuma.yas == 68 and okuma.kilo_kg is None
    assert okuma.ilaclar[0].ad == "Glifor"
