from dataclasses import replace
from datetime import date

import pytest

from rxlab.contracts.ek4e import Ek4eRow, Ek4eTable
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.tool_output import is_regulatory_finding
from rxlab.text import normalize_ad
from rxlab.tools import rule_checks as ke
from rxlab.tools.identity import KimlikCozucu


def _c(taban, okuma):
    cozucu = KimlikCozucu(taban)
    return [cozucu.coz(i) for i in okuma.ilaclar]


def test_mukerrer_t3_arveles_voltaren_m01a_uyar_k50(taban, okuma_yap):
    o = okuma_yap([("Arveles", 25, 2), ("Voltaren", 75, 2)])
    (b,) = ke.mukerrer_bulgulari(_c(taban, o))
    assert (b.kontrol, b.eylem_kumesi) == (CheckType.MUKERRER, [FindingAction.UYAR])


def test_mukerrer_farkli_sinif_bulgu_uretmez(taban, okuma_yap):
    assert (
        ke.mukerrer_bulgulari(
            _c(taban, okuma_yap([("Glifor", 1000, 2), ("Arveles", 25, 2)]))
        )
        == []
    )


def test_etkilesim_t3_verapamil_kolsisin_kub_siddeti_dogrudan_etken(taban, okuma_yap):
    o = okuma_yap([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)])
    (b,) = ke.etkilesim_bulgulari(taban, _c(taban, o))
    assert b.eylem_kumesi == [FindingAction.DOZ_SINIRI] and "örnek amaçlı" in b.kaynak
    assert ke.etkilesim_celiskileri(taban, _c(taban, o)) == []


def test_etkilesim_t3_kolsisin_klaritromisin_sinif_ve_celiski_agir_olan_alinir(
    taban, okuma_yap
):
    o = okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    c = _c(taban, o)
    (b,) = ke.etkilesim_bulgulari(taban, c)
    (celiski,) = ke.etkilesim_celiskileri(taban, c)
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]
    assert set(celiski.siddetler) == {FindingAction.KONTRENDIKASYON, FindingAction.UYAR}
    assert len(celiski.ilaclar) == 2 and len(celiski.kaynaklar) == 2


def test_etkilesim_sinif_anahtari_normalize_ad_ile_uretilir_ve_aranir(taban):
    assert "guclu cyp a inhibitorleri" in taban.sinif_etken.siniflar
    assert normalize_ad("güçlü CYP3A inhibitörleri") == "guclu cyp a inhibitorleri"


def test_gebelik_t3_29_y_k_gebe_varfarin_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1)], yas=29, cinsiyet="K", gebelik=True, gebelik_hafta=10
    )
    (b,) = ke.gebelik_bulgulari(taban, o, _c(taban, o))
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_gebelik_t3_32_y_k_yazilmamis_belirsiz_kume_gebelik_eksik_k43(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=32, cinsiyet="K")
    (b,) = ke.gebelik_bulgulari(taban, o, _c(taban, o))
    assert set(b.eylem_kumesi) == {FindingAction.KONTRENDIKASYON, FindingAction.UYGUN}
    assert b.eksik_alanlar == ["gebelik"]


def test_gebelik_t3_55_y_k_aralik_disi_denenmez(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K")
    assert ke.gebelik_bulgulari(taban, o, _c(taban, o)) == []


def test_gebelik_cinsiyet_yok_denenmez(taban, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=30)
    assert ke.gebelik_bulgulari(taban, o, _c(taban, o)) == []


def test_alerji_t3_penisilin_largopen_atc_sinifi_kontrendikasyon(taban, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=["Penisilin"])
    (b,) = ke.alerji_bulgulari(taban, o, _c(taban, o))
    assert (b.kontrol, b.eylem_kumesi) == (CheckType.ALERJI, [FindingAction.KONTRENDIKASYON])


def test_alerji_alani_bos_bulgu_yok(taban, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[])
    assert ke.alerji_bulgulari(taban, o, _c(taban, o)) == []


def test_alerji_ilgisiz_ilac_bulgu_yok(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], alerjiler=["Penisilin"])
    assert ke.alerji_bulgulari(taban, o, _c(taban, o)) == []


def _tek_satirli_ek4e(taban, **alan):
    """SENTETİK satır: gerçek tabloda saf branş koşullu, etken adıyla birebir eşleşen satır yok."""
    taban_alan = dict(  # noqa: C408
        sira=0, bolum="sentetik", no="S1", ilac="Tamsulosin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=["üroloji"], rapor_gerekli=None, ek_kosul=None,
        serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    satir = Ek4eRow(**{**taban_alan, **alan})
    e = Ek4eTable(ust=taban.ek4e.ust, kod_tanimlari={}, satirlar=[satir])
    return replace(taban, ek4e=e)


def _ek4e(t, o):
    return ke.ek4e_bulgulari(t, o, _c(t, o))


def test_ek4e_brans_saglanmiyor_mevzuat_uyumsuz_sentetik_satir(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban)
    o = okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Dahiliye")
    (b,) = _ek4e(t, o)
    assert (b.kontrol, b.eylem_kumesi) == (CheckType.EK4E, [FindingAction.MEVZUAT_UYUMSUZ])


def test_ek4e_brans_uyuyor_uygun_sentetik_satir(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban)
    o = okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Üroloji")
    assert _ek4e(t, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_brans_yazilmamis_belirsiz_hekim_brans_eksik_sentetik_satir(
    taban, okuma_yap
):
    t = _tek_satirli_ek4e(taban)
    (b,) = _ek4e(t, okuma_yap([("Flomax", 0.4, 1)]))
    assert set(b.eylem_kumesi) == {FindingAction.UYGUN, FindingAction.MEVZUAT_UYUMSUZ}
    assert b.eksik_alanlar == ["hekim_brans"]


def test_ek4e_ky_kodu_uygun_sentetik_satir(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban, kodlar=["KY"], branslar=[])
    assert _ek4e(t, okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Dahiliye"))[
        0
    ].eylem_kumesi == [FindingAction.UYGUN]


@pytest.mark.parametrize(
    "alan",
    [
        {"kodlar": ["UH-P"]},
        {"rapor_gerekli": True},
        {"ek_kosul": "x"},
        {"devret": True},
    ],
)
def test_ek4e_faz3_disi_kosullar_kural_eksik_sentetik_satir(taban, okuma_yap, alan):
    t = _tek_satirli_ek4e(taban, **alan)
    assert _ek4e(t, okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Üroloji"))[
        0
    ].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_ek4e_satiri_olmayan_etken_bulgu_uretmez(taban, okuma_yap):
    t = _tek_satirli_ek4e(taban)
    assert _ek4e(t, okuma_yap([("Glifor", 1000, 2)])) == []


def _satirli_ek4e(taban, *satirlar):
    """SENTETİK EK-4/E: (no, ilac, kodlar) satırları."""
    tam = [
        Ek4eRow(
            sira=i, bolum="sentetik", no=no, ilac=ilac, ham_kural="x", kural="x",
            gecerli=True, kodlar=kodlar, branslar=[], rapor_gerekli=None, ek_kosul=None,
            serbest_metin=False, devret=False, yapilandirildi=date(2026, 11, 14),
        )
        for i, (no, ilac, kodlar) in enumerate(satirlar)
    ]  # fmt: skip
    e = Ek4eTable(ust=taban.ek4e.ust, kod_tanimlari={}, satirlar=tam)
    return replace(taban, ek4e=e)


def test_ek4e_gercek_tablo_augmentin_kombinasyon_satirina_baglanir_yola_gore_kural_eksik(
    taban, okuma_yap
):
    # Satır 1 yalnız "Amoksisilin" (KY); Augmentin'e UYGUN verilmez (K59-5)
    (b,) = _ek4e(taban, okuma_yap([("Augmentin", 1000, 2)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]
    assert b.kural == "EK-4/E satır 2, 2.1"


def test_ek4e_gercek_tablo_tek_etken_amoksisilin_satir_1_uygun(taban, okuma_yap):
    (b,) = _ek4e(taban, okuma_yap([("Largopen", 1000, 2)]))
    assert b.eylem_kumesi == [FindingAction.UYGUN] and b.kural == "EK-4/E satır 1"


def test_ek4e_bicim_eki_oral_satiri_eslesir(taban, okuma_yap):
    t = _satirli_ek4e(taban, ("1", "Klaritromisin Oral", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Klacid", 500, 2)]))
    assert b.eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_yola_gore_ayrilan_satirlar_yol_bilinmiyorsa_kural_eksik(taban, okuma_yap):
    t = _satirli_ek4e(
        taban,
        ("1", "Klaritromisin Oral", ["KY"]),
        ("1.1", "Klaritromisin Parenteral", ["UH-P"]),
    )
    assert _ek4e(t, okuma_yap([("Klacid", 500, 2)]))[0].eylem_kumesi == [
        FindingAction.KURAL_EKSIK
    ]


def test_ek4e_yola_gore_ayrilan_satirlar_ayni_sonucu_veriyorsa_yol_gerekmez(
    taban, okuma_yap
):
    t = _satirli_ek4e(
        taban,
        ("1", "Klaritromisin Oral", ["KY"]),
        ("1.1", "Klaritromisin Parenteral", ["KY"]),
    )
    assert _ek4e(t, okuma_yap([("Klacid", 500, 2)]))[0].eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_kombinasyon_urunu_yalniz_tek_bilesen_satirina_baglanmaz(taban, okuma_yap):
    t = _satirli_ek4e(taban, ("1", "Amoksisilin", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Augmentin", 1000, 2)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_ek4e_kombinasyon_satiri_tek_etkenli_urune_baglanmaz(taban, okuma_yap):
    t = _satirli_ek4e(taban, ("2", "Amoksisilin-Klavulanat (Oral)", ["KY"]))
    assert _ek4e(t, okuma_yap([("Largopen", 1000, 2)])) == []


def test_ek4e_virgullu_alternatif_listesi_her_etkene_baglanir(taban, okuma_yap):
    t = _satirli_ek4e(taban, ("1", "Klaritromisin, Amoksisilin", ["KY"]))
    assert _ek4e(t, okuma_yap([("Largopen", 1000, 2)]))[0].eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_gercek_tablo_tek_dizgi_kombinasyon_tazeracin_piperasilin_tazobaktam_satirina(
    taban, okuma_yap
):
    # ilaclardb etkeni tek dizgi: "Piperasilin sodyum Tazobaktam sodyum"; satır 9 (yalnız Piperasilin) değil
    (b,) = _ek4e(taban, okuma_yap([("Tazeracin", 4500, 3)]))
    assert b.kural == "EK-4/E satır 10"


def test_ek4e_gercek_tablo_tek_dizgi_kombinasyon_sulbaksit_ampisilin_satirina_baglanmaz(
    taban, okuma_yap
):
    (b,) = _ek4e(taban, okuma_yap([("Sulbaksit", 1000, 3)]))
    assert b.kural == "EK-4/E satır 4, 4.1"  # satır 3 (yalnız Ampisilin) yok


def test_ek4e_tek_dizgi_kombinasyonun_kendi_satiri_varsa_uygun(taban, okuma_yap):
    t = _satirli_ek4e(taban, ("1", "Piperasilin-Tazobaktam", ["KY"]))
    assert _ek4e(t, okuma_yap([("Tazeracin", 4500, 3)]))[0].eylem_kumesi == [
        FindingAction.UYGUN
    ]


def test_ek4e_tek_dizgi_kombinasyonun_satiri_yoksa_kural_eksik_k66(taban, okuma_yap):
    # Yalnız bir bileşenin KY satırı var: kombinasyona uygulanmaz, sessiz geçilmez
    t = _satirli_ek4e(taban, ("1", "Piperasilin", ["KY"]), ("2", "Tazobaktam", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Tazeracin", 4500, 3)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


def _cozum(ad, etkenler, atc):
    from rxlab.tools.resolution import Cozum

    return Cozum(ad, etkenler, atc, 0.0, float("inf"), (), ())


@pytest.mark.parametrize(
    "metin",
    [
        "Penisilinler",
        "penisilin alerjisi",
        "Penisiline alerjisi var",
        "PENİSİLİN",
        "Beta-laktam",
        "Beta laktam antibiyotikler",
    ],
)
def test_alerji_yazim_varyantlari_largopen_kontrendikasyon(taban, okuma_yap, metin):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[metin])
    (b,) = ke.alerji_bulgulari(taban, o, _c(taban, o))
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON], metin


@pytest.mark.parametrize("metin", ["Sefalosporin", "Sefalosporinler", "Beta-laktam"])
def test_alerji_sefalosporin_ve_beta_laktam_atc_j01d_ile_eslesir(
    taban, okuma_yap, metin
):
    o = okuma_yap(alerjiler=[metin])
    c = [_cozum("Zinnat", ("sefuroksim",), "J01DC02")]
    (b,) = ke.alerji_bulgulari(taban, o, c)
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]


@pytest.mark.parametrize(
    ("atc", "kontr"),
    [
        ("J01DB01", True),
        ("J01DC02", True),
        ("J01DD01", True),
        ("J01DE01", True),
        ("J01DI54", True),  # seftolozan: sefalosporin
        ("J01DI03", False),  # faropenem: penem, K66 dışında bırakır
        ("J01DH02", False),  # karbapenem
    ],
)
def test_alerji_sefalosporin_sinifi_k66_j01di_yalniz_sefalosporin(
    taban, okuma_yap, atc, kontr
):
    o = okuma_yap(alerjiler=["Sefalosporin"])
    bulgular = ke.alerji_bulgulari(taban, o, [_cozum("X", ("x",), atc)])
    assert (
        [b.eylem_kumesi for b in bulgular if "tanınmadı" not in b.kural]
        == [[FindingAction.KONTRENDIKASYON]]
    ) is kontr


_AMOKSISILIN = ("Largopen", ("amoksisilin",), "J01CA04")
_SEFUROKSIM = ("Zinnat", ("sefuroksim",), "J01DC02")
_METFORMIN = ("Glifor", ("metformin",), "A10BA02")


def _alerji_eylemleri(taban, okuma_yap, metin):
    o = okuma_yap(alerjiler=[metin])
    c = [_cozum(*x) for x in (_AMOKSISILIN, _SEFUROKSIM, _METFORMIN)]
    return {b.ilaclar[0]: b.eylem_kumesi for b in ke.alerji_bulgulari(taban, o, c)}


@pytest.mark.parametrize(
    ("metin", "beklenen"),
    [
        ("Penisilinlere alerjisi", {"amoksisilin"}),
        ("Penisilinlere alerjisi var", {"amoksisilin"}),
        ("Sefalosporinlere", {"sefuroksim"}),
        ("Beta laktam antibiyotiklere", {"amoksisilin", "sefuroksim"}),
        ("Beta-laktamlara", {"amoksisilin", "sefuroksim"}),
        ("Betalaktamlara alerji", {"amoksisilin", "sefuroksim"}),
        ("Sefalosporin grubu", {"sefuroksim"}),
        ("Penisilin grubuna alerjisi", {"amoksisilin"}),
        ("penisilin ve sefalosporin", {"amoksisilin", "sefuroksim"}),
        ("Penisilinler, sefalosporinler", {"amoksisilin", "sefuroksim"}),
    ],
)
def test_alerji_turkce_ekler_ve_liste_k66_kontrendikasyon(
    taban, okuma_yap, metin, beklenen
):
    sonuc = _alerji_eylemleri(taban, okuma_yap, metin)
    assert {k for k, v in sonuc.items() if v == [FindingAction.KONTRENDIKASYON]} == beklenen
    assert not any(v == [FindingAction.KURAL_EKSIK] for v in sonuc.values()), sonuc


@pytest.mark.parametrize(
    "metin",
    ["var yok", "yok var", "Penisilin yok alerjisi", "alerjisi var", "Iyot"],
)
def test_alerji_belirsiz_metin_sessiz_gecmez_kural_eksik(taban, okuma_yap, metin):
    sonuc = _alerji_eylemleri(taban, okuma_yap, metin)
    assert set(sonuc) == {"amoksisilin", "sefuroksim", "metformin"}, metin
    assert all(v == [FindingAction.KURAL_EKSIK] for v in sonuc.values()), metin


def _alerji_tum_eylemler(taban, okuma_yap, alerjiler, ilaclar=(("Largopen", 1000, 2),)):
    o = okuma_yap(list(ilaclar), alerjiler=alerjiler)
    return [b.eylem_kumesi for b in ke.alerji_bulgulari(taban, o, _c(taban, o))]


# K67: araç alerji metninde olumsuzluk aramaz; tanımadığı her öğe KURAL_EKSIK. Sessiz yanlış negatif yok.
@pytest.mark.parametrize(
    "metin",
    [
        "Penisilinle anafilaksi. Diğer alerji yok.",
        "Penisilin alerjisi. Diğer ilaç alerjisi yok",
        "Penisilin allerjisi: döküntü. Sefalosporin yok",
        "amoksisilin: ürtiker. sefalosporin yok",
        "Penisilin - anafilaksi. Sulfa yok",
        "Alerji öyküsü: penisilin. Lateks alerjisi yok",
        "Penisilin\nAlerji yok",
        "Penisilin. Alerji yok",
        "Penisilin, alerji yok",
        "Penisilin; alerjisi yok",
        "Penisilin alerjisi yok",
        "penisilin alerjisi (-)",
        "Penisilin dışında alerjisi yok",
        "Penisilin hariç alerjisi yok",
        "Penisilin alerjisi var, lateks yok",
        "Penisilin alerjisi olmadığını belirtiyor",
        "penisilin değil",
        "Penisilin alerjisi bulunmamaktadır",
        "penisilin alerjisi yok, amoksisilin alerjisi var",
        "Penisilin alerjisi yok fakat amoksisilinle döküntü",
    ],
)
def test_alerji_k67_olumsuz_metin_asla_bulgusuz_degil(taban, okuma_yap, metin):
    eylemler = _alerji_tum_eylemler(taban, okuma_yap, [metin])
    assert eylemler, metin
    assert all(e in ([FindingAction.KONTRENDIKASYON], [FindingAction.KURAL_EKSIK]) for e in eylemler), (
        metin
    )


@pytest.mark.parametrize(
    "metin",
    ["alerji yok", "yok", "Alerjisi yoktur", "NKDA", "Hayır", "penisilin alerjisi yok"],
)
def test_alerji_k67_yalniz_olumsuz_ifade_kural_eksik(taban, okuma_yap, metin):
    assert _alerji_tum_eylemler(taban, okuma_yap, [metin]) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k67_bos_liste_bulgu_yok(taban, okuma_yap):
    assert _alerji_tum_eylemler(taban, okuma_yap, []) == []


def test_alerji_k67_alerjen_adi_ve_olumsuz_oge_ikisi_de_islenir(taban, okuma_yap):
    # Model K67'ye göre ["penisilin"] yazar; olumsuz öğe gelirse yanında yine tanınan ad işlenir
    assert _alerji_tum_eylemler(taban, okuma_yap, ["penisilin", "alerji yok"]) == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KURAL_EKSIK],
    ]


def test_alerji_sinif_arasi_capraz_reaksiyon_eklenmez_penisilin_sefalosporine_degil(
    taban, okuma_yap
):
    # Çapraz reaksiyon kaynaksız klinik karar: kullanıcıya soru (rapor)
    o = okuma_yap(alerjiler=["Penisilin"])
    c = [_cozum("Zinnat", ("sefuroksim",), "J01DC02")]
    assert ke.alerji_bulgulari(taban, o, c) == []
    o2 = okuma_yap(alerjiler=["Sefalosporin"])
    assert (
        ke.alerji_bulgulari(taban, o2, _c(taban, okuma_yap([("Largopen", 1000, 2)])))
        == []
    )


def test_alerji_taninmayan_metin_sessiz_gecmez_kural_eksik(taban, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2), ("Glifor", 1000, 2)], alerjiler=["Iyot"])
    bulgular = ke.alerji_bulgulari(taban, o, _c(taban, o))
    assert [b.ilaclar for b in bulgular] == [["amoksisilin"], ["metformin"]]
    assert all(
        b.eylem_kumesi == [FindingAction.KURAL_EKSIK] and "Iyot" in b.kural for b in bulgular
    )
    assert not any(is_regulatory_finding(b) for b in bulgular)


def test_alerji_bilinen_etken_baska_ilac_icin_kural_eksik_degil(taban, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], alerjiler=["Varfarin"])
    assert ke.alerji_bulgulari(taban, o, _c(taban, o)) == []


def test_etkilesim_tek_kub_dogrudan_ve_sinif_satiri_farkli_sidet_celiski_degil_agir_alinir(
    taban, okuma_yap
):
    from rxlab.contracts.kub import InteractionRule

    kurallar = []
    for k in taban.kub.kurallar:
        if k.etken == "klaritromisin":
            k = k.model_copy(update={"etkilesim": []})
        elif k.etken == "kolsisin":
            ek = InteractionRule(
                ile="klaritromisin", eylem=FindingAction.UYAR, kaynak="sentetik"
            )
            k = k.model_copy(update={"etkilesim": [*k.etkilesim, ek]})
        kurallar.append(k)
    t = replace(taban, kub=taban.kub.model_copy(update={"kurallar": kurallar}))
    c = _c(t, okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]))
    (b,) = ke.etkilesim_bulgulari(t, c)
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]
    assert ke.etkilesim_celiskileri(t, c) == []


def test_ek4d_k63_kural_eksik_ve_mevzuat_uyumsuz_ayni_recetede_birlikte_uretilir(
    taban, okuma_yap
):
    # Glifor: EK-4/D, I10 ile MEVZUAT_UYUMSUZ; Voltaren: hastalık alanı boş yaprak KURAL_EKSIK (K63)
    from rxlab.tools.rule_checks import ek4d_bulgulari

    o = okuma_yap([("Glifor", 1000, 2), ("Voltaren", 75, 2)], tani_icd10=["I10"])
    b = ek4d_bulgulari(taban, o, _c(taban, o))
    assert sorted(x.eylem_kumesi[0].value for x in b) == [
        "KURAL_EKSIK",
        "MEVZUAT_UYUMSUZ",
    ]
    assert all(is_regulatory_finding(x) for x in b)


def test_ek4d_birlestir_alternatif_yapraklardan_biri_uygunsa_uygun_yoksa_kural_eksik_once():
    from rxlab.tools.rule_checks import _birlestir

    assert _birlestir([FindingAction.MEVZUAT_UYUMSUZ, FindingAction.UYGUN]) is FindingAction.UYGUN
    assert _birlestir([FindingAction.MEVZUAT_UYUMSUZ, FindingAction.KURAL_EKSIK]) is FindingAction.KURAL_EKSIK
    assert _birlestir([FindingAction.MEVZUAT_UYUMSUZ]) is FindingAction.MEVZUAT_UYUMSUZ


def test_alerji_bulgusu_mevzuat_degildir(taban, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=["Penisilin"])
    assert not any(
        is_regulatory_finding(b) for b in ke.alerji_bulgulari(taban, o, _c(taban, o))
    )


def test_ek4e_k67_tuz_atildiktan_sonra_satirla_eslesmeyen_etken_sozcugu_kalirsa_kural_eksik(
    taban, okuma_yap
):
    # Ö4: "imipenem monohidrat silastatin sodyum" (CILAPEM): silastatin satırı yok, "Imipenem" KY satırına UYGUN bağlanmaz
    t = _satirli_ek4e(taban, ("1", "Imipenem", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Cilapem", 500, 3)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_ek4e_k67_tuz_atildiktan_sonra_etken_sozcugu_kalirsa_amoksisilin_klavulanat_kural_eksik(
    taban, okuma_yap
):
    from rxlab.tools.resolution import Cozum

    t = _satirli_ek4e(taban, ("1", "Amoksisilin", ["KY"]))
    c = Cozum(
        "X", ("amoksisilin potasyum klavulanat",), "J01CR02", 0.0, float("inf"), (), ()
    )
    (b,) = ke.ek4e_bulgulari(t, okuma_yap(), [c])
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


@pytest.mark.parametrize("metin", ["-", "?", "", "  ", "...", "123", "(-)", "+", "!!!"])
def test_alerji_k67_alerjen_adi_icermeyen_oge_kural_eksik_atlanmaz(
    taban, okuma_yap, metin
):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[metin])
    (b,) = ke.alerji_bulgulari(taban, o, _c(taban, o))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK], repr(metin)


@pytest.mark.parametrize("ilac", ["Fucidin", "Metrolynx 500"])
def test_ek4e_k67_tuzlari_kombinasyonlari_sozcugu_gurultu_satira_baglanir(
    taban, okuma_yap, ilac
):
    o = okuma_yap([(ilac, 1, 1)])
    (b,) = _ek4e(taban, o)
    assert b.eylem_kumesi == [FindingAction.UYGUN], ilac


@pytest.mark.parametrize("ilac", ["Devapen 400", "Devapen 800", "Fenopen 1.200.000"])
def test_ek4e_k70_form_sozcugu_satir_parantezinde_sayiliysa_satir_8e_baglanir(
    taban, okuma_yap, ilac
):
    o = okuma_yap([(ilac, 1, 1)])
    (b,) = _ek4e(taban, o)
    assert (b.kural, b.eylem_kumesi) == ("EK-4/E satır 8", [FindingAction.UYGUN]), ilac


def test_ek4e_k70_lipozomal_amfoterisin_satir_9a_baglanir_klasige_degil(
    taban, okuma_yap
):
    o = okuma_yap([("Ambisome", 1, 1)])
    (b,) = _ek4e(taban, o)
    assert (b.kural, b.eylem_kumesi) == (
        "EK-4/E satır 9",
        [FindingAction.KURAL_EKSIK],
    )  # 10-ANTİFUNGAL satır 9, Klasik satır 1 değil


def test_ek4e_k67_yalniz_tuz_artigi_kismi_eslesme_sayilmaz_heparin_sodyum_bulgu_yok(
    taban, okuma_yap
):
    o = okuma_yap([("Biemparin", 1, 1)])
    assert _ek4e(taban, o) == []


# --- K71: ilaç dışı alerjen, eşanlam, sınıf üyeliği, NSAİİ ---------------------------------


def _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, ilaclar):
    o = okuma_yap(alerjiler=[alerji])
    return [
        b.eylem_kumesi
        for b in ke.alerji_bulgulari(taban, o, [_cozum(*i) for i in ilaclar])
    ]


@pytest.mark.parametrize(
    "metin",
    ["Lateks", "lateks alerjisi", "Polen", "Polenler", "Ev tozu"],
)  # fmt: skip
def test_alerji_k71_ilac_disi_liste_bulgu_uretmez(taban, okuma_yap, metin):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, metin, [_AMOKSISILIN]) == [], metin


@pytest.mark.parametrize(
    "metin",
    [
        "Iyot",
        "Sülfa",
        "Gıda",
        "İlaç",
        "Yumurta",
        "Fıstık",
        "Deniz ürünleri",
        "Lateks penisilin",
        "Lateks yok",
        "Lateks alerjisi yok",
    ],
)
def test_alerji_k71_listede_olmayan_ya_da_karisik_oge_kural_eksik(
    taban, okuma_yap, metin
):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, metin, [_METFORMIN]) == [
        [FindingAction.KURAL_EKSIK]
    ], metin


def test_alerji_k71_ilac_disi_ve_ilac_ayri_parcalar_ilac_islenir(taban, okuma_yap):
    # "ve" parçalar: lateks sessiz, penisilin KONTRENDIKASYON; başka bulgu çıkmaz (K72)
    assert _alerji_bulgu_eylemleri(
        taban, okuma_yap, "Lateks ve penisilin", [_AMOKSISILIN]
    ) == [[FindingAction.KONTRENDIKASYON]]


_ASPIRIN = ("Aspirin", ("asetilsalisilik asit",), "N02BA01")
_VOLTAREN = ("Voltaren", ("diklofenak",), "M01AB05")
_BRUFEN = ("Brufen", ("ibuprofen",), "M01AE01")
_SEFTRIAKSON = ("Rocephin", ("seftriakson",), "J01DD04")
_METAMIZOL = ("Novalgin", ("metamizol",), "N02BB02")


def test_alerji_k71_aspirin_asetilsalisilik_asit_esanlami(taban, okuma_yap):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, "Aspirin", [_ASPIRIN]) == [
        [FindingAction.KONTRENDIKASYON]
    ]
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, "Aspirin", [_VOLTAREN]) == [
        [FindingAction.UYAR]
    ]


@pytest.mark.parametrize(
    ("alerji", "ilac", "beklenen"),
    [
        ("Ampisilin", _AMOKSISILIN, [[FindingAction.KONTRENDIKASYON]]),
        ("Ampisiline alerjisi", _AMOKSISILIN, [[FindingAction.KONTRENDIKASYON]]),
        (
            "Amoksisilin",
            ("Augmentin", ("amoksisilin", "klavulanik asit"), "J01CR02"),
            [[FindingAction.KONTRENDIKASYON]],
        ),
        ("Sefuroksim", _SEFTRIAKSON, [[FindingAction.KONTRENDIKASYON]]),
        ("Seftriakson", _SEFUROKSIM, [[FindingAction.KONTRENDIKASYON]]),
        ("Seftriakson", _AMOKSISILIN, []),  # sınıflar arası geçiş yok (K66)
        ("Ampisilin", _SEFUROKSIM, []),  # sınıflar arası geçiş yok (K66)
        ("Ampisilin", _SEFTRIAKSON, []),
        ("Sefuroksim", _AMOKSISILIN, []),
        ("Ampisilin", _METFORMIN, []),
        ("Ampisilin", ("Meronem", ("meropenem",), "J01DH02"), []),
        ("Meropenem", _SEFUROKSIM, []),
        (
            "Meropenem",
            ("Tienam", ("imipenem", "silastatin"), "J01DH51"),
            [[FindingAction.KONTRENDIKASYON]],
        ),
        (
            "Karbapenem",
            ("Tienam", ("imipenem", "silastatin"), "J01DH51"),
            [[FindingAction.KONTRENDIKASYON]],
        ),
        ("Meropenem", ("Azactam", ("aztreonam",), "J01DF01"), []),  # aztreonam sınıfsız
        ("Meropenem", _AMOKSISILIN, []),
    ],
)
def test_alerji_k71_sinif_uyeligi_ayni_sinif_kontrendikasyon_capraz_yok(
    taban, okuma_yap, alerji, ilac, beklenen
):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, [ilac]) == beklenen


@pytest.mark.parametrize(
    ("alerji", "ilac", "beklenen"),
    [
        ("Ibuprofen", _BRUFEN, [[FindingAction.KONTRENDIKASYON]]),
        ("Ibuprofen", _VOLTAREN, [[FindingAction.UYAR]]),
        ("Diklofenak", _BRUFEN, [[FindingAction.UYAR]]),
        ("Ibuprofene alerjisi", _VOLTAREN, [[FindingAction.UYAR]]),
        ("Ibuprofen", _ASPIRIN, [[FindingAction.UYAR]]),  # K72: aspirin ↔ M01A iki yönlü
        ("Ibuprofen", _METAMIZOL, []),  # M01A dışı
        ("Aspirin", _VOLTAREN, [[FindingAction.UYAR]]),  # K72
        ("Aspirin", _BRUFEN, [[FindingAction.UYAR]]),
        ("Aspirin", _ASPIRIN, [[FindingAction.KONTRENDIKASYON]]),
        ("Aspirin", _METAMIZOL, []),
        (
            "Ibuprofen",
            ("Tikagrelor ASA", ("tikagrelor", "asetilsalisilik asit"), "B01AC30"),
            [[FindingAction.UYAR]],
        ),
        ("Ibuprofen", _METFORMIN, []),
    ],
)
def test_alerji_k71_nsaii_ayni_etken_kontrendikasyon_m01a_baska_etken_uyar(
    taban, okuma_yap, alerji, ilac, beklenen
):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, [ilac]) == beklenen


# K72: tanınan ama ATC'si belirlenemeyen alerjen sessiz geçmez (gerçek rules/archive/drug_ilaclardb_raw.json)
@pytest.mark.parametrize("alerji", ["sefoperazon", "ketorolak trometamin"])
def test_alerji_k72_atc_siz_taninan_etken_ilac_basina_kural_eksik(
    taban, okuma_yap, alerji
):
    eylemler = _alerji_bulgu_eylemleri(
        taban, okuma_yap, alerji, [_SEFUROKSIM, _VOLTAREN]
    )
    assert eylemler == [[FindingAction.KURAL_EKSIK]] * 2


@pytest.mark.parametrize(
    "alerji",
    [
        "ketorolak trometamin",
        "dietilamin salisilat",
        "klorheksidin glukonat benzidamin hcl",
    ],
)
def test_alerji_k72_veri_bosluklu_nsaii_sessiz_gecmez(taban, okuma_yap, alerji):
    # kimlik tablosunda yalnız topikal ATC (M02AA/A01AD): sınıf üyeliği belirlenemez
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, [_VOLTAREN]) == [
        [FindingAction.KURAL_EKSIK]
    ]


# K93: bu etkenlerin sistemik ürünleri (ALGOPET, BI-PROFENID, CYCLADOL) kimlik tablosuna eklendi: sınıf belirlenir
@pytest.mark.parametrize("alerji", ["ketoprofen", "flurbiprofen", "piroksikam"])
def test_alerji_k93_sistemik_urunu_olan_nsaii_alerjisi_voltaren_icin_uyar(
    taban, okuma_yap, alerji
):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, [_VOLTAREN]) == [
        [FindingAction.UYAR]
    ]


def test_alerji_k72_aspirin_alerjisi_ilgisiz_ilac_kural_eksik_degil(taban, okuma_yap):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, "Aspirin", [_METFORMIN]) == []


def test_alerji_k72_sinif_adi_atc_kumesi_bos_olsa_da_kural_eksik_uretmez(
    taban, okuma_yap
):
    assert _alerji_bulgu_eylemleri(taban, okuma_yap, "Penisilin", [_SEFUROKSIM]) == []


@pytest.mark.parametrize("alerjen", ["lateks", "polen"])
def test_alerji_k72_ilacin_kub_asiri_duyarlilik_listesi_ilac_disi_atlamadan_once(
    taban, okuma_yap, alerjen
):
    kurallar = [
        k.model_copy(update={"asiri_duyarlilik": [*k.asiri_duyarlilik, alerjen]})
        if k.etken == "amoksisilin" else k
        for k in taban.kub.kurallar
    ]  # fmt: skip
    t = replace(taban, kub=taban.kub.model_copy(update={"kurallar": kurallar}))
    assert _alerji_bulgu_eylemleri(
        t, okuma_yap, alerjen, [_AMOKSISILIN, _METFORMIN]
    ) == [[FindingAction.KONTRENDIKASYON]]


# K73: gerçek ürün adları ve gerçek kimlik tablosu (rules/archive/drug_ilaclardb_raw.json)
def _gercek_alerji_eylemleri(taban, okuma_yap, alerji, ilac):
    o = okuma_yap([(ilac, 100, 1)], alerjiler=[alerji])
    return [b.eylem_kumesi for b in ke.alerji_bulgulari(taban, o, _c(taban, o))]


@pytest.mark.parametrize(
    ("alerji", "ilac", "beklenen"),
    [
        (
            "Aspirin",
            "Coraspin",
            [[FindingAction.KONTRENDIKASYON]],
        ),  # etken "Asetil Salisilik Asit", B01AC06
        ("Asetil salisilik asit", "Coraspin", [[FindingAction.KONTRENDIKASYON]]),
        ("Asetilsalisilik asit", "Coraspin", [[FindingAction.KONTRENDIKASYON]]),
        ("Ibuprofen", "Coraspin", [[FindingAction.UYAR]]),
        ("Diklofenak", "Coraspin", [[FindingAction.UYAR]]),
        ("Aspirin", "Voltaren", [[FindingAction.UYAR]]),
        ("Aspirin", "Glifor", []),
        # Tienam ve Meronem kimlik tablosunda yok (KIMLIK DEVRET); gerçek karbapenem ürünleri:
        ("Meropenem", "Cilapem", [[FindingAction.KONTRENDIKASYON]]),
        ("Imipenem", "Maxipen", [[FindingAction.KONTRENDIKASYON]]),
        ("Karbapenem", "Merosid", [[FindingAction.KONTRENDIKASYON]]),
        ("Ertapenem", "Maxipen", [[FindingAction.KONTRENDIKASYON]]),
        ("Meropenem", "Largopen", []),
    ],
)
def test_alerji_k73_gercek_urun_adlariyla_aspirin_ve_karbapenem(
    taban, okuma_yap, alerji, ilac, beklenen
):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, alerji, ilac) == beklenen


@pytest.mark.parametrize(
    "etken", ["tikagrelor ve asetilsalisilik asit", "asetil salisilik asit"]
)
def test_alerji_k73_aspirin_tanima_yazima_bagli_degil(taban, okuma_yap, etken):
    assert _alerji_bulgu_eylemleri(
        taban, okuma_yap, "Ibuprofen", [("X", (etken,), "B01AC30")]
    ) == [[FindingAction.UYAR]]
    assert _alerji_bulgu_eylemleri(
        taban, okuma_yap, "Aspirin", [("X", (etken,), "B01AC30")]
    ) == [[FindingAction.KONTRENDIKASYON]]


@pytest.mark.parametrize(
    "alerji",
    ["gentamisin", "siprofloksasin", "klotrimazol", "mupirosin", "povidon iyod"],
)
def test_alerji_k73_ailelere_baglanmayan_etken_yalniz_ayni_etken_yakalar(
    taban, okuma_yap, alerji
):
    assert (
        _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, [_AMOKSISILIN, _VOLTAREN])
        == []
    )


@pytest.mark.parametrize(
    "alerji",
    [
        "ketorolak trometamin",
        "dietilamin salisilat",
        "klorheksidin glukonat benzidamin hcl",
        "bromfenak",
        "nimesulid lidokain hcl",
        "sefoperazon",
    ],
)
def test_alerji_k73_ailelere_yalniz_topikal_ya_da_kombinasyon_koduyla_bagli_devret(
    taban, okuma_yap, alerji
):
    assert (
        _alerji_bulgu_eylemleri(taban, okuma_yap, alerji, [_AMOKSISILIN, _VOLTAREN])
        == [[FindingAction.KURAL_EKSIK]] * 2
    )


@pytest.mark.parametrize(
    ("ilac", "beklenen"),
    [
        ("Voltaren", [[FindingAction.UYAR]]),
        ("Aleve", [[FindingAction.KONTRENDIKASYON]]),
    ],
)
def test_alerji_k71_naproksen_gercek_kimlikle_m01a_uyar_ayni_etken_kontrendikasyon(
    taban, okuma_yap, ilac, beklenen
):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, "Naproksen", ilac) == beklenen


def _etken_alerjisi_eylemleri(taban, okuma_yap, alerji, etken):
    o = okuma_yap([("X", 100, 1)], alerjiler=[alerji])
    c = replace(_c(taban, o)[0], etkenler=(etken,))
    return [b.eylem_kumesi for b in ke.alerji_bulgulari(taban, o, [c])]


@pytest.mark.parametrize(
    ("alerji", "etken", "kontrendikasyon_mu"),
    [
        ("naproksen", "naproksen sodyum", True),
        ("naproksen sodyum", "naproksen", True),  # K74: alerjen tuz eki atılır
        ("flutikazon propionat", "flutikazon", True),  # K74: KÜB yazımı propionat
        ("beklometazon dipropionat", "beklometazon", True),
        ("naproks", "naproksen sodyum", False),  # sözcük sınırı
        ("naproksen", "naproksenat", False),
    ],
)
def test_alerji_ayni_etken_tuz_oneki_sozcuk_sinirinda_eslesir(
    taban, okuma_yap, alerji, etken, kontrendikasyon_mu
):
    eylemler = _etken_alerjisi_eylemleri(taban, okuma_yap, alerji, etken)
    assert ([FindingAction.KONTRENDIKASYON] in eylemler) is kontrendikasyon_mu


# K74: alerjen tuz/ester eki
@pytest.mark.parametrize(
    ("alerji", "ilac"),
    [
        ("Diklofenak sodyum", "Voltaren"),
        ("Diklofenak sodyum", "Cataflam"),
        ("Diklofenak potasyum", "Voltaren"),
        ("Diklofenak potasyum", "Cataflam"),
        ("Diklofenak potasyuma alerjisi", "Cataflam"),
    ],
)
def test_alerji_k74_alerjen_tuz_eki_atilir_ayni_etken_kontrendikasyon(
    taban, okuma_yap, alerji, ilac
):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, alerji, ilac) == [
        [FindingAction.KONTRENDIKASYON]
    ]


# K74: NSAİİ çapraz UYAR bileşen etkenin ATC'sine bakar
@pytest.mark.parametrize(
    ("alerji", "ilac", "beklenen"),
    [
        ("Ibuprofen", "Apranax Plus", [[FindingAction.UYAR]]),  # naproksen + kodein, N02AJ09
        ("Aspirin", "Apranax Plus", [[FindingAction.UYAR]]),
        ("Ibuprofen", "Voltaren Emulgel", [[FindingAction.UYAR]]),  # M02AA15
        ("Ibuprofen", "Dolphin", [[FindingAction.UYAR]]),  # diflunisal N02BA11
        ("Aspirin", "Dolphin", [[FindingAction.UYAR]]),
        ("Aspirin", "Voltaren Emulgel", [[FindingAction.UYAR]]),
        ("Diflunisal", "Voltaren", [[FindingAction.UYAR]]),
        ("Naproksen", "Apranax Plus", [[FindingAction.KONTRENDIKASYON]]),
        ("Diflunisal", "Dolphin", [[FindingAction.KONTRENDIKASYON]]),
        ("Diklofenak", "Voltaren Emulgel", [[FindingAction.KONTRENDIKASYON]]),
        ("Ibuprofen", "Glifor", []),
    ],
)
def test_alerji_k74_nsaii_capraz_uyar_bilesen_etkenle(
    taban, okuma_yap, alerji, ilac, beklenen
):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, alerji, ilac) == beklenen


# K74: "X ve Y" yalnız bütün parçalar tanınırsa bölünür
@pytest.mark.parametrize(
    "metin",
    [
        "Penisilin ve sefalosporin alerjisi yok",
        "Penisilin ve bilinmeyenmadde",
        "Penisilin alerjisi ve alerji yok",
    ],
)
def test_alerji_k74_taninmayan_parcali_ve_ogesi_tamami_kural_eksik(
    taban, okuma_yap, metin
):
    assert _alerji_tum_eylemler(taban, okuma_yap, [metin]) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k74_butun_parcalar_taninirsa_iki_sinif_calisir(taban, okuma_yap):
    ilaclar = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _alerji_tum_eylemler(
        taban, okuma_yap, ["Penisilin ve sefalosporin"], ilaclar
    ) == _alerji_tum_eylemler(taban, okuma_yap, ["Penisilin", "Sefalosporin"], ilaclar)


# K72/K73 inceleme boşlukları
@pytest.mark.parametrize(
    ("atc", "beklenen"),
    [
        ("N02BA49", False),
        ("N02BA50", True),
        ("N02BA51", True),
        ("N02AJ09", True),
        ("N02AJ01", True),
        ("M01AE02", False),
        ("N02BA", False),
        ("J01CR02", False),
    ],
)
def test_kombinasyon_kodu_mu_5_duzey_50_siniri_ve_n02aj(atc, beklenen):
    assert ke._kombinasyon_kodu_mu(atc) is beklenen


@pytest.mark.parametrize(
    ("ilac", "beklenen"),
    [
        (
            "Ekiperta",
            [[FindingAction.KONTRENDIKASYON]],
        ),  # J01DH03; alerjenin tek kodu J01DH51 (kombinasyon)
        ("Aklav", [[FindingAction.KURAL_EKSIK]]),  # sınıf dışı: K73 ilaç başına DEVRET
    ],
)
def test_alerji_k73_alerjen_yalniz_kombinasyon_kodlu_sinif_uyeligi_korunur(
    taban, okuma_yap, ilac, beklenen
):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, "Imipenem", ilac) == beklenen


def test_alerji_k74_butun_parcalar_taninirsa_sabit_beklenen(taban, okuma_yap):
    ilaclar = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _alerji_tum_eylemler(
        taban, okuma_yap, ["Penisilin ve sefalosporin"], ilaclar
    ) == [[FindingAction.KONTRENDIKASYON], [FindingAction.KONTRENDIKASYON]]


@pytest.mark.parametrize("alerji", ["Sodyum", "Magnezyum", "Kalsiyum"])
@pytest.mark.parametrize("ilac", ["Voltaren", "Glifor", "Parol", "Largopen"])
def test_alerji_k74_yalniz_tuz_eki_alerjen_rastgele_urunle_eslesmez(
    taban, okuma_yap, alerji, ilac
):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, alerji, ilac) == []


def test_alerji_k74_diklofenak_dietilamin_bugun_kural_eksik(taban, okuma_yap):
    # Bugünkü davranış sabitlenir: dietilamin tuz eki listesinde yok.
    assert _gercek_alerji_eylemleri(
        taban, okuma_yap, "Diklofenak dietilamin", "Voltaren"
    ) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k74_ibuprofen_alerjisi_parol_bulgu_yok(taban, okuma_yap):
    assert _gercek_alerji_eylemleri(taban, okuma_yap, "Ibuprofen", "Parol") == []


def test_alerji_k74_ibuprofen_alerjisi_flexo_im_m01ag_yoluyla_uyar(taban, okuma_yap):
    ad = "FLEXO 1 G / 2 ML I.M. ENJEKSIYONLUK COZELTI ICEREN AMPUL (1 AMPUL)"
    assert _gercek_alerji_eylemleri(taban, okuma_yap, "Ibuprofen", ad) == [[FindingAction.UYAR]]


# K75: alerjen kökü metalse tuz eki atılmaz ("demir sülfat" demir sukrozu tutmaz)
@pytest.mark.parametrize(
    ("alerji", "etken", "kontrendikasyon_mu"),
    [
        ("Demir sülfat", "demir sukroz", False),
        ("Demir sülfat", "demir", False),
        ("Demir sülfat", "demir sulfat", True),
        ("Kalsiyum karbonat", "kalsiyum asetat", False),
        ("Kalsiyum karbonat", "kalsiyum karbonat", True),
        ("Çinko sülfat", "cinko", False),
        ("Diklofenak sodyum", "diklofenak", True),  # metal kök değil: K74 sürer
    ],
)
def test_alerji_k75_metal_kokte_alerjen_tuz_eki_atilmaz(
    taban, okuma_yap, alerji, etken, kontrendikasyon_mu
):
    eylemler = _etken_alerjisi_eylemleri(taban, okuma_yap, alerji, etken)
    assert ([FindingAction.KONTRENDIKASYON] in eylemler) is kontrendikasyon_mu


@pytest.mark.parametrize("ilac", ["Oroferon Depo", "Tardyferon"])
def test_alerji_k75_demir_sulfat_gercek_urunde_kontrendikasyon_vermez(
    taban, okuma_yap, ilac
):
    # Ürün etkeni "demir ii sulfat"; alerjen "demir sulfat" tanınmıyor: KURAL_EKSIK, sessiz geçiş yok
    assert _gercek_alerji_eylemleri(taban, okuma_yap, "Demir sülfat", ilac) == [
        [FindingAction.KURAL_EKSIK]
    ]


# K75: virgülle ayrılmış alerji öğesine de K74 bölme kuralı uygulanır
def test_alerji_k75_virgullu_oge_taninmayan_parca_tamami_kural_eksik(taban, okuma_yap):
    assert _alerji_tum_eylemler(
        taban, okuma_yap, ["Penisilin, sefalosporin alerjisi yok"]
    ) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k75_virgullu_butun_parcalar_taninirsa_iki_sinif_kontrendikasyon(
    taban, okuma_yap
):
    ilaclar = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _alerji_tum_eylemler(
        taban, okuma_yap, ["Penisilin, sefalosporin"], ilaclar
    ) == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KONTRENDIKASYON],
    ]


def test_alerji_k75_ayri_liste_ogeleri_degismez(taban, okuma_yap):
    assert _alerji_tum_eylemler(taban, okuma_yap, ["penisilin", "alerji yok"]) == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KURAL_EKSIK],
    ]
