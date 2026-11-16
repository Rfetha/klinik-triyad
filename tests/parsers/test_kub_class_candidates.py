import json

from rxlab.parsers import kub_class_candidates as c
from rxlab.text import normalize_class_key


def _page(n, body):
    return f"<<<SAYFA {n}>>>\n{body}\n"


TEXT = (
    _page(1, "4.4. Özel uyarılar\nNSAİİ'ler bu bölümde sayılmaz.\n")
    + _page(
        2,
        "4.5. Diğer tıbbi ürünler ile etkileşimler\nGüçlü CYP3A4 inhibitörleri (örn. klaritromisin)\n"
        "ile birlikte dikkat.\n",
    )
    + _page(
        3,
        "MAO\ninhibitörleri ve NSAİİ ilaçlar artırır.\n4.6. Gebelik\nGüçlü CYP3A4 inhibitörleri\n",
    )
)


def test_section_45_returns_only_section_lines_with_pages():
    got = c.section_45(TEXT)
    assert [p for p, _ in got] == [2, 3]
    assert "NSAİİ'ler" not in " ".join(t for _, t in got)
    assert "Gebelik" not in " ".join(t for _, t in got)


def test_section_45_without_heading_is_empty():
    assert c.section_45(_page(1, "4.4. Uyarılar\nmetin")) == []


def test_class_hits_counts_each_class_once_per_document_and_keeps_page():
    hits = c.class_hits(c.section_45(TEXT))
    assert set(hits) == {
        "guclu cyp3a4 inhibitorleri",
        "cyp3a4 inhibitorleri",
        "mao inhibitorleri",
        "nsaii",
    }
    page, quote = hits["guclu cyp3a4 inhibitorleri"]
    assert page == 2 and "Güçlü CYP3A4 inhibitörleri" in quote


def test_class_hits_matches_decomposed_dotted_i():
    pages = [(1, "NSAİİ ilaçlar")]
    assert "nsaii" in c.class_hits(pages)


def test_count_classes_over_primary_docs(tmp_path):
    txt = tmp_path / "txt"
    txt.mkdir()
    (txt / "a_aaaaaaaaaaaaaaaa.txt").write_text(TEXT, encoding="utf-8")
    (txt / "b_bbbbbbbbbbbbbbbb.txt").write_text(TEXT, encoding="utf-8")
    primary = tmp_path / "primary.json"
    row = lambda i, inv=False: {"doc_id": i * 16, "invalid_root": inv}
    primary.write_text(
        json.dumps(
            {"roots": [row("a"), row("b"), row("c", True)], "combinations": [row("a")]}
        )
    )
    docs = c.primary_docs(primary, txt)
    assert sorted(docs) == ["a" * 16, "b" * 16]
    result = c.count_classes(docs)
    assert result["mao inhibitorleri"]["count"] == 2
    assert len(result["mao inhibitorleri"]["examples"]) == 2
    assert result["mao inhibitorleri"]["examples"][0]["doc_id"] == "a" * 16


def test_lexicon_keys_are_unique_after_class_key():
    assert len(c.LEXICON) == len(c._LEXICON)


def test_section_45_accepts_heading_without_space_after_dot():
    got = c.section_45(
        _page(1, "4.5.Diğer etkileşimler\nMAO inhibitörleri\n4.6.Gebelik\nx")
    )
    assert (
        [p for p, _ in got] == [1] and "MAO" in got[0][1] and "Gebelik" not in got[0][1]
    )


def test_class_key_keeps_digits_so_cyp_isoforms_stay_apart():
    assert normalize_class_key("CYP3A4 inhibitörleri") == "cyp3a4 inhibitorleri"
    assert normalize_class_key("CYP1A2 inhibitörleri") != normalize_class_key(
        "CYP3A4 inhibitörleri"
    )
    assert normalize_class_key("COX-2 inhibitörleri") == "cox 2 inhibitorleri"
    assert normalize_class_key("H1 reseptör antagonistleri") != normalize_class_key(
        "H2 reseptör antagonistleri"
    )


def test_section_45_does_not_reenter_on_cross_reference_lines():
    body = (
        "4.5. Diğer etkileşimler\nMAO inhibitörleri\n4.6. Gebelik\n"
        "4.5.). atıf\n4.5 mg doz\nNSAİİ ilaçlar\n"
    )
    got = " ".join(t for _, t in c.section_45(_page(1, body)))
    assert "MAO" in got and "NSAİİ" not in got


def test_section_45_ends_at_later_headings_such_as_5_2():
    body = "4.5. Diğer etkileşimler\nMAO inhibitörleri\n5.2. Farmakokinetik\nCYP1A2 inhibitörleri\n"
    got = " ".join(t for _, t in c.section_45(_page(1, body)))
    assert "CYP1A2" not in got


def test_class_forms_lists_inflected_surface_keys():
    forms = c.class_forms(
        [(1, "güçlü bir CYP3A4 inhibitörü ve CYP3A4 inhibitörlerinin")]
    )
    assert {"cyp3a4 inhibitorlerinin"} <= forms["cyp3a4 inhibitorleri"]
    assert "guclu bir cyp3a4 inhibitoru" in forms["guclu cyp3a4 inhibitorleri"]


def test_lexicon_splits_cyp_isoforms_and_h1_from_h2():
    hits = c.class_hits(
        [(1, "CYP1A2 inhibitörleri, CYP2C19 inhibitörleri, H1 reseptör antagonistleri")]
    )
    assert {
        "cyp1a2 inhibitorleri",
        "cyp2c19 inhibitorleri",
        "h1 reseptor antagonistleri",
    } <= set(hits)
    assert "h2 reseptor antagonistleri" not in hits
