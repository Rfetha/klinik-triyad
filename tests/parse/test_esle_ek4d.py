import json
from datetime import date

import pytest

from rxlab.parse.esle_ek4d import (
    KOK,
    esle,
    etken_esle,
    etken_indeksi,
    ilac_yapraklari,
    kategori_indeksi,
)
from rxlab.sozlesme.ek4d import Dugum, Ek4dTablosu
from rxlab.sozlesme.ek4d_atc import (
    Ek4dAtcTablosu,
    Ek4dEslesmeyenTablosu,
    SinifEslemeTaslagi,
    SinifSatiri,
)
from rxlab.sozlesme.ilac_kimlik import IlacKimlikTablosu, Urun
from rxlab.sozlesme.kural_tablo import TabloUstVeri

KURAL = KOK / "kural"
ILAC_JSON = KOK / "kaynak" / "ilaclardb" / "ilac.json"
gercek_veri = pytest.mark.skipif(
    not ILAC_JSON.exists(),
    reason="kaynak/ilaclardb git dışı; betikler/indir_ilaclardb.sh ile indirilir",
)
UST = TabloUstVeri(
    tablo="x", kaynak="k", kural_surum_tarihi=date(2026, 9, 5), gecerlilik_son=None
)


def _urun(etkenler, atc):
    return Urun(
        ad="U",
        ad_normal="u",
        etkenler=etkenler,
        etken_kaynagi="ilaclardb",
        atc=atc,
        barkod=1,
        guc_mg=None,
    )


def _dugum(no, ad, sinif=False, icd=()):
    return Dugum(
        no=no, ad=ad, icd=list(icd), icd_ham=[], yildiz=False,
        yaprak=True, hastalik="1", sinif=sinif,
    )  # fmt: skip


ILAC = IlacKimlikTablosu(
    ust=UST,
    urunler=[
        _urun(["Levofloksasin"], "J01MA12"),
        _urun(["Biperiden HCl"], "N04AA02"),
        _urun(["Trimetoprim"], "J01EA01"),
        _urun(["Trimetoprim"], "J01EE01"),
        _urun(["Trimetazidin Dihidroklorür"], "C01EB15"),
    ],
)


def _taslak(**satirlar):
    return SinifEslemeTaslagi(
        ust=UST,
        onay_tarihi=None,
        satirlar={
            no: SinifSatiri(ad="a", atc_onekleri=onek, gerekce="g")
            for no, onek in satirlar.items()
        },
    )


def test_etken_esle_tam_ad_tam_eslesir():
    assert etken_esle("LEVOFLOKSASİN", etken_indeksi(ILAC)) == (
        "tam", ["J01MA12"], ["levofloksasin"],
    )  # fmt: skip


def test_etken_esle_ilk_alti_harf_onek_eslesir():
    yontem, atc, adaylar = etken_esle("Biperiden", etken_indeksi(ILAC))
    assert (yontem, atc, adaylar) == ("onek6", ["N04AA02"], ["biperidenhcl"])


def test_etken_esle_ayni_oneki_tasiyan_farkli_etkenler_coklu_aday_verir():
    # Why: yanlış pozitif riski; çağıran adaylar >1 ise işaretler
    _, _, adaylar = etken_esle("Trimetazidin", etken_indeksi(ILAC))
    assert adaylar == ["trimetazidindihidroklorür", "trimetoprim"]


def test_etken_esle_bes_harften_kisa_anahtar_onekle_eslesmez():
    assert etken_esle("Levo", etken_indeksi(ILAC)) is None


def test_esle_sinif_yapragi_elle_taslak_kategori_eslesmesinden_once_gelir():
    ek4d = Ek4dTablosu(
        ust=UST, satirlar=[], dugumler=[_dugum("1", "Antibiyotikler", True)]
    )
    atc, eslesmeyen = esle(
        ek4d, ILAC, {"antibiyotikler": {"A07A"}}, _taslak(**{"1": ["J01"]})
    )
    assert [(b.yontem, b.atc) for b in atc.baglar] == [("sinif_elle", ["J01"])]
    assert eslesmeyen.eslesmeyenler == []


def test_esle_sinif_yapragi_taslak_yoksa_kategori_adiyla_otomatik_baglanir():
    ek4d = Ek4dTablosu(
        ust=UST, satirlar=[], dugumler=[_dugum("1", "Tiroid hormonları", True)]
    )
    atc, _ = esle(ek4d, ILAC, {"tiroidhormonlari": {"H03A"}}, _taslak())
    assert [(b.yontem, b.atc) for b in atc.baglar] == [("sinif_otomatik", ["H03A"])]


def test_esle_bos_taslak_satiri_olan_sinif_eslesmeyen_olur():
    ek4d = Ek4dTablosu(ust=UST, satirlar=[], dugumler=[_dugum("1", "Faktörler", True)])
    atc, eslesmeyen = esle(ek4d, ILAC, {}, _taslak(**{"1": []}))
    assert atc.baglar == []
    assert [(e.no, e.neden) for e in eslesmeyen.eslesmeyenler] == [
        ("1", "sinif_eslemesi_yok")
    ]


def test_esle_etken_bulunamazsa_eslesmeyen_hastalik_basligi_yaprak_sayilmaz():
    ek4d = Ek4dTablosu(
        ust=UST,
        satirlar=[],
        dugumler=[_dugum("1", "Viomisin"), _dugum("2", "Tüberküloz", icd=["A15"])],
    )
    assert [d.no for d in ilac_yapraklari(ek4d)] == ["1"]
    _, eslesmeyen = esle(ek4d, ILAC, {}, _taslak())
    assert [(e.no, e.neden) for e in eslesmeyen.eslesmeyenler] == [
        ("1", "etken_bulunamadi")
    ]


def test_kategori_indeksi_bes_duzeyi_tarar_yok_u_atlar():
    kayit = {
        "İlaç Bilgisi": {"ATC Kodu": "H03AA01"},
        "Kategori Bilgisi": {
            "Category_1": "Endokrin",
            "Category_3": "Tiroid hormonları",
            "Category_4": "Yok",
        },
    }
    assert kategori_indeksi([kayit]) == {
        "endokrin": {"H03A"},
        "tiroidhormonlari": {"H03A"},
    }


def _yukle(model, ad):
    return model.model_validate_json((KURAL / ad).read_text("utf-8"))


def test_kural_dosyalari_ek4d_yapraklarinin_tamamini_kapsar():
    ek4d = _yukle(Ek4dTablosu, "ek4d.json")
    atc = _yukle(Ek4dAtcTablosu, "ek4d_atc.json")
    eslesmeyen = _yukle(Ek4dEslesmeyenTablosu, "ek4d_eslesmeyen.json")
    assert len(atc.baglar) + len(eslesmeyen.eslesmeyenler) == len(ilac_yapraklari(ek4d))


def test_taslak_onekleri_ilaclardb_atc_kodlarinda_gecer():
    taslak = _yukle(SinifEslemeTaslagi, "sinif_esleme_ek4d.json")
    kodlar = [u.atc for u in _yukle(IlacKimlikTablosu, "ilac_kimlik.json").urunler]
    for no, satir in taslak.satirlar.items():
        for onek in satir.atc_onekleri:
            assert any(k.startswith(onek) for k in kodlar), (no, onek)


def test_taslak_onaylanmadan_onay_tarihi_bos():
    assert _yukle(SinifEslemeTaslagi, "sinif_esleme_ek4d.json").onay_tarihi is None


@gercek_veri
def test_esle_gercek_veride_kural_dosyalarini_aynen_uretir():
    atc, eslesmeyen = esle(
        _yukle(Ek4dTablosu, "ek4d.json"),
        _yukle(IlacKimlikTablosu, "ilac_kimlik.json"),
        kategori_indeksi(json.loads(ILAC_JSON.read_text("utf-8"))),
        _yukle(SinifEslemeTaslagi, "sinif_esleme_ek4d.json"),
    )
    assert atc == _yukle(Ek4dAtcTablosu, "ek4d_atc.json")
    assert eslesmeyen == _yukle(Ek4dEslesmeyenTablosu, "ek4d_eslesmeyen.json")
