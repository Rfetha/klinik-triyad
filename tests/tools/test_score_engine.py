import pytest

from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.tools.resolution import Cozum
from rxlab.tools.score_engine import skor_bulgulari


def _cozum(ad, atc):
    return Cozum(okunan_ad=ad, etkenler=(ad,), atc=atc, doz_alt=0.0, doz_ust=float("inf"),
                 doz_eksik=(), bulgular=())  # fmt: skip


BELOC = _cozum("metoprolol", "C07AB02")
VARFARIN = _cozum("varfarin", "B01AA03")
APIKSABAN = _cozum("apiksaban", "B01AF02")
IBUPROFEN = _cozum("ibuprofen", "M01AE01")

# (yas, tani, beklenen CHA2DS2-VA): ESC 2024 Table 10 (rules/score_guideline.md §1.1) ile elle hesaplandı
CHA2DS2_VA = [
    (78, ["AF", "HT", "DM"], 4),  # A>=75 2 + H 1 + D 1
    (70, ["AF"], 1),  # 65-74: 1
    (60, ["AF"], 0),
    (80, ["AF", "KY"], 3),  # 2 + 1
    (66, ["AF", "HT", "DM", "KY"], 4),  # 1+1+1+1
    (50, ["AF", "inme"], 2),
    (74, ["AF", "KAH"], 2),  # 1 + V 1
    (75, ["AF"], 2),  # sınır: >=75
    (64, ["AF", "HT"], 1),  # 64 yaş basamağa girmez
    (90, ["AF", "HT", "DM", "KY", "inme", "KAH"], 8),  # 2+1+1+1+2+1
    (
        60,
        ["AF", "Tip 2 DM", "Kalp Yetmezliği"],
        2,
    ),  # normalize_ad rakamı atar, "tip dm"
]


@pytest.mark.parametrize("yas, tani, beklenen", CHA2DS2_VA)
def test_cha2ds2_va_elle_hesaplanmis_tablo_10_olarak_doner(
    okuma_yap, yas, tani, beklenen
):
    skorlar, _ = skor_bulgulari(okuma_yap(yas=yas, tani=tani), [BELOC])
    s = next(s for s in skorlar if s.ad == "CHA2DS2-VA")
    assert (s.deger.alt, s.deger.ust) == (beklenen, beklenen)


def test_cha2ds2_va_icd_kodlari_tani_metni_olmadan_sayilir(okuma_yap):
    o = okuma_yap(yas=60, tani_icd10=["I48.0", "I50.9", "E11", "I25.1"])
    skorlar, _ = skor_bulgulari(o, [BELOC])
    assert skorlar[0].deger.ust == 3  # KY 1 + DM 1 + V 1


def test_skor_78_y_af_ht_dm_beloc_antikoagulan_yok_uyar(okuma_yap):
    _, b = skor_bulgulari(
        okuma_yap(yas=78, cinsiyet="K", tani=["AF", "HT", "DM"]), [BELOC]
    )
    assert [x.eylem_kumesi for x in b] == [[FindingAction.UYAR]] and b[
        0
    ].kontrol is CheckType.SKOR
    assert "OAK önerilir" in b[0].kural and "s.3342" in b[0].kaynak


def test_skor_cha2ds2_va_bir_uyar_ve_gerekcede_iia(okuma_yap):
    _, b = skor_bulgulari(okuma_yap(yas=70, tani=["AF"]), [BELOC])
    assert b[0].eylem_kumesi == [FindingAction.UYAR] and "IIa" in b[0].kural


def test_skor_cha2ds2_va_sifir_bulgu_uretmez_skor_doner_k57(okuma_yap):
    skorlar, b = skor_bulgulari(okuma_yap(yas=60, tani=["AF"]), [BELOC])
    assert b == [] and skorlar[0].ad == "CHA2DS2-VA" and skorlar[0].deger.ust == 0


def test_skor_af_yoksa_hicbir_sey_uretmez(okuma_yap):
    assert skor_bulgulari(okuma_yap(yas=80, tani=["HT"]), [BELOC]) == ([], [])


def test_skor_af_icd_ile_de_taninir(okuma_yap):
    skorlar, _ = skor_bulgulari(okuma_yap(yas=80, tani_icd10=["I48.1"]), [BELOC])
    assert skorlar[0].deger.ust == 2


def test_skor_yas_yok_bilesen_aralik_ve_belirsiz_kume_yas_eksik(okuma_yap):
    skorlar, b = skor_bulgulari(okuma_yap(tani=["AF"]), [BELOC])
    assert (skorlar[0].deger.alt, skorlar[0].deger.ust) == (0, 2)
    assert set(b[0].eylem_kumesi) == {FindingAction.UYGUN, FindingAction.UYAR} and b[
        0
    ].eksik_alanlar == ["yas"]


def test_skor_has_bled_uc_kesin_puan_antikoagulanla_uyar(okuma_yap):
    # E (yaş>65) 1 + S (inme) 1 + D (NSAİİ) 1 = en az 3
    _, b = skor_bulgulari(okuma_yap(yas=80, tani=["AF", "inme"]), [VARFARIN, IBUPROFEN])
    assert b[0].eylem_kumesi == [FindingAction.UYAR] and "OAK" in b[0].kural
    assert "kesme" in b[0].kural and "s.409" in b[0].kaynak  # K56: kesme önerisi yok


def test_skor_has_bled_belirsiz_ttr_ve_alkol_sor_icin_eksik_alan_verir(okuma_yap):
    _, b = skor_bulgulari(
        okuma_yap(yas=70, tani=["AF"]), [VARFARIN]
    )  # E 1; L, alkol bilinmiyor
    assert set(b[0].eylem_kumesi) == {FindingAction.UYGUN, FindingAction.UYAR}
    assert set(b[0].eksik_alanlar) == {"inr_ttr", "alkol"}


def test_skor_has_bled_doak_alirken_labil_inr_denenmez(okuma_yap):
    # L yalnız VKA'da (Table 10 dipnot b); E 1 + S 1 + alkol belirsiz → en çok 3 (alkol)
    _, b = skor_bulgulari(okuma_yap(yas=70, tani=["AF", "inme"]), [APIKSABAN])
    assert set(b[0].eksik_alanlar) == {"alkol"}


def test_skor_has_bled_esik_alti_bulgu_uretmez(okuma_yap):
    skorlar, b = skor_bulgulari(okuma_yap(yas=60, tani=["AF"]), [APIKSABAN, BELOC])
    assert b == [] or b[0].eksik_alanlar == ["alkol"]
    assert skorlar[0].ad == "HAS-BLED" and skorlar[0].deger.alt == 0


def test_skor_has_bled_hipertansiyon_yoksa_sbp_denenmez(okuma_yap):
    _, b = skor_bulgulari(okuma_yap(yas=70, tani=["AF", "inme"]), [VARFARIN])
    assert "kan_basinci_sbp" not in b[0].eksik_alanlar  # E 1 + S 1 + L? + alkol?
    _, b = skor_bulgulari(okuma_yap(yas=70, tani=["AF", "HT"]), [VARFARIN])
    assert "kan_basinci_sbp" in b[0].eksik_alanlar


@pytest.mark.parametrize(
    "kre, birim, beklenen_alt",
    [
        (2.3, "mg/dL", 1),
        (2.2, "mg/dL", 0),
        (201, "µmol/L", 1),
        (199, "µmol/L", 0),
        (3.0, None, 1),
    ],
)
def test_skor_has_bled_kreatinin_200_umol_esigi(okuma_yap, kre, birim, beklenen_alt):
    o = okuma_yap(yas=40, tani=["AF"], kreatinin=kre, kreatinin_birim=birim)
    skorlar, _ = skor_bulgulari(o, [APIKSABAN])
    assert skorlar[0].deger.alt == beklenen_alt  # 200 µmol/L = 2,262 mg/dL


def test_skor_has_bled_siroz_ve_ileri_bobrek_ayri_puan(okuma_yap):
    o = okuma_yap(yas=40, tani=["AF"], tani_icd10=["K74.6", "Z99.2"])
    skorlar, _ = skor_bulgulari(o, [APIKSABAN])
    assert skorlar[0].deger.alt == 2  # A böbrek 1 + A karaciğer 1


def test_skor_has_bled_antiplatelet_ve_nsai_tek_puan(okuma_yap):
    klopidogrel = _cozum("klopidogrel", "B01AC04")
    skorlar, _ = skor_bulgulari(
        okuma_yap(yas=40, tani=["AF"]), [APIKSABAN, klopidogrel, IBUPROFEN]
    )
    assert skorlar[0].deger.alt == 1  # Table 10 D: antiplatelet ya da NSAİİ


def test_skor_has_bled_hemorajik_inme_s_ve_b_den_puan_alir(okuma_yap):
    # ESC 2020 Table 10 S + dipnot a (B); E 1 → 3 kesin
    _, b = skor_bulgulari(okuma_yap(yas=70, tani_icd10=["I48", "I61"]), [VARFARIN])
    assert b[0].eylem_kumesi == [FindingAction.UYAR] and b[0].eksik_alanlar == []


@pytest.mark.parametrize("kod", ["G45", "I74.0"])
def test_skor_has_bled_tia_ve_arteriyel_emboli_s_puani_vermez(okuma_yap, kod):
    skorlar, _ = skor_bulgulari(okuma_yap(yas=40, tani_icd10=["I48", kod]), [APIKSABAN])
    assert skorlar[0].deger.alt == 0
    skorlar, _ = skor_bulgulari(okuma_yap(yas=40, tani_icd10=["I48", kod]), [BELOC])
    assert skorlar[0].deger.ust == 2  # CHA2DS2-VA S yine sayılır


def test_skor_has_bled_birimsiz_kreatinin_mg_dl_sayilir_bilinmeyen_birim_hata(
    okuma_yap,
):
    skorlar, _ = skor_bulgulari(
        okuma_yap(yas=40, tani=["AF"], kreatinin=2.5), [APIKSABAN]
    )
    assert skorlar[0].deger.alt == 1
    with pytest.raises(ValueError):
        o = okuma_yap(yas=40, tani=["AF"], kreatinin=2.0)
        object.__setattr__(o, "kreatinin_birim", "mmol/L")
        skor_bulgulari(o, [APIKSABAN])


@pytest.mark.parametrize(
    "kod, beklenen",
    [
        ("Z94.0", 1),
        ("Z94.1", 0),
        ("Z49.0", 0),
        ("Z49.1", 1),
        ("Z49.2", 1),
        ("K74.0", 0),
        ("K74.1", 0),
        ("K74.6", 1),
        ("Z99.2", 1),
        ("N18.6", 1),
        ("D69.6", 1),
        ("K70.3", 1),
    ],
)
def test_skor_has_bled_icd_table_10_metniyle_sinirli(okuma_yap, kod, beklenen):
    skorlar, _ = skor_bulgulari(okuma_yap(yas=40, tani_icd10=["I48", kod]), [APIKSABAN])
    assert skorlar[0].deger.alt == beklenen


def test_skor_cha2ds2_va_yas_eksik_alt_bir_ust_iki_kural_iia_ve_i_c(okuma_yap):
    _, b = skor_bulgulari(okuma_yap(tani=["AF", "HT"]), [BELOC])  # 18 y → 1, 90 y → 3
    assert "IIa" in b[0].kural and "I/C" in b[0].kural


def test_skor_has_bled_birimsiz_kreatinin_birim_belirsiz_bilesen_bilinmiyor_k68(
    okuma_yap,
):
    o = okuma_yap(yas=40, tani=["AF"], kreatinin=250.0, tani_icd10=["K74.6", "D69.6"])
    skorlar, bulgular = skor_bulgulari(o, [APIKSABAN])
    assert (skorlar[0].deger.alt, skorlar[0].deger.ust) == (2, 4)
    assert set(bulgular[0].eylem_kumesi) == {FindingAction.UYGUN, FindingAction.UYAR}
    assert "kreatinin_birim" in bulgular[0].eksik_alanlar
