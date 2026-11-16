import json

import pytest

from rxlab.contracts.drug_consistency import KubEvidence, KubMismatchDecision
from rxlab.parsers.drug_consistency import audit
from rxlab.parsers.kub_evidence import KubSource
from rxlab.parsers.titck_match import titck_index, titck_match


def _section_2(row):
    return (
        "2. KALİTATİF VE KANTİTATİF BİLEŞİM\nEtkin madde:\n"
        f"{row}\nYardımcı maddeler:\nLaktoz 5 mg\n3. FARMASÖTİK FORM\n"
    )


def _record(name, element, url=None):
    k = {"name": name, "element": element}
    if url:
        k["documentPathKub"] = (
            f'<div><a href="https://t.example/{url}" class="badge">PDF</a></div>'
        )
    return k


@pytest.fixture
def env(tmp_path):
    """Sentetik kaynak: txt dizini + manifest; belgeler ad -> KÜB metni."""
    txt = tmp_path / "txt"
    txt.mkdir()
    entries = []

    def document(file, text, url):
        (txt / f"{file}.txt").write_text(text, encoding="utf-8")
        entries.append({"url": f"https://t.example/{url}", "file": f"{file}.pdf"})

    def source():
        m = tmp_path / "manifest.json"
        m.write_text(json.dumps({"downloaded": entries}), encoding="utf-8")
        return m, txt

    return document, source


def _evidence(env, items, name, ingredients):
    _, source = env
    manifest, txt = source()
    k = KubSource([manifest], txt)
    return k.evidence(name, ingredients, titck_index(items))


def test_titck_match_gives_step_and_matched_records():
    items = [
        _record("FOO 5 MG TABLET", "X", "u1"),
        _record("FOO 10 MG TABLET", "X", "u2"),
    ]
    step, records = titck_match("FOO 5 MG TABLET", titck_index(items))
    assert step == "exact"
    assert [k["documentPathKub"] for k in records] == [items[0]["documentPathKub"]]


def test_kub_evidence_canonical_set_equal_gives_equal_and_records_path(env):
    document, _ = env
    document("foo", _section_2("Foomolol hidroklorür 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL HCL", "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"])
    assert (k.status, k.step, k.file, k.set) == (
        "equal",
        "exact",
        "foo.txt",
        ["foomolol"],
    )


def test_kub_evidence_clavulanate_and_clavulanic_acid_single_form(env):
    document, _ = env
    document(
        "ak", _section_2("Amoksisilin trihidrat 875 mg\nKlavulanik asit 125 mg"), "u1"
    )
    items = [_record("AK 1000 MG TABLET", "AMOKSISILIN + KLAVULANIK ASIT", "u1")]
    k = _evidence(
        env,
        items,
        "AK 1000 MG TABLET",
        ["Amoksisilin Trihidrat", "Potasyum Klavulanat"],
    )
    assert k.status == "equal"


@pytest.mark.parametrize(
    ("ingredients", "row"),
    [
        (
            ["Foomolol HCl/barmolol HCl"],
            "Foomolol 5 mg\nBarmolol 2 mg",
        ),  # "/" ile tek dizge
        (["foomolol ve barmolol"], "Foomolol 5 mg\nBarmolol 2 mg"),
        (["foomolol sileksetil_x000D_\nbarmolol"], "Foomolol 5 mg\nBarmolol 2 mg"),
        (
            ["Foomolol 4000 (polietilen Glikol 4000)"],
            "Foomolol 4000 4 g",
        ),  # parantez eş ad
    ],
)
def test_kub_evidence_ilaclardb_single_string_multi_ingredient_split_before_comparison(
    env, ingredients, row
):
    document, _ = env
    document("foo", _section_2(row), "u1")
    element = " + ".join(["FOOMOLOL", "BARMOLOL"][: row.count("\n") + 1])
    items = [_record("FOO 5 MG TABLET", element, "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ingredients)
    assert k.status == "equal"


def test_kub_evidence_subset_is_not_evidence(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol", "Barmolol"])
    assert k.status == "different"


def test_kub_evidence_different_ingredient_different(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Barmolol"])
    assert (k.status, k.set) == ("different", ["foomolol"])


def test_kub_evidence_titck_ingredient_count_above_kub_names_not_counted_equal(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")  # ikinci ad ayrıştırıcıda düştü
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL", "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.status == "different"
    assert "titck_ingredient_count" in k.reason


@pytest.mark.parametrize(
    "element", ["FOOMOLOL, BARMOLOL", "FOOMOLOL ve BARMOLOL", "FOOMOLOL VE BARMOLOL"]
)
def test_kub_evidence_titck_ingredient_count_comma_and_ve_count_as_separators(
    env, element
):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", element, "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.status == "different"
    assert "titck_ingredient_count" in k.reason


def test_kub_evidence_titck_ingredient_decimal_comma_is_not_separator(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL (0,5 MG VITAMIN D3)", "u1")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.status == "equal"


def test_kub_evidence_out_of_evidence_document_is_not_evidence(env):
    document, _ = env
    document("asi", _section_2("Hepatit B aşısı 20 mcg"), "u1")
    items = [_record("ASI 20 MCG", "HEPATIT B", "u1")]
    k = _evidence(env, items, "ASI 20 MCG", ["Hepatit B"])
    assert k.status == "out_of_evidence"


def test_kub_evidence_section_2_missing_not_found(env):
    document, _ = env
    document("foo", "KULLANMA TALİMATI\nbu ilacı", "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    assert _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"]).status == "not_found"


def test_kub_evidence_other_products_kub_not_used(env):
    document, _ = env
    document("diger", _section_2("Foomolol 5 mg"), "u9")
    # aynı etken, başka firmanın ürünü; ürünün kendi adı listede yok
    items = [_record("DIGER 5 MG TABLET", "FOOMOLOL", "u9")]
    k = _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"])
    assert k.status == "unreachable"


def test_kub_evidence_weak_brand_match_not_used(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    k = _evidence(env, items, "FOO PLUS 5 MG TABLET", ["Foomolol"])
    assert k.status == "unreachable"


def test_kub_evidence_url_not_in_manifest_unreachable(env):
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "yok-url")]
    assert (
        _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"]).status == "unreachable"
    )


def test_kub_evidence_no_url_unreachable(env):
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL")]
    assert (
        _evidence(env, items, "FOO 5 MG TABLET", ["Foomolol"]).status == "unreachable"
    )


WHO_TWO = {"names": {"C07AB99": "foomolol", "C07AB98": "barmolol"}}


def _identity(*products):
    return {
        "products": [
            {"barcode": b, "name": name, "atc": atc, "ingredients": et}
            for b, name, atc, et in products
        ]
    }


def _source(env):
    _, source = env
    manifest, txt = source()
    return KubSource([manifest], txt)


def test_audit_kub_equal_converts_uncertain_to_kub_ingredient_class(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg\nBarmolol 2 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL", "u1")]
    identity = _identity((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    who = {
        "names": {"C07AB99": "foomolol, barmolol and bazmolol"}
    }  # WHO adı üç bileşen, ürün ikisi: belirsiz; tek bileşen adı olmadığı için K90 kuralı işlemez
    previous = audit(identity, who, items)
    assert (
        previous.counts["uncertain"] == 1 and previous.kub_evidence_available == "none"
    )

    t = audit(identity, who, items, kub=_source(env))

    assert (
        t.counts["kub_ingredient"],
        t.counts["consistent"],
        t.counts["uncertain"],
    ) == (
        1,
        0,
        0,
    )
    assert t.consistent_evidence == {}
    assert t.kub_evidence_available == "present"
    assert t.kub_results[0].previous_class == "uncertain"
    assert t.kub_results[0].kub.file == "foo.txt"
    assert t.kub_measurement == {"uncertain": {"equal": 1}}


def _combination_env(env, kub_ingredients, url="u1"):
    document, _ = env
    document("foo", _section_2(kub_ingredients), url)
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL", url)]
    identity = _identity((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    return identity, items


def test_audit_k90_atc_single_component_kub_ingredient_set_equal_consistent(env):
    identity, items = _combination_env(env, "Foomolol 5 mg\nBarmolol 2 mg")
    t = audit(identity, WHO_TWO, items, kub=_source(env))
    assert (
        t.counts["consistent"],
        t.counts["uncertain"],
        t.counts["kub_ingredient"],
    ) == (
        1,
        0,
        0,
    )
    assert t.consistent_evidence == {"kub": 1}
    assert t.kub_results[0].previous_class == "uncertain"


def test_audit_k90_sibling_kub_equal_still_not_consistent(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg\nBarmolol 2 mg"), "u1")
    items = [
        _record("FOO 50 MG TABLET", "FOOMOLOL + BARMOLOL", "u1")
    ]  # kardeş: güç farklı
    identity = _identity((1, "FOO 25 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    t = audit(identity, WHO_TWO, items, kub=_source(env))
    assert t.kub_results[0].kub.sibling is True
    assert (t.counts["consistent"], t.counts["kub_ingredient"]) == (0, 1)


def test_audit_k90_kub_different_not_consistent(env):
    identity, items = _combination_env(env, "Foomolol 5 mg")
    t = audit(identity, WHO_TWO, items, kub=_source(env))
    assert (t.counts["consistent"], t.counts["uncertain"]) == (0, 1)


def test_audit_k90_no_kub_not_consistent(env):
    identity, _ = _combination_env(env, "Foomolol 5 mg\nBarmolol 2 mg")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL")]  # KÜB URL'si yok
    t = audit(identity, WHO_TWO, items, kub=_source(env))
    assert (t.counts["consistent"], t.counts["uncertain"]) == (0, 1)
    assert t.uncertain[0].kub.status == "unreachable"


def test_audit_k90_no_kub_source_at_all_not_consistent(env):
    identity, items = _combination_env(env, "Foomolol 5 mg\nBarmolol 2 mg")
    t = audit(identity, WHO_TWO, items)
    assert (t.counts["consistent"], t.counts["uncertain"]) == (0, 1)


def test_audit_k90_atc_naming_multiple_components_rule_not_tied_to_kub_evidence(
    env,
):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg\nBarmolol 2 mg\nBazmolol 1 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL + BARMOLOL + BAZMOLOL", "u1")]
    identity = _identity(
        (1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol", "Bazmolol"])
    )
    who = {"names": {"C07AB99": "foomolol and barmolol", "C07AB98": "bazmolol"}}
    t = audit(identity, who, items, kub=_source(env))
    assert t.consistent_evidence == {"who": 1} and t.kub_results == []


def test_audit_kub_different_does_not_change_class_shows_set(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol", "Barmolol"]))
    t = audit(identity, WHO_TWO, items, kub=_source(env))
    assert t.counts["uncertain"] == 1 and t.counts["consistent"] == 0
    assert t.uncertain[0].kub.status == "different"
    assert t.uncertain[0].kub.set == ["foomolol"]


def test_audit_kub_inconsistent_product_only_evidence_added(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity((1, "FOO 5 MG TABLET", "A10BK01", ["Foomolol"]))
    t = audit(
        identity, {"names": {"A10BK01": "dapagliflozin"}}, items, kub=_source(env)
    )
    assert t.counts["inconsistent"] == 1 and t.counts["consistent"] == 0
    assert t.inconsistent[0].kub.status == "equal"


def test_audit_kub_consistent_product_untouched(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity((1, "FOO 5 MG TABLET", "C07AB99", ["Foomolol"]))
    t = audit(identity, {"names": {"C07AB99": "foomolol"}}, items, kub=_source(env))
    assert t.consistent_evidence == {"who": 1} and t.kub_results == []


def test_audit_kub_atc_missing_unaudited_product_converted_to_kub_ingredient_class(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity((1, "FOO 5 MG TABLET", "C07", ["Foomolol"]))
    t = audit(identity, {"names": {}}, items, kub=_source(env))
    assert (
        t.counts["kub_ingredient"],
        t.counts["consistent"],
        t.counts["not_audited"],
    ) == (
        1,
        0,
        0,
    )
    assert t.unaudited_reasons == {}
    assert t.kub_results[0].previous_class == "not_audited"


def test_audit_kub_without_ingredient_unaudited_product_set_only_shown(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity((1, "FOO 5 MG TABLET", "C07AB99", []))
    t = audit(identity, {"names": {"C07AB99": "foomolol"}}, items, kub=_source(env))
    assert t.counts["not_audited"] == 1
    assert t.kub_results[0].kub.status == "different"
    assert t.kub_results[0].kub.set == ["foomolol"]


def test_audit_no_kub_writes_no_evidence():
    t = audit(_identity(), {"names": {}}, [])
    assert t.kub_evidence_available == "none" and t.kub_measurement == {}


def _brand_form_evidence(env, product, record_name):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record(record_name, "FOOMOLOL", "u1")]
    return _evidence(env, items, product, ["Foomolol"])


@pytest.mark.parametrize(
    ("product", "record", "sibling"),
    [
        ("FOO 25 MG TABLET (30 ADET)", "FOO 50 MG TABLET", True),  # güç farklı
        ("FOO 5 MG/10 MG TABLET", "FOO 5/10 MG TABLET", False),  # yazım farkı
        ("FOO %1 MERHEM", "FOO % 1 KREM", True),  # form farklı
        (
            "FOO 5 MG 30 FILM TABLET",
            "FOO 5 MG FILM KAPLI TABLET",
            False,
        ),  # paket sayısı
        ("FOO 5 MG TABLET", "FOO 5 MG TABLET", False),  # tam eşleşme
    ],
)
def test_kub_evidence_sibling_strength_or_form_not_matching_record_flagged(
    env, product, record, sibling
):
    k = _brand_form_evidence(env, product, record)
    assert k.status == "equal"  # kardeş KÜB kanıt sayılmaya devam eder
    assert k.sibling is sibling


def test_kub_evidence_sibling_default_is_false():
    assert KubEvidence(status="unreachable").sibling is False


def _different_consistent(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    document("bar", _section_2("Foomolol 5 mg"), "u2")
    items = [
        _record("FOO 5 MG TABLET", "FOOMOLOL", "u1"),
        _record("BAR 5 MG TABLET", "FOOMOLOL", "u2"),
    ]
    identity = _identity(
        (1, "FOO 5 MG TABLET", "C07AB99", ["Barmolol"]),
        (2, "BAR 5 MG TABLET", "C07AB99", ["Barmolol"]),
    )
    who = {"names": {"C07AB99": "barmolol"}}
    return identity, who, items


def _decision(barcode, drug_class):
    return KubMismatchDecision(
        barcode=barcode,
        name="X",
        mismatch_class=drug_class,
        rationale="g",
        kub_active_ingredient_line="Foomolol 5 mg",
    )


def test_audit_consistent_but_kub_different_product_without_manual_decision_unclassified_inconsistent(
    env,
):
    # K71: onaylanana kadar tutarsız; elle tabloda olmayan "different" ürün sessizce tutarlı kalmaz
    identity, who, items = _different_consistent(env)
    t = audit(identity, who, items, kub=_source(env))
    assert t.counts["consistent"] == 0 and t.counts["inconsistent"] == 2
    assert {(u.reason, u.evidence) for u in t.inconsistent} == {
        ("kub_mismatch_unclassified", "kub")
    }
    assert [(s.barcode, s.previous_class) for s in t.kub_results] == [
        (1, "consistent"),
        (2, "consistent"),
    ]
    assert t.kub_measurement == {"consistent": {"different": 2}}


def test_audit_kub_different_product_absent_from_manual_table_becomes_unclassified(
    env,
):
    identity, who, items = _different_consistent(env)
    manual = {1: _decision(1, "normalization")}
    t = audit(identity, who, items, kub=_source(env), kub_manual=manual)
    assert (t.counts["consistent"], t.counts["inconsistent"]) == (1, 1)
    assert [(u.barcode, u.reason) for u in t.inconsistent] == [
        (2, "kub_mismatch_unclassified")
    ]


def test_audit_kub_different_genuine_ingredient_error_counted_inconsistent_others_consistent(
    env,
):
    identity, who, items = _different_consistent(env)
    manual = {
        1: _decision(1, "real_ingredient_error"),
        2: _decision(2, "normalization"),
    }
    t = audit(identity, who, items, kub=_source(env), kub_manual=manual)
    assert (t.counts["inconsistent"], t.counts["consistent"]) == (1, 1)
    u = t.inconsistent[0]
    assert (u.barcode, u.reason, u.evidence) == (1, "kub_ingredient_differs", "kub")
    assert u.kub.set == ["foomolol"]  # düzeltme önerisi: KÜB etkeni


def test_audit_kub_manual_decision_not_applied_without_kub():
    identity = _identity((1, "FOO 5 MG TABLET", "C07AB99", ["Barmolol"]))
    t = audit(
        identity,
        {"names": {"C07AB99": "barmolol"}},
        [],
        kub_manual={1: _decision(1, "real_ingredient_error")},
    )
    assert t.counts["consistent"] == 1 and t.counts["inconsistent"] == 0


def test_audit_sibling_equal_consistent_product_recorded(env):
    document, _ = env
    document("foo", _section_2("Foomolol 5 mg"), "u1")
    items = [_record("FOO 50 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity((1, "FOO 25 MG TABLET", "C07AB99", ["Foomolol"]))
    t = audit(identity, {"names": {"C07AB99": "foomolol"}}, items, kub=_source(env))
    assert t.counts["consistent"] == 1
    assert t.kub_results[0].kub.sibling is True


def test_audit_atc_not_7_chars_kub_out_of_evidence_product_made_out_of_audit(env):
    document, _ = env
    document("foo", _section_2("Foomolol kuru ekstresi 5 mg"), "u1")
    items = [_record("FOO 5 MG TABLET", "FOOMOLOL", "u1")]
    identity = _identity(
        (1, "FOO 5 MG TABLET", "C07", ["Foomolol"]),
        (2, "BAR 5 MG TABLET", "C07", ["Foomolol"]),
    )
    t = audit(identity, {"names": {}}, items, kub=_source(env))
    assert t.kub_results[0].kub.status == "out_of_evidence"
    assert (t.counts["out_of_audit"], t.counts["not_audited"]) == (1, 1)
    assert t.out_of_audit[0].reason == "kub_out_of_evidence"
