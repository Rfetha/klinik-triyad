import json
from pathlib import Path

from rxlab.contracts.drug_class_ingredients import DrugClassIngredientTable
from rxlab.contracts.kub import KubTable
from rxlab.contracts.validate import errors
from rxlab.text import normalize_ad

FIKSTUR = Path(__file__).resolve().parents[1] / "fixtures" / "kub"


def _belge(ad):
    return json.loads((FIKSTUR / ad).read_text(encoding="utf-8"))


def test_kub_fikstur_sema_ve_modelden_gecer():
    belge = _belge("kub_fixture.json")
    assert errors("kub", belge) == []
    KubTable.model_validate(belge)


def test_sinif_etken_fikstur_sema_ve_modelden_gecer():
    belge = _belge("drug_class_ingredient_fixture.json")
    assert errors("drug_class_ingredients", belge) == []
    DrugClassIngredientTable.model_validate(belge)


def test_kub_fikstur_her_kuralin_kaynagi_dolu():
    assert all(k["kaynak"].strip() for k in _belge("kub_fixture.json")["kurallar"])


def test_kub_fikstur_ornek_amacli_kurallar_readmede_listeli():
    readme = (FIKSTUR / "README.md").read_text(encoding="utf-8")
    ornek = [
        k["etken"]
        for k in _belge("kub_fixture.json")["kurallar"]
        if k["kaynak"].startswith("örnek amaçlı")
    ]
    assert ornek and all(e in readme for e in ornek)


def test_kub_fikstur_spironolakton_kaynagi_ornek_amaclidir():
    kural = next(
        k
        for k in _belge("kub_fixture.json")["kurallar"]
        if k["etken"] == "spironolakton"
    )
    assert kural["kaynak"].startswith("örnek amaçlı")


def test_kub_fikstur_gabapentin_bantlari_tablo2_ile_ayni():
    kural = next(
        k for k in _belge("kub_fixture.json")["kurallar"] if k["etken"] == "gabapentin"
    )
    assert [(b["alt"], b["ust"], b["maks_mg_gun"]) for b in kural["bantlar"]] == [
        (None, 15, 300), (15, 30, 600), (30, 50, 900), (50, 80, 1800),
    ]  # fmt: skip


def test_taban_fikstur_yuklenir(taban):
    assert {"metformin", "gabapentin", "diklofenak"} <= set(taban.kub_etkenleri())


def test_kub_fikstur_sinif_anahtarlari_ve_basvurulari_normalize_ad_ile_ayni():
    # Why: normalize_ad rakamları atar ("cyp3a4" → "cyp a"); üreten ve arayan aynı fonksiyon olmalı.
    siniflar = _belge("drug_class_ingredient_fixture.json")["siniflar"]
    kub = _belge("kub_fixture.json")["kurallar"]
    basvurular = {
        e["ile"]
        for k in kub
        for e in k["etkilesim"]
        if e["ile"] in siniflar or e["ile"] not in {x["etken"] for x in kub}
    }
    basvurular |= {a for k in kub for a in k["asiri_duyarlilik"]}
    for ad in [*siniflar, *basvurular]:
        assert normalize_ad(ad) == ad
