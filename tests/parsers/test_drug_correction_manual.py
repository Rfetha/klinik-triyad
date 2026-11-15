import json
import re
from datetime import date
from pathlib import Path

from rxlab.contracts.drug_consistency import KubMismatchManualTable
from rxlab.contracts.drug_correction import DrugCorrectionTable
from rxlab.parsers.drug_consistency import classify
from rxlab.tools.rule_base import RuleBase

KURAL = Path(__file__).resolve().parents[2] / "rules"
ONAY = "kullanıcı onayı 2026-11-14 (K73)"
ONAY_K74 = "kullanıcı onayı 2026-11-14 (K74)"
ONAY_K75 = "kullanıcı onayı 2026-11-14 (K75)"
ONAY_K77 = "kullanıcı onayı 2026-11-15"
AYRA_8 = 8699536011424  # KÜB başka ürüne ait: düzeltmeye yazılmaz
K77_SUPHELI = {
    8699546355174: ["dekspantenol", "klorheksidin"],  # BEPANTHEN PLUS
    8699708340475: ["heparin", "allantoin", "soğan özütü"],  # CONTRACTUBEX
    8699559330014: ["lidokain", "tribenosid"],  # PROCTO-GLYVENOL
}
ONAY_K80 = "kullanıcı onayı 2026-11-15 (K80)"
ONAY_K81 = "kullanıcı onayı 2026-11-15 (K81)"
ONAY_K82 = "kullanıcı onayı 2026-11-15 (K82)"
ONAY_K88 = "kullanıcı onayı 2026-11-15 (K88)"
ONAY_K91 = "K91 (kullanıcı onayı, 2026-11-15)"
ONAY_K93 = "K93 (K86): ilaclardb etkeni boş; KÜB "
K93_SAYI = 743  # 752 taslak, 9 OCR bozuk/kesik alıntı yazılmadı
ONAY_K94 = "K94 (K86): ilaclardb etkeni boş; KÜB "
K94_SAYI = 72  # 67 ilaç + 5 aşı; 3 bitkisel/takviye yazılmadı
KUVVET_NOTU = "kuvvet/form farkı: KÜB başlığındaki kuvvet ürünle farklı olabilir"
BOTULINUM = (8684172950008, 8680869372016)  # BOCOUTURE, NABOTA
K88_MEVCUT = 7  # BENPAIN x2, BIOFLEKS DEKSTRAN x2, TANFLEX x2, TANTUM VERDE: önceden tabloda
K88_ORNEK = {
    8680199610277: ["travoprost"],  # TRAVOCOM
    8699569900061: ["tiokonazol", "tinidazol", "lidokain"],  # TRIVAG (KÜB: lidokain baz)
    8699622380106: ["lidokain hidroklorür"],  # LOKALEN
}
K82_IZOKONAZOL = {  # 10 ürün: izokonazol nitrat + diflukortolon valerat; ATC D01AC20 kalır
    8680131752447, 8680760350014, 8680771491065, 8699514350194, 8699525350015,
    8699566355901, 8699569350040, 8699690350094, 8699772350073, 8699792353818,
}  # fmt: skip
DERMO_REST = 8681801350949  # tiokonazol + hidrokortizon asetat
K82 = K82_IZOKONAZOL | {DERMO_REST}
K81_ETKEN = {  # 7 etken düzeltmesi; ATC değişmez
    8699673955049: ["mirikizumab"],  # MISUVYA 100 MG
    8699673765235: ["mirikizumab"],  # MISUVYA 300 MG
    8680199094640: ["bisoprolol fumarat"],  # RIZOPROL
    8699788699043: ["teofilin"],  # BIOFLEKS TEOSEL-200 (dekstroz yazılmaz)
    8699788693041: ["teofilin"],
    8699561340094: ["mikonazol nitrat", "triamsinolon asetonid"],  # EKZE-MANT
    8699525757685: [  # NOROGRIZOVIM (ATC B03BA53 kalır)
        "hidroksokobalamin",
        "piridoksin hidroklorür",
        "tiamin hidroklorür",
        "lidokain hidroklorür",
    ],
}
GLUTAMINE = 8690632990194  # ilaç değil: yazılmaz
K80 = {  # 57 etken düzeltmesi: 51 etken değişir, 6 yalnız yazım normalleştirilir
    8681801561321, 8699586096563, 8699511796056, 8699511796063, 8699514091516,
    8699514091523, 8699514091530, 8699543010274, 8699543010250, 8681689395001,
    8699856712278, 8699525610126, 8680972609160, 8699650772430, 8699650772447,
    8699702611533, 8699844340995, 8699525529695, 8699525529701, 8699522521500,
    8699522521517, 8680741521549, 8680741520306, 8699786092730, 8699822520173,
    8699522967360, 8699512008806, 8699527341523, 8699828760122, 8699525349620,
    8680400770332, 8699514890058, 8697637691750, 8699676790883, 8699676790890,
    8699844751012, 8699819251127, 8699606693482, 8699606693499, 8699606693505,
    8699606693512, 8699844750961, 8683280337367, 8683280337381, 8699636790380,
    8680614140112, 8699828691150, 8699828691167, 8699828691174, 8699828691181,
    8699540170308, 8699540170407, 8699540170506, 8681735790095, 8698760090014,
    8681801010928, 8681308261007,
}  # fmt: skip
K80_YAZILMAYAN = {  # K81 (7) ve K82 (11) etken düzeltmeleri çıkarıldı
    8699717150126,  # NEOVEN (K75'te çıkarıldı)
    8690632990194,  # RESOURCE GLUTAMINE (ilaç değil)
    8699541350013, 8699541380010,  # PREDNOL (belirsiz)
    8699536011424,  # AYRA 8 (K77 kuralı: düzeltmeye yazılmaz)
}  # fmt: skip
K80_ETKEN = {
    8699636790380: ["infliximab"],
    8680614140112: ["infliximab"],
    8680400770332: ["Sennozid A", "b Kalsiyum"],
    8681801010928: ["Sennozid A", "b Kalsiyum"],
}
NEOVEN = 8699717150126
ASPIRIN_500 = 8699546010011
BIOFLEKS_DEKSTRAN = {8699788694178, 8699788698220}
NOROGRIZOVIM = 8699525757685
ESTER_ON_ILAC = {  # K73: (b) → (a), ester/ön-ilaç adı yanlış
    8699874080359, 8699844772536, 8699828090908, 8699828090915, 8699606866688,
    8683280337084, 8680400771155, 8699828750345, 8699693150059, 8699693150127,
}  # fmt: skip
# K73'te siniflandir tutarlı bulmadığı için yazılamayan 5 ürün; K74 ad/sınıf eşlemeleriyle yazıldı
K73_YAZILAMAYAN = {
    8699606866688,  # FOSEMAZON
    8699828090908, 8699828090915,  # MOFECEPT
    8699680030173, 8699680030197,  # DOPADEX SR
}  # fmt: skip
TENORETIC = {8699514096788, 8699786090224, 8699514096764, 8699786090217}
ETOFENAMAT_IM = {  # EFAMAT, DOLINE-IM, ETOFAST, ETOVER, FLEXO, RESTAFEN, RHEUMON IM
    8699525756275, 8699772750439, 8699587753472, 8681085010621,
    8699566755107, 8699844750480, 8698856750167,
}  # fmt: skip
ATC_DEGISEN = TENORETIC | {
    8699844192785,
    8699508270088,
    8699508270095,
    8681308771117,
    8681308771100,
}
# KARBIDOZ, IECILLINE x2, ELREXFIO x2
GRUP_KODU = {  # BROKSIN, CANEPHRON, MAGNEZINC, ZINOMAG, TELMODIP PLUS x2, MESIGYNA (NEOVEN K75'te çıkarıldı)
    8699772570525, 8680952381918, 8699591010363, 8680150090018,
    8697927014498, 8697927014528, 8699546959334,
}  # fmt: skip
TOPLU_ONAY = {  # ilaclardb, KÜB 5.1 ve WHO aynı ATC'yi taşıyan 29 ürün
    8699543030579, 8680131758296, 8699591190034, 8699591570423, 8699525704054, 8699772020044,
    8680881023545, 8680881023569, 8697927024367, 8697927024343, 8680150570121, 8699546085767,
    8699514095422, 8699578653873, 8682897260020, 8699772040080, 8681801570866, 8681801570873,
    8683873408054, 8699593083013, 8684269940035, 8699828140030, 8699749140010, 8683280337374,
    8680400771186, 8680952380997, 8699540091436, 8699788694178, 8699788698220,
}  # fmt: skip


def _duzeltme() -> DrugCorrectionTable:
    return DrugCorrectionTable.model_validate_json(
        (KURAL / "archive" / "drug_ingredient_correction_approved.json").read_text(encoding="utf-8")
    )


def _kimlik() -> dict[int, dict]:
    products = json.loads((KURAL / "archive" / "drug_ilaclardb_raw.json").read_text(encoding="utf-8"))[
        "urunler"
    ]
    return {u["barkod"]: u for u in products}


def _gercek_etken_hatalari():
    manual = KubMismatchManualTable.model_validate_json(
        (KURAL / "archive" / "drug_kub_mismatch_approved.json").read_text(encoding="utf-8")
    )
    return [k for k in manual.kararlar if k.sinif == "gercek_etken_hatasi"]


def test_ilac_duzeltme_elle_k77_65_kayit_kub_alintili_atc_ayni_ayra_yok():
    identity = _kimlik()
    k77 = {
        d.barkod: d
        for d in _duzeltme().duzeltmeler
        if ONAY_K77 in d.gerekce
        and ONAY_K80 not in d.gerekce
        and ONAY_K81 not in d.gerekce
        and ONAY_K82 not in d.gerekce
        and ONAY_K88 not in d.gerekce
        and ONAY_K91 not in d.gerekce
        and ONAY_K93 not in d.gerekce
        and ONAY_K94 not in d.gerekce
    }
    assert len(k77) == 65
    assert len(_duzeltme().duzeltmeler) == 297 + 65 + len(K80) + len(K81_ETKEN) + len(
        K82
    ) + (44 - K88_MEVCUT) + len(BOTULINUM) + K93_SAYI + K94_SAYI
    assert AYRA_8 not in {d.barkod for d in _duzeltme().duzeltmeler}
    assert not any("bekliyor" in d.gerekce for d in k77.values())
    assert all(
        ".txt" in d.gerekce and d.atc == identity[b]["atc"] for b, d in k77.items()
    )
    assert {b: k77[b].etkenler for b in K77_SUPHELI} == K77_SUPHELI


def test_ilac_duzeltme_elle_onay_tarihi_ve_barkod_tekil():
    t = _duzeltme()
    barcodes = [d.barkod for d in t.duzeltmeler]
    assert t.onay_tarihi == date(2026, 11, 14)
    assert len(barcodes) == len(set(barcodes))


def test_ilac_duzeltme_elle_her_kayit_k73_ya_da_k74_ya_da_k81_onayi_tasir():
    t = _duzeltme()
    assert all(
        ONAY in d.gerekce
        or ONAY_K74 in d.gerekce
        or ONAY_K75 in d.gerekce
        or ONAY_K77 in d.gerekce
        or ONAY_K80 in d.gerekce
        or ONAY_K81 in d.gerekce
        or ONAY_K82 in d.gerekce
        or ONAY_K88 in d.gerekce
        or ONAY_K91 in d.gerekce
        or ONAY_K93 in d.gerekce
        or ONAY_K94 in d.gerekce
        for d in t.duzeltmeler
    )


def test_ilac_kub_farkli_elle_ester_on_ilac_on_urun_gercek_etken_hatasi():
    manual = KubMismatchManualTable.model_validate_json(
        (KURAL / "archive" / "drug_kub_mismatch_approved.json").read_text(encoding="utf-8")
    )
    chosen = [k for k in manual.kararlar if k.barkod in ESTER_ON_ILAC]
    assert len(chosen) == 10
    assert all(k.sinif == "gercek_etken_hatasi" for k in chosen)
    assert all("K73: ester/ön-ilaç adı yanlış" in k.gerekce for k in chosen)
    assert len(_gercek_etken_hatalari()) == 55


def test_ilac_duzeltme_elle_gercek_etken_hatalari_kub_alintili_ve_who_ile_tutarli():
    who = json.loads((KURAL / "atc_who.json").read_text(encoding="utf-8"))["adlar"]
    correction = {d.barkod: d for d in _duzeltme().duzeltmeler}
    assert {k.barkod for k in _gercek_etken_hatalari()} <= correction.keys()
    for k in _gercek_etken_hatalari():
        d = correction[k.barkod]
        assert ".txt" in d.gerekce and k.kub_etkin_madde_satiri in d.gerekce
        assert classify(d.etkenler, who[d.atc])[0] == "tutarli", d.ad


def test_ilac_duzeltme_elle_yazilamayan_bes_urun_k74_ile_kub_etkeniyle_yazildi():
    correction = {d.barkod: d for d in _duzeltme().duzeltmeler}
    assert K73_YAZILAMAYAN <= correction.keys()
    assert all(ONAY_K74 in correction[b].gerekce for b in K73_YAZILAMAYAN)
    assert {b: correction[b].etkenler for b in K73_YAZILAMAYAN} == {
        8699606866688: ["fosaprepitant"],
        8699828090908: ["mikofenolat mofetil"],
        8699828090915: ["mikofenolat mofetil"],
        8699680030173: ["levodopa", "karbidopa"],
        8699680030197: ["levodopa", "karbidopa"],
    }


def test_ilac_duzeltme_elle_atc_yalniz_k74_kararlarinda_degisir():
    identity = _kimlik()
    degisen = {
        d.barkod for d in _duzeltme().duzeltmeler if d.atc != identity[d.barkod]["atc"]
    }
    assert degisen == ATC_DEGISEN


def test_ilac_duzeltme_elle_k74_atc_kararlari():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    assert {d[b].atc for b in TENORETIC} == {"C07CB03"}
    assert d[8699844192785].atc == "B05XA02"
    assert {d[b].atc for b in (8699508270088, 8699508270095)} == {"J01CE01"}
    for b in (8681308771117, 8681308771100):
        assert (d[b].atc, d[b].etkenler) == ("L01FX32", ["elranatamab"])
    assert all(ONAY_K74 in d[b].gerekce for b in ATC_DEGISEN)


def test_ilac_duzeltme_elle_etofenamat_im_iki_atc_tasir_ve_atc_who_adini_bulur():
    who = json.loads((KURAL / "atc_who.json").read_text(encoding="utf-8"))["adlar"]
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    assert all(
        (d[b].atc, d[b].ek_atc, d[b].etkenler) == ("M01AG", ["M02AA06"], ["etofenamat"])
        for b in ETOFENAMAT_IM
    )
    assert all(ONAY_K74 in d[b].gerekce for b in ETOFENAMAT_IM)
    assert who["M02AA06"] == "etofenamate"
    # ilaclardb'de M01AG taşıyan etofenamat ürünlerinin hepsi kapsanır
    identity = _kimlik()
    assert ETOFENAMAT_IM == {
        b
        for b, u in identity.items()
        if u["atc"] == "M01AG" and u["etkenler"] == ["Etofenamat"]
    }


def test_ilac_duzeltme_elle_grup_kodlari_kabul_edilir_ve_isaretlenir():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    assert {b for b, x in d.items() if x.grup_kodu} == GRUP_KODU
    for b in GRUP_KODU:
        assert d[b].atc == identity[b]["atc"] and len(d[b].atc) < 7
        assert ONAY_K74 in d[b].gerekce


def test_ilac_duzeltme_elle_toplu_onay_29_urun_ilaclardb_atc_ve_etkeniyle_yazildi():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    assert len(TOPLU_ONAY) == 29 and TOPLU_ONAY <= d.keys()
    levodropropizin = {
        8680150570121,
        8699591570423,
    }  # "A/ B" birleşik adı iki etkene ayrıldı
    for b in TOPLU_ONAY - levodropropizin - BIOFLEKS_DEKSTRAN:
        assert (d[b].atc, d[b].etkenler) == (identity[b]["atc"], identity[b]["etkenler"])
    for b in levodropropizin:
        assert d[b].etkenler == ["Levodropropizin", "Klorfeniramin Maleat"]
    for b in TOPLU_ONAY:
        assert d[b].atc == identity[b]["atc"]
        assert ONAY_K74 in d[b].gerekce and not d[b].grup_kodu


def test_ilac_duzeltme_elle_etken_adlari_temiz():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    ingredients = {x.barkod: x.etkenler for x in d.values()}
    tum = [e for es in ingredients.values() for e in es]
    assert not [e for e in tum if "  " in e or e != e.strip()]
    assert not [e for e in tum if "propiyonat" in e.lower()]
    assert not [e for e in tum if re.search(r"\.h | ve | - |/", e)]
    assert ingredients[8699514344421] == [
        "lidokain hidroklorür",
        "Hidroksipolietoksidodekan 600",
        "Kamomil tentürü",
    ]
    assert ingredients[8699760610233] == ["Dekstran 70", "hipromelloz"]
    assert all(
        "betametazon dipropionat" in ingredients[b] for b in (8680400771155, 8683280337084)
    )
    assert all(
        ONAY_K74 in d[b].gerekce for b in (8699514344421, 8699760610233, 8680400771155)
    )


def test_ilac_duzeltme_elle_titcksiz_tutarsiz_urunler_yazilmadi_onaysiz_kalir():
    t = json.loads((KURAL / "archive" / "drug_consistency_audit.json").read_text(encoding="utf-8"))
    correction = {d.barkod for d in _duzeltme().duzeltmeler}
    # K73: TİTCK kaydı olmayan ya da yalnız marka eşlemeli ürünler KÜB indirmesi bitene kadar tutarsız kalır
    titcksiz = {u["barkod"] for u in t["tutarsiz"] if u["titck_adim"] in ("", "marka")}
    # K80: KÜB alıntısı ve kullanıcı onayıyla yazılan 57 kayıt bu kuralın dışındadır
    assert titcksiz and not titcksiz & correction - K80 - K81_ETKEN.keys() - K82
    assert not K73_YAZILAMAYAN & {u["barkod"] for u in t["tutarsiz"]} - correction


def test_ilac_duzeltme_elle_taban_onaysiz_tutarsiz_kapisi_yazilanlari_disarida_birakir():
    ornek = KURAL.parent / "schemas" / "examples"
    rule_base = RuleBase.load(
        KURAL,
        ornek / "kub.metformin.json",
        ornek / "drug_class_ingredients.example.json",
        KURAL.parent / "data" / "drug_identity.json",
    )
    tutarsiz = {u.barkod for u in rule_base.ilac.urunler if u.sinif == "tutarsiz"}
    onaysiz = {b for b in tutarsiz if rule_base.is_unapproved_inconsistent(b)}
    yazilan = {d.barkod for d in _duzeltme().duzeltmeler}
    assert onaysiz == tutarsiz - yazilan
    assert 8699786092730 not in onaysiz  # Forziga: K80 ile KÜB alıntısıyla yazıldı
    assert NOROGRIZOVIM not in onaysiz  # K81: etkenler yazıldı
    assert not (
        onaysiz
        & (
            TOPLU_ONAY
            | ATC_DEGISEN
            | ETOFENAMAT_IM
            | K73_YAZILAMAYAN
            | K80
            | K81_ETKEN.keys()
            | K82
        )
    )


def test_ilac_duzeltme_elle_sozlesme_ek_alanlari_varsayilan_bos():
    d = _duzeltme().duzeltmeler[0]
    assert d.ek_atc == [] and d.grup_kodu is False


def test_ilac_duzeltme_elle_aspirin_500_etkeni_titck_ve_kub_alintisiyla_yazildi():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}[ASPIRIN_500]
    assert (d.atc, d.etkenler) == ("N02BA01", ["asetilsalisilik asit"])
    assert ONAY_K75 in d.gerekce
    assert "Etkin madde: 500 mg asetilsalisilik asit" in d.gerekce
    assert "ASPİRİN 500 MG TABLET" in d.gerekce and "ASETİLSALİSİLİK ASİT" in d.gerekce


def test_ilac_duzeltme_elle_bifleks_dekstran_etkeni_kub_dekstran_ve_dekstroz():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    for b in BIOFLEKS_DEKSTRAN:
        assert d[b].etkenler == ["Dekstran", "Dekstroz"]
        assert d[b].atc == "B05AA05"
        assert ONAY_K75 in d[b].gerekce and ONAY_K74 in d[b].gerekce
        assert "Dekstroz monohidrat: 5 g" in d[b].gerekce


def test_ilac_duzeltme_elle_neoven_onayli_kayitta_yok_gercek_etkeni_kub_indirmesinden_sonra_sorulur():
    # NEOVEN tutarlılık tablosunda "denetlenmedi" (ATC 5 karakter), "tutarsiz" değil: kapı onu işaretlemez
    assert NEOVEN not in {d.barkod for d in _duzeltme().duzeltmeler}
    ornek = KURAL.parent / "schemas" / "examples"
    rule_base = RuleBase.load(
        KURAL,
        ornek / "kub.metformin.json",
        ornek / "drug_class_ingredients.example.json",
        KURAL.parent / "data" / "drug_identity.json",
    )
    assert rule_base.correction(NEOVEN) is None


def test_ilac_duzeltme_elle_k80_57_kayit_onayli_atc_ayni_yazilmayanlar_tabloda_yok():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    assert {b for b, x in d.items() if ONAY_K80 in x.gerekce} == K80 and len(K80) == 57
    assert not K80_YAZILMAYAN & d.keys()
    assert not any("bekliyor" in d[b].gerekce for b in K80)
    assert all(d[b].atc == identity[b]["atc"] for b in K80)
    # kaynak biçimi: KÜB alıntısı (.txt) ya da yalnız TİTCK dayanağı (NEOFLEKS: KÜB yok)
    assert all(".txt" in d[b].gerekce or "TİTCK" in d[b].gerekce for b in K80)
    assert (
        "KÜB yok" in d[8697637691750].gerekce and ".txt" not in d[8697637691750].gerekce
    )
    assert {b: d[b].etkenler for b in K80_ETKEN} == K80_ETKEN


def test_ilac_duzeltme_elle_k80_novoseven_gerekcesi_kendi_kub_yok_demez():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    for b in (8699676790883, 8699676790890):
        assert "KÜB'ü yok" not in d[b].gerekce and "kendi" not in d[b].gerekce


def test_ilac_duzeltme_elle_k81_7_etken_duzeltmesi_atc_ayni_kaynakli_glutamine_yok():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    k81 = {b for b, x in d.items() if ONAY_K81 in x.gerekce}
    assert k81 == K81_ETKEN.keys()
    assert {b: d[b].etkenler for b in K81_ETKEN} == K81_ETKEN
    assert all(d[b].atc == identity[b]["atc"] for b in K81_ETKEN)
    ikincil = K81_ETKEN.keys() - {NOROGRIZOVIM}  # NOROGRIZOVIM yerel KÜB alıntılı
    assert all("TİTCK KÜB satırı bulunamadı" in d[b].gerekce for b in ikincil)
    assert all("https://" in d[b].gerekce for b in K81_ETKEN)
    assert GLUTAMINE not in d
    # NOROGRIZOVIM: yerel KÜB alıntısı, ATC B03BA53 kalır, KÜB'deki A11EA gerekçede
    n = d[NOROGRIZOVIM]
    assert n.atc == "B03BA53" and "A11EA" in n.gerekce
    assert "b-komp-vit_7bf13f5387106cb3.txt" in n.gerekce


def test_ilac_duzeltme_elle_k82_11_d01ac20_etken_duzeltmesi_atc_ayni_kub_alintili():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    assert {b for b, x in d.items() if ONAY_K82 in x.gerekce} == K82
    assert all(d[b].atc == identity[b]["atc"] == "D01AC20" for b in K82)
    assert all(
        d[b].etkenler == ["izokonazol nitrat", "diflukortolon valerat"]
        for b in K82_IZOKONAZOL
    )
    assert d[DERMO_REST].etkenler == ["tiokonazol", "hidrokortizon asetat"]
    assert all(".txt" in d[b].gerekce and "Etkin madde" in d[b].gerekce for b in K82)
    assert not any("bekliyor" in d[b].gerekce for b in K82)
    assert 8699561340094 in d and ONAY_K81 in d[8699561340094].gerekce  # EKZE-MANT K81


def test_ilac_duzeltme_elle_k88_37_yeni_kayit_kub_alintili_atc_ayni_klogel_a_yok():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    k88 = {b for b, x in d.items() if ONAY_K88 in x.gerekce}
    assert len(k88) == 44 - K88_MEVCUT
    assert all(d[b].atc == identity[b]["atc"] for b in k88)
    assert all(".txt" in d[b].gerekce and "K88" in d[b].gerekce for b in k88)
    assert 8680881155192 not in d  # KLOGEL-A 75/75: DOĞRULANAMADI
    assert {b: d[b].etkenler for b in K88_ORNEK} == K88_ORNEK
    deposilin = [x for x in d.values() if x.ad.startswith("DEPOSILIN")]
    assert len(deposilin) == 2
    assert all(x.etkenler == ["benzatin benzilpenisilin"] for x in deposilin)


def test_ilac_duzeltme_elle_k91_botulinum_etken_adi_kub_satirindan_atc_ayni():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    for b in BOTULINUM:
        assert d[b].etkenler == ["Botulinum toksini tip A"]
        assert d[b].atc == identity[b]["atc"] == "M03AX01"
        assert ONAY_K91 in d[b].gerekce
        assert "Etkin madde: Botulinum toksini" in d[b].gerekce


def test_ilac_duzeltme_elle_k93_743_kayit_etkeni_bos_urun_kub_alintili_atc_ayni():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    k93 = {b: x for b, x in d.items() if ONAY_K93 in x.gerekce}
    assert len(k93) == K93_SAYI
    assert all(
        identity[b]["etkenler"] == [] and x.atc == identity[b]["atc"] and x.etkenler
        for b, x in k93.items()
    )
    assert all(
        ".txt: \"" in x.gerekce and "; kullanıcı onayı 2026-11-15" in x.gerekce
        for x in k93.values()
    )
    assert d[8681308091246].etkenler == ["sultamisilin tosilat"]  # DUOCID
    assert d[8680133000478].etkenler == ["lidokain", "prilokain"]  # LPKAIN
    assert d[8680199041835].etkenler == ["dorzolamid hidroklorür", "timolol maleat"]
    assert "Etkin maddeler:" in d[8680199041835].gerekce  # KÜB dosyasındaki etiket


def test_ilac_duzeltme_elle_k93_kardes_153_kuvvet_form_notlu_klobetazol_tuzsuz():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    kuvvet_notlu = [
        x for x in d.values() if ONAY_K93 in x.gerekce and "kuvvet/form farkı" in x.gerekce
    ]
    assert len(kuvvet_notlu) == 152  # 153 kardeş riski, AMETIK (OCR) yazılmadı
    klobetazol = [x for x in d.values() if ONAY_K93 in x.gerekce and "klobetazol" in " ".join(x.etkenler)]
    assert len(klobetazol) == 12  # 10 propiyonat + 2 propionat (+ "merhem" etkeni atıldı)
    assert all(x.etkenler == ["klobetazol"] and x.atc == "D07AD01" for x in klobetazol)
    assert {8680760350076, 8699522386307, 8699522490738, 8699580310047} <= d.keys()


def test_ilac_duzeltme_elle_k93_etkenlerde_form_sozcugu_yok():
    k93 = [x for x in _duzeltme().duzeltmeler if ONAY_K93 in x.gerekce]
    form = {"merhem", "krem", "tablet"}
    assert not [x.barkod for x in k93 for e in x.etkenler if e in form]


def test_ilac_duzeltme_elle_k94_72_kayit_etkeni_bos_kanit_disi_kub_alintili_atc_ayni():
    d = {x.barkod: x for x in _duzeltme().duzeltmeler}
    identity = _kimlik()
    k94 = {b: x for b, x in d.items() if ONAY_K94 in x.gerekce}
    assert len(k94) == K94_SAYI
    assert all(
        identity[b]["etkenler"] == [] and x.atc == identity[b]["atc"] and x.etkenler
        for b, x in k94.items()
    )
    assert all(
        ".txt: \"" in x.gerekce and "; kullanıcı onayı 2026-11-15" in x.gerekce
        for x in k94.values()
    )
    form = {"merhem", "krem", "tablet", "çözelti", "flakon", "jel"}
    assert not [b for b, x in k94.items() for e in x.etkenler if e in form]
    assert d[8680150570169].etkenler[:2] == ["vitamin A palmitat", "vitamin D3 (kolekalsiferol)"]
    assert len(d[8680150570169].etkenler) == 8  # BERAVIT; KÜB yazımı "Pridoksin"
    assert "pridoksin hidroklorür" in d[8680150570169].etkenler
    assert d[8681429550363].etkenler == [  # FEIBA
        "insan plazma proteini (faktör VIII inhibitör by-pass aktivitesine sahip)"
    ]
    assert d[8681308961211].atc == "J07AL02"  # PREVENAR 20: KÜB serotip listesi
    assert d[8681308961211].etkenler[0].startswith("pnömokokal polisakkarid (serotip 1,")
    assert d[8681308277435].etkenler == ["etanersept"]  # ENBREL: KÜB "Etanersept"
    assert d[8681428951420].etkenler == ["etanercept"]  # ERELZI: KÜB "Etanercept"
    assert "methiyonin" in d[8681413880667].etkenler  # NUTRINEAL: KÜB yazımı
    assert d[8681807005409].etkenler == ["insan albümini"]
    kuvvet_notlu = {b for b, x in k94.items() if KUVVET_NOTU in x.gerekce}
    assert kuvvet_notlu == {8681807005416, 8681624980248, 8681624980125, 8681429550141}
