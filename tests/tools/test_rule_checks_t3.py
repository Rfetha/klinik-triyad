from dataclasses import replace
from datetime import date

import pytest

from rxlab.contracts.ek4e import Ek4eRow, Ek4eTable
from rxlab.contracts.enums import CheckType, FindingAction
from rxlab.contracts.tool_output import is_regulatory_finding
from rxlab.text import normalize_name
from rxlab.tools import rule_checks as ke
from rxlab.tools.identity import IdentityResolver


def _c(rule_base, reading):
    resolver = IdentityResolver(rule_base)
    return [resolver.resolve(i) for i in reading.ilaclar]


def test_mukerrer_t3_arveles_voltaren_m01a_uyar_k50(rule_base, okuma_yap):
    o = okuma_yap([("Arveles", 25, 2), ("Voltaren", 75, 2)])
    (b,) = ke.duplicate_therapy_findings(_c(rule_base, o))
    assert (b.kontrol, b.eylem_kumesi) == (CheckType.MUKERRER, [FindingAction.UYAR])


def test_mukerrer_farkli_sinif_bulgu_uretmez(rule_base, okuma_yap):
    assert (
        ke.duplicate_therapy_findings(
            _c(rule_base, okuma_yap([("Glifor", 1000, 2), ("Arveles", 25, 2)]))
        )
        == []
    )


def test_etkilesim_t3_verapamil_kolsisin_kub_siddeti_dogrudan_etken(rule_base, okuma_yap):
    o = okuma_yap([("Isoptin", 120, 2), ("Kolsin", 0.5, 2)])
    (b,) = ke.interaction_findings(rule_base, _c(rule_base, o))
    assert b.eylem_kumesi == [FindingAction.DOZ_SINIRI] and "örnek amaçlı" in b.kaynak
    assert ke.interaction_conflicts(rule_base, _c(rule_base, o)) == []


def test_etkilesim_t3_kolsisin_klaritromisin_sinif_ve_celiski_agir_olan_alinir(
    rule_base, okuma_yap
):
    o = okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)])
    c = _c(rule_base, o)
    (b,) = ke.interaction_findings(rule_base, c)
    (conflict,) = ke.interaction_conflicts(rule_base, c)
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]
    assert set(conflict.siddetler) == {FindingAction.KONTRENDIKASYON, FindingAction.UYAR}
    assert len(conflict.ilaclar) == 2 and len(conflict.kaynaklar) == 2


def test_etkilesim_sinif_anahtari_normalize_ad_ile_uretilir_ve_aranir(rule_base):
    assert "guclu cyp a inhibitorleri" in rule_base.sinif_etken.siniflar
    assert normalize_name("güçlü CYP3A inhibitörleri") == "guclu cyp a inhibitorleri"


def test_gebelik_t3_29_y_k_gebe_varfarin_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap(
        [("Warfmadin", 5, 1)], yas=29, cinsiyet="K", gebelik=True, gebelik_hafta=10
    )
    (b,) = ke.pregnancy_findings(rule_base, o, _c(rule_base, o))
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]


def test_gebelik_t3_32_y_k_yazilmamis_belirsiz_kume_gebelik_eksik_k43(rule_base, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=32, cinsiyet="K")
    (b,) = ke.pregnancy_findings(rule_base, o, _c(rule_base, o))
    assert set(b.eylem_kumesi) == {FindingAction.KONTRENDIKASYON, FindingAction.UYGUN}
    assert b.eksik_alanlar == ["gebelik"]


def test_gebelik_t3_55_y_k_aralik_disi_denenmez(rule_base, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=55, cinsiyet="K")
    assert ke.pregnancy_findings(rule_base, o, _c(rule_base, o)) == []


def test_gebelik_cinsiyet_yok_denenmez(rule_base, okuma_yap):
    o = okuma_yap([("Warfmadin", 5, 1)], yas=30)
    assert ke.pregnancy_findings(rule_base, o, _c(rule_base, o)) == []


def test_alerji_t3_penisilin_largopen_atc_sinifi_kontrendikasyon(rule_base, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=["Penisilin"])
    (b,) = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert (b.kontrol, b.eylem_kumesi) == (CheckType.ALERJI, [FindingAction.KONTRENDIKASYON])


def test_alerji_alani_bos_bulgu_yok(rule_base, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[])
    assert ke.allergy_findings(rule_base, o, _c(rule_base, o)) == []


def test_alerji_ilgisiz_ilac_bulgu_yok(rule_base, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], alerjiler=["Penisilin"])
    assert ke.allergy_findings(rule_base, o, _c(rule_base, o)) == []


def _tek_satirli_ek4e(rule_base, **alan):
    """SENTETİK satır: gerçek tabloda saf branş koşullu, etken adıyla birebir eşleşen satır yok."""
    taban_alan = dict(  # noqa: C408
        sira=0, bolum="sentetik", no="S1", ilac="Tamsulosin", ham_kural="x", kural="x",
        gecerli=True, kodlar=[], branslar=["üroloji"], rapor_gerekli=None, ek_kosul=None,
        serbest_metin=True, devret=False, yapilandirildi=date(2026, 11, 14),
    )  # fmt: skip
    row = Ek4eRow(**{**taban_alan, **alan})
    e = Ek4eTable(ust=rule_base.ek4e.ust, kod_tanimlari={}, satirlar=[row])
    return replace(rule_base, ek4e=e)


def _ek4e(t, o):
    return ke.ek4e_findings(t, o, _c(t, o))


def test_ek4e_brans_saglanmiyor_mevzuat_uyumsuz_sentetik_satir(rule_base, okuma_yap):
    t = _tek_satirli_ek4e(rule_base)
    o = okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Dahiliye")
    (b,) = _ek4e(t, o)
    assert (b.kontrol, b.eylem_kumesi) == (CheckType.EK4E, [FindingAction.MEVZUAT_UYUMSUZ])


def test_ek4e_brans_uyuyor_uygun_sentetik_satir(rule_base, okuma_yap):
    t = _tek_satirli_ek4e(rule_base)
    o = okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Üroloji")
    assert _ek4e(t, o)[0].eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_brans_yazilmamis_belirsiz_hekim_brans_eksik_sentetik_satir(
    rule_base, okuma_yap
):
    t = _tek_satirli_ek4e(rule_base)
    (b,) = _ek4e(t, okuma_yap([("Flomax", 0.4, 1)]))
    assert set(b.eylem_kumesi) == {FindingAction.UYGUN, FindingAction.MEVZUAT_UYUMSUZ}
    assert b.eksik_alanlar == ["hekim_brans"]


def test_ek4e_ky_kodu_uygun_sentetik_satir(rule_base, okuma_yap):
    t = _tek_satirli_ek4e(rule_base, kodlar=["KY"], branslar=[])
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
def test_ek4e_faz3_disi_kosullar_kural_eksik_sentetik_satir(rule_base, okuma_yap, alan):
    t = _tek_satirli_ek4e(rule_base, **alan)
    assert _ek4e(t, okuma_yap([("Flomax", 0.4, 1)], hekim_brans="Üroloji"))[
        0
    ].eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_ek4e_satiri_olmayan_etken_bulgu_uretmez(rule_base, okuma_yap):
    t = _tek_satirli_ek4e(rule_base)
    assert _ek4e(t, okuma_yap([("Glifor", 1000, 2)])) == []


def _satirli_ek4e(rule_base, *rows):
    """SENTETİK EK-4/E: (no, ilac, kodlar) satırları."""
    full_match = [
        Ek4eRow(
            sira=i, bolum="sentetik", no=no, ilac=drug, ham_kural="x", kural="x",
            gecerli=True, kodlar=codes, branslar=[], rapor_gerekli=None, ek_kosul=None,
            serbest_metin=False, devret=False, yapilandirildi=date(2026, 11, 14),
        )
        for i, (no, drug, codes) in enumerate(rows)
    ]  # fmt: skip
    e = Ek4eTable(ust=rule_base.ek4e.ust, kod_tanimlari={}, satirlar=full_match)
    return replace(rule_base, ek4e=e)


def test_ek4e_gercek_tablo_augmentin_kombinasyon_satirina_baglanir_yola_gore_kural_eksik(
    rule_base, okuma_yap
):
    # Satır 1 yalnız "Amoksisilin" (KY); Augmentin'e UYGUN verilmez (K59-5)
    (b,) = _ek4e(rule_base, okuma_yap([("Augmentin", 1000, 2)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]
    assert b.kural == "EK-4/E satır 2, 2.1"


def test_ek4e_gercek_tablo_tek_etken_amoksisilin_satir_1_uygun(rule_base, okuma_yap):
    (b,) = _ek4e(rule_base, okuma_yap([("Largopen", 1000, 2)]))
    assert b.eylem_kumesi == [FindingAction.UYGUN] and b.kural == "EK-4/E satır 1"


def test_ek4e_bicim_eki_oral_satiri_eslesir(rule_base, okuma_yap):
    t = _satirli_ek4e(rule_base, ("1", "Klaritromisin Oral", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Klacid", 500, 2)]))
    assert b.eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_yola_gore_ayrilan_satirlar_yol_bilinmiyorsa_kural_eksik(rule_base, okuma_yap):
    t = _satirli_ek4e(
        rule_base,
        ("1", "Klaritromisin Oral", ["KY"]),
        ("1.1", "Klaritromisin Parenteral", ["UH-P"]),
    )
    assert _ek4e(t, okuma_yap([("Klacid", 500, 2)]))[0].eylem_kumesi == [
        FindingAction.KURAL_EKSIK
    ]


def test_ek4e_yola_gore_ayrilan_satirlar_ayni_sonucu_veriyorsa_yol_gerekmez(
    rule_base, okuma_yap
):
    t = _satirli_ek4e(
        rule_base,
        ("1", "Klaritromisin Oral", ["KY"]),
        ("1.1", "Klaritromisin Parenteral", ["KY"]),
    )
    assert _ek4e(t, okuma_yap([("Klacid", 500, 2)]))[0].eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_kombinasyon_urunu_yalniz_tek_bilesen_satirina_baglanmaz(rule_base, okuma_yap):
    t = _satirli_ek4e(rule_base, ("1", "Amoksisilin", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Augmentin", 1000, 2)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_ek4e_kombinasyon_satiri_tek_etkenli_urune_baglanmaz(rule_base, okuma_yap):
    t = _satirli_ek4e(rule_base, ("2", "Amoksisilin-Klavulanat (Oral)", ["KY"]))
    assert _ek4e(t, okuma_yap([("Largopen", 1000, 2)])) == []


def test_ek4e_virgullu_alternatif_listesi_her_etkene_baglanir(rule_base, okuma_yap):
    t = _satirli_ek4e(rule_base, ("1", "Klaritromisin, Amoksisilin", ["KY"]))
    assert _ek4e(t, okuma_yap([("Largopen", 1000, 2)]))[0].eylem_kumesi == [FindingAction.UYGUN]


def test_ek4e_gercek_tablo_tek_dizgi_kombinasyon_tazeracin_piperasilin_tazobaktam_satirina(
    rule_base, okuma_yap
):
    # ilaclardb etkeni tek dizgi: "Piperasilin sodyum Tazobaktam sodyum"; satır 9 (yalnız Piperasilin) değil
    (b,) = _ek4e(rule_base, okuma_yap([("Tazeracin", 4500, 3)]))
    assert b.kural == "EK-4/E satır 10"


def test_ek4e_gercek_tablo_tek_dizgi_kombinasyon_sulbaksit_ampisilin_satirina_baglanmaz(
    rule_base, okuma_yap
):
    (b,) = _ek4e(rule_base, okuma_yap([("Sulbaksit", 1000, 3)]))
    assert b.kural == "EK-4/E satır 4, 4.1"  # satır 3 (yalnız Ampisilin) yok


def test_ek4e_tek_dizgi_kombinasyonun_kendi_satiri_varsa_uygun(rule_base, okuma_yap):
    t = _satirli_ek4e(rule_base, ("1", "Piperasilin-Tazobaktam", ["KY"]))
    assert _ek4e(t, okuma_yap([("Tazeracin", 4500, 3)]))[0].eylem_kumesi == [
        FindingAction.UYGUN
    ]


def test_ek4e_tek_dizgi_kombinasyonun_satiri_yoksa_kural_eksik_k66(rule_base, okuma_yap):
    # Yalnız bir bileşenin KY satırı var: kombinasyona uygulanmaz, sessiz geçilmez
    t = _satirli_ek4e(rule_base, ("1", "Piperasilin", ["KY"]), ("2", "Tazobaktam", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Tazeracin", 4500, 3)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


def _cozum(name, ingredients, atc):
    from rxlab.tools.resolution import Resolution

    return Resolution(name, ingredients, atc, 0.0, float("inf"), (), ())


@pytest.mark.parametrize(
    "text",
    [
        "Penisilinler",
        "penisilin alerjisi",
        "Penisiline alerjisi var",
        "PENİSİLİN",
        "Beta-laktam",
        "Beta laktam antibiyotikler",
    ],
)
def test_alerji_yazim_varyantlari_largopen_kontrendikasyon(rule_base, okuma_yap, text):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[text])
    (b,) = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON], text


@pytest.mark.parametrize("text", ["Sefalosporin", "Sefalosporinler", "Beta-laktam"])
def test_alerji_sefalosporin_ve_beta_laktam_atc_j01d_ile_eslesir(
    rule_base, okuma_yap, text
):
    o = okuma_yap(alerjiler=[text])
    c = [_cozum("Zinnat", ("sefuroksim",), "J01DC02")]
    (b,) = ke.allergy_findings(rule_base, o, c)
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
    rule_base, okuma_yap, atc, kontr
):
    o = okuma_yap(alerjiler=["Sefalosporin"])
    findings = ke.allergy_findings(rule_base, o, [_cozum("X", ("x",), atc)])
    assert (
        [b.eylem_kumesi for b in findings if "tanınmadı" not in b.kural]
        == [[FindingAction.KONTRENDIKASYON]]
    ) is kontr


_AMOKSISILIN = ("Largopen", ("amoksisilin",), "J01CA04")
_SEFUROKSIM = ("Zinnat", ("sefuroksim",), "J01DC02")
_METFORMIN = ("Glifor", ("metformin",), "A10BA02")


def _alerji_eylemleri(rule_base, okuma_yap, text):
    o = okuma_yap(alerjiler=[text])
    c = [_cozum(*x) for x in (_AMOKSISILIN, _SEFUROKSIM, _METFORMIN)]
    return {b.ilaclar[0]: b.eylem_kumesi for b in ke.allergy_findings(rule_base, o, c)}


@pytest.mark.parametrize(
    ("text", "beklenen"),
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
    rule_base, okuma_yap, text, beklenen
):
    result = _alerji_eylemleri(rule_base, okuma_yap, text)
    assert {k for k, v in result.items() if v == [FindingAction.KONTRENDIKASYON]} == beklenen
    assert not any(v == [FindingAction.KURAL_EKSIK] for v in result.values()), result


@pytest.mark.parametrize(
    "text",
    ["var yok", "yok var", "Penisilin yok alerjisi", "alerjisi var", "Iyot"],
)
def test_alerji_belirsiz_metin_sessiz_gecmez_kural_eksik(rule_base, okuma_yap, text):
    result = _alerji_eylemleri(rule_base, okuma_yap, text)
    assert set(result) == {"amoksisilin", "sefuroksim", "metformin"}, text
    assert all(v == [FindingAction.KURAL_EKSIK] for v in result.values()), text


def _alerji_tum_eylemler(rule_base, okuma_yap, alerjiler, drugs=(("Largopen", 1000, 2),)):
    o = okuma_yap(list(drugs), alerjiler=alerjiler)
    return [b.eylem_kumesi for b in ke.allergy_findings(rule_base, o, _c(rule_base, o))]


# K67: araç alerji metninde olumsuzluk aramaz; tanımadığı her öğe KURAL_EKSIK. Sessiz yanlış negatif yok.
@pytest.mark.parametrize(
    "text",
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
def test_alerji_k67_olumsuz_metin_asla_bulgusuz_degil(rule_base, okuma_yap, text):
    actions = _alerji_tum_eylemler(rule_base, okuma_yap, [text])
    assert actions, text
    assert all(e in ([FindingAction.KONTRENDIKASYON], [FindingAction.KURAL_EKSIK]) for e in actions), (
        text
    )


@pytest.mark.parametrize(
    "text",
    ["alerji yok", "yok", "Alerjisi yoktur", "NKDA", "Hayır", "penisilin alerjisi yok"],
)
def test_alerji_k67_yalniz_olumsuz_ifade_kural_eksik(rule_base, okuma_yap, text):
    assert _alerji_tum_eylemler(rule_base, okuma_yap, [text]) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k67_bos_liste_bulgu_yok(rule_base, okuma_yap):
    assert _alerji_tum_eylemler(rule_base, okuma_yap, []) == []


def test_alerji_k67_alerjen_adi_ve_olumsuz_oge_ikisi_de_islenir(rule_base, okuma_yap):
    # Model K67'ye göre ["penisilin"] yazar; olumsuz öğe gelirse yanında yine tanınan ad işlenir
    assert _alerji_tum_eylemler(rule_base, okuma_yap, ["penisilin", "alerji yok"]) == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KURAL_EKSIK],
    ]


def test_alerji_sinif_arasi_capraz_reaksiyon_eklenmez_penisilin_sefalosporine_degil(
    rule_base, okuma_yap
):
    # Çapraz reaksiyon kaynaksız klinik karar: kullanıcıya soru (rapor)
    o = okuma_yap(alerjiler=["Penisilin"])
    c = [_cozum("Zinnat", ("sefuroksim",), "J01DC02")]
    assert ke.allergy_findings(rule_base, o, c) == []
    o2 = okuma_yap(alerjiler=["Sefalosporin"])
    assert (
        ke.allergy_findings(rule_base, o2, _c(rule_base, okuma_yap([("Largopen", 1000, 2)])))
        == []
    )


def test_alerji_taninmayan_metin_sessiz_gecmez_kural_eksik(rule_base, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2), ("Glifor", 1000, 2)], alerjiler=["Iyot"])
    findings = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert [b.ilaclar for b in findings] == [["amoksisilin"], ["metformin"]]
    assert all(
        b.eylem_kumesi == [FindingAction.KURAL_EKSIK] and "Iyot" in b.kural for b in findings
    )
    assert not any(is_regulatory_finding(b) for b in findings)


def test_alerji_bilinen_etken_baska_ilac_icin_kural_eksik_degil(rule_base, okuma_yap):
    o = okuma_yap([("Glifor", 1000, 2)], alerjiler=["Varfarin"])
    assert ke.allergy_findings(rule_base, o, _c(rule_base, o)) == []


def test_etkilesim_tek_kub_dogrudan_ve_sinif_satiri_farkli_sidet_celiski_degil_agir_alinir(
    rule_base, okuma_yap
):
    from rxlab.contracts.kub import InteractionRule

    rules = []
    for k in rule_base.kub.kurallar:
        if k.etken == "klaritromisin":
            k = k.model_copy(update={"etkilesim": []})
        elif k.etken == "kolsisin":
            ek = InteractionRule(
                ile="klaritromisin", eylem=FindingAction.UYAR, kaynak="sentetik"
            )
            k = k.model_copy(update={"etkilesim": [*k.etkilesim, ek]})
        rules.append(k)
    t = replace(rule_base, kub=rule_base.kub.model_copy(update={"kurallar": rules}))
    c = _c(t, okuma_yap([("Kolsin", 0.5, 2), ("Klacid", 500, 2)]))
    (b,) = ke.interaction_findings(t, c)
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON]
    assert ke.interaction_conflicts(t, c) == []


def test_ek4d_k63_kural_eksik_ve_mevzuat_uyumsuz_ayni_recetede_birlikte_uretilir(
    rule_base, okuma_yap
):
    # Glifor: EK-4/D, I10 ile MEVZUAT_UYUMSUZ; Voltaren: hastalık alanı boş yaprak KURAL_EKSIK (K63)
    from rxlab.tools.rule_checks import ek4d_findings

    o = okuma_yap([("Glifor", 1000, 2), ("Voltaren", 75, 2)], tani_icd10=["I10"])
    b = ek4d_findings(rule_base, o, _c(rule_base, o))
    assert sorted(x.eylem_kumesi[0].value for x in b) == [
        "KURAL_EKSIK",
        "MEVZUAT_UYUMSUZ",
    ]
    assert all(is_regulatory_finding(x) for x in b)


def test_ek4d_birlestir_alternatif_yapraklardan_biri_uygunsa_uygun_yoksa_kural_eksik_once():
    from rxlab.tools.rule_checks import _combine

    assert _combine([FindingAction.MEVZUAT_UYUMSUZ, FindingAction.UYGUN]) is FindingAction.UYGUN
    assert _combine([FindingAction.MEVZUAT_UYUMSUZ, FindingAction.KURAL_EKSIK]) is FindingAction.KURAL_EKSIK
    assert _combine([FindingAction.MEVZUAT_UYUMSUZ]) is FindingAction.MEVZUAT_UYUMSUZ


def test_alerji_bulgusu_mevzuat_degildir(rule_base, okuma_yap):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=["Penisilin"])
    assert not any(
        is_regulatory_finding(b) for b in ke.allergy_findings(rule_base, o, _c(rule_base, o))
    )


def test_ek4e_k67_tuz_atildiktan_sonra_satirla_eslesmeyen_etken_sozcugu_kalirsa_kural_eksik(
    rule_base, okuma_yap
):
    # Ö4: "imipenem monohidrat silastatin sodyum" (CILAPEM): silastatin satırı yok, "Imipenem" KY satırına UYGUN bağlanmaz
    t = _satirli_ek4e(rule_base, ("1", "Imipenem", ["KY"]))
    (b,) = _ek4e(t, okuma_yap([("Cilapem", 500, 3)]))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


def test_ek4e_k67_tuz_atildiktan_sonra_etken_sozcugu_kalirsa_amoksisilin_klavulanat_kural_eksik(
    rule_base, okuma_yap
):
    from rxlab.tools.resolution import Resolution

    t = _satirli_ek4e(rule_base, ("1", "Amoksisilin", ["KY"]))
    c = Resolution(
        "X", ("amoksisilin potasyum klavulanat",), "J01CR02", 0.0, float("inf"), (), ()
    )
    (b,) = ke.ek4e_findings(t, okuma_yap(), [c])
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK]


@pytest.mark.parametrize("text", ["-", "?", "", "  ", "...", "123", "(-)", "+", "!!!"])
def test_alerji_k67_alerjen_adi_icermeyen_oge_kural_eksik_atlanmaz(
    rule_base, okuma_yap, text
):
    o = okuma_yap([("Largopen", 1000, 2)], alerjiler=[text])
    (b,) = ke.allergy_findings(rule_base, o, _c(rule_base, o))
    assert b.eylem_kumesi == [FindingAction.KURAL_EKSIK], repr(text)


@pytest.mark.parametrize("drug", ["Fucidin", "Metrolynx 500"])
def test_ek4e_k67_tuzlari_kombinasyonlari_sozcugu_gurultu_satira_baglanir(
    rule_base, okuma_yap, drug
):
    o = okuma_yap([(drug, 1, 1)])
    (b,) = _ek4e(rule_base, o)
    assert b.eylem_kumesi == [FindingAction.UYGUN], drug


@pytest.mark.parametrize("drug", ["Devapen 400", "Devapen 800", "Fenopen 1.200.000"])
def test_ek4e_k70_form_sozcugu_satir_parantezinde_sayiliysa_satir_8e_baglanir(
    rule_base, okuma_yap, drug
):
    o = okuma_yap([(drug, 1, 1)])
    (b,) = _ek4e(rule_base, o)
    assert (b.kural, b.eylem_kumesi) == ("EK-4/E satır 8", [FindingAction.UYGUN]), drug


def test_ek4e_k70_lipozomal_amfoterisin_satir_9a_baglanir_klasige_degil(
    rule_base, okuma_yap
):
    o = okuma_yap([("Ambisome", 1, 1)])
    (b,) = _ek4e(rule_base, o)
    assert (b.kural, b.eylem_kumesi) == (
        "EK-4/E satır 9",
        [FindingAction.KURAL_EKSIK],
    )  # 10-ANTİFUNGAL satır 9, Klasik satır 1 değil


def test_ek4e_k67_yalniz_tuz_artigi_kismi_eslesme_sayilmaz_heparin_sodyum_bulgu_yok(
    rule_base, okuma_yap
):
    o = okuma_yap([("Biemparin", 1, 1)])
    assert _ek4e(rule_base, o) == []


# --- K71: ilaç dışı alerjen, eşanlam, sınıf üyeliği, NSAİİ ---------------------------------


def _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, drugs):
    o = okuma_yap(alerjiler=[alerji])
    return [
        b.eylem_kumesi
        for b in ke.allergy_findings(rule_base, o, [_cozum(*i) for i in drugs])
    ]


@pytest.mark.parametrize(
    "text",
    ["Lateks", "lateks alerjisi", "Polen", "Polenler", "Ev tozu"],
)  # fmt: skip
def test_alerji_k71_ilac_disi_liste_bulgu_uretmez(rule_base, okuma_yap, text):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, text, [_AMOKSISILIN]) == [], text


@pytest.mark.parametrize(
    "text",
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
    rule_base, okuma_yap, text
):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, text, [_METFORMIN]) == [
        [FindingAction.KURAL_EKSIK]
    ], text


def test_alerji_k71_ilac_disi_ve_ilac_ayri_parcalar_ilac_islenir(rule_base, okuma_yap):
    # "ve" parçalar: lateks sessiz, penisilin KONTRENDIKASYON; başka bulgu çıkmaz (K72)
    assert _alerji_bulgu_eylemleri(
        rule_base, okuma_yap, "Lateks ve penisilin", [_AMOKSISILIN]
    ) == [[FindingAction.KONTRENDIKASYON]]


_ASPIRIN = ("Aspirin", ("asetilsalisilik asit",), "N02BA01")
_VOLTAREN = ("Voltaren", ("diklofenak",), "M01AB05")
_BRUFEN = ("Brufen", ("ibuprofen",), "M01AE01")
_SEFTRIAKSON = ("Rocephin", ("seftriakson",), "J01DD04")
_METAMIZOL = ("Novalgin", ("metamizol",), "N02BB02")


def test_alerji_k71_aspirin_asetilsalisilik_asit_esanlami(rule_base, okuma_yap):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, "Aspirin", [_ASPIRIN]) == [
        [FindingAction.KONTRENDIKASYON]
    ]
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, "Aspirin", [_VOLTAREN]) == [
        [FindingAction.UYAR]
    ]


@pytest.mark.parametrize(
    ("alerji", "drug", "beklenen"),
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
    rule_base, okuma_yap, alerji, drug, beklenen
):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, [drug]) == beklenen


@pytest.mark.parametrize(
    ("alerji", "drug", "beklenen"),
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
    rule_base, okuma_yap, alerji, drug, beklenen
):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, [drug]) == beklenen


# K72: tanınan ama ATC'si belirlenemeyen alerjen sessiz geçmez (gerçek rules/archive/drug_ilaclardb_raw.json)
@pytest.mark.parametrize("alerji", ["sefoperazon", "ketorolak trometamin"])
def test_alerji_k72_atc_siz_taninan_etken_ilac_basina_kural_eksik(
    rule_base, okuma_yap, alerji
):
    actions = _alerji_bulgu_eylemleri(
        rule_base, okuma_yap, alerji, [_SEFUROKSIM, _VOLTAREN]
    )
    assert actions == [[FindingAction.KURAL_EKSIK]] * 2


@pytest.mark.parametrize(
    "alerji",
    [
        "ketorolak trometamin",
        "dietilamin salisilat",
        "klorheksidin glukonat benzidamin hcl",
    ],
)
def test_alerji_k72_veri_bosluklu_nsaii_sessiz_gecmez(rule_base, okuma_yap, alerji):
    # kimlik tablosunda yalnız topikal ATC (M02AA/A01AD): sınıf üyeliği belirlenemez
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, [_VOLTAREN]) == [
        [FindingAction.KURAL_EKSIK]
    ]


# K93: bu etkenlerin sistemik ürünleri (ALGOPET, BI-PROFENID, CYCLADOL) kimlik tablosuna eklendi: sınıf belirlenir
@pytest.mark.parametrize("alerji", ["ketoprofen", "flurbiprofen", "piroksikam"])
def test_alerji_k93_sistemik_urunu_olan_nsaii_alerjisi_voltaren_icin_uyar(
    rule_base, okuma_yap, alerji
):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, [_VOLTAREN]) == [
        [FindingAction.UYAR]
    ]


def test_alerji_k72_aspirin_alerjisi_ilgisiz_ilac_kural_eksik_degil(rule_base, okuma_yap):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, "Aspirin", [_METFORMIN]) == []


def test_alerji_k72_sinif_adi_atc_kumesi_bos_olsa_da_kural_eksik_uretmez(
    rule_base, okuma_yap
):
    assert _alerji_bulgu_eylemleri(rule_base, okuma_yap, "Penisilin", [_SEFUROKSIM]) == []


@pytest.mark.parametrize("alerjen", ["lateks", "polen"])
def test_alerji_k72_ilacin_kub_asiri_duyarlilik_listesi_ilac_disi_atlamadan_once(
    rule_base, okuma_yap, alerjen
):
    rules = [
        k.model_copy(update={"asiri_duyarlilik": [*k.asiri_duyarlilik, alerjen]})
        if k.etken == "amoksisilin" else k
        for k in rule_base.kub.kurallar
    ]  # fmt: skip
    t = replace(rule_base, kub=rule_base.kub.model_copy(update={"kurallar": rules}))
    assert _alerji_bulgu_eylemleri(
        t, okuma_yap, alerjen, [_AMOKSISILIN, _METFORMIN]
    ) == [[FindingAction.KONTRENDIKASYON]]


# K73: gerçek ürün adları ve gerçek kimlik tablosu (rules/archive/drug_ilaclardb_raw.json)
def _gercek_alerji_eylemleri(rule_base, okuma_yap, alerji, drug):
    o = okuma_yap([(drug, 100, 1)], alerjiler=[alerji])
    return [b.eylem_kumesi for b in ke.allergy_findings(rule_base, o, _c(rule_base, o))]


@pytest.mark.parametrize(
    ("alerji", "drug", "beklenen"),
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
    rule_base, okuma_yap, alerji, drug, beklenen
):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, alerji, drug) == beklenen


@pytest.mark.parametrize(
    "ingredient", ["tikagrelor ve asetilsalisilik asit", "asetil salisilik asit"]
)
def test_alerji_k73_aspirin_tanima_yazima_bagli_degil(rule_base, okuma_yap, ingredient):
    assert _alerji_bulgu_eylemleri(
        rule_base, okuma_yap, "Ibuprofen", [("X", (ingredient,), "B01AC30")]
    ) == [[FindingAction.UYAR]]
    assert _alerji_bulgu_eylemleri(
        rule_base, okuma_yap, "Aspirin", [("X", (ingredient,), "B01AC30")]
    ) == [[FindingAction.KONTRENDIKASYON]]


@pytest.mark.parametrize(
    "alerji",
    ["gentamisin", "siprofloksasin", "klotrimazol", "mupirosin", "povidon iyod"],
)
def test_alerji_k73_ailelere_baglanmayan_etken_yalniz_ayni_etken_yakalar(
    rule_base, okuma_yap, alerji
):
    assert (
        _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, [_AMOKSISILIN, _VOLTAREN])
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
    rule_base, okuma_yap, alerji
):
    assert (
        _alerji_bulgu_eylemleri(rule_base, okuma_yap, alerji, [_AMOKSISILIN, _VOLTAREN])
        == [[FindingAction.KURAL_EKSIK]] * 2
    )


@pytest.mark.parametrize(
    ("drug", "beklenen"),
    [
        ("Voltaren", [[FindingAction.UYAR]]),
        ("Aleve", [[FindingAction.KONTRENDIKASYON]]),
    ],
)
def test_alerji_k71_naproksen_gercek_kimlikle_m01a_uyar_ayni_etken_kontrendikasyon(
    rule_base, okuma_yap, drug, beklenen
):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, "Naproksen", drug) == beklenen


def _etken_alerjisi_eylemleri(rule_base, okuma_yap, alerji, ingredient):
    o = okuma_yap([("X", 100, 1)], alerjiler=[alerji])
    c = replace(_c(rule_base, o)[0], etkenler=(ingredient,))
    return [b.eylem_kumesi for b in ke.allergy_findings(rule_base, o, [c])]


@pytest.mark.parametrize(
    ("alerji", "ingredient", "kontrendikasyon_mu"),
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
    rule_base, okuma_yap, alerji, ingredient, kontrendikasyon_mu
):
    actions = _etken_alerjisi_eylemleri(rule_base, okuma_yap, alerji, ingredient)
    assert ([FindingAction.KONTRENDIKASYON] in actions) is kontrendikasyon_mu


# K74: alerjen tuz/ester eki
@pytest.mark.parametrize(
    ("alerji", "drug"),
    [
        ("Diklofenak sodyum", "Voltaren"),
        ("Diklofenak sodyum", "Cataflam"),
        ("Diklofenak potasyum", "Voltaren"),
        ("Diklofenak potasyum", "Cataflam"),
        ("Diklofenak potasyuma alerjisi", "Cataflam"),
    ],
)
def test_alerji_k74_alerjen_tuz_eki_atilir_ayni_etken_kontrendikasyon(
    rule_base, okuma_yap, alerji, drug
):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, alerji, drug) == [
        [FindingAction.KONTRENDIKASYON]
    ]


# K74: NSAİİ çapraz UYAR bileşen etkenin ATC'sine bakar
@pytest.mark.parametrize(
    ("alerji", "drug", "beklenen"),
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
    rule_base, okuma_yap, alerji, drug, beklenen
):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, alerji, drug) == beklenen


# K74: "X ve Y" yalnız bütün parçalar tanınırsa bölünür
@pytest.mark.parametrize(
    "text",
    [
        "Penisilin ve sefalosporin alerjisi yok",
        "Penisilin ve bilinmeyenmadde",
        "Penisilin alerjisi ve alerji yok",
    ],
)
def test_alerji_k74_taninmayan_parcali_ve_ogesi_tamami_kural_eksik(
    rule_base, okuma_yap, text
):
    assert _alerji_tum_eylemler(rule_base, okuma_yap, [text]) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k74_butun_parcalar_taninirsa_iki_sinif_calisir(rule_base, okuma_yap):
    drugs = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _alerji_tum_eylemler(
        rule_base, okuma_yap, ["Penisilin ve sefalosporin"], drugs
    ) == _alerji_tum_eylemler(rule_base, okuma_yap, ["Penisilin", "Sefalosporin"], drugs)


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
    assert ke._is_combination_code(atc) is beklenen


@pytest.mark.parametrize(
    ("drug", "beklenen"),
    [
        (
            "Ekiperta",
            [[FindingAction.KONTRENDIKASYON]],
        ),  # J01DH03; alerjenin tek kodu J01DH51 (kombinasyon)
        ("Aklav", [[FindingAction.KURAL_EKSIK]]),  # sınıf dışı: K73 ilaç başına DEVRET
    ],
)
def test_alerji_k73_alerjen_yalniz_kombinasyon_kodlu_sinif_uyeligi_korunur(
    rule_base, okuma_yap, drug, beklenen
):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, "Imipenem", drug) == beklenen


def test_alerji_k74_butun_parcalar_taninirsa_sabit_beklenen(rule_base, okuma_yap):
    drugs = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _alerji_tum_eylemler(
        rule_base, okuma_yap, ["Penisilin ve sefalosporin"], drugs
    ) == [[FindingAction.KONTRENDIKASYON], [FindingAction.KONTRENDIKASYON]]


@pytest.mark.parametrize("alerji", ["Sodyum", "Magnezyum", "Kalsiyum"])
@pytest.mark.parametrize("drug", ["Voltaren", "Glifor", "Parol", "Largopen"])
def test_alerji_k74_yalniz_tuz_eki_alerjen_rastgele_urunle_eslesmez(
    rule_base, okuma_yap, alerji, drug
):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, alerji, drug) == []


def test_alerji_k74_diklofenak_dietilamin_bugun_kural_eksik(rule_base, okuma_yap):
    # Bugünkü davranış sabitlenir: dietilamin tuz eki listesinde yok.
    assert _gercek_alerji_eylemleri(
        rule_base, okuma_yap, "Diklofenak dietilamin", "Voltaren"
    ) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k74_ibuprofen_alerjisi_parol_bulgu_yok(rule_base, okuma_yap):
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, "Ibuprofen", "Parol") == []


def test_alerji_k74_ibuprofen_alerjisi_flexo_im_m01ag_yoluyla_uyar(rule_base, okuma_yap):
    name = "FLEXO 1 G / 2 ML I.M. ENJEKSIYONLUK COZELTI ICEREN AMPUL (1 AMPUL)"
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, "Ibuprofen", name) == [[FindingAction.UYAR]]


# K75: alerjen kökü metalse tuz eki atılmaz ("demir sülfat" demir sukrozu tutmaz)
@pytest.mark.parametrize(
    ("alerji", "ingredient", "kontrendikasyon_mu"),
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
    rule_base, okuma_yap, alerji, ingredient, kontrendikasyon_mu
):
    actions = _etken_alerjisi_eylemleri(rule_base, okuma_yap, alerji, ingredient)
    assert ([FindingAction.KONTRENDIKASYON] in actions) is kontrendikasyon_mu


@pytest.mark.parametrize("drug", ["Oroferon Depo", "Tardyferon"])
def test_alerji_k75_demir_sulfat_gercek_urunde_kontrendikasyon_vermez(
    rule_base, okuma_yap, drug
):
    # Ürün etkeni "demir ii sulfat"; alerjen "demir sulfat" tanınmıyor: KURAL_EKSIK, sessiz geçiş yok
    assert _gercek_alerji_eylemleri(rule_base, okuma_yap, "Demir sülfat", drug) == [
        [FindingAction.KURAL_EKSIK]
    ]


# K75: virgülle ayrılmış alerji öğesine de K74 bölme kuralı uygulanır
def test_alerji_k75_virgullu_oge_taninmayan_parca_tamami_kural_eksik(rule_base, okuma_yap):
    assert _alerji_tum_eylemler(
        rule_base, okuma_yap, ["Penisilin, sefalosporin alerjisi yok"]
    ) == [[FindingAction.KURAL_EKSIK]]


def test_alerji_k75_virgullu_butun_parcalar_taninirsa_iki_sinif_kontrendikasyon(
    rule_base, okuma_yap
):
    drugs = (("Largopen", 1000, 2), ("Cefaks", 500, 2))
    assert _alerji_tum_eylemler(
        rule_base, okuma_yap, ["Penisilin, sefalosporin"], drugs
    ) == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KONTRENDIKASYON],
    ]


def test_alerji_k75_ayri_liste_ogeleri_degismez(rule_base, okuma_yap):
    assert _alerji_tum_eylemler(rule_base, okuma_yap, ["penisilin", "alerji yok"]) == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KURAL_EKSIK],
    ]
