"""Antibiyogram motoru (Kart 1.2.i, K40): kültür S/I/R ya da MIC → EUCAST yorumu ve bulgu.

Etken adı farkı yok: tez satırları gerçek kimlik tablosuyla çözülür (siprofloksasin J01MA02,
nitrofurantoin J01XE01). EUCAST v16.1 Enterobacterales: nitrofurantoin E. coli S ≤ 64, R > 64
(xlsx satır 151, kaynaktan doğrulandı).
"""

from dataclasses import replace
from datetime import date

import pytest

from rxlab.contracts.enums import CheckType, DecisionLabel, FindingAction
from rxlab.contracts.reading import AntibiogramResult, CultureResult
from rxlab.tools.antibiogram_engine import antibiyogram_bulgulari
from rxlab.tools.tool_output import calistir
from rxlab.verifier import karar_ver

CIPRO = ("Siprofloksasin", 500, 2)
NITRO = ("Nitrofurantoin", 100, 2)


def _kultur(*sonuclar, etken="E. coli"):
    """sonuclar: (antibiyotik, S/I/R ya da None, mic ya da None)."""
    return [
        CultureResult(
            etken=etken,
            numune="idrar",
            antibiyogram=[
                AntibiogramResult(antibiyotik=a, sonuc=s, mic=m)
                for a, s, m in sonuclar
            ],
        )
    ]


def _calistir_motor(taban, okuma_yap, ilaclar, kultur):
    okuma = okuma_yap(ilaclar, kultur=kultur)
    cozumler = [c for c in _cozumler(taban, okuma)]
    return antibiyogram_bulgulari(taban, okuma, cozumler)


def _cozumler(taban, okuma):
    from rxlab.tools.identity import KimlikCozucu

    cozucu = KimlikCozucu(taban)
    return [cozucu.coz(i) for i in okuma.ilaclar]


def test_antibiyogram_kultur_yok_yorum_ve_bulgu_yok(taban, okuma_yap):
    assert _calistir_motor(taban, okuma_yap, [CIPRO], None) == ([], [])


def test_antibiyogram_direncli_r_kontrendikasyon(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "R", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert [(y.kategori, y.kaynak) for y in yorumlar] == [("R", "kultur")]
    assert [b.eylem_kumesi for b in bulgular] == [[FindingAction.KONTRENDIKASYON]]
    assert bulgular[0].kontrol is CheckType.ANTIBIYOGRAM


def test_antibiyogram_i_kategorisi_doz_siniri_bulgusu_karar_doz_duzelt(
    taban, okuma_yap
):
    # Zincir kilidi: bulgu tarafında DOZ_SINIRI, doğrulayıcıda DOZ_DÜZELT (tez: I → DOZ_DÜZELT)
    _, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO], _kultur(("siprofloksasin", "I", None))
    )
    assert [b.eylem_kumesi for b in bulgular] == [[FindingAction.DOZ_SINIRI]]
    assert karar_ver(bulgular).etiket is DecisionLabel.DOZ_DUZELT


def test_antibiyogram_en_dar_ilac_s_bulgu_yok(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [NITRO],
        _kultur(("siprofloksasin", "R", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert bulgular == []
    assert [(y.antibiyotik, y.kategori, y.daha_dar_duyarli) for y in yorumlar] == [
        ("nitrofurantoin", "S", [])
    ]


def test_antibiyogram_s_ve_daha_dar_da_s_uyar_de_eskalasyon(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "S", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert yorumlar[0].daha_dar_duyarli == ["nitrofurantoin"]
    assert [b.eylem_kumesi for b in bulgular] == [[FindingAction.UYAR]]


def test_antibiyogram_s_ve_daha_dar_r_bulgu_yok(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "S", None), ("nitrofurantoin", "R", None)),
    )  # fmt: skip
    assert yorumlar[0].daha_dar_duyarli == [] and bulgular == []


def test_antibiyogram_kulturde_yok_test_edilmedi_ve_belirsiz_kume(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO], _kultur(("nitrofurantoin", "S", None))
    )
    assert [(y.kategori, y.kaynak) for y in yorumlar] == [(None, "test_edilmedi")]
    (b,) = bulgular
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON, FindingAction.DOZ_SINIRI, FindingAction.UYAR]
    assert b.eksik_alanlar == ["kultur"]
    assert karar_ver(bulgular).etiket is DecisionLabel.SOR


def test_antibiyogram_yalniz_mic_eucast_siniriyla_s(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [NITRO], _kultur(("nitrofurantoin", None, 32.0))
    )
    (y,) = yorumlar
    assert (y.kategori, y.kaynak, y.mic, y.s_en_fazla, y.r_den_buyuk) == (
        "S", "mic", 32.0, 64.0, 64.0,
    )  # fmt: skip
    assert bulgular == []


def test_antibiyogram_yalniz_mic_sinirin_ustu_r_kontrendikasyon(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [NITRO], _kultur(("nitrofurantoin", None, 128.0))
    )
    assert yorumlar[0].kategori == "R"
    assert [b.eylem_kumesi for b in bulgular] == [[FindingAction.KONTRENDIKASYON]]


def test_antibiyogram_yazili_kategori_mic_ten_ustundur(taban, okuma_yap):
    yorumlar, _ = _calistir_motor(
        taban, okuma_yap, [NITRO], _kultur(("nitrofurantoin", "S", 128.0))
    )
    assert (yorumlar[0].kategori, yorumlar[0].kaynak) == ("S", "kultur")


def test_antibiyogram_beklenen_direnc_kulturde_s_yazsa_da_r(taban, okuma_yap):
    # EUCAST ERP v1.2: Proteus mirabilis nitrofurantoine doğal dirençli
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [NITRO],
        _kultur(("nitrofurantoin", "S", None), etken="Proteus mirabilis"),
    )  # fmt: skip
    assert [(y.kategori, y.kaynak) for y in yorumlar] == [("R", "beklenen_direnc")]
    assert [b.eylem_kumesi for b in bulgular] == [[FindingAction.KONTRENDIKASYON]]


def test_antibiyogram_bilinmeyen_etken_yazili_kategoriyle_calisir(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "R", None), etken="Citrobacter freundii"),
    )  # fmt: skip
    assert yorumlar[0].etken == "Citrobacter freundii"
    # KURAL_EKSIK: etken tabloda tanımlı değil, doğal direnç/UYAR denetlenemedi
    assert [b.eylem_kumesi for b in bulgular] == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KURAL_EKSIK],
    ]


def test_antibiyogram_antibiyotik_olmayan_ilac_yok_sayilir(taban, okuma_yap):
    assert _calistir_motor(
        taban, okuma_yap, [("Glifor", 1000, 2)], _kultur(("siprofloksasin", "R", None))
    ) == ([], [])


def test_calistir_kulturlu_okuma_yorumlari_ve_kaynaklari_doldurur(taban, okuma_yap):
    o = okuma_yap(
        [CIPRO], kultur=_kultur(("siprofloksasin", "R", None)),
        recete_tarihi=date(2026, 11, 1),
    )  # fmt: skip
    c = calistir(o, taban)
    assert [y.kategori for y in c.eucast_yorumlari] == ["R"]
    assert {"eucast", "eucast_ad_esleme", "spektrum_tablosu", "beklenen_direnc"} <= {
        u.tablo for u in c.kural_surumleri
    }


def test_calistir_eucast_gecerlilik_sonrasi_recete_kapsam_disi_yalniz_kulturluyse(
    taban, okuma_yap
):
    # Güncel tabloda geçerlilik sonu boş (K52); biten tablo fikstür olarak yerelde kurulur
    ust = taban.eucast.ust.model_copy(update={"gecerlilik_son": date(2026, 12, 31)})
    taban = replace(taban, eucast=taban.eucast.model_copy(update={"ust": ust}))
    kultur = _kultur(("siprofloksasin", "R", None))
    kulturlu = calistir(
        okuma_yap([CIPRO], kultur=kultur, recete_tarihi=date(2027, 1, 1)), taban
    )
    kultursuz = calistir(okuma_yap([CIPRO], recete_tarihi=date(2027, 1, 1)), taban)
    kapsam = lambda c: [b.kural for b in c.bulgular if b.kontrol is CheckType.KAPSAM]
    assert any("eucast" in k for k in kapsam(kulturlu))
    assert not any("eucast" in k for k in kapsam(kultursuz))


# --- inceleme düzeltmeleri (fail-open kapatıldı) ---
@pytest.mark.parametrize("sira", [("S", "R"), ("R", "S"), ("S", "I"), ("I", "S")])
def test_antibiyogram_yinelenen_satir_en_kotu_kategori_kazanir(taban, okuma_yap, sira):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(*[("siprofloksasin", k, None) for k in sira]),
    )  # fmt: skip
    en_kotu = "R" if "R" in sira else "I"
    assert yorumlar[0].kategori == en_kotu
    assert [b.eylem_kumesi for b in bulgular] == [
        [FindingAction.KONTRENDIKASYON if en_kotu == "R" else FindingAction.DOZ_SINIRI]
    ]


@pytest.mark.parametrize(
    "ilac, ab, mic",
    [
        (("Amikozit", 500, 1), "amikacin", 4.0),  # sistemik satır parantezli (ECOFF)
        (CIPRO, "siprofloksasin", 0.25),  # menenjit satırı farklı kategori verir
    ],
)
def test_antibiyogram_mic_belirsiz_satir_kategori_cikarilmaz_endikasyon_sorulur(
    taban, okuma_yap, ilac, ab, mic
):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [ilac], _kultur((ab, None, mic))
    )
    assert [(y.kategori, y.kaynak, y.mic) for y in yorumlar] == [
        (None, "test_edilmedi", mic)
    ]
    (b,) = bulgular
    assert b.eksik_alanlar == ["endikasyon"]
    assert karar_ver(bulgular).etiket is DecisionLabel.SOR


def _kural_eksik(bulgular):
    return [b for b in bulgular if b.eylem_kumesi == [FindingAction.KURAL_EKSIK]]


def test_antibiyogram_etken_taninmiyor_kural_eksik_bulgusu_de_uretilir(
    taban, okuma_yap
):
    _, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "S", None), etken="Citrobacter freundii"),
    )  # fmt: skip
    assert len(_kural_eksik(bulgular)) == 1
    assert karar_ver(bulgular).etiket is DecisionLabel.DEVRET


def test_antibiyogram_tanimli_etken_kural_eksik_uretmez(taban, okuma_yap):
    _, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO], _kultur(("siprofloksasin", "R", None))
    )
    assert _kural_eksik(bulgular) == []


def test_antibiyogram_antibiyotik_eslemede_yok_kulturluyse_kural_eksik(
    taban, okuma_yap
):
    # J01CE02 (fenoksimetilpenisilin) eucast_ad_esleme'de yok
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [("Fenopen", 1200000, 2)], _kultur(("siprofloksasin", "R", None))
    )  # fmt: skip
    assert yorumlar == [] and len(_kural_eksik(bulgular)) == 1


def test_antibiyogram_antibiyotik_eslemede_yok_kultursuzse_bulgu_yok(taban, okuma_yap):
    assert _calistir_motor(taban, okuma_yap, [("Fenopen", 1200000, 2)], None) == (
        [],
        [],
    )


@pytest.mark.parametrize(
    "ilac, ab, belirsiz_mic",
    [(CIPRO, "siprofloksasin", 0.25), (("Amikozit", 500, 1), "amikacin", 4.0)],
)
@pytest.mark.parametrize("kesin", ["S", "I"])
def test_antibiyogram_kesin_s_ya_da_i_ile_belirsiz_mic_satiri_sor_endikasyon(
    taban, okuma_yap, ilac, ab, belirsiz_mic, kesin
):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [ilac], _kultur((ab, kesin, None), (ab, None, belirsiz_mic))
    )
    assert [(y.kategori, y.kaynak, y.mic) for y in yorumlar] == [
        (None, "test_edilmedi", belirsiz_mic)
    ]
    assert [b.eksik_alanlar for b in bulgular] == [["endikasyon"]]
    assert karar_ver(bulgular).etiket is DecisionLabel.SOR


def test_antibiyogram_kesin_r_ile_belirsiz_mic_satiri_r_kalir(taban, okuma_yap):
    yorumlar, bulgular = _calistir_motor(
        taban, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", None, 0.25), ("siprofloksasin", "R", None)),
    )  # fmt: skip
    assert yorumlar[0].kategori == "R"
    assert [b.eylem_kumesi for b in bulgular] == [[FindingAction.KONTRENDIKASYON]]
