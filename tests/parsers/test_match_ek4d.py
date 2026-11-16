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
    ROOT,
    drug_leaves,
    ingredient_index,
    match,
    match_ingredient,
)

RULE = ROOT / "rules"
META = TableMeta(
    table="x", source="k", rule_version_date=date(2026, 9, 5), valid_until=None
)


def _product(ingredients, atc):
    return Product(
        name="U",
        name_normalized="u",
        ingredients=ingredients,
        ingredient_source="ilaclardb",
        atc=atc,
        barcode=1,
        strength_mg=None,
    )


def _node(no, name, drug_class=False, icd=(), disease="1"):
    return Node(
        no=no, name=name, icd=list(icd), icd_raw=[], star=False,
        leaf=True, disease=disease, is_drug_class=drug_class,
    )  # fmt: skip


DRUG = DrugIdentityRawTable(
    meta=META,
    products=[
        _product(["Levofloksasin Hemihidrat"], "J01MA12"),
        _product(["Biperiden HCl"], "N04AA02"),
        _product(["Trimetoprim"], "J01EE01"),
        _product(["Trimetazidin Dihidroklorür"], "C01EB15"),
        _product(["Digoksin"], "C01AA05"),
        _product(["Lamotrijin"], "N03AX09"),
    ],
)


def _draft(**rows):
    return DrugClassMappingDraft(
        meta=META,
        approval_date=None,
        rows={
            no: DrugClassRow(
                name="a", kind="drug_class", atc_prefixes=prefix, rationale="g"
            )
            for no, prefix in rows.items()
        },
    )


def _ek4d(*nodes):
    return Ek4dTable(meta=META, rows=[], nodes=list(nodes))


def test_match_ingredient_salt_suffix_at_word_boundary_counts_as_exact():
    method, atc, candidates = match_ingredient("Levofloksasin", ingredient_index(DRUG))
    assert (method, atc, candidates) == (
        "exact",
        ["J01MA12"],
        ["levofloksasin hemihidrat"],
    )


def test_match_ingredient_spelling_variant_matches_by_folding_turkish_letters():
    assert (
        match_ingredient("Trimetazidin Dihidroklorür", ingredient_index(DRUG))[0]
        == "exact"
    )


def test_match_ingredient_single_candidate_six_letter_prefix_matches():
    method, atc, _ = match_ingredient("Lamotrigin", ingredient_index(DRUG))
    assert (method, atc) == ("prefix6", ["N03AX09"])


def test_match_ingredient_multiple_candidates_no_match_lists_candidates_in_reason():
    # Why: "trimet" hem trimetazidin hem trimetoprim; yanlış pozitif yerine taslağa düşer
    result = match_ingredient("Trimetazidin HCl", ingredient_index(DRUG))
    assert result == "çoklu aday: trimetazidin dihidroklorur, trimetoprim"


def test_match_ingredient_ingredient_absent_in_ilaclardb_returns_reason_text():
    assert isinstance(match_ingredient("Viomisin", ingredient_index(DRUG)), str)


def test_match_ingredient_name_shorter_than_five_letters_does_not_prefix_match():
    assert match_ingredient("Levo", ingredient_index(DRUG)) == "etken adı çok kısa"


def test_match_filled_draft_row_overrides_automatic_match():
    atc, _ = match(_ek4d(_node("1", "Lamotrigin")), DRUG, _draft(**{"1": ["N03AX"]}))
    assert [(b.method, b.atc) for b in atc.links] == [("manual", ["N03AX"])]


def test_match_automatically_unmatched_linked_manually_by_filled_draft_row():
    ek4d = _ek4d(_node("1", "Digoxin", True))
    atc, unmatched = match(ek4d, DRUG, _draft(**{"1": ["C01AA05"]}))
    assert [(b.method, b.atc) for b in atc.links] == [("manual", ["C01AA05"])]
    assert unmatched.unmatched == []


def test_match_leaf_with_empty_draft_row_becomes_unmatched_with_rationale():
    atc, unmatched = match(
        _ek4d(_node("1", "Faktörler", True)), DRUG, _draft(**{"1": []})
    )
    assert atc.links == []
    assert [(e.no, e.reason) for e in unmatched.unmatched] == [("1", "g")]


def test_match_unmatched_leaf_absent_from_draft_writes_reason_disease_heading_not_counted_leaf():
    ek4d = _ek4d(
        _node("1", "Viomisin"), _node("2", "Tüberküloz", icd=["A15"], disease="2")
    )
    assert [d.no for d in drug_leaves(ek4d)] == ["1"]
    _, unmatched = match(ek4d, DRUG, _draft())
    assert unmatched.unmatched[0].reason.startswith("taslak satırı yok")


def test_match_k66_drug_leaf_with_own_icd_linked_disease_leaf_skipped():
    # 4.3.3 gibi: yaprağın kendi ICD'si var, hastalık düğümü başka (hastalik != no) → ilaç yaprağı
    drug_leaf = _node("4.3.3", "Digoksin", icd=["I48"], disease="4.3")
    # hastalık yaprağı (hastalik == no): eşleşmezse sessizce atlanır, eşleşmeyen listesine girmez
    disease_leaf = _node("8.1.1", "Aplastik anemi", icd=["D61"], disease="8.1.1")
    # kendi ICD'si olup etken adıyla eşleşen ilaç yaprağı (ör. 9.2.28 Ustekinumab) bağlanır
    with_ingredient = _node("9.2.28", "Digoksin", icd=["M07.0"], disease="9.2.28")
    ek4d = _ek4d(drug_leaf, disease_leaf, with_ingredient)
    assert [d.no for d in drug_leaves(ek4d)] == ["4.3.3"]
    atc, unmatched = match(ek4d, DRUG, _draft(**{"4.3.3": ["C01AA"]}))
    assert {b.no for b in atc.links} == {"4.3.3", "9.2.28"}
    assert unmatched.unmatched == []


def test_match_k66_leaf_with_own_disease_not_linked_by_prefix_match():
    # "Lamotriginemi" önekle lamotrijine uyar; hastalık adı ilaca bağlanmamalı
    ek4d = _ek4d(_node("8.1.9", "Lamotriginemi", icd=["D61"], disease="8.1.9"))
    atc, unmatched = match(ek4d, DRUG, _draft())
    assert atc.links == [] and unmatched.unmatched == []


def _load(model, name):
    return model.model_validate_json((RULE / name).read_text("utf-8"))


def test_rule_files_cover_all_ek4d_leaves():
    ek4d = _load(Ek4dTable, "ek4d.json")
    atc = _load(Ek4dAtcTable, "ek4d_atc.json")
    unmatched = _load(Ek4dUnmatchedTable, "ek4d_unmatched.json")
    exact = {d.no for d in drug_leaves(ek4d)}
    processed = {b.no for b in atc.links} | {e.no for e in unmatched.unmatched}
    assert exact <= processed
    # kalan: kendi ICD'si olan, etken adıyla eşleşen yapraklar (hastalık yaprağı mı ilaç mı ayırt edilemeyenler)
    assert all(
        d.icd and d.disease == d.no for d in ek4d.nodes if d.no in processed - exact
    )


def test_ek4d_atc_4_1_12_contains_dapagliflozin_a10bk01_k83():
    links = {b.no: b.atc for b in _load(Ek4dAtcTable, "ek4d_atc.json").links}
    assert "A10BK01" in links["4.1.12"]
    assert "A10BK01" not in links["4.1.13"]


def test_draft_prefixes_appear_in_ilaclardb_atc_codes():
    draft = _load(DrugClassMappingDraft, "drug_class_mapping_ek4d.json")
    codes = [
        u.atc
        for u in _load(DrugIdentityRawTable, "archive/drug_ilaclardb_raw.json").products
    ]
    # K83: ilaclardb'de olmayan tek etkenli ürünler onaylı elle düzeltmede (K60)
    codes += [
        d.atc
        for d in _load(
            DrugCorrectionTable, "archive/drug_ingredient_correction_approved.json"
        ).corrections
    ]
    for no, row in draft.rows.items():
        for prefix in row.atc_prefixes:
            assert any(k.startswith(prefix) for k in codes), (no, prefix)


def test_class_mapping_user_approved():
    from datetime import date

    assert _load(
        DrugClassMappingDraft, "drug_class_mapping_ek4d.json"
    ).approval_date == date(2026, 11, 14)


def test_match_regenerates_rule_files_exactly():
    atc, unmatched = match(
        _load(Ek4dTable, "ek4d.json"),
        _load(DrugIdentityRawTable, "archive/drug_ilaclardb_raw.json"),
        _load(DrugClassMappingDraft, "drug_class_mapping_ek4d.json"),
    )
    assert atc == _load(Ek4dAtcTable, "ek4d_atc.json")
    assert unmatched == _load(Ek4dUnmatchedTable, "ek4d_unmatched.json")


def test_all_unmatched_have_empty_draft_row():
    unmatched = _load(Ek4dUnmatchedTable, "ek4d_unmatched.json")
    draft = _load(DrugClassMappingDraft, "drug_class_mapping_ek4d.json")
    assert all(not draft.rows[e.no].atc_prefixes for e in unmatched.unmatched)
