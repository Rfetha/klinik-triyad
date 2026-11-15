from datetime import date

from rxlab.contracts.drug_correction import DrugCorrectionTable
from rxlab.contracts.drug_identity_raw import DrugIdentityRawTable, Product
from rxlab.contracts.ek4d import Ek4dTable, Node
from rxlab.contracts.ek4d_atc import (
    DrugClassMappingDraft,
    DrugClassRow,
    Ek4dAtcTable,
    Ek4dUnmatchedTable,
)
from rxlab.contracts.table_meta import TableMeta
from rxlab.parsers.match_ek4d import (
    KOK,
    esle,
    etken_esle,
    etken_indeksi,
    ilac_yapraklari,
)

KURAL = KOK / "rules"
UST = TableMeta(
    tablo="x", kaynak="k", kural_surum_tarihi=date(2026, 9, 5), gecerlilik_son=None
)


def _urun(etkenler, atc):
    return Product(
        ad="U",
        ad_normal="u",
        etkenler=etkenler,
        etken_kaynagi="ilaclardb",
        atc=atc,
        barkod=1,
        guc_mg=None,
    )


def _dugum(no, ad, sinif=False, icd=(), hastalik="1"):
    return Node(
        no=no, ad=ad, icd=list(icd), icd_ham=[], yildiz=False,
        yaprak=True, hastalik=hastalik, sinif=sinif,
    )  # fmt: skip


ILAC = DrugIdentityRawTable(
    ust=UST,
    urunler=[
        _urun(["Levofloksasin Hemihidrat"], "J01MA12"),
        _urun(["Biperiden HCl"], "N04AA02"),
        _urun(["Trimetoprim"], "J01EE01"),
        _urun(["Trimetazidin Dihidroklorür"], "C01EB15"),
        _urun(["Digoksin"], "C01AA05"),
        _urun(["Lamotrijin"], "N03AX09"),
    ],
)


def _taslak(**satirlar):
    return DrugClassMappingDraft(
        ust=UST,
        onay_tarihi=None,
        satirlar={
            no: DrugClassRow(ad="a", tur="sinif", atc_onekleri=onek, gerekce="g")
            for no, onek in satirlar.items()
        },
    )


def _ek4d(*dugumler):
    return Ek4dTable(ust=UST, satirlar=[], dugumler=list(dugumler))


def test_etken_esle_tuz_eki_sozcuk_sinirinda_tam_sayilir():
    yontem, atc, adaylar = etken_esle("Levofloksasin", etken_indeksi(ILAC))
    assert (yontem, atc, adaylar) == ("tam", ["J01MA12"], ["levofloksasin hemihidrat"])


def test_etken_esle_yazim_varyanti_turkce_harf_katlanarak_eslesir():
    assert etken_esle("Trimetazidin Dihidroklorür", etken_indeksi(ILAC))[0] == "tam"


def test_etken_esle_tek_aday_alti_harf_oneki_eslesir():
    yontem, atc, _ = etken_esle("Lamotrigin", etken_indeksi(ILAC))
    assert (yontem, atc) == ("onek6", ["N03AX09"])


def test_etken_esle_coklu_aday_eslesmez_adaylari_nedende_sayar():
    # Why: "trimet" hem trimetazidin hem trimetoprim; yanlış pozitif yerine taslağa düşer
    sonuc = etken_esle("Trimetazidin HCl", etken_indeksi(ILAC))
    assert sonuc == "çoklu aday: trimetazidin dihidroklorur, trimetoprim"


def test_etken_esle_ilaclardbde_olmayan_etken_neden_metni_doner():
    assert isinstance(etken_esle("Viomisin", etken_indeksi(ILAC)), str)


def test_etken_esle_bes_harften_kisa_ad_onekle_eslesmez():
    assert etken_esle("Levo", etken_indeksi(ILAC)) == "etken adı çok kısa"


def test_esle_dolu_taslak_satiri_otomatik_eslesmenin_onune_gecer():
    atc, _ = esle(_ek4d(_dugum("1", "Lamotrigin")), ILAC, _taslak(**{"1": ["N03AX"]}))
    assert [(b.yontem, b.atc) for b in atc.baglar] == [("elle", ["N03AX"])]


def test_esle_otomatik_eslesmeyen_dolu_taslak_satiriyla_elle_baglanir():
    ek4d = _ek4d(_dugum("1", "Digoxin", True))
    atc, eslesmeyen = esle(ek4d, ILAC, _taslak(**{"1": ["C01AA05"]}))
    assert [(b.yontem, b.atc) for b in atc.baglar] == [("elle", ["C01AA05"])]
    assert eslesmeyen.eslesmeyenler == []


def test_esle_bos_taslak_satiri_olan_yaprak_gerekceyle_eslesmeyen_olur():
    atc, eslesmeyen = esle(
        _ek4d(_dugum("1", "Faktörler", True)), ILAC, _taslak(**{"1": []})
    )
    assert atc.baglar == []
    assert [(e.no, e.neden) for e in eslesmeyen.eslesmeyenler] == [("1", "g")]


def test_esle_taslakta_olmayan_eslesmeyen_yaprak_nedenini_yazar_hastalik_basligi_yaprak_sayilmaz():
    ek4d = _ek4d(
        _dugum("1", "Viomisin"), _dugum("2", "Tüberküloz", icd=["A15"], hastalik="2")
    )
    assert [d.no for d in ilac_yapraklari(ek4d)] == ["1"]
    _, eslesmeyen = esle(ek4d, ILAC, _taslak())
    assert eslesmeyen.eslesmeyenler[0].neden.startswith("taslak satırı yok")


def test_esle_k66_kendi_icdsi_olan_ilac_yapragi_baglanir_hastalik_yapragi_atlanir():
    # 4.3.3 gibi: yaprağın kendi ICD'si var, hastalık düğümü başka (hastalik != no) → ilaç yaprağı
    ilac_yaprak = _dugum("4.3.3", "Digoksin", icd=["I48"], hastalik="4.3")
    # hastalık yaprağı (hastalik == no): eşleşmezse sessizce atlanır, eşleşmeyen listesine girmez
    hastalik_yaprak = _dugum("8.1.1", "Aplastik anemi", icd=["D61"], hastalik="8.1.1")
    # kendi ICD'si olup etken adıyla eşleşen ilaç yaprağı (ör. 9.2.28 Ustekinumab) bağlanır
    etkenli = _dugum("9.2.28", "Digoksin", icd=["M07.0"], hastalik="9.2.28")
    ek4d = _ek4d(ilac_yaprak, hastalik_yaprak, etkenli)
    assert [d.no for d in ilac_yapraklari(ek4d)] == ["4.3.3"]
    atc, eslesmeyen = esle(ek4d, ILAC, _taslak(**{"4.3.3": ["C01AA"]}))
    assert {b.no for b in atc.baglar} == {"4.3.3", "9.2.28"}
    assert eslesmeyen.eslesmeyenler == []


def test_esle_k66_kendi_hastaligi_olan_yaprak_onek_eslesmesiyle_baglanmaz():
    # "Lamotriginemi" önekle lamotrijine uyar; hastalık adı ilaca bağlanmamalı
    ek4d = _ek4d(_dugum("8.1.9", "Lamotriginemi", icd=["D61"], hastalik="8.1.9"))
    atc, eslesmeyen = esle(ek4d, ILAC, _taslak())
    assert atc.baglar == [] and eslesmeyen.eslesmeyenler == []


def _yukle(model, ad):
    return model.model_validate_json((KURAL / ad).read_text("utf-8"))


def test_kural_dosyalari_ek4d_yapraklarinin_tamamini_kapsar():
    ek4d = _yukle(Ek4dTable, "ek4d.json")
    atc = _yukle(Ek4dAtcTable, "ek4d_atc.json")
    eslesmeyen = _yukle(Ek4dUnmatchedTable, "ek4d_unmatched.json")
    kesin = {d.no for d in ilac_yapraklari(ek4d)}
    islenen = {b.no for b in atc.baglar} | {e.no for e in eslesmeyen.eslesmeyenler}
    assert kesin <= islenen
    # kalan: kendi ICD'si olan, etken adıyla eşleşen yapraklar (hastalık yaprağı mı ilaç mı ayırt edilemeyenler)
    assert all(
        d.icd and d.hastalik == d.no for d in ek4d.dugumler if d.no in islenen - kesin
    )


def test_ek4d_atc_4_1_12_dapagliflozin_a10bk01_icerir_k83():
    baglar = {b.no: b.atc for b in _yukle(Ek4dAtcTable, "ek4d_atc.json").baglar}
    assert "A10BK01" in baglar["4.1.12"]
    assert "A10BK01" not in baglar["4.1.13"]


def test_taslak_onekleri_ilaclardb_atc_kodlarinda_gecer():
    taslak = _yukle(DrugClassMappingDraft, "drug_class_mapping_ek4d.json")
    kodlar = [u.atc for u in _yukle(DrugIdentityRawTable, "archive/drug_ilaclardb_raw.json").urunler]
    # K83: ilaclardb'de olmayan tek etkenli ürünler onaylı elle düzeltmede (K60)
    kodlar += [
        d.atc
        for d in _yukle(DrugCorrectionTable, "archive/drug_ingredient_correction_approved.json").duzeltmeler
    ]
    for no, satir in taslak.satirlar.items():
        for onek in satir.atc_onekleri:
            assert any(k.startswith(onek) for k in kodlar), (no, onek)


def test_sinif_esleme_kullanici_onayli():
    from datetime import date

    assert _yukle(DrugClassMappingDraft, "drug_class_mapping_ek4d.json").onay_tarihi == date(
        2026, 11, 14
    )


def test_esle_kural_dosyalarini_aynen_uretir():
    atc, eslesmeyen = esle(
        _yukle(Ek4dTable, "ek4d.json"),
        _yukle(DrugIdentityRawTable, "archive/drug_ilaclardb_raw.json"),
        _yukle(DrugClassMappingDraft, "drug_class_mapping_ek4d.json"),
    )
    assert atc == _yukle(Ek4dAtcTable, "ek4d_atc.json")
    assert eslesmeyen == _yukle(Ek4dUnmatchedTable, "ek4d_unmatched.json")


def test_eslesmeyenlerin_hepsinin_bos_taslak_satiri_var():
    eslesmeyen = _yukle(Ek4dUnmatchedTable, "ek4d_unmatched.json")
    taslak = _yukle(DrugClassMappingDraft, "drug_class_mapping_ek4d.json")
    assert all(not taslak.satirlar[e.no].atc_onekleri for e in eslesmeyen.eslesmeyenler)
