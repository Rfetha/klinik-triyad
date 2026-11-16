import pytest

from rxlab.parsers import kub_primary as p

T, S, TR = p.TextState.TEXT, p.TextState.SCANNED, p.TextState.TRUNCATED


TEXTLESS = (46, 23)
REASONS = {"newer_other_doc": 463, "target": 2199, "target_textless_other_doc": 41}


def _doc(doc_id, date, state=T, firm=None, target=False, root="R"):
    return p.Doc(
        root, doc_id, firm or f"firm-{doc_id}", f"prod-{doc_id}", date, state, target
    )


def test_choose_primary_picks_newest_kub_date():
    got = p.choose_primary(
        [_doc("a", "2020-01-01", target=True), _doc("b", "2024-05-01")]
    )
    assert (got.doc_id, got.reason, got.candidates) == (
        "b",
        p.Reason.NEWER_OTHER_DOC,
        2,
    )
    assert got.target_doc_id == "a"


def test_choose_primary_keeps_target_when_it_is_newest():
    got = p.choose_primary(
        [_doc("a", "2024-01-01", target=True), _doc("b", "2020-01-01")]
    )
    assert (got.doc_id, got.reason) == ("a", p.Reason.TARGET)


def test_choose_primary_tie_prefers_target_then_alphabetical_doc_id():
    docs = [
        _doc("a", "2024-01-01"),
        _doc("c", "2024-01-01", target=True),
        _doc("b", "2024-01-01"),
    ]
    assert p.choose_primary(docs).doc_id == "c"
    assert (
        p.choose_primary([_doc("c", "2024-01-01"), _doc("b", "2024-01-01")]).doc_id
        == "b"
    )


def test_choose_primary_undated_candidate_goes_last():
    got = p.choose_primary([_doc("a", None, target=True), _doc("b", "1999-01-01")])
    assert got.doc_id == "b"
    only = p.choose_primary([_doc("a", None, target=True)])
    assert (only.doc_id, only.kub_date, only.reason) == ("a", None, p.Reason.TARGET)


@pytest.mark.parametrize("state", [S, TR, p.TextState.NOT_PDF, p.TextState.MISSING])
def test_choose_primary_ignores_textless_candidate_even_if_newest(state):
    got = p.choose_primary(
        [_doc("new", "2026-01-01", state), _doc("old", "2010-01-01", target=True)]
    )
    assert got.doc_id == "old" and got.candidates == 1


def test_choose_primary_textless_target_falls_to_other_firm():
    got = p.choose_primary(
        [_doc("t", "2026-01-01", S, target=True), _doc("x", "2015-01-01", firm="Y")]
    )
    assert (got.doc_id, got.firm, got.reason) == (
        "x",
        "Y",
        p.Reason.TARGET_TEXTLESS_OTHER_DOC,
    )


def test_choose_primary_without_text_returns_textless_with_target_reason():
    got = p.choose_primary(
        [_doc("t", "2026-01-01", S, target=True), _doc("x", "2015-01-01", TR)]
    )
    assert got == p.Textless("R", p.TextState.SCANNED, ("t", "x"))


def test_build_rows_separates_primary_textless_and_conflicts():
    docs = [
        _doc("a", "2020-01-01", firm="F1", target=True, root="A"),
        _doc("b", "2021-01-01", firm="F2", root="A"),
        _doc("c", "2022-01-01", firm="F2", root="A"),
        _doc("d", "2022-01-01", S, target=True, root="B"),
    ]
    out = p.build_files(docs, combinations={"B"})
    assert [r["root"] for r in out["primary"]["roots"]] == ["A"]
    assert out["primary"]["roots"][0]["doc_id"] == "c"
    assert [r["combination"] for r in out["textless"]["combinations"]] == ["B"]
    conflict = out["conflicts"]["roots"][0]
    assert conflict["root"] == "A" and conflict["differences"] is None
    assert [c["doc_id"] for c in conflict["candidates"]] == ["a", "b", "c"]


def test_build_files_single_firm_is_not_a_conflict():
    docs = [
        _doc("a", "2020-01-01", firm="F", target=True),
        _doc("b", "2021-01-01", firm="F"),
    ]
    assert p.build_files(docs, combinations=set())["conflicts"]["roots"] == []


def test_main_check_detects_drift_and_accepts_identical(tmp_path, monkeypatch):
    monkeypatch.setattr(
        p, "build_all", lambda: {"primary": {"a": 1}, "textless": {}, "conflicts": {}}
    )
    monkeypatch.setattr(p, "OUT_DIR", tmp_path)
    assert p.main(["x", "check"]) == 1
    assert p.main(["x", "build"]) == 0
    assert p.main(["x", "check"]) == 0
    (tmp_path / "primary.json").write_text("{}", encoding="utf-8")
    assert p.main(["x", "check"]) == 1
    assert p.main(["x"]) == 2


def test_combination_group_ignores_order_separator_and_salt_words():
    g = p.combination_group
    assert g("AMOKSISILIN + KLAVULANIK ASIT") == g("KLAVULANIK ASIT/AMOKSISILIN")
    assert g("AMPISILIN SODYUM + SULBAKTAM SODYUM") == g("SULBAKTAM, AMPISILIN")
    assert g("A + B") != g("A + C")


def test_build_files_group_rescues_textless_target_from_other_spelling():
    docs = [
        p.Doc("A + B", "t", "F1", "pt", "2020-01-01", S, True, group="G"),
        p.Doc("A, B", "x", "F2", "px", "2019-01-01", T, True, group="G"),
        p.Doc("B/A", "y", "F3", "py", "2021-01-01", T, False, group="G"),
    ]
    out = p.build_files(docs, combinations={"A + B", "A, B"})
    rows = {r["combination"]: r for r in out["primary"]["combinations"]}
    assert set(rows) == {"A + B", "A, B"} and out["textless"]["count"] == 0
    assert rows["A + B"]["doc_id"] == "y"
    assert rows["A + B"]["reason"] == "target_textless_other_doc"
    assert rows["A, B"]["reason"] == "newer_other_doc"
    assert len(out["conflicts"]["combinations"]) == 1  # grup başına tek satır


def test_build_files_flags_invalid_root_and_keeps_it_out_of_conflicts():
    docs = [
        _doc("a", "2020-01-01", firm="F1", target=True, root="KUBE BAKINIZ"),
        _doc("b", "2021-01-01", firm="F2", root="KUBE BAKINIZ"),
        _doc("c", "2020-01-01", target=True, root="ASPIRIN"),
    ]
    out = p.build_files(docs, combinations=set())
    flags = {r["root"]: r["invalid_root"] for r in out["primary"]["roots"]}
    assert flags == {"ASPIRIN": False, "KUBE BAKINIZ": True}
    assert out["conflicts"]["roots"] == []


def test_build_files_two_undated_candidates_tie_by_target_then_doc_id():
    docs = [_doc("b", None), _doc("a", None, target=True)]
    assert p.choose_primary(docs).doc_id == "a"


HEDEF = p.KUB / "hedef.json"


@pytest.mark.skipif(
    not HEDEF.exists(), reason="sources/kub/hedef.json yok (sources/ git dışı)"
)
def test_real_scope_regenerated_counts_and_check_matches_committed(monkeypatch):
    out = p.build_all()
    pr, tl = out["primary"], out["textless"]
    assert len(pr["roots"]) + len(tl["roots"]) == 1699
    assert len(pr["combinations"]) + len(tl["combinations"]) == 1073
    assert (len(tl["roots"]), len(tl["combinations"])) == TEXTLESS
    assert pr["meta"]["reason_counts"] == REASONS
    assert p.main(["x", "check"]) == 0


def test_build_files_note_mentions_ester_conflict_tracking():
    files = p.build_files([], set())
    assert "ester" in files["primary"]["meta"]["note"]
    assert "K129" in files["primary"]["meta"]["decisions"]
