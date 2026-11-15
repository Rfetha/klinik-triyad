import json
import os
from dataclasses import replace
from datetime import date

import pytest

from rxlab.arac.kimlik import KimlikCozucu
from rxlab.arac.kural_engine import ek4d_bulgulari
from rxlab.arac.taban import KuralTabani
from rxlab.sozlesme.etiketler import Eylem, KontrolTuru
from tests.arac.conftest import KOK

FORZIGA_BARKOD = 8699786092730  # kural/archive/ilac_ilaclardb_ham.json: etken "Flurbiprofen" (K60 tutarsız), ATC A10BK01


def _ek4d(taban, okuma):
    cozucu = KimlikCozucu(taban)
    return ek4d_bulgulari(taban, okuma, [cozucu.coz(i) for i in okuma.ilaclar])


def _duzeltmeli_taban(tmp_path, atc):
    """SENTETİK onaylı düzeltme (K60): gerçek kural/archive/ilac_etken_duzeltme_onayli.json değil."""
    kural = tmp_path / "kural"
    kural.mkdir()
    for f in (KOK / "kural").glob("*.json"):
        os.symlink(f, kural / f.name)
    (kural / "archive").mkdir()
    for f in (KOK / "kural" / "archive").glob("*.json"):
        if f.name != "ilac_etken_duzeltme_onayli.json":
            os.symlink(f, kural / "archive" / f.name)
    (kural / "archive" / "ilac_etken_duzeltme_onayli.json").write_text(json.dumps({
        "ust": {"tablo": "ilac_duzeltme_elle", "kaynak": "sentetik test",
                "kural_surum_tarihi": "2026-11-14", "gecerlilik_son": None},
        "onay_tarihi": str(date(2026, 11, 14)),
        "duzeltmeler": [{"barkod": FORZIGA_BARKOD, "ad": "FORZIGA 10 MG", "atc": atc,
                         "etkenler": ["dapagliflozin"], "gerekce": "sentetik"}],
    }), encoding="utf-8")  # fmt: skip
    fikstur = KOK / "tests" / "fikstur" / "kub"
    return KuralTabani.yukle(
        kural, fikstur / "kub_fikstur.json", fikstur / "sinif_etken_fikstur.json"
    )


def test_ek4d_t1_satir_1_tip_2_dm_glifor_uygun(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], tani=["Tip 2 DM"], tani_icd10=["E11"])
    (b,) = _ek4d(taban, o)
    assert (b.kontrol, b.eylem_kumesi) == (KontrolTuru.EK4D, [Eylem.UYGUN])


def test_ek4d_serbest_metin_ek4d_adiyla_kesin_eslesir_k28(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], tani=["İnsülin-bağımlı olmayan Diyabetes mellitüs"]
    )
    assert _ek4d(taban, o)[0].eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_t1_satir_2_i10_glifor_mevzuat_uyumsuz(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], tani_icd10=["I10"])
    assert _ek4d(taban, o)[0].eylem_kumesi == [Eylem.MEVZUAT_UYUMSUZ]


def test_ek4d_t1_satir_3_tani_yok_belirsiz_kume_tani_icd10_eksik_k28(taban, okuma_yap):
    (b,) = _ek4d(taban, okuma_yap([("Glifor", 1000, 2)]))
    assert set(b.eylem_kumesi) == {Eylem.UYGUN, Eylem.MEVZUAT_UYUMSUZ}
    assert b.eksik_alanlar == ["tani_icd10"]


def test_ek4d_serbest_metin_eslesmezse_belirsiz_kalir_k28(taban, okuma_yap):
    # "Tip 2 DM" EK-4/D adına 0,8 oranında bile benzemez; ICD'ye kaynaksız eşleme yapılmaz
    (b,) = _ek4d(taban, okuma_yap([("Glifor", 1000, 2)], tani=["Tip 2 DM"]))
    assert b.eksik_alanlar == ["tani_icd10"]


def test_ek4d_t1_satir_4_forziga_gercek_veri_k83_yildizli_yaprak_uygun(
    taban, okuma_yap
):
    # Gerçek veri: K80 düzeltmesiyle Forziga = dapagliflozin A10BK01; K83 ile EK-4/D 4.1.12'ye bağlı
    o = okuma_yap([("Forziga", 10, 1)], tani_icd10=["I50"])
    cozumler = [KimlikCozucu(taban).coz(i) for i in o.ilaclar]
    assert [b for c in cozumler for b in c.bulgular] == []
    assert ek4d_bulgulari(taban, o, cozumler)[0].eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_t1_satir_4_k60_duzeltmesi_sonrasi_yildizli_yaprak_uygun(
    tmp_path, okuma_yap
):
    # SENTETİK: K60 düzeltmesi sonrası ek4d_atc yeniden üretimini modeller (4.1.12 A10BK01'e de bağlanır)
    t = _duzeltmeli_taban(tmp_path, "A10BK01")
    baglar = [
        b.model_copy(update={"atc": [*b.atc, "A10BK01"]}) if b.no == "4.1.12" else b
        for b in t.ek4d_atc.baglar
    ]
    t = replace(t, ek4d_atc=t.ek4d_atc.model_copy(update={"baglar": baglar}))
    o = okuma_yap([("Forziga", 10, 1)], tani_icd10=["I50"])
    assert _ek4d(t, o)[0].eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_yildizli_yaprak_endikasyon_verisi_yoksa_kural_eksik_k48(
    tmp_path, taban, okuma_yap
):
    bos = taban.kub.model_copy(update={"kurallar": [
        k.model_copy(update={"endikasyon": None}) if k.etken == "dapagliflozin" else k
        for k in taban.kub.kurallar
    ]})  # fmt: skip
    t = _duzeltmeli_taban(tmp_path, "A10BD15")
    t = replace(t, kub=bos)
    o = okuma_yap([("Forziga", 10, 1)], tani_icd10=["I50"])
    assert _ek4d(t, o)[0].eylem_kumesi == [Eylem.KURAL_EKSIK]


def test_ek4d_hastalik_alani_bos_yaprak_kural_eksik(taban, okuma_yap):
    # Voltaren M01AB05 → 9.2.21 (M01A), hastalik alanı boş
    o = okuma_yap([("Voltaren", 75, 2)], tani_icd10=["M54"])
    assert _ek4d(taban, o)[0].eylem_kumesi == [Eylem.KURAL_EKSIK]


def test_ek4d_ek4dde_olmayan_ilac_bulgu_uretmez(taban, okuma_yap):
    # Nexium (A02BC05): ek4d_atc.json'da hiçbir bağın öneki değil (aşağıda dosyadan doğrulanır)
    atc = next(
        u.atc for u in taban.ilac_kimlik.urunler if u.ad_normal.startswith("nexium")
    )
    assert not any(atc.startswith(o) for b in taban.ek4d_atc.baglar for o in b.atc)
    assert _ek4d(taban, okuma_yap([("Nexium", 40, 1)], tani_icd10=["K21"])) == []


def test_ek4d_atc_bagi_olan_ama_kimligi_cozulmeyen_ilac_bulgu_uretmez(taban, okuma_yap):
    assert _ek4d(taban, okuma_yap([("Bilinmeyenilac", 1, 1)])) == []


def test_ek4d_icd_yazili_serbest_metin_tani_yok_sayilir_k65(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], tani=["Hipertansiyon"], tani_icd10=["I10"])
    (b,) = _ek4d(taban, o)
    assert b.eylem_kumesi == [Eylem.MEVZUAT_UYUMSUZ] and b.eksik_alanlar == []


def test_ek4d_icd_yazili_eslesmeyen_kisaltma_sahte_sor_uretmez_k65(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], tani=["Tip 2 DM"], tani_icd10=["I10"])
    assert _ek4d(taban, o)[0].eylem_kumesi == [Eylem.MEVZUAT_UYUMSUZ]


def test_ek4d_icd_bos_serbest_metin_yolu_k28_eskisi_gibi(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], tani=["Hipertansiyon"])
    (b,) = _ek4d(taban, o)
    assert b.eksik_alanlar == ["tani_icd10"]


def test_ek4d_kucuk_harfli_icd_buyutulur(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], tani_icd10=["e11"])
    assert _ek4d(taban, o)[0].eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_bicimi_gecersiz_icd_cokmez_eslenemeyen_tani_sor(taban, okuma_yap):
    for kod in ("E11.", "E1", "xyz", "", "E11999"):
        o = okuma_yap([("Glifor", 1000, 2)], tani_icd10=[kod])
        (b,) = _ek4d(taban, o)
        assert set(b.eylem_kumesi) == {Eylem.UYGUN, Eylem.MEVZUAT_UYUMSUZ}, kod
        assert b.eksik_alanlar == ["tani_icd10"]


def test_ek4d_noktasiz_icd_k66_noktali_okunur(taban, okuma_yap):
    # K66: harf + en az 3 rakam, 3. karakterden sonra nokta: E119 -> E11.9
    for kod in ("E119", " e119 "):
        o = okuma_yap([("Glifor", 1000, 2)], tani_icd10=[kod])
        (b,) = _ek4d(taban, o)
        assert b.eylem_kumesi == [Eylem.UYGUN], kod
    from rxlab.arac.kural_engine import _tani_adaylari

    assert _tani_adaylari(taban, okuma_yap(tani_icd10=["E119"])) == {"icd_0": ["E11.9"]}


def test_tani_adaylari_ayni_adli_butun_ek4d_kodlari_aday_olur(taban, okuma_yap):
    from rxlab.arac.kural_engine import _tani_adaylari

    o = okuma_yap(tani=["Nefritik sendrom, tanımlanmamış"])
    assert set(_tani_adaylari(taban, o)["tani_0"]) >= {"N05", "N05.9"}


def test_ek4d_k66_af_varfarin_kendi_icdsi_olan_yaprak_uygun(taban, okuma_yap):
    # 4.3.3 Antikoagülanlar (I48, I49.5): yaprağın kendi ICD'si, hastalık düğümününki (I47-I49) değil
    o = okuma_yap([("Warfmadin", 5, 1)], tani_icd10=["I48"])
    (b,) = _ek4d(taban, o)
    assert b.eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_k66_8_2_antikoagulan_kan_hastaligi_icdsiyle_uygun(taban, okuma_yap):
    # 8.2.4 Antikoagülanlar: hastalık kümesi 8.1'deki kan hastalıkları (D61 aplastik anemi)
    o = okuma_yap([("Warfmadin", 5, 1)], tani_icd10=["D61"])
    (b,) = _ek4d(taban, o)
    assert b.eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_k66_varfarin_ilgisiz_icd_mevzuat_uyumsuz(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], tani_icd10=["E11"])
    (b,) = _ek4d(taban, o)
    assert b.eylem_kumesi == [Eylem.MEVZUAT_UYUMSUZ]


@pytest.mark.parametrize(
    ("icd", "beklenen"),
    [
        ("I25.1", Eylem.MEVZUAT_UYUMSUZ),  # SUT 4.2.7 yalnız I25.2-I25.5
        ("Z95.0", Eylem.MEVZUAT_UYUMSUZ),  # SUT 4.2.7 yalnız Z95.1-Z95.9
        ("Z950", Eylem.MEVZUAT_UYUMSUZ),
        ("I25.3", Eylem.UYGUN),
        ("Z95.1", Eylem.UYGUN),
    ],
)
def test_ek4d_icd_araligi_alt_kod_duzeyinde_varfarin(taban, okuma_yap, icd, beklenen):
    o = okuma_yap([("Warfmadin", 5, 1)], tani_icd10=[icd])
    (b,) = _ek4d(taban, o)
    assert b.eylem_kumesi == [beklenen]


@pytest.mark.parametrize("icd", ["D47.3", "D70", "D81.1", "M31.1", "T86.0", "D61"])
def test_ek4d_k67_8_2_antikoagulan_8_1_numarasiz_baslik_icdleriyle_uygun(
    taban, okuma_yap, icd
):
    o = okuma_yap([("Warfmadin", 5, 1)], tani_icd10=[icd])
    (b,) = _ek4d(taban, o)
    assert b.eylem_kumesi == [Eylem.UYGUN]


def test_ek4d_k67_8_2_yildizli_yaprak_birlesim_dugumu_endikasyon_denenmez_kural_eksik(
    taban, okuma_yap
):
    # Ö1: 8.2.x yaprağının hastalık düğümü ("Yalnızca bu hastalıkların...") hastalık adı değildir;
    # KÜB endikasyonu olsa bile ad eşleşmesi denenmez (K59-5): MEVZUAT_UYUMSUZ değil KURAL_EKSIK
    from rxlab.arac.cozum import Cozum

    ornek = next(k for k in taban.kub.kurallar if k.etken == "dapagliflozin")
    filgrastim = ornek.model_copy(
        update={"etken": "filgrastim", "endikasyon": ["Nötropeni"]}
    )
    t = replace(
        taban,
        kub=taban.kub.model_copy(
            update={"kurallar": [*taban.kub.kurallar, filgrastim]}
        ),
    )
    c = Cozum("Granocyte", ("filgrastim",), "L03AA02", 0.0, float("inf"), (), ())
    o = okuma_yap(tani_icd10=["D61"])
    (b,) = ek4d_bulgulari(t, o, [c])
    assert b.eylem_kumesi == [Eylem.KURAL_EKSIK]
