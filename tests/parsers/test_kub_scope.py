import pytest

from rxlab.parsers import kub_scope as s

ATC_NULL_AFTER = 158
FREQUENT_AFTER = 254  # Why: K129/K130 sonrası 264 sık kök - 9 biyolojik - invalid_root, 2026-11-16 ölçümü


def _root(root, count, doc="d"):
    return {"root": root, "product_count": count, "doc_id": f"{doc}-{root}"}


def _combo(name, count):
    return {"combination": name, "product_count": count, "doc_id": f"c-{name}"}


def _scope(roots, atc=None, combos=()):
    hedef = {"root": roots, "combination": list(combos)}
    return s.build_scope(hedef, atc or {})


def _row(scope, root):
    return next(r for r in scope["roots"] if r["root"] == root)


def test_build_scope_orders_by_count_desc_then_name():
    sc = _scope([_root("B", 5), _root("C", 9), _root("A", 5)])
    assert [r["root"] for r in sc["roots"]] == ["C", "A", "B"]
    assert [r["rank"] for r in sc["roots"]] == [1, 2, 3]


@pytest.mark.parametrize("count, expected", [(11, False), (12, True), (13, True)])
def test_build_scope_threshold_is_twelve(count, expected):
    sc = _scope([_root("X", count)])
    assert _row(sc, "X")["in_frequent_list"] is expected


@pytest.mark.parametrize("prefix", s.BIOLOGIC_ATC_PREFIXES)
def test_build_scope_excludes_each_biologic_prefix_but_keeps_rank(prefix):
    sc = _scope(
        [_root("BIO", 20), _root("SMALL", 15)],
        {"BIO": {prefix + "01": "t"}, "SMALL": {"N02BE01": "t"}},
    )
    bio = _row(sc, "BIO")
    assert (bio["in_frequent_list"], bio["excluded_biologic"], bio["rank"]) == (
        False,
        prefix,
        1,
    )
    assert _row(sc, "SMALL")["in_frequent_list"] is True
    assert sc["frequent_before_exclusion"] == 2 and sc["frequent_count"] == 1
    assert [e["root"] for e in sc["excluded_biologic"]] == ["BIO"]


def test_build_scope_root_without_atc_stays_in_list_with_reason():
    sc = _scope([_root("NOATC", 14)])
    row = _row(sc, "NOATC")
    assert row["atc"] is None and row["atc_missing_reason"]
    assert row["in_frequent_list"] is True
    assert sc["atc_null_count"] == 1


def test_build_scope_conflicting_atc_is_reported_and_not_excluded():
    sc = _scope([_root("MIX", 14)], {"MIX": {"L04AB01": "a", "N02BE01": "b"}})
    row = _row(sc, "MIX")
    assert row["atc"] == ["L04AB01", "N02BE01"]
    assert row["excluded_biologic"] is None and row["in_frequent_list"] is True
    assert [c["root"] for c in sc["atc_conflicts"]] == ["MIX"]


def test_build_scope_combination_has_own_rank_and_never_in_frequent_list():
    sc = _scope([_root("A", 3)], combos=[_combo("X+Y", 50), _combo("P+Q", 60)])
    assert [c["combination"] for c in sc["combinations"]] == ["P+Q", "X+Y"]
    assert [c["combination_rank"] for c in sc["combinations"]] == [1, 2]
    assert sc["frequent_count"] == 0
    assert all("in_frequent_list" not in c for c in sc["combinations"])


def _cand(doc, date):
    return {
        "doc_id": doc,
        "product": f"P-{doc}",
        "firm": "F",
        "kub_date": date,
        "text_file": f"{doc}.txt",
    }


def _sample(frequent_roots, candidates, txt_names, size=2):
    roots = [_root(r, 20) for r in frequent_roots]
    return s.select_sample(_scope(roots), candidates, set(txt_names), size=size)


def test_select_sample_is_deterministic_and_sorted_before_sampling():
    names = [f"R{i:02d}" for i in range(10)]
    cands = {n: [_cand(f"{n}-1", "2024-01-01")] for n in names}
    txt = {f"{n}-1.txt" for n in names}
    a = _sample(names, cands, txt, size=4)
    b = _sample(list(reversed(names)), cands, txt, size=4)
    assert a == b and len(a) == 4
    assert all(r["class"] is None and r["quote"] is None for r in a)


def test_select_sample_picks_newest_text_kub_ties_by_smallest_doc_id():
    cands = {
        "A": [
            _cand("z", "2025-01-01"),
            _cand("b", "2025-01-01"),
            _cand("o", "2020-01-01"),
        ]
    }
    row = _sample(["A"], cands, {"z.txt", "b.txt", "o.txt"}, size=1)[0]
    assert row["doc_id"] == "b"


def test_select_sample_falls_back_when_target_has_no_text():
    sc = {"roots": [{"root": "A", "doc_id": "tgt", "in_frequent_list": True}]}
    cands = {"A": [_cand("tgt", "2026-01-01"), _cand("alt", "2019-01-01")]}
    row = s.select_sample(sc, cands, {"alt.txt"}, size=1)[0]
    assert (row["doc_id"], row["target_has_text"]) == ("alt", False)


def test_select_sample_without_any_text_raises_naming_root():
    with pytest.raises(ValueError, match="A"):
        _sample(["A"], {"A": [_cand("x", "2020-01-01")]}, set(), size=1)


@pytest.mark.parametrize(
    "line, expected",
    [
        ("ATC kodu: M05 BA07\n", "M05BA07"),
        ("ATC kodu: \nB01AF02", "B01AF02"),
        ("ATC Kodu \n : B03AB05", "B03AB05"),
        ("ATC Kodu : L04A B04", "L04AB04"),
        ("ATC kodu:  R06A E09", "R06AE09"),
        ("ATC sınıfı: N02BA01", "N02BA01"),
        ("ATC kodu: JO6BA01", "J06BA01"),
        ("ATC kodu: M05", None),
        ("ATC kodu: M05 ve diğer", None),
        ("Farmakoterapötik grup: Bifosfonat", None),
    ],
)
def test_kub_text_atc_reads_full_code_only(line, expected):
    assert s.kub_text_atc("5.1 Farmakodinamik özellikler\n" + line) == expected


def _product(name, atc, ingredients=("X",), cls="consistent"):
    return {
        "name": name,
        "atc": atc,
        "raw_ingredients": list(ingredients),
        "consistency_class": cls,
    }


def test_identity_atc_by_root_skips_topical_combination_and_inconsistent():
    got = s.identity_atc_by_root(
        [
            _product(
                "GENTA 80 MG ENJEKSIYONLUK COZELTI", "J01GB03", ["GENTAMISIN SULFAT"]
            ),
            _product("GENTA GOZ DAMLASI", "S01AA11", ["GENTAMISIN SULFAT"]),
            _product("X KREM", "D06AX07", ["GENTAMISIN"]),
            _product("A TABLET", "N02BE01", ["PARASETAMOL", "KAFEIN"]),
            _product("B TABLET", "N02BE51", ["PARASETAMOL"], cls="inconsistent"),
        ]
    )
    assert got == {"GENTAMISIN": {"J01GB03": "drug_identity"}}


def test_load_atc_by_root_prefers_target_kub_code_over_identity(tmp_path, monkeypatch):
    (tmp_path / "txt").mkdir()
    (tmp_path / "txt" / "a.txt").write_text("ATC kodu: M05 BA07", encoding="utf-8")
    monkeypatch.setattr(s, "KUB", tmp_path)
    monkeypatch.setattr(
        s,
        "identity_atc_by_root",
        lambda _, __=None: {
            "A": {"S01XX01": "drug_identity"},
            "B": {"N02BE01": "drug_identity"},
        },
    )
    monkeypatch.setattr(s, "ROOT", tmp_path)
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "drug_identity.json").write_text(
        '{"products": []}', encoding="utf-8"
    )
    hedef = {"root": [_root("A", 1), _root("B", 1)]}
    got = s.load_atc_by_root(hedef, {"d-A": "a.txt", "d-B": "b.txt"})
    assert got == {"A": {"M05BA07": "kub_text"}, "B": {"N02BE01": "drug_identity"}}


def test_build_scope_invalid_root_leaves_frequent_list_but_keeps_rank():
    sc = _scope([_root("KUBE BAKINIZ", 20), _root("OK", 15)])
    bad = _row(sc, "KUBE BAKINIZ")
    assert (bad["invalid_root"], bad["in_frequent_list"], bad["rank"]) == (
        True,
        False,
        1,
    )
    assert sc["invalid_roots"] == ["KUBE BAKINIZ"] and sc["frequent_count"] == 1


def test_main_check_detects_drift_and_accepts_identical(tmp_path, monkeypatch):
    monkeypatch.setattr(s, "build_all", lambda: {"a": 1})
    monkeypatch.setattr(s, "SCOPE_PATH", tmp_path / "scope.json")
    sample = tmp_path / "sample.json"
    sample.write_text("donuk", encoding="utf-8")
    monkeypatch.setattr(s, "SAMPLE_PATH", sample)
    assert s.main(["x", "check"]) == 1
    assert s.main(["x", "build"]) == 0
    assert s.main(["x", "check"]) == 0
    (tmp_path / "scope.json").write_text("{}", encoding="utf-8")
    assert s.main(["x", "check"]) == 1
    assert s.main(["x"]) == 2
    assert (
        sample.read_text(encoding="utf-8") == "donuk"
    )  # K126: örneklem dosyası dokunulmaz


HEDEF = s.KUB / "hedef.json"


@pytest.mark.skipif(
    not HEDEF.exists(), reason="sources/kub/hedef.json yok (sources/ git dışı)"
)
def test_real_scope_regenerated_counts():
    scope = s.build_all()
    assert len(scope["roots"]) + len(scope["combinations"]) == s.SCOPE_TOTAL == 2754
    assert scope["frequent_before_exclusion"] == 264
    assert scope["frequent_count"] == FREQUENT_AFTER
    assert scope["atc_null_count"] == ATC_NULL_AFTER


# Why: K129 (2): 9.34 incelemesindeki 14 çöp anahtar; tek liste kub_scope.INVALID_ROOTS.
K129_JUNK_ROOTS = (
    "BKZ. KUB",
    "ICERIGE BAKINIZ",
    "KUB E BAKINIZ",
    "KUB ICERIGINE BAKINIZ",
    "KUB ICERIGINE BAKINIZ.",
    "KUB'E BAKINIZ",
    "KUB.E BAKINIZ",
    "AMINOASITLER (KUB&APOS;E BAKINIZ)",
    "BIRDEN COK ETKIN MADDE ICERDIGINDEN KUB&APOS;E BAKINIZ",
    "KUB&APOS;E BAKINIZ",
    "KUB&APOS;E BAKINIZ.",
    "KUBE BAKINIZ&APOS;",
    "KT ICERIGINE BAKINIZ",
)
NEOVEN_ROOT_PREFIX = "HER BIR KAPSUL ETKIN MADDE OLARAK 4,5 MG"


def test_invalid_roots_include_k129_junk_keys():
    assert (
        len(K129_JUNK_ROOTS) == 13
    )  # 14. anahtar NEOVEN: uzun dizge, aşağıda önek ile
    assert set(K129_JUNK_ROOTS) <= s.INVALID_ROOTS
    assert sum(r.startswith(NEOVEN_ROOT_PREFIX) for r in s.INVALID_ROOTS) == 1
    assert "SAKUBITRIL" not in s.INVALID_ROOTS


def test_identity_atc_by_root_applies_root_override():
    products = [
        {
            "raw_ingredients": ["Vitamin D3"],
            "atc": "A11CC05",
            "consistency_class": "consistent",
            "name": "D VIT KAPSUL",
        }
    ]
    got = s.identity_atc_by_root(products, {"VITAMIN D3": {"root": "KOLEKALSIFEROL"}})
    assert got == {"KOLEKALSIFEROL": {"A11CC05": "drug_identity"}}
