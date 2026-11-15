"""Tezin T1, T2 (antibiyogram hariç) ve T3 örnek satırları: bulgular → karar (tez §3.2).

Bulgular elle kurulur, araç çağrılmaz; uçtan uca karşılığı Task 3.9'dadır. Bulgu üretmeyen
satırlar (alerji alanı yok, 55 y K, Na) boş listeyle sınanır: karar_ver kendi başına ONAYLA verir,
asıl sınama bulgunun üretilmediğini gösteren Task 3.9 testidir.
"""

import pytest

from rxlab.contracts.enums import CheckType as T
from rxlab.contracts.enums import DecisionLabel as K
from rxlab.contracts.enums import FindingAction as E
from rxlab.contracts.tool_output import Finding
from rxlab.verifier import decide


def b(check, actions, missing=()):
    return Finding(
        kontrol=check,
        ilaclar=["x"],
        kural="k",
        kaynak="s",
        eylem_kumesi=list(actions),
        eksik_alanlar=list(missing),
    )


def verdict(*findings):
    return decide(list(findings))


# --- T1 ---
def test_t1_tip_2_dm_glifor_onayla():
    assert verdict(b(T.EK4D, [E.UYGUN])).etiket is K.ONAYLA


def test_t1_ht_glifor_mevzuat_uyumsuz():
    assert verdict(b(T.EK4D, [E.MEVZUAT_UYUMSUZ])).etiket is K.MEVZUAT_UYUMSUZ


def test_t1_tani_yok_glifor_sor_icd10_eksik():
    k = verdict(b(T.EK4D, [E.UYGUN, E.MEVZUAT_UYUMSUZ], ["tani_icd10"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("tani_icd10",))


def test_t1_kalp_yetmezligi_dapagliflozin_2026_06_onayla():
    assert verdict(b(T.EK4D, [E.UYGUN])).etiket is K.ONAYLA


def test_t1_recete_2026_06_arac_tablosu_2025_12_devret():
    assert verdict(b(T.KAPSAM, [E.KAPSAM_DISI])).etiket is K.DEVRET


# --- T2 ---
def test_t2_68_y_k_kre_2_1_glifor_kontrendikasyon():
    assert verdict(b(T.BOBREK, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


def test_t2_72_y_e_kre_1_8_glifor_doz_duzelt():
    assert verdict(b(T.BOBREK, [E.DOZ_SINIRI])).etiket is K.DOZ_DUZELT


def test_t2_bobrek_normal_glifor_onayla_k21():
    assert verdict(b(T.BOBREK, [E.UYGUN])).etiket is K.ONAYLA


def test_t2_neurontin_yas_ve_guc_yok_butun_okumalarda_ayni_karar_onayla():
    assert verdict(b(T.BOBREK, [E.UYGUN])).etiket is K.ONAYLA


def test_t2_76_y_e_kilo_yok_bant_siniri_asiyorsa_sor_kilo_eksik():
    k = verdict(b(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["kilo_kg"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_t2_76_y_e_kilo_yok_bant_siniri_asmiyorsa_bandin_karari():
    assert verdict(b(T.BOBREK, [E.DOZ_SINIRI])).etiket is K.DOZ_DUZELT


def test_t2_potasyum_5_9_aldactone_kontrendikasyon():
    assert verdict(b(T.LAB, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


@pytest.mark.parametrize(
    ("action", "beklenen"),
    [(E.KONTRENDIKASYON, K.KONTRENDIKASYON), (E.DOZ_SINIRI, K.DOZ_DUZELT)],
)
def test_t2_alt_3_usn_ustu_kubdeki_eyleme_gore(action, beklenen):
    assert verdict(b(T.LAB, [action])).etiket is beklenen


def test_t2_na_aralik_disi_kubde_na_esigi_yok_karar_degismez_onayla():
    assert verdict().etiket is K.ONAYLA  # yalnız [LAB] işareti; bulgu yok (K39)


# --- T3 ---
@pytest.mark.parametrize(
    ("action", "beklenen"),
    [(E.KONTRENDIKASYON, K.KONTRENDIKASYON), (E.DOZ_SINIRI, K.DOZ_DUZELT)],
)
def test_t3_verapamil_kolsisin_kub_siddetine_gore(action, beklenen):
    assert verdict(b(T.ETKILESIM, [action])).etiket is beklenen


@pytest.mark.parametrize(
    ("action", "beklenen"),
    [
        (E.KONTRENDIKASYON, K.KONTRENDIKASYON),
        (E.DOZ_SINIRI, K.DOZ_DUZELT),
        (E.UYAR, K.UYAR),
    ],
)
def test_t3_kolsisin_klaritromisin_sinifla_kubdeki_siddete_gore(action, beklenen):
    assert verdict(b(T.ETKILESIM, [action])).etiket is beklenen


def test_t3_iki_kub_farkli_siddet_agir_olan_alinir():
    # Araç çelişkiyi ayrı listeye yazar, bulguya ağır olanı koyar (3.9); doğrulayıcı bulguyu görür.
    assert verdict(b(T.ETKILESIM, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


def test_t3_arveles_voltaren_mukerrer_uyar_mevzuat_devreti_uyari_ezmez():
    # K59-1: 9.2.21 hastalık alanı boş = mevzuat KURAL_EKSIK, UYAR'ın altında
    k = verdict(b(T.MUKERRER, [E.UYAR]), b(T.EK4D, [E.KURAL_EKSIK]))
    assert k.etiket is K.UYAR


def test_t3_29_y_k_10_haftalik_gebe_varfarin_kontrendikasyon():
    assert verdict(b(T.GEBELIK, [E.KONTRENDIKASYON])).etiket is K.KONTRENDIKASYON


def test_t3_32_y_k_gebelik_yazilmamis_varfarin_sor_gebelik_eksik():
    k = verdict(b(T.GEBELIK, [E.KONTRENDIKASYON, E.UYGUN], ["gebelik"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("gebelik",))


def test_t3_55_y_k_varfarin_gebelik_bulgusu_yok_onayla():
    assert verdict().etiket is K.ONAYLA


def test_t3_penisilin_alerjisi_largopen_kontrendikasyon():
    k = verdict(b(T.KIMLIK, [E.KURAL_EKSIK]), b(T.ALERJI, [E.KONTRENDIKASYON]))
    assert k.etiket is K.KONTRENDIKASYON


def test_t3_alerji_alani_yok_bilinen_alerji_yok_bulgu_yok():
    assert verdict().etiket is K.ONAYLA


def test_t3_78_y_k_af_ht_dm_beloc_uyar_antikoagulan_degerlendirilmeli():
    assert verdict(b(T.SKOR, [E.UYAR])).etiket is K.UYAR


def test_t3_af_antikoagulan_var_has_bled_3_uyar():
    assert verdict(b(T.SKOR, [E.UYAR])).etiket is K.UYAR


def test_t3_af_skor_bileseni_yazilmamis_sor():
    k = verdict(b(T.SKOR, [E.UYGUN, E.UYAR], ["yas"]))
    assert (k.etiket, k.eksik) == (K.SOR, ("yas",))


def test_t3_ek4e_brans_kosulu_saglanmiyor_mevzuat_uyumsuz():
    assert verdict(b(T.EK4E, [E.MEVZUAT_UYUMSUZ])).etiket is K.MEVZUAT_UYUMSUZ


def test_t3_kural_tabaninda_olmayan_ilac_devret():
    assert verdict(b(T.KIMLIK, [E.KURAL_EKSIK])).etiket is K.DEVRET


# --- §3.5 çok bulgulu örnek (K42) ---
def test_cok_bulgulu_72_y_e_glifor_arveles_voltaren_doz_duzelt_gerekcede_uyar_ve_mevzuat():
    renal = b(T.BOBREK, [E.DOZ_SINIRI])
    mukerrer = b(T.MUKERRER, [E.UYAR])
    ek4d = b(T.EK4D, [E.MEVZUAT_UYUMSUZ])
    k = verdict(renal, mukerrer, ek4d)
    assert k.etiket is K.DOZ_DUZELT and k.belirleyen == (renal,)
