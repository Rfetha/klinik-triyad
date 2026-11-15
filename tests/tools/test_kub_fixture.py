import json
from pathlib import Path

from rxlab.contracts.drug_class_ingredients import DrugClassIngredientTable
from rxlab.contracts.kub import KubTable
from rxlab.contracts.validate import errors
from rxlab.text import normalize_name

FIKSTUR = Path(__file__).resolve().parents[1] / "fixtures" / "kub"


def _document(name):
    return json.loads((FIKSTUR / name).read_text(encoding="utf-8"))


def test_kub_fikstur_sema_ve_modelden_gecer():
    document = _document("kub_fixture.json")
    assert errors("kub", document) == []
    KubTable.model_validate(document)


def test_sinif_etken_fikstur_sema_ve_modelden_gecer():
    document = _document("drug_class_ingredient_fixture.json")
    assert errors("drug_class_ingredients", document) == []
    DrugClassIngredientTable.model_validate(document)


def test_kub_fikstur_her_kuralin_kaynagi_dolu():
    assert all(k["kaynak"].strip() for k in _document("kub_fixture.json")["kurallar"])


def test_kub_fikstur_ornek_amacli_kurallar_readmede_listeli():
    readme = (FIKSTUR / "README.md").read_text(encoding="utf-8")
    ornek = [
        k["etken"]
        for k in _document("kub_fixture.json")["kurallar"]
        if k["kaynak"].startswith("örnek amaçlı")
    ]
    assert ornek and all(e in readme for e in ornek)


def test_kub_fikstur_spironolakton_kaynagi_ornek_amaclidir():
    rule = next(
        k
        for k in _document("kub_fixture.json")["kurallar"]
        if k["etken"] == "spironolakton"
    )
    assert rule["kaynak"].startswith("örnek amaçlı")


def test_kub_fikstur_gabapentin_bantlari_tablo2_ile_ayni():
    rule = next(
        k for k in _document("kub_fixture.json")["kurallar"] if k["etken"] == "gabapentin"
    )
    assert [(b["alt"], b["ust"], b["maks_mg_gun"]) for b in rule["bantlar"]] == [
        (None, 15, 300), (15, 30, 600), (30, 50, 900), (50, 80, 1800),
    ]  # fmt: skip


def test_taban_fikstur_yuklenir(rule_base):
    assert {"metformin", "gabapentin", "diklofenak"} <= set(rule_base.kub_ingredients())


def test_kub_fikstur_sinif_anahtarlari_ve_basvurulari_normalize_ad_ile_ayni():
    # Why: normalize_name rakamları atar ("cyp3a4" → "cyp a"); üreten ve arayan aynı fonksiyon olmalı.
    siniflar = _document("drug_class_ingredient_fixture.json")["siniflar"]
    kub = _document("kub_fixture.json")["kurallar"]
    basvurular = {
        e["ile"]
        for k in kub
        for e in k["etkilesim"]
        if e["ile"] in siniflar or e["ile"] not in {x["etken"] for x in kub}
    }
    basvurular |= {a for k in kub for a in k["asiri_duyarlilik"]}
    for name in [*siniflar, *basvurular]:
        assert normalize_name(name) == name
