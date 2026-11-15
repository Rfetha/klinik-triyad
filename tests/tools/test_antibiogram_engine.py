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
from rxlab.tools.antibiogram_engine import antibiogram_findings
from rxlab.tools.tool_output import run_tools
from rxlab.verifier import decide

CIPRO = ("Siprofloksasin", 500, 2)
NITRO = ("Nitrofurantoin", 100, 2)


def _kultur(*results, ingredient="E. coli"):
    """sonuclar: (antibiyotik, S/I/R ya da None, mic ya da None)."""
    return [
        CultureResult(
            etken=ingredient,
            numune="idrar",
            antibiyogram=[
                AntibiogramResult(antibiyotik=a, sonuc=s, mic=m)
                for a, s, m in results
            ],
        )
    ]


def _calistir_motor(rule_base, okuma_yap, drugs, culture):
    reading = okuma_yap(drugs, kultur=culture)
    resolutions = [c for c in _cozumler(rule_base, reading)]
    return antibiogram_findings(rule_base, reading, resolutions)


def _cozumler(rule_base, reading):
    from rxlab.tools.identity import IdentityResolver

    resolver = IdentityResolver(rule_base)
    return [resolver.resolve(i) for i in reading.ilaclar]


def test_antibiyogram_kultur_yok_yorum_ve_bulgu_yok(rule_base, okuma_yap):
    assert _calistir_motor(rule_base, okuma_yap, [CIPRO], None) == ([], [])


def test_antibiyogram_direncli_r_kontrendikasyon(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "R", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert [(y.kategori, y.kaynak) for y in yorumlar] == [("R", "kultur")]
    assert [b.eylem_kumesi for b in findings] == [[FindingAction.KONTRENDIKASYON]]
    assert findings[0].kontrol is CheckType.ANTIBIYOGRAM


def test_antibiyogram_i_kategorisi_doz_siniri_bulgusu_karar_doz_duzelt(
    rule_base, okuma_yap
):
    # Zincir kilidi: bulgu tarafında DOZ_SINIRI, doğrulayıcıda DOZ_DÜZELT (tez: I → DOZ_DÜZELT)
    _, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO], _kultur(("siprofloksasin", "I", None))
    )
    assert [b.eylem_kumesi for b in findings] == [[FindingAction.DOZ_SINIRI]]
    assert decide(findings).etiket is DecisionLabel.DOZ_DUZELT


def test_antibiyogram_en_dar_ilac_s_bulgu_yok(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [NITRO],
        _kultur(("siprofloksasin", "R", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert findings == []
    assert [(y.antibiyotik, y.kategori, y.daha_dar_duyarli) for y in yorumlar] == [
        ("nitrofurantoin", "S", [])
    ]


def test_antibiyogram_s_ve_daha_dar_da_s_uyar_de_eskalasyon(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "S", None), ("nitrofurantoin", "S", None)),
    )  # fmt: skip
    assert yorumlar[0].daha_dar_duyarli == ["nitrofurantoin"]
    assert [b.eylem_kumesi for b in findings] == [[FindingAction.UYAR]]


def test_antibiyogram_s_ve_daha_dar_r_bulgu_yok(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "S", None), ("nitrofurantoin", "R", None)),
    )  # fmt: skip
    assert yorumlar[0].daha_dar_duyarli == [] and findings == []


def test_antibiyogram_kulturde_yok_test_edilmedi_ve_belirsiz_kume(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO], _kultur(("nitrofurantoin", "S", None))
    )
    assert [(y.kategori, y.kaynak) for y in yorumlar] == [(None, "test_edilmedi")]
    (b,) = findings
    assert b.eylem_kumesi == [FindingAction.KONTRENDIKASYON, FindingAction.DOZ_SINIRI, FindingAction.UYAR]
    assert b.eksik_alanlar == ["kultur"]
    assert decide(findings).etiket is DecisionLabel.SOR


def test_antibiyogram_yalniz_mic_eucast_siniriyla_s(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [NITRO], _kultur(("nitrofurantoin", None, 32.0))
    )
    (y,) = yorumlar
    assert (y.kategori, y.kaynak, y.mic, y.s_en_fazla, y.r_den_buyuk) == (
        "S", "mic", 32.0, 64.0, 64.0,
    )  # fmt: skip
    assert findings == []


def test_antibiyogram_yalniz_mic_sinirin_ustu_r_kontrendikasyon(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [NITRO], _kultur(("nitrofurantoin", None, 128.0))
    )
    assert yorumlar[0].kategori == "R"
    assert [b.eylem_kumesi for b in findings] == [[FindingAction.KONTRENDIKASYON]]


def test_antibiyogram_yazili_kategori_mic_ten_ustundur(rule_base, okuma_yap):
    yorumlar, _ = _calistir_motor(
        rule_base, okuma_yap, [NITRO], _kultur(("nitrofurantoin", "S", 128.0))
    )
    assert (yorumlar[0].kategori, yorumlar[0].kaynak) == ("S", "kultur")


def test_antibiyogram_beklenen_direnc_kulturde_s_yazsa_da_r(rule_base, okuma_yap):
    # EUCAST ERP v1.2: Proteus mirabilis nitrofurantoine doğal dirençli
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [NITRO],
        _kultur(("nitrofurantoin", "S", None), ingredient="Proteus mirabilis"),
    )  # fmt: skip
    assert [(y.kategori, y.kaynak) for y in yorumlar] == [("R", "beklenen_direnc")]
    assert [b.eylem_kumesi for b in findings] == [[FindingAction.KONTRENDIKASYON]]


def test_antibiyogram_bilinmeyen_etken_yazili_kategoriyle_calisir(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "R", None), ingredient="Citrobacter freundii"),
    )  # fmt: skip
    assert yorumlar[0].etken == "Citrobacter freundii"
    # KURAL_EKSIK: etken tabloda tanımlı değil, doğal direnç/UYAR denetlenemedi
    assert [b.eylem_kumesi for b in findings] == [
        [FindingAction.KONTRENDIKASYON],
        [FindingAction.KURAL_EKSIK],
    ]


def test_antibiyogram_antibiyotik_olmayan_ilac_yok_sayilir(rule_base, okuma_yap):
    assert _calistir_motor(
        rule_base, okuma_yap, [("Glifor", 1000, 2)], _kultur(("siprofloksasin", "R", None))
    ) == ([], [])


def test_calistir_kulturlu_okuma_yorumlari_ve_kaynaklari_doldurur(rule_base, okuma_yap):
    o = okuma_yap(
        [CIPRO], kultur=_kultur(("siprofloksasin", "R", None)),
        recete_tarihi=date(2026, 11, 1),
    )  # fmt: skip
    c = run_tools(o, rule_base)
    assert [y.kategori for y in c.eucast_yorumlari] == ["R"]
    assert {"eucast", "eucast_ad_esleme", "spektrum_tablosu", "beklenen_direnc"} <= {
        u.tablo for u in c.kural_surumleri
    }


def test_calistir_eucast_gecerlilik_sonrasi_recete_kapsam_disi_yalniz_kulturluyse(
    rule_base, okuma_yap
):
    # Güncel tabloda geçerlilik sonu boş (K52); biten tablo fikstür olarak yerelde kurulur
    upper = rule_base.eucast.ust.model_copy(update={"gecerlilik_son": date(2026, 12, 31)})
    rule_base = replace(rule_base, eucast=rule_base.eucast.model_copy(update={"ust": upper}))
    culture = _kultur(("siprofloksasin", "R", None))
    kulturlu = run_tools(
        okuma_yap([CIPRO], kultur=culture, recete_tarihi=date(2027, 1, 1)), rule_base
    )
    kultursuz = run_tools(okuma_yap([CIPRO], recete_tarihi=date(2027, 1, 1)), rule_base)
    scope = lambda c: [b.kural for b in c.bulgular if b.kontrol is CheckType.KAPSAM]
    assert any("eucast" in k for k in scope(kulturlu))
    assert not any("eucast" in k for k in scope(kultursuz))


# --- inceleme düzeltmeleri (fail-open kapatıldı) ---
@pytest.mark.parametrize("order", [("S", "R"), ("R", "S"), ("S", "I"), ("I", "S")])
def test_antibiyogram_yinelenen_satir_en_kotu_kategori_kazanir(rule_base, okuma_yap, order):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(*[("siprofloksasin", k, None) for k in order]),
    )  # fmt: skip
    worst = "R" if "R" in order else "I"
    assert yorumlar[0].kategori == worst
    assert [b.eylem_kumesi for b in findings] == [
        [FindingAction.KONTRENDIKASYON if worst == "R" else FindingAction.DOZ_SINIRI]
    ]


@pytest.mark.parametrize(
    "drug, ab, mic",
    [
        (("Amikozit", 500, 1), "amikacin", 4.0),  # sistemik satır parantezli (ECOFF)
        (CIPRO, "siprofloksasin", 0.25),  # menenjit satırı farklı kategori verir
    ],
)
def test_antibiyogram_mic_belirsiz_satir_kategori_cikarilmaz_endikasyon_sorulur(
    rule_base, okuma_yap, drug, ab, mic
):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [drug], _kultur((ab, None, mic))
    )
    assert [(y.kategori, y.kaynak, y.mic) for y in yorumlar] == [
        (None, "test_edilmedi", mic)
    ]
    (b,) = findings
    assert b.eksik_alanlar == ["endikasyon"]
    assert decide(findings).etiket is DecisionLabel.SOR


def _rule_missing(findings):
    return [b for b in findings if b.eylem_kumesi == [FindingAction.KURAL_EKSIK]]


def test_antibiyogram_etken_taninmiyor_kural_eksik_bulgusu_de_uretilir(
    rule_base, okuma_yap
):
    _, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", "S", None), ingredient="Citrobacter freundii"),
    )  # fmt: skip
    assert len(_rule_missing(findings)) == 1
    assert decide(findings).etiket is DecisionLabel.DEVRET


def test_antibiyogram_tanimli_etken_kural_eksik_uretmez(rule_base, okuma_yap):
    _, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO], _kultur(("siprofloksasin", "R", None))
    )
    assert _rule_missing(findings) == []


def test_antibiyogram_antibiyotik_eslemede_yok_kulturluyse_kural_eksik(
    rule_base, okuma_yap
):
    # J01CE02 (fenoksimetilpenisilin) eucast_ad_esleme'de yok
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [("Fenopen", 1200000, 2)], _kultur(("siprofloksasin", "R", None))
    )  # fmt: skip
    assert yorumlar == [] and len(_rule_missing(findings)) == 1


def test_antibiyogram_antibiyotik_eslemede_yok_kultursuzse_bulgu_yok(rule_base, okuma_yap):
    assert _calistir_motor(rule_base, okuma_yap, [("Fenopen", 1200000, 2)], None) == (
        [],
        [],
    )


@pytest.mark.parametrize(
    "drug, ab, belirsiz_mic",
    [(CIPRO, "siprofloksasin", 0.25), (("Amikozit", 500, 1), "amikacin", 4.0)],
)
@pytest.mark.parametrize("exact", ["S", "I"])
def test_antibiyogram_kesin_s_ya_da_i_ile_belirsiz_mic_satiri_sor_endikasyon(
    rule_base, okuma_yap, drug, ab, belirsiz_mic, exact
):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [drug], _kultur((ab, exact, None), (ab, None, belirsiz_mic))
    )
    assert [(y.kategori, y.kaynak, y.mic) for y in yorumlar] == [
        (None, "test_edilmedi", belirsiz_mic)
    ]
    assert [b.eksik_alanlar for b in findings] == [["endikasyon"]]
    assert decide(findings).etiket is DecisionLabel.SOR


def test_antibiyogram_kesin_r_ile_belirsiz_mic_satiri_r_kalir(rule_base, okuma_yap):
    yorumlar, findings = _calistir_motor(
        rule_base, okuma_yap, [CIPRO],
        _kultur(("siprofloksasin", None, 0.25), ("siprofloksasin", "R", None)),
    )  # fmt: skip
    assert yorumlar[0].kategori == "R"
    assert [b.eylem_kumesi for b in findings] == [[FindingAction.KONTRENDIKASYON]]
