import json
import re
from datetime import date
from pathlib import Path

from rxlab.contracts.drug_consistency import KubMismatchManualTable
from rxlab.contracts.drug_correction import DrugCorrectionTable
from rxlab.parsers.drug_consistency import classify
from rxlab.tools.rule_base import RuleBase

RULE = Path(__file__).resolve().parents[2] / "rules"
APPROVAL = "kullanıcı onayı 2026-11-14 (K73)"
APPROVAL_K74 = "kullanıcı onayı 2026-11-14 (K74)"
APPROVAL_K75 = "kullanıcı onayı 2026-11-14 (K75)"
APPROVAL_K77 = "kullanıcı onayı 2026-11-15"
AYRA_8 = 8699536011424  # KÜB başka ürüne ait: düzeltmeye yazılmaz
K77_SUSPICIOUS = {
    8699546355174: ["dekspantenol", "klorheksidin"],  # BEPANTHEN PLUS
    8699708340475: ["heparin", "allantoin", "soğan özütü"],  # CONTRACTUBEX
    8699559330014: ["lidokain", "tribenosid"],  # PROCTO-GLYVENOL
}
APPROVAL_K80 = "kullanıcı onayı 2026-11-15 (K80)"
APPROVAL_K81 = "kullanıcı onayı 2026-11-15 (K81)"
APPROVAL_K82 = "kullanıcı onayı 2026-11-15 (K82)"
APPROVAL_K88 = "kullanıcı onayı 2026-11-15 (K88)"
APPROVAL_K91 = "K91 (kullanıcı onayı, 2026-11-15)"
APPROVAL_K93 = "K93 (K86): ilaclardb etkeni boş; KÜB "
K93_COUNT = 743  # 752 taslak, 9 OCR bozuk/kesik alıntı yazılmadı
APPROVAL_K94 = "K94 (K86): ilaclardb etkeni boş; KÜB "
K94_COUNT = 72  # 67 ilaç + 5 aşı; 3 bitkisel/takviye yazılmadı
STRENGTH_NOTE = "kuvvet/form farkı: KÜB başlığındaki kuvvet ürünle farklı olabilir"
BOTULINUM = (8684172950008, 8680869372016)  # BOCOUTURE, NABOTA
K88_EXISTING = (
    7  # BENPAIN x2, BIOFLEKS DEKSTRAN x2, TANFLEX x2, TANTUM VERDE: önceden tabloda
)
K88_EXAMPLE = {
    8680199610277: ["travoprost"],  # TRAVOCOM
    8699569900061: [
        "tiokonazol",
        "tinidazol",
        "lidokain",
    ],  # TRIVAG (KÜB: lidokain baz)
    8699622380106: ["lidokain hidroklorür"],  # LOKALEN
}
K82_ISOCONAZOLE = {  # 10 ürün: izokonazol nitrat + diflukortolon valerat; ATC D01AC20 kalır
    8680131752447, 8680760350014, 8680771491065, 8699514350194, 8699525350015,
    8699566355901, 8699569350040, 8699690350094, 8699772350073, 8699792353818,
}  # fmt: skip
DERMO_REST = 8681801350949  # tiokonazol + hidrokortizon asetat
K82 = K82_ISOCONAZOLE | {DERMO_REST}
K81_INGREDIENT = {  # 7 etken düzeltmesi; ATC değişmez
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
K80_UNWRITTEN = {  # K81 (7) ve K82 (11) etken düzeltmeleri çıkarıldı
    8699717150126,  # NEOVEN (K75'te çıkarıldı)
    8690632990194,  # RESOURCE GLUTAMINE (ilaç değil)
    8699541350013, 8699541380010,  # PREDNOL (belirsiz)
    8699536011424,  # AYRA 8 (K77 kuralı: düzeltmeye yazılmaz)
}  # fmt: skip
K80_INGREDIENT = {
    8699636790380: ["infliximab"],
    8680614140112: ["infliximab"],
    8680400770332: ["Sennozid A", "b Kalsiyum"],
    8681801010928: ["Sennozid A", "b Kalsiyum"],
}
NEOVEN = 8699717150126
ASPIRIN_500 = 8699546010011
BIOFLEKS_DEXTRAN = {8699788694178, 8699788698220}
NOROGRIZOVIM = 8699525757685
ESTER_PRODRUG = {  # K73: (b) → (a), ester/ön-ilaç adı yanlış
    8699874080359, 8699844772536, 8699828090908, 8699828090915, 8699606866688,
    8683280337084, 8680400771155, 8699828750345, 8699693150059, 8699693150127,
}  # fmt: skip
# K73'te siniflandir tutarlı bulmadığı için yazılamayan 5 ürün; K74 ad/sınıf eşlemeleriyle yazıldı
K73_UNWRITABLE = {
    8699606866688,  # FOSEMAZON
    8699828090908, 8699828090915,  # MOFECEPT
    8699680030173, 8699680030197,  # DOPADEX SR
}  # fmt: skip
TENORETIC = {8699514096788, 8699786090224, 8699514096764, 8699786090217}
ETOFENAMATE_IM = {  # EFAMAT, DOLINE-IM, ETOFAST, ETOVER, FLEXO, RESTAFEN, RHEUMON IM
    8699525756275, 8699772750439, 8699587753472, 8681085010621,
    8699566755107, 8699844750480, 8698856750167,
}  # fmt: skip
ATC_CHANGED = TENORETIC | {
    8699844192785,
    8699508270088,
    8699508270095,
    8681308771117,
    8681308771100,
}
# KARBIDOZ, IECILLINE x2, ELREXFIO x2
GROUP_CODE = {  # BROKSIN, CANEPHRON, MAGNEZINC, ZINOMAG, TELMODIP PLUS x2, MESIGYNA (NEOVEN K75'te çıkarıldı)
    8699772570525, 8680952381918, 8699591010363, 8680150090018,
    8697927014498, 8697927014528, 8699546959334,
}  # fmt: skip
BULK_APPROVAL = {  # ilaclardb, KÜB 5.1 ve WHO aynı ATC'yi taşıyan 29 ürün
    8699543030579, 8680131758296, 8699591190034, 8699591570423, 8699525704054, 8699772020044,
    8680881023545, 8680881023569, 8697927024367, 8697927024343, 8680150570121, 8699546085767,
    8699514095422, 8699578653873, 8682897260020, 8699772040080, 8681801570866, 8681801570873,
    8683873408054, 8699593083013, 8684269940035, 8699828140030, 8699749140010, 8683280337374,
    8680400771186, 8680952380997, 8699540091436, 8699788694178, 8699788698220,
}  # fmt: skip


def _correction() -> DrugCorrectionTable:
    return DrugCorrectionTable.model_validate_json(
        (RULE / "archive" / "drug_ingredient_correction_approved.json").read_text(
            encoding="utf-8"
        )
    )


def _identity() -> dict[int, dict]:
    products = json.loads(
        (RULE / "archive" / "drug_ilaclardb_raw.json").read_text(encoding="utf-8")
    )["urunler"]
    return {u["barkod"]: u for u in products}


def _genuine_ingredient_errors():
    manual = KubMismatchManualTable.model_validate_json(
        (RULE / "archive" / "drug_kub_mismatch_approved.json").read_text(
            encoding="utf-8"
        )
    )
    return [k for k in manual.kararlar if k.sinif == "gercek_etken_hatasi"]


def test_drug_correction_manual_k77_65_records_kub_quoted_atc_same_ayra_absent():
    identity = _identity()
    k77 = {
        d.barkod: d
        for d in _correction().duzeltmeler
        if APPROVAL_K77 in d.gerekce
        and APPROVAL_K80 not in d.gerekce
        and APPROVAL_K81 not in d.gerekce
        and APPROVAL_K82 not in d.gerekce
        and APPROVAL_K88 not in d.gerekce
        and APPROVAL_K91 not in d.gerekce
        and APPROVAL_K93 not in d.gerekce
        and APPROVAL_K94 not in d.gerekce
    }
    assert len(k77) == 65
    assert (
        len(_correction().duzeltmeler)
        == 297
        + 65
        + len(K80)
        + len(K81_INGREDIENT)
        + len(K82)
        + (44 - K88_EXISTING)
        + len(BOTULINUM)
        + K93_COUNT
        + K94_COUNT
    )
    assert AYRA_8 not in {d.barkod for d in _correction().duzeltmeler}
    assert not any("bekliyor" in d.gerekce for d in k77.values())
    assert all(
        ".txt" in d.gerekce and d.atc == identity[b]["atc"] for b, d in k77.items()
    )
    assert {b: k77[b].etkenler for b in K77_SUSPICIOUS} == K77_SUSPICIOUS


def test_drug_correction_manual_approval_date_and_barcode_unique():
    t = _correction()
    barcodes = [d.barkod for d in t.duzeltmeler]
    assert t.onay_tarihi == date(2026, 11, 14)
    assert len(barcodes) == len(set(barcodes))


def test_drug_correction_manual_every_record_carries_k73_or_k74_or_k81_approval():
    t = _correction()
    assert all(
        APPROVAL in d.gerekce
        or APPROVAL_K74 in d.gerekce
        or APPROVAL_K75 in d.gerekce
        or APPROVAL_K77 in d.gerekce
        or APPROVAL_K80 in d.gerekce
        or APPROVAL_K81 in d.gerekce
        or APPROVAL_K82 in d.gerekce
        or APPROVAL_K88 in d.gerekce
        or APPROVAL_K91 in d.gerekce
        or APPROVAL_K93 in d.gerekce
        or APPROVAL_K94 in d.gerekce
        for d in t.duzeltmeler
    )


def test_drug_kub_mismatch_manual_ester_prodrug_ten_products_genuine_ingredient_error():
    manual = KubMismatchManualTable.model_validate_json(
        (RULE / "archive" / "drug_kub_mismatch_approved.json").read_text(
            encoding="utf-8"
        )
    )
    chosen = [k for k in manual.kararlar if k.barkod in ESTER_PRODRUG]
    assert len(chosen) == 10
    assert all(k.sinif == "gercek_etken_hatasi" for k in chosen)
    assert all("K73: ester/ön-ilaç adı yanlış" in k.gerekce for k in chosen)
    assert len(_genuine_ingredient_errors()) == 55


def test_drug_correction_manual_genuine_ingredient_errors_kub_quoted_and_consistent_with_who():
    who = json.loads((RULE / "atc_who.json").read_text(encoding="utf-8"))["adlar"]
    correction = {d.barkod: d for d in _correction().duzeltmeler}
    assert {k.barkod for k in _genuine_ingredient_errors()} <= correction.keys()
    for k in _genuine_ingredient_errors():
        d = correction[k.barkod]
        assert ".txt" in d.gerekce and k.kub_etkin_madde_satiri in d.gerekce
        assert classify(d.etkenler, who[d.atc])[0] == "tutarli", d.ad


def test_drug_correction_manual_five_unwritable_products_written_with_k74_kub_ingredient():
    correction = {d.barkod: d for d in _correction().duzeltmeler}
    assert K73_UNWRITABLE <= correction.keys()
    assert all(APPROVAL_K74 in correction[b].gerekce for b in K73_UNWRITABLE)
    assert {b: correction[b].etkenler for b in K73_UNWRITABLE} == {
        8699606866688: ["fosaprepitant"],
        8699828090908: ["mikofenolat mofetil"],
        8699828090915: ["mikofenolat mofetil"],
        8699680030173: ["levodopa", "karbidopa"],
        8699680030197: ["levodopa", "karbidopa"],
    }


def test_drug_correction_manual_atc_changes_only_in_k74_decisions():
    identity = _identity()
    changed = {
        d.barkod
        for d in _correction().duzeltmeler
        if d.atc != identity[d.barkod]["atc"]
    }
    assert changed == ATC_CHANGED


def test_drug_correction_manual_k74_atc_decisions():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    assert {d[b].atc for b in TENORETIC} == {"C07CB03"}
    assert d[8699844192785].atc == "B05XA02"
    assert {d[b].atc for b in (8699508270088, 8699508270095)} == {"J01CE01"}
    for b in (8681308771117, 8681308771100):
        assert (d[b].atc, d[b].etkenler) == ("L01FX32", ["elranatamab"])
    assert all(APPROVAL_K74 in d[b].gerekce for b in ATC_CHANGED)


def test_drug_correction_manual_etofenamate_im_carries_two_atc_and_finds_atc_who_name():
    who = json.loads((RULE / "atc_who.json").read_text(encoding="utf-8"))["adlar"]
    d = {x.barkod: x for x in _correction().duzeltmeler}
    assert all(
        (d[b].atc, d[b].ek_atc, d[b].etkenler) == ("M01AG", ["M02AA06"], ["etofenamat"])
        for b in ETOFENAMATE_IM
    )
    assert all(APPROVAL_K74 in d[b].gerekce for b in ETOFENAMATE_IM)
    assert who["M02AA06"] == "etofenamate"
    # ilaclardb'de M01AG taşıyan etofenamat ürünlerinin hepsi kapsanır
    identity = _identity()
    assert ETOFENAMATE_IM == {
        b
        for b, u in identity.items()
        if u["atc"] == "M01AG" and u["etkenler"] == ["Etofenamat"]
    }


def test_drug_correction_manual_group_codes_accepted_and_flagged():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    assert {b for b, x in d.items() if x.grup_kodu} == GROUP_CODE
    for b in GROUP_CODE:
        assert d[b].atc == identity[b]["atc"] and len(d[b].atc) < 7
        assert APPROVAL_K74 in d[b].gerekce


def test_drug_correction_manual_bulk_approval_29_products_written_with_ilaclardb_atc_and_ingredient():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    assert len(BULK_APPROVAL) == 29 and BULK_APPROVAL <= d.keys()
    levodropropizin = {
        8680150570121,
        8699591570423,
    }  # "A/ B" birleşik adı iki etkene ayrıldı
    for b in BULK_APPROVAL - levodropropizin - BIOFLEKS_DEXTRAN:
        assert (d[b].atc, d[b].etkenler) == (
            identity[b]["atc"],
            identity[b]["etkenler"],
        )
    for b in levodropropizin:
        assert d[b].etkenler == ["Levodropropizin", "Klorfeniramin Maleat"]
    for b in BULK_APPROVAL:
        assert d[b].atc == identity[b]["atc"]
        assert APPROVAL_K74 in d[b].gerekce and not d[b].grup_kodu


def test_drug_correction_manual_ingredient_names_clean():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    ingredients = {x.barkod: x.etkenler for x in d.values()}
    all_items = [e for es in ingredients.values() for e in es]
    assert not [e for e in all_items if "  " in e or e != e.strip()]
    assert not [e for e in all_items if "propiyonat" in e.lower()]
    assert not [e for e in all_items if re.search(r"\.h | ve | - |/", e)]
    assert ingredients[8699514344421] == [
        "lidokain hidroklorür",
        "Hidroksipolietoksidodekan 600",
        "Kamomil tentürü",
    ]
    assert ingredients[8699760610233] == ["Dekstran 70", "hipromelloz"]
    assert all(
        "betametazon dipropionat" in ingredients[b]
        for b in (8680400771155, 8683280337084)
    )
    assert all(
        APPROVAL_K74 in d[b].gerekce
        for b in (8699514344421, 8699760610233, 8680400771155)
    )


def test_drug_correction_manual_inconsistent_products_without_titck_not_written_stay_unapproved():
    t = json.loads(
        (RULE / "archive" / "drug_consistency_audit.json").read_text(encoding="utf-8")
    )
    correction = {d.barkod for d in _correction().duzeltmeler}
    # K73: TİTCK kaydı olmayan ya da yalnız marka eşlemeli ürünler KÜB indirmesi bitene kadar tutarsız kalır
    titcksiz = {u["barkod"] for u in t["tutarsiz"] if u["titck_adim"] in ("", "marka")}
    # K80: KÜB alıntısı ve kullanıcı onayıyla yazılan 57 kayıt bu kuralın dışındadır
    assert titcksiz and not titcksiz & correction - K80 - K81_INGREDIENT.keys() - K82
    assert not K73_UNWRITABLE & {u["barkod"] for u in t["tutarsiz"]} - correction


def test_drug_correction_manual_rule_base_unapproved_inconsistent_gate_excludes_written():
    example = RULE.parent / "schemas" / "examples"
    rule_base = RuleBase.load(
        RULE,
        example / "kub.metformin.json",
        example / "drug_class_ingredients.example.json",
        RULE.parent / "data" / "drug_identity.json",
    )
    inconsistent = {u.barkod for u in rule_base.ilac.urunler if u.sinif == "tutarsiz"}
    unapproved = {b for b in inconsistent if rule_base.is_unapproved_inconsistent(b)}
    written = {d.barkod for d in _correction().duzeltmeler}
    assert unapproved == inconsistent - written
    assert 8699786092730 not in unapproved  # Forziga: K80 ile KÜB alıntısıyla yazıldı
    assert NOROGRIZOVIM not in unapproved  # K81: etkenler yazıldı
    assert not (
        unapproved
        & (
            BULK_APPROVAL
            | ATC_CHANGED
            | ETOFENAMATE_IM
            | K73_UNWRITABLE
            | K80
            | K81_INGREDIENT.keys()
            | K82
        )
    )


def test_drug_correction_manual_contract_extra_fields_default_empty():
    d = _correction().duzeltmeler[0]
    assert d.ek_atc == [] and d.grup_kodu is False


def test_drug_correction_manual_aspirin_500_ingredient_written_with_titck_and_kub_quote():
    d = {x.barkod: x for x in _correction().duzeltmeler}[ASPIRIN_500]
    assert (d.atc, d.etkenler) == ("N02BA01", ["asetilsalisilik asit"])
    assert APPROVAL_K75 in d.gerekce
    assert "Etkin madde: 500 mg asetilsalisilik asit" in d.gerekce
    assert "ASPİRİN 500 MG TABLET" in d.gerekce and "ASETİLSALİSİLİK ASİT" in d.gerekce


def test_drug_correction_manual_bifleks_dextran_ingredient_kub_dextran_and_dextrose():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    for b in BIOFLEKS_DEXTRAN:
        assert d[b].etkenler == ["Dekstran", "Dekstroz"]
        assert d[b].atc == "B05AA05"
        assert APPROVAL_K75 in d[b].gerekce and APPROVAL_K74 in d[b].gerekce
        assert "Dekstroz monohidrat: 5 g" in d[b].gerekce


def test_drug_correction_manual_neoven_not_in_approved_records_real_ingredient_asked_after_kub_download():
    # NEOVEN tutarlılık tablosunda "denetlenmedi" (ATC 5 karakter), "tutarsiz" değil: kapı onu işaretlemez
    assert NEOVEN not in {d.barkod for d in _correction().duzeltmeler}
    example = RULE.parent / "schemas" / "examples"
    rule_base = RuleBase.load(
        RULE,
        example / "kub.metformin.json",
        example / "drug_class_ingredients.example.json",
        RULE.parent / "data" / "drug_identity.json",
    )
    assert rule_base.correction(NEOVEN) is None


def test_drug_correction_manual_k80_57_records_approved_atc_same_unwritten_absent_from_table():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    assert {b for b, x in d.items() if APPROVAL_K80 in x.gerekce} == K80 and len(
        K80
    ) == 57
    assert not K80_UNWRITTEN & d.keys()
    assert not any("bekliyor" in d[b].gerekce for b in K80)
    assert all(d[b].atc == identity[b]["atc"] for b in K80)
    # kaynak biçimi: KÜB alıntısı (.txt) ya da yalnız TİTCK dayanağı (NEOFLEKS: KÜB yok)
    assert all(".txt" in d[b].gerekce or "TİTCK" in d[b].gerekce for b in K80)
    assert (
        "KÜB yok" in d[8697637691750].gerekce and ".txt" not in d[8697637691750].gerekce
    )
    assert {b: d[b].etkenler for b in K80_INGREDIENT} == K80_INGREDIENT


def test_drug_correction_manual_k80_novoseven_rationale_does_not_say_no_own_kub():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    for b in (8699676790883, 8699676790890):
        assert "KÜB'ü yok" not in d[b].gerekce and "kendi" not in d[b].gerekce


def test_drug_correction_manual_k81_7_ingredient_corrections_atc_same_sourced_glutamine_absent():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    k81 = {b for b, x in d.items() if APPROVAL_K81 in x.gerekce}
    assert k81 == K81_INGREDIENT.keys()
    assert {b: d[b].etkenler for b in K81_INGREDIENT} == K81_INGREDIENT
    assert all(d[b].atc == identity[b]["atc"] for b in K81_INGREDIENT)
    secondary = K81_INGREDIENT.keys() - {
        NOROGRIZOVIM
    }  # NOROGRIZOVIM yerel KÜB alıntılı
    assert all("TİTCK KÜB satırı bulunamadı" in d[b].gerekce for b in secondary)
    assert all("https://" in d[b].gerekce for b in K81_INGREDIENT)
    assert GLUTAMINE not in d
    # NOROGRIZOVIM: yerel KÜB alıntısı, ATC B03BA53 kalır, KÜB'deki A11EA gerekçede
    n = d[NOROGRIZOVIM]
    assert n.atc == "B03BA53" and "A11EA" in n.gerekce
    assert "b-komp-vit_7bf13f5387106cb3.txt" in n.gerekce


def test_drug_correction_manual_k82_11_d01ac20_ingredient_correction_atc_same_kub_quoted():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    assert {b for b, x in d.items() if APPROVAL_K82 in x.gerekce} == K82
    assert all(d[b].atc == identity[b]["atc"] == "D01AC20" for b in K82)
    assert all(
        d[b].etkenler == ["izokonazol nitrat", "diflukortolon valerat"]
        for b in K82_ISOCONAZOLE
    )
    assert d[DERMO_REST].etkenler == ["tiokonazol", "hidrokortizon asetat"]
    assert all(".txt" in d[b].gerekce and "Etkin madde" in d[b].gerekce for b in K82)
    assert not any("bekliyor" in d[b].gerekce for b in K82)
    assert (
        8699561340094 in d and APPROVAL_K81 in d[8699561340094].gerekce
    )  # EKZE-MANT K81


def test_drug_correction_manual_k88_37_new_records_kub_quoted_atc_same_klogel_a_absent():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    k88 = {b for b, x in d.items() if APPROVAL_K88 in x.gerekce}
    assert len(k88) == 44 - K88_EXISTING
    assert all(d[b].atc == identity[b]["atc"] for b in k88)
    assert all(".txt" in d[b].gerekce and "K88" in d[b].gerekce for b in k88)
    assert 8680881155192 not in d  # KLOGEL-A 75/75: DOĞRULANAMADI
    assert {b: d[b].etkenler for b in K88_EXAMPLE} == K88_EXAMPLE
    deposilin = [x for x in d.values() if x.ad.startswith("DEPOSILIN")]
    assert len(deposilin) == 2
    assert all(x.etkenler == ["benzatin benzilpenisilin"] for x in deposilin)


def test_drug_correction_manual_k91_botulinum_ingredient_name_from_kub_row_atc_same():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    for b in BOTULINUM:
        assert d[b].etkenler == ["Botulinum toksini tip A"]
        assert d[b].atc == identity[b]["atc"] == "M03AX01"
        assert APPROVAL_K91 in d[b].gerekce
        assert "Etkin madde: Botulinum toksini" in d[b].gerekce


def test_drug_correction_manual_k93_743_records_empty_ingredient_product_kub_quoted_atc_same():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    k93 = {b: x for b, x in d.items() if APPROVAL_K93 in x.gerekce}
    assert len(k93) == K93_COUNT
    assert all(
        identity[b]["etkenler"] == [] and x.atc == identity[b]["atc"] and x.etkenler
        for b, x in k93.items()
    )
    assert all(
        '.txt: "' in x.gerekce and "; kullanıcı onayı 2026-11-15" in x.gerekce
        for x in k93.values()
    )
    assert d[8681308091246].etkenler == ["sultamisilin tosilat"]  # DUOCID
    assert d[8680133000478].etkenler == ["lidokain", "prilokain"]  # LPKAIN
    assert d[8680199041835].etkenler == ["dorzolamid hidroklorür", "timolol maleat"]
    assert "Etkin maddeler:" in d[8680199041835].gerekce  # KÜB dosyasındaki etiket


def test_drug_correction_manual_k93_sibling_153_strength_form_noted_clobetasol_saltless():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    strength_noted = [
        x
        for x in d.values()
        if APPROVAL_K93 in x.gerekce and "kuvvet/form farkı" in x.gerekce
    ]
    assert len(strength_noted) == 152  # 153 kardeş riski, AMETIK (OCR) yazılmadı
    klobetazol = [
        x
        for x in d.values()
        if APPROVAL_K93 in x.gerekce and "klobetazol" in " ".join(x.etkenler)
    ]
    assert (
        len(klobetazol) == 12
    )  # 10 propiyonat + 2 propionat (+ "merhem" etkeni atıldı)
    assert all(x.etkenler == ["klobetazol"] and x.atc == "D07AD01" for x in klobetazol)
    assert {8680760350076, 8699522386307, 8699522490738, 8699580310047} <= d.keys()


def test_drug_correction_manual_k93_no_form_word_in_ingredients():
    k93 = [x for x in _correction().duzeltmeler if APPROVAL_K93 in x.gerekce]
    form = {"merhem", "krem", "tablet"}
    assert not [x.barkod for x in k93 for e in x.etkenler if e in form]


def test_drug_correction_manual_k94_72_records_empty_ingredient_out_of_evidence_kub_quoted_atc_same():
    d = {x.barkod: x for x in _correction().duzeltmeler}
    identity = _identity()
    k94 = {b: x for b, x in d.items() if APPROVAL_K94 in x.gerekce}
    assert len(k94) == K94_COUNT
    assert all(
        identity[b]["etkenler"] == [] and x.atc == identity[b]["atc"] and x.etkenler
        for b, x in k94.items()
    )
    assert all(
        '.txt: "' in x.gerekce and "; kullanıcı onayı 2026-11-15" in x.gerekce
        for x in k94.values()
    )
    form = {"merhem", "krem", "tablet", "çözelti", "flakon", "jel"}
    assert not [b for b, x in k94.items() for e in x.etkenler if e in form]
    assert d[8680150570169].etkenler[:2] == [
        "vitamin A palmitat",
        "vitamin D3 (kolekalsiferol)",
    ]
    assert len(d[8680150570169].etkenler) == 8  # BERAVIT; KÜB yazımı "Pridoksin"
    assert "pridoksin hidroklorür" in d[8680150570169].etkenler
    assert d[8681429550363].etkenler == [  # FEIBA
        "insan plazma proteini (faktör VIII inhibitör by-pass aktivitesine sahip)"
    ]
    assert d[8681308961211].atc == "J07AL02"  # PREVENAR 20: KÜB serotip listesi
    assert (
        d[8681308961211].etkenler[0].startswith("pnömokokal polisakkarid (serotip 1,")
    )
    assert d[8681308277435].etkenler == ["etanersept"]  # ENBREL: KÜB "Etanersept"
    assert d[8681428951420].etkenler == ["etanercept"]  # ERELZI: KÜB "Etanercept"
    assert "methiyonin" in d[8681413880667].etkenler  # NUTRINEAL: KÜB yazımı
    assert d[8681807005409].etkenler == ["insan albümini"]
    strength_noted = {b for b, x in k94.items() if STRENGTH_NOTE in x.gerekce}
    assert strength_noted == {
        8681807005416,
        8681624980248,
        8681624980125,
        8681429550141,
    }
