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
APPROVAL_K100 = "K100 (K86): ilaclardb etkeni boş; "
APPROVAL_K128 = "K128 (K86): ilaclardb etkeni boş; KÜB "
K128_COUNT = (
    146  # 147 yüksek güvenli taslak; POLIVIT ("B vitamini" belirsiz, K102) yazılmadı
)
APPROVAL_K132 = "K132 (K86): ilaclardb etkeni boş; KÜB "
K132_MEDIUM_COUNT = (
    20  # 16 mannitol, 3 magnezyum sülfat, 1 sultamisilin (marka birden çok KÜB'e gider)
)
K132_CONFLICT = {
    8697927522504: "R03AL02",  # IPRALEV
    8699514110002: "R02AA",  # LYSOBACT, ATC değişmez
    8699772340012: "M02AC",  # JELGO, ATC değişmez
}
IPRALEV = 8697927522504
IMEX = 8699708380075  # K128: yalnız ATC D10AF -> D10AF05
K100_COUNT = 60  # 67 KÜB metni/katalog; 3 OCR bozuk, 3 bitkisel ve POLIVIT (kısaltmalı katalog) yazılmadı
K100_UNWRITTEN = {
    8681697750090, 8699578350420, 8699638015207,  # LEKARNITIN, CORBINAL, MODIODAL (OCR bozuk)
    8680952380911, 8699514093640, 8680952510929,  # AGNUCASTON, VENOTREX, OSTEOFLEX (bitkisel)
    8699514574934,  # POLIVIT
}  # fmt: skip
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
    )["products"]
    return {u["barcode"]: u for u in products}


def _genuine_ingredient_errors():
    manual = KubMismatchManualTable.model_validate_json(
        (RULE / "archive" / "drug_kub_mismatch_approved.json").read_text(
            encoding="utf-8"
        )
    )
    return [k for k in manual.decisions if k.mismatch_class == "real_ingredient_error"]


def test_drug_correction_manual_k77_65_records_kub_quoted_atc_same_ayra_absent():
    identity = _identity()
    k77 = {
        d.barcode: d
        for d in _correction().corrections
        if APPROVAL_K77 in d.rationale
        and APPROVAL_K80 not in d.rationale
        and APPROVAL_K81 not in d.rationale
        and APPROVAL_K82 not in d.rationale
        and APPROVAL_K88 not in d.rationale
        and APPROVAL_K91 not in d.rationale
        and APPROVAL_K93 not in d.rationale
        and APPROVAL_K94 not in d.rationale
        and APPROVAL_K100 not in d.rationale
    }
    assert len(k77) == 65
    assert (
        len(_correction().corrections)
        == 297
        + 65
        + len(K80)
        + len(K81_INGREDIENT)
        + len(K82)
        + (44 - K88_EXISTING)
        + len(BOTULINUM)
        + K93_COUNT
        + K94_COUNT
        + K100_COUNT
        + K128_COUNT
        + 1  # IMEX (ATC)
        + K132_MEDIUM_COUNT
        + len(K132_CONFLICT)
    )
    assert AYRA_8 not in {d.barcode for d in _correction().corrections}
    assert not any("pending" in d.rationale for d in k77.values())
    assert all(
        ".txt" in d.rationale and d.atc == identity[b]["atc"] for b, d in k77.items()
    )
    assert {b: k77[b].ingredients for b in K77_SUSPICIOUS} == K77_SUSPICIOUS


def test_drug_correction_manual_approval_date_and_barcode_unique():
    t = _correction()
    barcodes = [d.barcode for d in t.corrections]
    assert t.approval_date == date(2026, 11, 14)
    assert len(barcodes) == len(set(barcodes))


def test_drug_correction_manual_every_record_carries_k73_or_k74_or_k81_approval():
    t = _correction()
    assert all(
        APPROVAL in d.rationale
        or APPROVAL_K74 in d.rationale
        or APPROVAL_K75 in d.rationale
        or APPROVAL_K77 in d.rationale
        or APPROVAL_K80 in d.rationale
        or APPROVAL_K81 in d.rationale
        or APPROVAL_K82 in d.rationale
        or APPROVAL_K88 in d.rationale
        or APPROVAL_K91 in d.rationale
        or APPROVAL_K93 in d.rationale
        or APPROVAL_K94 in d.rationale
        or APPROVAL_K100 in d.rationale
        or "(K128)" in d.rationale
        or "(K132)" in d.rationale
        for d in t.corrections
    )


def test_drug_kub_mismatch_manual_ester_prodrug_ten_products_genuine_ingredient_error():
    manual = KubMismatchManualTable.model_validate_json(
        (RULE / "archive" / "drug_kub_mismatch_approved.json").read_text(
            encoding="utf-8"
        )
    )
    chosen = [k for k in manual.decisions if k.barcode in ESTER_PRODRUG]
    assert len(chosen) == 10
    assert all(k.mismatch_class == "real_ingredient_error" for k in chosen)
    assert all("K73: ester/ön-ilaç adı yanlış" in k.rationale for k in chosen)
    assert len(_genuine_ingredient_errors()) == 55


def test_drug_correction_manual_genuine_ingredient_errors_kub_quoted_and_consistent_with_who():
    who = json.loads((RULE / "atc_who.json").read_text(encoding="utf-8"))["names"]
    correction = {d.barcode: d for d in _correction().corrections}
    assert {k.barcode for k in _genuine_ingredient_errors()} <= correction.keys()
    for k in _genuine_ingredient_errors():
        d = correction[k.barcode]
        assert ".txt" in d.rationale and k.kub_active_ingredient_line in d.rationale
        assert classify(d.ingredients, who[d.atc])[0] == "consistent", d.name


def test_drug_correction_manual_five_unwritable_products_written_with_k74_kub_ingredient():
    correction = {d.barcode: d for d in _correction().corrections}
    assert K73_UNWRITABLE <= correction.keys()
    assert all(APPROVAL_K74 in correction[b].rationale for b in K73_UNWRITABLE)
    assert {b: correction[b].ingredients for b in K73_UNWRITABLE} == {
        8699606866688: ["fosaprepitant"],
        8699828090908: ["mikofenolat mofetil"],
        8699828090915: ["mikofenolat mofetil"],
        8699680030173: ["levodopa", "karbidopa"],
        8699680030197: ["levodopa", "karbidopa"],
    }


def test_drug_correction_manual_atc_changes_only_in_k74_decisions():
    identity = _identity()
    changed = {
        d.barcode
        for d in _correction().corrections
        if d.atc != identity[d.barcode]["atc"]
    }
    assert changed == ATC_CHANGED | {
        IMEX,
        IPRALEV,
    }  # K128 IMEX, K132 IPRALEV: 5 karakterli ATC tamamlandı


def test_drug_correction_manual_k74_atc_decisions():
    d = {x.barcode: x for x in _correction().corrections}
    assert {d[b].atc for b in TENORETIC} == {"C07CB03"}
    assert d[8699844192785].atc == "B05XA02"
    assert {d[b].atc for b in (8699508270088, 8699508270095)} == {"J01CE01"}
    for b in (8681308771117, 8681308771100):
        assert (d[b].atc, d[b].ingredients) == ("L01FX32", ["elranatamab"])
    assert all(APPROVAL_K74 in d[b].rationale for b in ATC_CHANGED)


def test_drug_correction_manual_etofenamate_im_carries_two_atc_and_finds_atc_who_name():
    who = json.loads((RULE / "atc_who.json").read_text(encoding="utf-8"))["names"]
    d = {x.barcode: x for x in _correction().corrections}
    assert all(
        (d[b].atc, d[b].extra_atc, d[b].ingredients)
        == ("M01AG", ["M02AA06"], ["etofenamat"])
        for b in ETOFENAMATE_IM
    )
    assert all(APPROVAL_K74 in d[b].rationale for b in ETOFENAMATE_IM)
    assert who["M02AA06"] == "etofenamate"
    # ilaclardb'de M01AG taşıyan etofenamat ürünlerinin hepsi kapsanır
    identity = _identity()
    assert ETOFENAMATE_IM == {
        b
        for b, u in identity.items()
        if u["atc"] == "M01AG" and u["ingredients"] == ["Etofenamat"]
    }


def test_drug_correction_manual_group_codes_accepted_and_flagged():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    assert {b for b, x in d.items() if x.is_group_code} == GROUP_CODE
    for b in GROUP_CODE:
        assert d[b].atc == identity[b]["atc"] and len(d[b].atc) < 7
        assert APPROVAL_K74 in d[b].rationale


def test_drug_correction_manual_bulk_approval_29_products_written_with_ilaclardb_atc_and_ingredient():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    assert len(BULK_APPROVAL) == 29 and BULK_APPROVAL <= d.keys()
    levodropropizin = {
        8680150570121,
        8699591570423,
    }  # "A/ B" birleşik adı iki etkene ayrıldı
    for b in BULK_APPROVAL - levodropropizin - BIOFLEKS_DEXTRAN:
        assert (d[b].atc, d[b].ingredients) == (
            identity[b]["atc"],
            identity[b]["ingredients"],
        )
    for b in levodropropizin:
        assert d[b].ingredients == ["Levodropropizin", "Klorfeniramin Maleat"]
    for b in BULK_APPROVAL:
        assert d[b].atc == identity[b]["atc"]
        assert APPROVAL_K74 in d[b].rationale and not d[b].is_group_code


def test_drug_correction_manual_ingredient_names_clean():
    d = {x.barcode: x for x in _correction().corrections}
    ingredients = {x.barcode: x.ingredients for x in d.values()}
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
        APPROVAL_K74 in d[b].rationale
        for b in (8699514344421, 8699760610233, 8680400771155)
    )


def test_drug_correction_manual_inconsistent_products_without_titck_not_written_stay_unapproved():
    t = json.loads(
        (RULE / "archive" / "drug_consistency_audit.json").read_text(encoding="utf-8")
    )
    correction = {d.barcode for d in _correction().corrections}
    # K73: TİTCK kaydı olmayan ya da yalnız marka eşlemeli ürünler KÜB indirmesi bitene kadar tutarsız kalır
    titcksiz = {
        u["barcode"] for u in t["inconsistent"] if u["titck_step"] in ("", "brand")
    }
    # K80: KÜB alıntısı ve kullanıcı onayıyla yazılan 57 kayıt bu kuralın dışındadır
    assert titcksiz and not titcksiz & correction - K80 - K81_INGREDIENT.keys() - K82
    assert not K73_UNWRITABLE & {u["barcode"] for u in t["inconsistent"]} - correction


def test_drug_correction_manual_rule_base_unapproved_inconsistent_gate_excludes_written():
    example = RULE.parent / "schemas" / "examples"
    rule_base = RuleBase.load(
        RULE,
        example / "kub.metformin.json",
        example / "drug_class_ingredients.example.json",
        RULE.parent / "data" / "drug_identity.json",
    )
    inconsistent = {
        u.barcode
        for u in rule_base.drug.products
        if u.consistency_class == "inconsistent"
    }
    unapproved = {b for b in inconsistent if rule_base.is_unapproved_inconsistent(b)}
    written = {d.barcode for d in _correction().corrections}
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
    d = _correction().corrections[0]
    assert d.extra_atc == [] and d.is_group_code is False


def test_drug_correction_manual_aspirin_500_ingredient_written_with_titck_and_kub_quote():
    d = {x.barcode: x for x in _correction().corrections}[ASPIRIN_500]
    assert (d.atc, d.ingredients) == ("N02BA01", ["asetilsalisilik asit"])
    assert APPROVAL_K75 in d.rationale
    assert "Etkin madde: 500 mg asetilsalisilik asit" in d.rationale
    assert (
        "ASPİRİN 500 MG TABLET" in d.rationale and "ASETİLSALİSİLİK ASİT" in d.rationale
    )


def test_drug_correction_manual_bifleks_dextran_ingredient_kub_dextran_and_dextrose():
    d = {x.barcode: x for x in _correction().corrections}
    for b in BIOFLEKS_DEXTRAN:
        assert d[b].ingredients == ["Dekstran", "Dekstroz"]
        assert d[b].atc == "B05AA05"
        assert APPROVAL_K75 in d[b].rationale and APPROVAL_K74 in d[b].rationale
        assert "Dekstroz monohidrat: 5 g" in d[b].rationale


def test_drug_correction_manual_neoven_not_in_approved_records_real_ingredient_asked_after_kub_download():
    # NEOVEN tutarlılık tablosunda "not_audited" (ATC 5 karakter), "inconsistent" değil: kapı onu işaretlemez
    assert NEOVEN not in {d.barcode for d in _correction().corrections}
    example = RULE.parent / "schemas" / "examples"
    rule_base = RuleBase.load(
        RULE,
        example / "kub.metformin.json",
        example / "drug_class_ingredients.example.json",
        RULE.parent / "data" / "drug_identity.json",
    )
    assert rule_base.correction(NEOVEN) is None


def test_drug_correction_manual_k80_57_records_approved_atc_same_unwritten_absent_from_table():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    assert {b for b, x in d.items() if APPROVAL_K80 in x.rationale} == K80 and len(
        K80
    ) == 57
    assert not K80_UNWRITTEN & d.keys()
    assert not any("pending" in d[b].rationale for b in K80)
    assert all(d[b].atc == identity[b]["atc"] for b in K80)
    # kaynak biçimi: KÜB alıntısı (.txt) ya da yalnız TİTCK dayanağı (NEOFLEKS: KÜB yok)
    assert all(".txt" in d[b].rationale or "TİTCK" in d[b].rationale for b in K80)
    assert (
        "KÜB yok" in d[8697637691750].rationale
        and ".txt" not in d[8697637691750].rationale
    )
    assert {b: d[b].ingredients for b in K80_INGREDIENT} == K80_INGREDIENT


def test_drug_correction_manual_k80_novoseven_rationale_does_not_say_no_own_kub():
    d = {x.barcode: x for x in _correction().corrections}
    for b in (8699676790883, 8699676790890):
        assert "KÜB'ü yok" not in d[b].rationale and "kendi" not in d[b].rationale


def test_drug_correction_manual_k81_7_ingredient_corrections_atc_same_sourced_glutamine_absent():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    k81 = {b for b, x in d.items() if APPROVAL_K81 in x.rationale}
    assert k81 == K81_INGREDIENT.keys()
    assert {b: d[b].ingredients for b in K81_INGREDIENT} == K81_INGREDIENT
    assert all(d[b].atc == identity[b]["atc"] for b in K81_INGREDIENT)
    secondary = K81_INGREDIENT.keys() - {
        NOROGRIZOVIM
    }  # NOROGRIZOVIM yerel KÜB alıntılı
    assert all("TİTCK KÜB satırı bulunamadı" in d[b].rationale for b in secondary)
    assert all("https://" in d[b].rationale for b in K81_INGREDIENT)
    assert GLUTAMINE not in d
    # NOROGRIZOVIM: yerel KÜB alıntısı, ATC B03BA53 kalır, KÜB'deki A11EA gerekçede
    n = d[NOROGRIZOVIM]
    assert n.atc == "B03BA53" and "A11EA" in n.rationale
    assert "b-komp-vit_7bf13f5387106cb3.txt" in n.rationale


def test_drug_correction_manual_k82_11_d01ac20_ingredient_correction_atc_same_kub_quoted():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    assert {b for b, x in d.items() if APPROVAL_K82 in x.rationale} == K82
    assert all(d[b].atc == identity[b]["atc"] == "D01AC20" for b in K82)
    assert all(
        d[b].ingredients == ["izokonazol nitrat", "diflukortolon valerat"]
        for b in K82_ISOCONAZOLE
    )
    assert d[DERMO_REST].ingredients == ["tiokonazol", "hidrokortizon asetat"]
    assert all(
        ".txt" in d[b].rationale and "Etkin madde" in d[b].rationale for b in K82
    )
    assert not any("pending" in d[b].rationale for b in K82)
    assert (
        8699561340094 in d and APPROVAL_K81 in d[8699561340094].rationale
    )  # EKZE-MANT K81


def test_drug_correction_manual_k88_37_new_records_kub_quoted_atc_same_klogel_a_absent():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    k88 = {b for b, x in d.items() if APPROVAL_K88 in x.rationale}
    assert len(k88) == 44 - K88_EXISTING
    assert all(d[b].atc == identity[b]["atc"] for b in k88)
    assert all(".txt" in d[b].rationale and "K88" in d[b].rationale for b in k88)
    assert 8680881155192 not in d  # KLOGEL-A 75/75: DOĞRULANAMADI
    assert {b: d[b].ingredients for b in K88_EXAMPLE} == K88_EXAMPLE
    deposilin = [x for x in d.values() if x.name.startswith("DEPOSILIN")]
    assert len(deposilin) == 2
    assert all(x.ingredients == ["benzatin benzilpenisilin"] for x in deposilin)


def test_drug_correction_manual_k91_botulinum_ingredient_name_from_kub_row_atc_same():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    for b in BOTULINUM:
        assert d[b].ingredients == ["Botulinum toksini tip A"]
        assert d[b].atc == identity[b]["atc"] == "M03AX01"
        assert APPROVAL_K91 in d[b].rationale
        assert "Etkin madde: Botulinum toksini" in d[b].rationale


def test_drug_correction_manual_k93_743_records_empty_ingredient_product_kub_quoted_atc_same():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    k93 = {b: x for b, x in d.items() if APPROVAL_K93 in x.rationale}
    assert len(k93) == K93_COUNT
    assert all(
        identity[b]["ingredients"] == []
        and x.atc == identity[b]["atc"]
        and x.ingredients
        for b, x in k93.items()
    )
    assert all(
        '.txt: "' in x.rationale and "; kullanıcı onayı 2026-11-15" in x.rationale
        for x in k93.values()
    )
    assert d[8681308091246].ingredients == ["sultamisilin tosilat"]  # DUOCID
    assert d[8680133000478].ingredients == ["lidokain", "prilokain"]  # LPKAIN
    assert d[8680199041835].ingredients == ["dorzolamid hidroklorür", "timolol maleat"]
    assert "Etkin maddeler:" in d[8680199041835].rationale  # KÜB dosyasındaki etiket


def test_drug_correction_manual_k93_sibling_153_strength_form_noted_clobetasol_saltless():
    d = {x.barcode: x for x in _correction().corrections}
    strength_noted = [
        x
        for x in d.values()
        if APPROVAL_K93 in x.rationale and "kuvvet/form farkı" in x.rationale
    ]
    assert len(strength_noted) == 152  # 153 kardeş riski, AMETIK (OCR) yazılmadı
    klobetazol = [
        x
        for x in d.values()
        if APPROVAL_K93 in x.rationale and "klobetazol" in " ".join(x.ingredients)
    ]
    assert (
        len(klobetazol) == 12
    )  # 10 propiyonat + 2 propionat (+ "merhem" etkeni atıldı)
    assert all(
        x.ingredients == ["klobetazol"] and x.atc == "D07AD01" for x in klobetazol
    )
    assert {8680760350076, 8699522386307, 8699522490738, 8699580310047} <= d.keys()


def test_drug_correction_manual_k93_no_form_word_in_ingredients():
    k93 = [x for x in _correction().corrections if APPROVAL_K93 in x.rationale]
    form = {"merhem", "krem", "tablet"}
    assert not [x.barcode for x in k93 for e in x.ingredients if e in form]


def test_drug_correction_manual_k94_72_records_empty_ingredient_out_of_evidence_kub_quoted_atc_same():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    k94 = {b: x for b, x in d.items() if APPROVAL_K94 in x.rationale}
    assert len(k94) == K94_COUNT
    assert all(
        identity[b]["ingredients"] == []
        and x.atc == identity[b]["atc"]
        and x.ingredients
        for b, x in k94.items()
    )
    assert all(
        '.txt: "' in x.rationale and "; kullanıcı onayı 2026-11-15" in x.rationale
        for x in k94.values()
    )
    form = {"merhem", "krem", "tablet", "çözelti", "flakon", "jel"}
    assert not [b for b, x in k94.items() for e in x.ingredients if e in form]
    assert d[8680150570169].ingredients[:2] == [
        "vitamin A palmitat",
        "vitamin D3 (kolekalsiferol)",
    ]
    assert len(d[8680150570169].ingredients) == 8  # BERAVIT; KÜB yazımı "Pridoksin"
    assert "pridoksin hidroklorür" in d[8680150570169].ingredients
    assert d[8681429550363].ingredients == [  # FEIBA
        "insan plazma proteini (faktör VIII inhibitör by-pass aktivitesine sahip)"
    ]
    assert d[8681308961211].atc == "J07AL02"  # PREVENAR 20: KÜB serotip listesi
    assert (
        d[8681308961211]
        .ingredients[0]
        .startswith("pnömokokal polisakkarid (serotip 1,")
    )
    assert d[8681308277435].ingredients == ["etanersept"]  # ENBREL: KÜB "Etanersept"
    assert d[8681428951420].ingredients == ["etanercept"]  # ERELZI: KÜB "Etanercept"
    assert "methiyonin" in d[8681413880667].ingredients  # NUTRINEAL: KÜB yazımı
    assert d[8681807005409].ingredients == ["insan albümini"]
    strength_noted = {b for b, x in k94.items() if STRENGTH_NOTE in x.rationale}
    assert strength_noted == {
        8681807005416,
        8681624980248,
        8681624980125,
        8681429550141,
    }


def test_drug_correction_manual_k100_60_records_empty_ingredient_kub_or_catalog_quoted_atc_same():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    k100 = {b: x for b, x in d.items() if APPROVAL_K100 in x.rationale}
    assert len(k100) == K100_COUNT
    # MODIODAL: K100'de OCR bozuktu, K128'de temiz KÜB başlığıyla yazıldı
    assert not (K100_UNWRITTEN - {8699638015207}) & d.keys()
    assert all(
        identity[b]["ingredients"] == []
        and x.atc == identity[b]["atc"]
        and x.ingredients
        for b, x in k100.items()
    )
    assert all(
        (
            '.txt: "' in x.rationale
            or 'TİTCK katalog (liste.json) element: "' in x.rationale
        )
        and "; kullanıcı onayı 2026-11-16" in x.rationale
        for x in k100.values()
    )
    assert sum("TİTCK katalog" in x.rationale for x in k100.values()) == 13


def test_drug_correction_manual_k100_ingredient_names_same_kub_source_same_name():
    d = {x.barcode: x for x in _correction().corrections}
    assert d[8699512490014].ingredients == ["klobetazol"]  # PSOVATE: K93 gibi tuzsuz
    assert {
        tuple(d[b].ingredients)
        for b in (8699514010197, 8699514010944, 8699808010032, 8699808010049)
    } == {("levotiroksin sodyum",)}  # LEVOTIRON, EUTHYROX
    assert d[8699512590011].ingredients == [
        "trimetobenzamid hidroklorür"
    ]  # AMETIK: KÜB "HC1" = HCl
    assert "HC1" in d[8699512590011].rationale and "OCR" in d[8699512590011].rationale
    assert d[8681413880353].ingredients == d[8681413880377].ingredients  # PHYSIONEAL
    assert d[8680881010071].ingredients == ["ezetimib"]  # katalog: tr küçük harf
    assert d[8680678181014].ingredients == ["tirofiban hidroklorür monohidrat"]


def test_drug_correction_manual_k128_146_ingredients_kub_quoted_plus_imex_atc_d10af05():
    d = {x.barcode: x for x in _correction().corrections}
    identity = _identity()
    k128 = {b: x for b, x in d.items() if APPROVAL_K128 in x.rationale}
    assert len(k128) == K128_COUNT and 8699514574934 not in d  # POLIVIT yazılmadı
    assert all(
        identity[b]["ingredients"] == []
        and x.atc == identity[b]["atc"]
        and x.ingredients
        for b, x in k128.items()
    )
    assert all(
        ".txt (sayfa " in x.rationale
        and "marka düzeyi eşleme" in x.rationale
        and "K71'den bilinçli sapma" in x.rationale
        and "kullanıcı onayı 2026-11-16 (K128)" in x.rationale
        for x in k128.values()
    )
    assert d[IMEX].atc == "D10AF05" and d[IMEX].ingredients == ["nadifloksasin"]


def _fold_words(text: str) -> str:
    text = text.translate(str.maketrans("İIı", "iii")).lower()
    return " " + " ".join(re.sub(r"[^a-zçğıöşü0-9]+", " ", text).split()) + " "


def test_drug_correction_manual_k128_k132_every_ingredient_name_is_a_whole_word_run_in_rationale_quote():
    checked = 0
    for x in _correction().corrections:
        m = re.search(r'Etkin madde bloğu: "(.*?)"; kullanıcı onayı', x.rationale)
        if not m or not (APPROVAL_K128 in x.rationale or "K132 (K86)" in x.rationale):
            continue
        quote = _fold_words(m.group(1))
        for name in x.ingredients:
            assert _fold_words(name) in quote, (x.name, name)
        checked += 1
    assert checked == K128_COUNT + K132_MEDIUM_COUNT + len(K132_CONFLICT)


def test_drug_correction_manual_neofleks_izoplen_p_keeps_magnesium_chloride_and_sodium_bisulfite():
    d = {x.barcode: x for x in _correction().corrections}
    assert d[8697637691620].ingredients == [
        "dekstroz", "sodyum laktat", "potasyum klorür", "magnezyum klorür",
        "dibazik potasyum fosfat", "sodyum bisülfit",
    ]  # fmt: skip
    assert "onay sonrası düzeltme" in d[8697637691620].rationale


def test_drug_correction_manual_k132_post_approval_fixes_and_medium_20_and_conflicts():
    d = {x.barcode: x for x in _correction().corrections}
    for b in (8699814270260, 8699814270277, 8699546778706):
        assert "onay sonrası düzeltme, K132" in d[b].rationale
    assert d[8699546778706].ingredients == [
        "sodyum amidotrizoat",
        "meglumin amidotrizoat",
    ]
    medium = [x for x in d.values() if APPROVAL_K132 in x.rationale]
    assert len(medium) == K132_MEDIUM_COUNT
    assert {tuple(x.ingredients) for x in medium} == {
        ("mannitol",),
        ("magnezyum sülfat",),
        ("sultamisilin",),
    }
    assert all("kuvvet/form farkı" in x.rationale for x in medium)
    for b, atc in K132_CONFLICT.items():
        assert d[b].atc == atc and "(K132)" in d[b].rationale
    assert d[IPRALEV].ingredients == ["ipratropium bromür", "levosalbutamol sülfat"]
    assert d[8699514110002].ingredients == [
        "lizozim hidroklorür",
        "piridoksin hidroklorür",
    ]
    assert d[8699772340012].ingredients == ["essin", "dietilamin salisilat"]
