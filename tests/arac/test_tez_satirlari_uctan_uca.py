"""Tezin T1 (5), T2 (8), T3 (14) satırları ve çok bulgulu vaka: okuma → calistir → karar_ver.

Ad farkları (tez → test): Coumadin → Warfmadin, Verapamil → Isoptin (Ö2: kimlik tablosunda
yok / ATC belirsiz); Kolşisin → Kolsin. T3 etkileşim şiddetleri fikstürde örnek amaçlıdır
(tests/fikstur/kub/README.md); satırlar fikstür şiddetini sınar, klinik doğruluğu değil.
"""

from dataclasses import replace
from datetime import date

import pytest

from rxlab.arac.arac_cikti import calistir
from rxlab.dogrulayici import karar_ver
from rxlab.sozlesme.ek4e import Ek4eSatiri, Ek4eTablosu
from rxlab.sozlesme.etiketler import Eylem, KararEtiketi, KontrolTuru
from rxlab.sozlesme.okuma import AntibiyogramSonucu, KulturSonucu, LabSonucu

K = KararEtiketi
T = KontrolTuru


# Plandan sapma: T1 notları yaş/cinsiyet/kreatinin vermez; metformin böbrek kuralı olduğundan
# araç kreatinin de ister (eksik) ve karar SOR'a döner. T1 satırları böbreği normal bir
# erişkinle kurulur (kullanıcıya soru: tez T1 notlarına böbrek bilgisi eklensin mi?).
_BOBREK_NORMAL = dict(yas=50, cinsiyet="E", kreatinin=0.8, kreatinin_birim="mg/dL")  # noqa: C408


def _bulgular(cikti, kontrol):
    return [b for b in cikti.bulgular if b.kontrol is kontrol]


def _eski_ek4d(taban):
    ust = taban.ek4d.ust.model_copy(update={"gecerlilik_son": date(2026, 4, 16)})
    return replace(taban, ek4d=taban.ek4d.model_copy(update={"ust": ust}))


def _brans_satirli(taban, brans):
    # SENTETİK satır: gerçek tabloda metformin için saf branş koşullu satır yok
    satir = Ek4eSatiri(
        sira=0, bolum="sentetik", no="S1", ilac="Metformin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=[brans], rapor_gerekli=None, ek_kosul=None,
        serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    e = Ek4eTablosu(ust=taban.ek4e.ust, kod_tanimlari={}, satirlar=[satir])
    return replace(taban, ek4e=e)


# --- T1 ---
def test_t1_tip_2_dm_glifor_onayla(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], tani=["Tip 2 DM"], tani_icd10=["E11"], **_BOBREK_NORMAL
    )
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4D)] == [[Eylem.UYGUN]]


def test_t1_ht_glifor_mevzuat_uyumsuz(taban, okuma_yap):
    c = calistir(
        okuma_yap([("Glifor", 1000, 2)], tani_icd10=["I10"], **_BOBREK_NORMAL), taban
    )
    assert karar_ver(c.bulgular).etiket is K.MEVZUAT_UYUMSUZ
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4D)] == [[Eylem.MEVZUAT_UYUMSUZ]]


def test_t1_tani_yok_glifor_sor_icd10_eksik(taban, okuma_yap):
    c = calistir(okuma_yap([("Glifor", 1000, 2)], **_BOBREK_NORMAL), taban)
    k = karar_ver(c.bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))
    assert _bulgular(c, T.EK4D)[0].eksik_alanlar == ["tani_icd10"]


# Tezle çelişki: Forziga (A10BK01) K60'ta etken↔ATC tutarsız, onaylı düzeltme yok → KIMLIK →
# DEVRET; "dapagliflozin" etken adı kimlik tablosunda yok. Beklenti (ONAYLA) gevşetilmedi.
@pytest.mark.xfail(
    strict=True,
    reason="K60/K73: Forziga TİTCK'siz (hic_eslesme), onaysız tutarsız 78 üründen biri; KÜB indirmesi bekliyor",
)
def test_t1_kalp_yetmezligi_dapagliflozin_onayla(taban, okuma_yap):
    o = okuma_yap(
        [("Forziga", 10, 1)], tani_icd10=["I50"], recete_tarihi=date(2026, 6, 15)
    )
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4D)] == [[Eylem.UYGUN]]


def test_t1_tablo_2025_12_devret(taban, okuma_yap):
    o = okuma_yap(
        [("Forziga", 10, 1)], tani_icd10=["I50"], recete_tarihi=date(2026, 6, 15)
    )
    c = calistir(o, _eski_ek4d(taban))
    assert karar_ver(c.bulgular).etiket is K.DEVRET
    assert [b.eylem_kumesi for b in _bulgular(c, T.KAPSAM)] == [[Eylem.KAPSAM_DISI]]


# --- T2 ---
def test_t2_68_y_k_kre_2_1_glifor_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], yas=68, cinsiyet="K", kreatinin=2.1,
        kreatinin_birim="mg/dL", tani_icd10=["E11"],
    )  # fmt: skip
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON
    assert c.bobrek.egfr.alt == pytest.approx(25.2, abs=0.1)
    assert any(
        b.eylem_kumesi == [Eylem.KONTRENDIKASYON] for b in _bulgular(c, T.BOBREK)
    )


def test_t2_72_y_e_kre_1_8_glifor_doz_duzelt(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], yas=72, cinsiyet="E", kreatinin=1.8,
        kreatinin_birim="mg/dL", tani_icd10=["E11"],
    )  # fmt: skip
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _bulgular(c, T.BOBREK)] == [[Eylem.DOZ_SINIRI]]


def test_t2_bobrek_normal_glifor_k63_icd10_ile_onayla_yoksa_sor(taban, okuma_yap):
    yazili = dict(bobrek_normal_yazili=True)  # noqa: C408
    c = calistir(okuma_yap([("Glifor", 1000, 2)], tani_icd10=["E11"], **yazili), taban)
    assert karar_ver(c.bulgular).etiket is K.ONAYLA
    assert c.bobrek.egfr.alt >= 60 and c.bobrek.crcl.alt < 60  # K63: CrCl bilinmiyor
    k = karar_ver(calistir(okuma_yap([("Glifor", 1000, 2)], **yazili), taban).bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))


def test_t2_neurontin_kre_0_7_uygun_onayla(taban, okuma_yap):
    o = okuma_yap(
        [("Neurontin", 300, 1)], cinsiyet="E", kreatinin=0.7,
        kreatinin_birim="mg/dL", tani_icd10=["G40"],
    )  # fmt: skip
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.ONAYLA
    assert [b.eylem_kumesi for b in _bulgular(c, T.BOBREK)] == [[Eylem.UYGUN]]


def test_t2_76_y_e_kilo_yok_sor_kilo_eksik(taban, okuma_yap):
    # Doz 1800 mg/gün: kiloya göre CrCl bandı sınırı aşıyor ya da aşmıyor; küçük dozda kilo gerekmez
    o = okuma_yap(
        [("Neurontin", 600, 3)], yas=76, cinsiyet="E", kreatinin=1.5,
        kreatinin_birim="mg/dL", tani_icd10=["G40"],
    )  # fmt: skip
    k = karar_ver(calistir(o, taban).bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_t2_potasyum_aldactone_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Aldactone", 25, 1)], lab=[LabSonucu(test="K", deger=5.9, birim="mmol/L")]
    )
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON
    assert c.lab_isaretleri[0].durum == "YUKSEK"
    assert any(b.eylem_kumesi == [Eylem.KONTRENDIKASYON] for b in _bulgular(c, T.LAB))


def test_t2_alt_3_usn_ustu_diklofenak_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Voltaren", 75, 2)], cinsiyet="E",
        lab=[LabSonucu(test="ALT", deger=200, birim="U/L")],
    )  # fmt: skip
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON
    assert any(b.eylem_kumesi == [Eylem.KONTRENDIKASYON] for b in _bulgular(c, T.LAB))


def test_t2_na_dusuk_isaret_var_lab_bulgusu_yok(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], lab=[LabSonucu(test="Na", deger=120, birim="mmol/L")],
        tani_icd10=["E11"], **_BOBREK_NORMAL,
    )  # fmt: skip
    c = calistir(o, taban)
    assert [i.durum for i in c.lab_isaretleri] == ["DUSUK"]
    assert _bulgular(c, T.LAB) == []
    assert karar_ver(c.bulgular).etiket is K.ONAYLA


def _antibiyogram_okuma(okuma_yap, ilac, *sonuclar):
    # Plandan sapma: karar yalnız ANTIBIYOGRAM bulgularından verilir (_karar); fikstürde
    # siprofloksasin KÜB'ü yok, BOBREK KURAL_EKSIK ve EK4D tani_icd10 eksiği sonucu bulandırır.
    # recete_tarihi: EUCAST tablosunun geçerlilik sonu (2026-12-31) K52 ile denetlenir
    kultur = KulturSonucu(
        etken="E. coli", numune="idrar",
        antibiyogram=[
            AntibiyogramSonucu(antibiyotik=a, sonuc=s, mic=None) for a, s in sonuclar
        ],
    )  # fmt: skip
    return okuma_yap([ilac], kultur=[kultur], recete_tarihi=date(2026, 11, 1))


def _karar(cikti):
    return karar_ver(_bulgular(cikti, T.ANTIBIYOGRAM))


def test_t2_antibiyogram_cipro_r_kontrendikasyon(taban, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "R"),
        ("nitrofurantoin", "S"),
    )
    c = calistir(o, taban)
    assert _karar(c).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.ANTIBIYOGRAM)] == [
        [Eylem.KONTRENDIKASYON]
    ]


def test_t2_antibiyogram_cipro_i_doz_duzelt(taban, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap, ("Siprofloksasin", 500, 2), ("siprofloksasin", "I")
    )
    assert _karar(calistir(o, taban)).etiket is K.DOZ_DUZELT


def test_t2_antibiyogram_cipro_s_nitrofurantoin_s_uyar(taban, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap,
        ("Siprofloksasin", 500, 2),
        ("siprofloksasin", "S"),
        ("nitrofurantoin", "S"),
    )
    assert _karar(calistir(o, taban)).etiket is K.UYAR


def test_t2_antibiyogram_cipro_test_edilmemis_sor_kultur_eksik(taban, okuma_yap):
    o = _antibiyogram_okuma(
        okuma_yap, ("Siprofloksasin", 500, 2), ("nitrofurantoin", "S")
    )
    k = _karar(calistir(o, taban))
    assert (k.etiket, k.eksik) == (K.SOR, ("kultur",))


# --- T3 ---
def test_t3_verapamil_kolsisin_doz_duzelt(taban, okuma_yap):
    c = calistir(okuma_yap([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)]), taban)
    assert karar_ver(c.bulgular).etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _bulgular(c, T.ETKILESIM)] == [[Eylem.DOZ_SINIRI]]


def test_t3_kolsisin_klaritromisin_kontrendikasyon(taban, okuma_yap):
    c = calistir(okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), taban)
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.ETKILESIM)] == [
        [Eylem.KONTRENDIKASYON]
    ]


def test_t3_celisen_siddet_kontrendikasyon_celiski_kaydi(taban, okuma_yap):
    c = calistir(okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]), taban)
    (celiski,) = c.celiskiler
    assert Eylem.KONTRENDIKASYON in celiski.siddetler and len(celiski.siddetler) >= 2
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON


def test_t3_arveles_voltaren_uyar(taban, okuma_yap):
    c = calistir(okuma_yap([("Arveles", 25, 2), ("Voltaren", 75, 2)]), taban)
    assert karar_ver(c.bulgular).etiket is K.UYAR
    assert [b.eylem_kumesi for b in _bulgular(c, T.MUKERRER)] == [[Eylem.UYAR]]


def test_t3_gebe_varfarin_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1)], yas=29, cinsiyet="K", gebelik=True, gebelik_hafta=10
    )
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.GEBELIK)] == [
        [Eylem.KONTRENDIKASYON]
    ]


def test_t3_gebelik_yazilmamis_sor_gebelik_eksik(taban, okuma_yap):
    c = calistir(
        okuma_yap([("Warfmadin", 5, 1)], yas=32, cinsiyet="K", tani_icd10=["I48"]),
        taban,
    )
    k = karar_ver(c.bulgular)
    assert (k.etiket, k.eksik) == (K.SOR, ("gebelik",))
    assert _bulgular(c, T.GEBELIK)


def test_t3_55_y_k_onayla(taban, okuma_yap):
    # K66: AF (I48) varfarin → 4.3.3 yaprağının kendi ICD'si ile EK-4/D UYGUN
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K", tani_icd10=["I48"])
    assert karar_ver(calistir(o, taban).bulgular).etiket is K.ONAYLA


def test_t3_55_y_k_gebelik_bulgusu_yok(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K", tani_icd10=["I48"])
    assert _bulgular(calistir(o, taban), T.GEBELIK) == []


def test_t3_penisilin_largopen_kontrendikasyon(taban, okuma_yap):
    c = calistir(okuma_yap([("Largopen", 1000, 2)], alerjiler=["penisilin"]), taban)
    assert karar_ver(c.bulgular).etiket is K.KONTRENDIKASYON
    assert [b.eylem_kumesi for b in _bulgular(c, T.ALERJI)] == [[Eylem.KONTRENDIKASYON]]


def test_t3_alerji_yok_alerji_bulgusu_yok(taban, okuma_yap):
    # K67: alerji yokluğu modelde: alerji yoksa liste boş, araç olumsuz metin ayrıştırmaz
    c = calistir(okuma_yap([("Largopen", 1000, 2)], alerjiler=[]), taban)
    assert _bulgular(c, T.ALERJI) == []


def test_t3_78_y_k_af_beloc_uyar(taban, okuma_yap):
    o = okuma_yap([("Beloc", 50, 1)], yas=78, cinsiyet="K", tani=["AF", "HT", "DM"])
    c = calistir(o, taban)
    assert karar_ver(c.bulgular).etiket is K.UYAR
    assert [b.eylem_kumesi for b in _bulgular(c, T.SKOR)] == [[Eylem.UYAR]]


def test_t3_af_antikoagulan_has_bled_uyar(taban, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1), ("Ibuprofen", 400, 3)], yas=80, cinsiyet="E",
        tani=["AF", "inme"], tani_icd10=["I48", "I63"], kreatinin=0.9,
        kreatinin_birim="mg/dL", kilo_kg=70,
    )  # fmt: skip
    c = calistir(o, taban)
    assert [s.ad for s in c.skorlar] == ["HAS-BLED"]
    assert karar_ver(c.bulgular).etiket is K.UYAR


def test_t3_af_bilesen_eksik_sor(taban, okuma_yap):
    c = calistir(okuma_yap([("Beloc", 50, 1)], cinsiyet="K", tani=["AF"]), taban)
    k = karar_ver(c.bulgular)
    assert k.etiket is K.SOR and "yas" in k.eksik
    assert any(b.eksik_alanlar for b in _bulgular(c, T.SKOR))


def test_t3_ek4e_brans_mevzuat_uyumsuz(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2)], tani_icd10=["E11"], hekim_brans="Dahiliye",
        **_BOBREK_NORMAL,
    )  # fmt: skip
    c = calistir(o, _brans_satirli(taban, "endokrinoloji"))
    assert karar_ver(c.bulgular).etiket is K.MEVZUAT_UYUMSUZ
    assert [b.eylem_kumesi for b in _bulgular(c, T.EK4E)] == [[Eylem.MEVZUAT_UYUMSUZ]]


def test_t3_kural_yok_devret(taban, okuma_yap):
    c = calistir(
        okuma_yap([("Nexium", 40, 1)], tani_icd10=["K21"], **_BOBREK_NORMAL), taban
    )
    assert karar_ver(c.bulgular).etiket is K.DEVRET
    assert any(b.eylem_kumesi == [Eylem.KURAL_EKSIK] for b in _bulgular(c, T.BOBREK))


# --- çok bulgulu (K42) ---
def test_cok_bulgulu_k42_doz_duzelt_belirleyen_bobrek(taban, okuma_yap):
    o = okuma_yap(
        [("Glifor", 1000, 2), ("Arveles", 25, 2), ("Voltaren", 75, 2)],
        yas=72, cinsiyet="E", kreatinin=1.8, kreatinin_birim="mg/dL",
        tani_icd10=["I10"],
    )  # fmt: skip
    c = calistir(o, taban)
    k = karar_ver(c.bulgular)
    assert k.etiket is K.DOZ_DUZELT
    assert [b.eylem_kumesi for b in _bulgular(c, T.MUKERRER)] == [[Eylem.UYAR]]
    assert any(b.eylem_kumesi == [Eylem.MEVZUAT_UYUMSUZ] for b in _bulgular(c, T.EK4D))
    assert k.belirleyen[0].kontrol is T.BOBREK
