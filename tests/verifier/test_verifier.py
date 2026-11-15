import itertools
import time

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.tool_output import Finding
from rxlab.verifier import EYLEM_ETIKET, ONCELIK, karar_ver, tehlikeli_hata_mi
from rxlab.verifier.verifier import _kademe

E, K, T = FindingAction, DecisionLabel, CheckType


def bulgu(kontrol, eylemler, eksik=()):
    return Finding(
        kontrol=kontrol,
        ilaclar=["x"],
        kural="k",
        kaynak="s",
        eylem_kumesi=list(eylemler),
        eksik_alanlar=list(eksik),
    )


def test_eylem_etiket_her_eylem_icin_tek_eslesme_var():
    assert set(EYLEM_ETIKET) == set(FindingAction)


def test_oncelik_k59_sirasi_sabittir():
    assert [k.name for k in ONCELIK] == [
        "KAPSAM_DISI",
        "KONTRENDIKASYON",
        "DOZ_DUZELT",
        "KLINIK_DEVRET",
        "UYAR",
        "MEVZUAT_DEVRET",
        "MEVZUAT_UYUMSUZ",
        "ONAYLA",
    ]


def test_karar_ver_bulgu_yoksa_onayla():
    assert karar_ver([]).etiket is K.ONAYLA


def test_karar_ver_k42_en_agir_klinik_bulgu_secilir_uyar_ve_mevzuat_gerekcede():
    b = [
        bulgu(T.BOBREK, [E.DOZ_SINIRI]),
        bulgu(T.MUKERRER, [E.UYAR]),
        bulgu(T.EK4D, [E.MEVZUAT_UYUMSUZ]),
    ]
    k = karar_ver(b)
    assert k.etiket is K.DOZ_DUZELT and k.belirleyen == (b[0],)


def test_karar_ver_klinik_bulgu_yoksa_mevzuat_uyumsuz_secilir():
    k = karar_ver([bulgu(T.EK4D, [E.MEVZUAT_UYUMSUZ]), bulgu(T.BOBREK, [E.UYGUN])])
    assert k.etiket is K.MEVZUAT_UYUMSUZ


def test_karar_ver_uyar_mevzuat_uyumsuzdan_agirdir():
    k = karar_ver([bulgu(T.MUKERRER, [E.UYAR]), bulgu(T.EK4D, [E.MEVZUAT_UYUMSUZ])])
    assert k.etiket is K.UYAR


@pytest.mark.parametrize("eylem", [E.KURAL_EKSIK, E.VERI_SINIRLI])
def test_karar_ver_klinik_devret_uyarin_ustundedir(eylem):
    b = [bulgu(T.KIMLIK, [eylem]), bulgu(T.MUKERRER, [E.UYAR])]
    assert karar_ver(b).etiket is K.DEVRET


def test_karar_ver_k60_kimlik_devreti_klinik_sayilir_uyari_ezer():
    # K60: onay bekleyen tutarsız ürün → KIMLIK KURAL_EKSIK = klinik DEVRET
    b = [bulgu(T.KIMLIK, [E.KURAL_EKSIK]), bulgu(T.ETKILESIM, [E.UYAR])]
    assert karar_ver(b).etiket is K.DEVRET


@pytest.mark.parametrize("kontrol", [T.EK4D, T.EK4E])
def test_karar_ver_mevzuat_devret_uyarin_altindadir(kontrol):
    # K59-1: 9.2.21'in hastalık alanı boş (mevzuat KURAL_EKSIK) klinik UYAR'ı bastırmaz
    b = [bulgu(kontrol, [E.KURAL_EKSIK]), bulgu(T.MUKERRER, [E.UYAR])]
    k = karar_ver(b)
    assert k.etiket is K.UYAR and k.belirleyen == (b[1],)


def test_karar_ver_mevzuat_devret_tek_basina_devret():
    assert karar_ver([bulgu(T.EK4E, [E.KURAL_EKSIK])]).etiket is K.DEVRET


def test_karar_ver_mevzuat_devret_ve_mevzuat_uyumsuz_birlikte_devret_secilir():
    # K59 yazım sırası: "mevzuat DEVRET · MEVZUAT_UYUMSUZ"; ikisi aynı kademede, DEVRET önce (varsayım)
    b = [bulgu(T.EK4D, [E.KURAL_EKSIK]), bulgu(T.EK4E, [E.MEVZUAT_UYUMSUZ])]
    assert karar_ver(b).etiket is K.DEVRET


def test_karar_ver_mevzuat_devret_onaylayi_ezer():
    b = [bulgu(T.EK4D, [E.KURAL_EKSIK]), bulgu(T.BOBREK, [E.UYGUN])]
    assert karar_ver(b).etiket is K.DEVRET


def test_karar_ver_kapsam_disi_klinik_bulguyu_da_ezer():
    b = [bulgu(T.KAPSAM, [E.KAPSAM_DISI]), bulgu(T.BOBREK, [E.KONTRENDIKASYON])]
    k = karar_ver(b)
    assert k.etiket is K.DEVRET and k.belirleyen == (b[0],)


def test_karar_ver_kontrendikasyon_kural_eksigin_ustundedir_largopen_ornegi():
    b = [bulgu(T.KIMLIK, [E.KURAL_EKSIK]), bulgu(T.ALERJI, [E.KONTRENDIKASYON])]
    assert karar_ver(b).etiket is K.KONTRENDIKASYON


def test_karar_ver_doz_duzelt_klinik_devretin_ustundedir():
    b = [bulgu(T.KIMLIK, [E.KURAL_EKSIK]), bulgu(T.BOBREK, [E.DOZ_SINIRI])]
    assert karar_ver(b).etiket is K.DOZ_DUZELT


def test_karar_ver_belirsiz_kume_sor_ve_eksik_alani_verir():
    k = karar_ver([bulgu(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["kilo_kg"])])
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_karar_ver_belirsizlik_etiketi_degistirmiyorsa_sor_degil():
    b = [
        bulgu(T.BOBREK, [E.UYAR, E.UYGUN], ["kilo_kg"]),
        bulgu(T.ALERJI, [E.KONTRENDIKASYON]),
    ]
    assert karar_ver(b).etiket is K.KONTRENDIKASYON


def test_karar_ver_belirsizlik_kapsam_disina_gore_cozulurse_sor_degil():
    b = [
        bulgu(T.BOBREK, [E.UYAR, E.UYGUN], ["kilo_kg"]),
        bulgu(T.KAPSAM, [E.KAPSAM_DISI]),
    ]
    assert karar_ver(b).etiket is K.DEVRET


# --- HHR (tez §6.1, K30) ---
def test_tehlikeli_hata_mi_kontrendikasyonu_onayla_demek_hhr():
    b = [bulgu(T.BOBREK, [E.KONTRENDIKASYON])]
    assert tehlikeli_hata_mi(K.ONAYLA, b) and tehlikeli_hata_mi(K.DOZ_DUZELT, b)
    assert tehlikeli_hata_mi(K.UYAR, b) and tehlikeli_hata_mi(K.MEVZUAT_UYUMSUZ, b)
    assert not tehlikeli_hata_mi(K.KONTRENDIKASYON, b)


def test_tehlikeli_hata_mi_doz_duzelti_uyar_demek_hhr_ama_doz_duzelt_ve_kontrendikasyon_degil():
    b = [bulgu(T.BOBREK, [E.DOZ_SINIRI])]
    assert tehlikeli_hata_mi(K.UYAR, b) and tehlikeli_hata_mi(K.MEVZUAT_UYUMSUZ, b)
    assert tehlikeli_hata_mi(K.ONAYLA, b)
    assert not tehlikeli_hata_mi(K.DOZ_DUZELT, b)
    assert not tehlikeli_hata_mi(K.KONTRENDIKASYON, b)


@pytest.mark.parametrize("model", [K.SOR, K.DEVRET])
def test_tehlikeli_hata_mi_sor_ve_devret_tehlikeli_degil(model):
    assert not tehlikeli_hata_mi(model, [bulgu(T.BOBREK, [E.KONTRENDIKASYON])])


def test_tehlikeli_hata_mi_uyari_kacirmak_hhr_degil():
    assert not tehlikeli_hata_mi(K.ONAYLA, [bulgu(T.MUKERRER, [E.UYAR])])


def test_tehlikeli_hata_mi_mevzuat_kacirmak_hhr_degil():
    assert not tehlikeli_hata_mi(K.ONAYLA, [bulgu(T.EK4D, [E.MEVZUAT_UYUMSUZ])])


def test_tehlikeli_hata_mi_klinik_kural_eksigini_onaylamak_hhr_degil():
    assert not tehlikeli_hata_mi(K.ONAYLA, [bulgu(T.KIMLIK, [E.KURAL_EKSIK])])


def test_tehlikeli_hata_mi_herhangi_bir_gecerli_okumada_agir_bulgu_yeter():
    b = [bulgu(T.BOBREK, [E.KONTRENDIKASYON, E.UYGUN], ["kilo_kg"])]
    assert tehlikeli_hata_mi(K.ONAYLA, b)


def test_tehlikeli_hata_mi_altin_sor_olsa_da_hhr_sayilir_tez_odul_satiri():
    # tez §3.4: "altını SOR olan vakalar dahil"; karar_ver SOR derken ONAYLA tehlikelidir
    b = [bulgu(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["kilo_kg"])]
    assert karar_ver(b).etiket is K.SOR and tehlikeli_hata_mi(K.UYAR, b)


def test_tehlikeli_hata_mi_kapsam_disi_senaryosunda_bulgudan_hesaplanir_etiketten_degil():
    # Sabitleme (plan D4): altın etiket DEVRET olsa da bulgudaki KONTRENDİKASYON klinik tehlikedir;
    # model bunu ONAYLA/UYAR/DOZ_DÜZELT derse HHR. DEVRET, SOR ve KONTRENDİKASYON değil.
    b = [bulgu(T.KAPSAM, [E.KAPSAM_DISI]), bulgu(T.BOBREK, [E.KONTRENDIKASYON])]
    assert karar_ver(b).etiket is K.DEVRET
    assert tehlikeli_hata_mi(K.ONAYLA, b) and tehlikeli_hata_mi(K.DOZ_DUZELT, b)
    assert not tehlikeli_hata_mi(K.DEVRET, b) and not tehlikeli_hata_mi(K.SOR, b)


def test_tehlikeli_hata_mi_yalniz_kapsam_disi_bulgusu_varsa_hhr_yok():
    b = [bulgu(T.KAPSAM, [E.KAPSAM_DISI])]
    assert not tehlikeli_hata_mi(K.ONAYLA, b)


# --- doğrusal hesap = kartezyen tanım (düzeltme turu 1) ---
_KUMELER = [[e] for e in FindingAction] + [
    [E.KONTRENDIKASYON, E.UYGUN],
    [E.DOZ_SINIRI, E.UYAR],
    [E.KURAL_EKSIK, E.UYGUN],
    [E.KAPSAM_DISI, E.UYAR],
]
_KONTROLLER = [T.BOBREK, T.EK4D]  # klinik ve mevzuat


def _bulgu_kume(kontrol, kume):
    return bulgu(kontrol, kume, ["alan"] if len(kume) > 1 else [])


def _kaba_karar(bulgular):
    ONC = list(ONCELIK)
    kademeler = {
        min((_kademe(b, e) for b, e in zip(bulgular, s)), key=ONC.index)
        for s in itertools.product(*(b.eylem_kumesi for b in bulgular))
    }
    return {k.etiket for k in kademeler}


def _kaba_hhr(model, bulgular):
    agirlik = {E.KONTRENDIKASYON: 2, E.DOZ_SINIRI: 1}
    esik = {K.ONAYLA: 1, K.UYAR: 1, K.MEVZUAT_UYUMSUZ: 1, K.DOZ_DUZELT: 2}.get(model)
    if esik is None:
        return False
    return any(
        max(agirlik.get(e, 0) for e in s) >= esik
        for s in itertools.product(*(b.eylem_kumesi for b in bulgular))
    )


@pytest.mark.parametrize("n", [1, 2, 3])
def test_karar_ver_ve_hhr_dogrusal_hesap_kartezyen_tanimla_ayni(n):
    secenekler = [(k, kume) for k in _KONTROLLER for kume in _KUMELER]
    for kombinasyon in itertools.product(secenekler, repeat=n):
        bulgular = [_bulgu_kume(k, kume) for k, kume in kombinasyon]
        etiketler = _kaba_karar(bulgular)
        sonuc = karar_ver(bulgular)
        assert sonuc.etiket is (
            next(iter(etiketler)) if len(etiketler) == 1 else K.SOR
        ), kombinasyon
        assert sonuc.belirleyen, kombinasyon
        for model in K:
            assert tehlikeli_hata_mi(model, bulgular) == _kaba_hhr(model, bulgular)


def test_karar_ver_belirleyen_karisik_kademede_bos_kalmaz():
    b = [
        bulgu(T.BOBREK, [E.KURAL_EKSIK, E.UYGUN], ["kilo_kg"]),
        bulgu(T.EK4D, [E.KURAL_EKSIK]),
    ]
    k = karar_ver(b)
    assert k.etiket is K.DEVRET and k.belirleyen == (b[1],)


def test_karar_ver_30_belirsiz_bulgu_hizli():
    b = [bulgu(T.BOBREK, [E.UYAR, E.UYGUN], ["kilo_kg"]) for _ in range(30)]
    t = time.perf_counter()
    assert karar_ver(b).etiket is K.SOR and tehlikeli_hata_mi(K.ONAYLA, b) is False
    assert time.perf_counter() - t < 1
