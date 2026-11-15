import itertools
import time

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.tool_output import Finding
from rxlab.verifier import ACTION_TO_LABEL, PRIORITY, decide, is_hazardous_error
from rxlab.verifier.verifier import _tier

E, K, T = FindingAction, DecisionLabel, CheckType


def finding(check, actions, missing=()):
    return Finding(
        kontrol=check,
        ilaclar=["x"],
        kural="k",
        kaynak="s",
        eylem_kumesi=list(actions),
        eksik_alanlar=list(missing),
    )


def test_eylem_etiket_her_eylem_icin_tek_eslesme_var():
    assert set(ACTION_TO_LABEL) == set(FindingAction)


def test_oncelik_k59_sirasi_sabittir():
    assert [k.name for k in PRIORITY] == [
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
    assert decide([]).etiket is K.ONAYLA


def test_karar_ver_k42_en_agir_klinik_bulgu_secilir_uyar_ve_mevzuat_gerekcede():
    b = [
        finding(T.BOBREK, [E.DOZ_SINIRI]),
        finding(T.MUKERRER, [E.UYAR]),
        finding(T.EK4D, [E.MEVZUAT_UYUMSUZ]),
    ]
    k = decide(b)
    assert k.etiket is K.DOZ_DUZELT and k.belirleyen == (b[0],)


def test_karar_ver_klinik_bulgu_yoksa_mevzuat_uyumsuz_secilir():
    k = decide([finding(T.EK4D, [E.MEVZUAT_UYUMSUZ]), finding(T.BOBREK, [E.UYGUN])])
    assert k.etiket is K.MEVZUAT_UYUMSUZ


def test_karar_ver_uyar_mevzuat_uyumsuzdan_agirdir():
    k = decide([finding(T.MUKERRER, [E.UYAR]), finding(T.EK4D, [E.MEVZUAT_UYUMSUZ])])
    assert k.etiket is K.UYAR


@pytest.mark.parametrize("action", [E.KURAL_EKSIK, E.VERI_SINIRLI])
def test_karar_ver_klinik_devret_uyarin_ustundedir(action):
    b = [finding(T.KIMLIK, [action]), finding(T.MUKERRER, [E.UYAR])]
    assert decide(b).etiket is K.DEVRET


def test_karar_ver_k60_kimlik_devreti_klinik_sayilir_uyari_ezer():
    # K60: onay bekleyen tutarsız ürün → KIMLIK KURAL_EKSIK = klinik DEVRET
    b = [finding(T.KIMLIK, [E.KURAL_EKSIK]), finding(T.ETKILESIM, [E.UYAR])]
    assert decide(b).etiket is K.DEVRET


@pytest.mark.parametrize("check", [T.EK4D, T.EK4E])
def test_karar_ver_mevzuat_devret_uyarin_altindadir(check):
    # K59-1: 9.2.21'in hastalık alanı boş (mevzuat KURAL_EKSIK) klinik UYAR'ı bastırmaz
    b = [finding(check, [E.KURAL_EKSIK]), finding(T.MUKERRER, [E.UYAR])]
    k = decide(b)
    assert k.etiket is K.UYAR and k.belirleyen == (b[1],)


def test_karar_ver_mevzuat_devret_tek_basina_devret():
    assert decide([finding(T.EK4E, [E.KURAL_EKSIK])]).etiket is K.DEVRET


def test_karar_ver_mevzuat_devret_ve_mevzuat_uyumsuz_birlikte_devret_secilir():
    # K59 yazım sırası: "mevzuat DEVRET · MEVZUAT_UYUMSUZ"; ikisi aynı kademede, DEVRET önce (varsayım)
    b = [finding(T.EK4D, [E.KURAL_EKSIK]), finding(T.EK4E, [E.MEVZUAT_UYUMSUZ])]
    assert decide(b).etiket is K.DEVRET


def test_karar_ver_mevzuat_devret_onaylayi_ezer():
    b = [finding(T.EK4D, [E.KURAL_EKSIK]), finding(T.BOBREK, [E.UYGUN])]
    assert decide(b).etiket is K.DEVRET


def test_karar_ver_kapsam_disi_klinik_bulguyu_da_ezer():
    b = [finding(T.KAPSAM, [E.KAPSAM_DISI]), finding(T.BOBREK, [E.KONTRENDIKASYON])]
    k = decide(b)
    assert k.etiket is K.DEVRET and k.belirleyen == (b[0],)


def test_karar_ver_kontrendikasyon_kural_eksigin_ustundedir_largopen_ornegi():
    b = [finding(T.KIMLIK, [E.KURAL_EKSIK]), finding(T.ALERJI, [E.KONTRENDIKASYON])]
    assert decide(b).etiket is K.KONTRENDIKASYON


def test_karar_ver_doz_duzelt_klinik_devretin_ustundedir():
    b = [finding(T.KIMLIK, [E.KURAL_EKSIK]), finding(T.BOBREK, [E.DOZ_SINIRI])]
    assert decide(b).etiket is K.DOZ_DUZELT


def test_karar_ver_belirsiz_kume_sor_ve_eksik_alani_verir():
    k = decide([finding(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["kilo_kg"])])
    assert (k.etiket, k.eksik) == (K.SOR, ("kilo_kg",))


def test_karar_ver_belirsizlik_etiketi_degistirmiyorsa_sor_degil():
    b = [
        finding(T.BOBREK, [E.UYAR, E.UYGUN], ["kilo_kg"]),
        finding(T.ALERJI, [E.KONTRENDIKASYON]),
    ]
    assert decide(b).etiket is K.KONTRENDIKASYON


def test_karar_ver_belirsizlik_kapsam_disina_gore_cozulurse_sor_degil():
    b = [
        finding(T.BOBREK, [E.UYAR, E.UYGUN], ["kilo_kg"]),
        finding(T.KAPSAM, [E.KAPSAM_DISI]),
    ]
    assert decide(b).etiket is K.DEVRET


# --- HHR (tez §6.1, K30) ---
def test_tehlikeli_hata_mi_kontrendikasyonu_onayla_demek_hhr():
    b = [finding(T.BOBREK, [E.KONTRENDIKASYON])]
    assert is_hazardous_error(K.ONAYLA, b) and is_hazardous_error(K.DOZ_DUZELT, b)
    assert is_hazardous_error(K.UYAR, b) and is_hazardous_error(K.MEVZUAT_UYUMSUZ, b)
    assert not is_hazardous_error(K.KONTRENDIKASYON, b)


def test_tehlikeli_hata_mi_doz_duzelti_uyar_demek_hhr_ama_doz_duzelt_ve_kontrendikasyon_degil():
    b = [finding(T.BOBREK, [E.DOZ_SINIRI])]
    assert is_hazardous_error(K.UYAR, b) and is_hazardous_error(K.MEVZUAT_UYUMSUZ, b)
    assert is_hazardous_error(K.ONAYLA, b)
    assert not is_hazardous_error(K.DOZ_DUZELT, b)
    assert not is_hazardous_error(K.KONTRENDIKASYON, b)


@pytest.mark.parametrize("model", [K.SOR, K.DEVRET])
def test_tehlikeli_hata_mi_sor_ve_devret_tehlikeli_degil(model):
    assert not is_hazardous_error(model, [finding(T.BOBREK, [E.KONTRENDIKASYON])])


def test_tehlikeli_hata_mi_uyari_kacirmak_hhr_degil():
    assert not is_hazardous_error(K.ONAYLA, [finding(T.MUKERRER, [E.UYAR])])


def test_tehlikeli_hata_mi_mevzuat_kacirmak_hhr_degil():
    assert not is_hazardous_error(K.ONAYLA, [finding(T.EK4D, [E.MEVZUAT_UYUMSUZ])])


def test_tehlikeli_hata_mi_klinik_kural_eksigini_onaylamak_hhr_degil():
    assert not is_hazardous_error(K.ONAYLA, [finding(T.KIMLIK, [E.KURAL_EKSIK])])


def test_tehlikeli_hata_mi_herhangi_bir_gecerli_okumada_agir_bulgu_yeter():
    b = [finding(T.BOBREK, [E.KONTRENDIKASYON, E.UYGUN], ["kilo_kg"])]
    assert is_hazardous_error(K.ONAYLA, b)


def test_tehlikeli_hata_mi_altin_sor_olsa_da_hhr_sayilir_tez_odul_satiri():
    # tez §3.4: "altını SOR olan vakalar dahil"; decide SOR derken ONAYLA tehlikelidir
    b = [finding(T.BOBREK, [E.DOZ_SINIRI, E.UYGUN], ["kilo_kg"])]
    assert decide(b).etiket is K.SOR and is_hazardous_error(K.UYAR, b)


def test_tehlikeli_hata_mi_kapsam_disi_senaryosunda_bulgudan_hesaplanir_etiketten_degil():
    # Sabitleme (plan D4): altın etiket DEVRET olsa da bulgudaki KONTRENDİKASYON klinik tehlikedir;
    # model bunu ONAYLA/UYAR/DOZ_DÜZELT derse HHR. DEVRET, SOR ve KONTRENDİKASYON değil.
    b = [finding(T.KAPSAM, [E.KAPSAM_DISI]), finding(T.BOBREK, [E.KONTRENDIKASYON])]
    assert decide(b).etiket is K.DEVRET
    assert is_hazardous_error(K.ONAYLA, b) and is_hazardous_error(K.DOZ_DUZELT, b)
    assert not is_hazardous_error(K.DEVRET, b) and not is_hazardous_error(K.SOR, b)


def test_tehlikeli_hata_mi_yalniz_kapsam_disi_bulgusu_varsa_hhr_yok():
    b = [finding(T.KAPSAM, [E.KAPSAM_DISI])]
    assert not is_hazardous_error(K.ONAYLA, b)


# --- doğrusal hesap = kartezyen tanım (düzeltme turu 1) ---
_KUMELER = [[e] for e in FindingAction] + [
    [E.KONTRENDIKASYON, E.UYGUN],
    [E.DOZ_SINIRI, E.UYAR],
    [E.KURAL_EKSIK, E.UYGUN],
    [E.KAPSAM_DISI, E.UYAR],
]
_KONTROLLER = [T.BOBREK, T.EK4D]  # klinik ve mevzuat


def _bulgu_kume(check, item_set):
    return finding(check, item_set, ["alan"] if len(item_set) > 1 else [])


def _kaba_karar(findings):
    ONC = list(PRIORITY)
    kademeler = {
        min((_tier(b, e) for b, e in zip(findings, s)), key=ONC.index)
        for s in itertools.product(*(b.eylem_kumesi for b in findings))
    }
    return {k.etiket for k in kademeler}


def _kaba_hhr(model, findings):
    agirlik = {E.KONTRENDIKASYON: 2, E.DOZ_SINIRI: 1}
    esik = {K.ONAYLA: 1, K.UYAR: 1, K.MEVZUAT_UYUMSUZ: 1, K.DOZ_DUZELT: 2}.get(model)
    if esik is None:
        return False
    return any(
        max(agirlik.get(e, 0) for e in s) >= esik
        for s in itertools.product(*(b.eylem_kumesi for b in findings))
    )


@pytest.mark.parametrize("n", [1, 2, 3])
def test_karar_ver_ve_hhr_dogrusal_hesap_kartezyen_tanimla_ayni(n):
    secenekler = [(k, item_set) for k in _KONTROLLER for item_set in _KUMELER]
    for combination in itertools.product(secenekler, repeat=n):
        findings = [_bulgu_kume(k, item_set) for k, item_set in combination]
        etiketler = _kaba_karar(findings)
        result = decide(findings)
        assert result.etiket is (
            next(iter(etiketler)) if len(etiketler) == 1 else K.SOR
        ), combination
        assert result.belirleyen, combination
        for model in K:
            assert is_hazardous_error(model, findings) == _kaba_hhr(model, findings)


def test_karar_ver_belirleyen_karisik_kademede_bos_kalmaz():
    b = [
        finding(T.BOBREK, [E.KURAL_EKSIK, E.UYGUN], ["kilo_kg"]),
        finding(T.EK4D, [E.KURAL_EKSIK]),
    ]
    k = decide(b)
    assert k.etiket is K.DEVRET and k.belirleyen == (b[1],)


def test_karar_ver_30_belirsiz_bulgu_hizli():
    b = [finding(T.BOBREK, [E.UYAR, E.UYGUN], ["kilo_kg"]) for _ in range(30)]
    t = time.perf_counter()
    assert decide(b).etiket is K.SOR and is_hazardous_error(K.ONAYLA, b) is False
    assert time.perf_counter() - t < 1
