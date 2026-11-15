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
    "ek4d.json", "ek4d_atc.json", "ek4e.json", "ozarda.json",
    "eucast.json", "eucast_ad_esleme.json", "spektrum_tablosu.json",
    "beklenen_direnc_elle.json",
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
    (tmp_path / "archive").mkdir()
    shutil.copy(KOK / "kural" / "archive" / "ilac_ilaclardb_ham.json", tmp_path / "archive")
    return tmp_path


def _yukle(dizin) -> KuralTabani:
    return KuralTabani.yukle(dizin, ORNEK_KUB, ORNEK_SINIF)


def _yaz_tutarsiz(dizin, barkodlar, denetim_disi=()):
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
        "denetim_disi": [
            {"barkod": b, "ad": "X", "atc": "A10BK01", "etkenler": ["Flurbiprofen"],
             "who_adi": "grup adi", "neden": "who_adi_grup"}
            for b in denetim_disi
        ],
    }  # fmt: skip
    (dizin / "archive" / "ilac_tutarlilik_denetim.json").write_text(json.dumps(belge), encoding="utf-8")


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
    (dizin / "archive" / "ilac_etken_duzeltme_onayli.json").write_text(json.dumps(belge), encoding="utf-8")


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


def test_onaysiz_tutarsiz_mi_gercek_kural_dizini_kopyasi_duzeltmeyle_false(tmp_path):
    shutil.copytree(KOK / "kural", tmp_path, dirs_exist_ok=True)
    ham = json.loads((tmp_path / "archive" / "ilac_tutarlilik_denetim.json").read_text("utf-8"))
    duzeltilen, digeri = (u["barkod"] for u in ham["tutarsiz"][:2])
    _yaz_duzeltme(tmp_path, [duzeltilen])
    taban = _yukle(tmp_path)
    assert not taban.onaysiz_tutarsiz_mi(duzeltilen)
    assert taban.onaysiz_tutarsiz_mi(digeri)


def test_denetim_disi_mi_onaysiz_denetim_disi_barkod_true(kural_dizini):
    _yaz_tutarsiz(kural_dizini, [111], denetim_disi=[333, 444])
    taban = _yukle(kural_dizini)
    assert taban.denetim_disi_mi(333) and taban.denetim_disi_mi(444)
    assert not taban.denetim_disi_mi(111) and not taban.denetim_disi_mi(555)
    assert not taban.onaysiz_tutarsiz_mi(333)


def test_denetim_disi_mi_onayli_duzeltmesi_olan_false(kural_dizini):
    _yaz_tutarsiz(kural_dizini, [], denetim_disi=[333, 444])
    _yaz_duzeltme(kural_dizini, [333])
    taban = _yukle(kural_dizini)
    assert not taban.denetim_disi_mi(333) and taban.denetim_disi_mi(444)


def test_denetim_disi_mi_tutarlilik_dosyasi_yoksa_false(kural_dizini):
    assert not _yukle(kural_dizini).denetim_disi_mi(8680199597189)


def test_yukle_eksik_dosya_dosya_adini_soyler(kural_dizini):
    (kural_dizini / "ozarda.json").unlink()
    with pytest.raises(FileNotFoundError, match="ozarda.json"):
        _yukle(kural_dizini)


def test_yukle_bozuk_json_dosya_adini_soyler(kural_dizini):
    (kural_dizini / "ek4e.json").write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ValueError, match="ek4e.json"):
        _yukle(kural_dizini)


def test_yukle_yinelenen_kub_etkeni_acik_hata_verir(kural_dizini, tmp_path_factory):
    belge = json.loads(ORNEK_KUB.read_text("utf-8"))
    belge["kurallar"].append(belge["kurallar"][0])
    kub = tmp_path_factory.mktemp("kub") / "kub_yinelenen.json"
    kub.write_text(json.dumps(belge), encoding="utf-8")
    with pytest.raises(ValueError, match="kub_yinelenen.json"):
        KuralTabani.yukle(kural_dizini, kub, ORNEK_SINIF)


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
