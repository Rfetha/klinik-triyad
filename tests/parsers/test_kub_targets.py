from rxlab.parsers.kub_targets import generate_targets, path, root


def _r(doc_id, name, ingredient, date, url="https://x/a.pdf"):
    return {
        "doc_id": doc_id,
        "titck_name": name,
        "active_ingredient": ingredient,
        "titck_firm": "F",
        "kub_date": date,
        "kub_url": url,
    }


def test_root_salt_dropped():
    assert root("METFORMIN HIDROKLORUR") == "METFORMIN"


def test_path_eye_drops_not_systemic():
    assert path("XYZ GOZ DAMLASI") == "eye"
    assert path("XYZ 500 MG FILM KAPLI TABLET") == "systemic"


def test_generate_targets_latest_systemic_kub_per_root():
    record = [
        _r("a", "GLIFOR 500 MG TABLET", "METFORMİN HİDROKLORÜR", "2020-01-01"),
        _r("b", "MATOFIN 1000 MG TABLET", "METFORMIN", "2024-05-01"),
        _r("c", "METFORMIN KREM", "METFORMIN", "2026-01-01"),  # topikal: seçilmez
        _r("d", "ARVELES KOMBI TABLET", "A + B", "2023-01-01"),
        _r("e", "SADECE GOZ DAMLASI", "TIMOLOL", "2023-01-01"),  # kök sistemik değil
        _r("f", "URL YOK TABLET", "PARASETAMOL", "2023-01-01", url=None),
    ]
    s = generate_targets(record)
    assert [(h["root"], h["doc_id"], h["product_count"]) for h in s["root"]] == [
        ("METFORMIN", "b", 3)
    ]
    assert [h["combination"] for h in s["combination"]] == ["A + B"]
    assert s["counts"]["root_total"] == 2


def test_generate_targets_same_date_smallest_doc_id():
    record = [
        _r("z9", "A 1 MG TABLET", "ETKEN", "2024-01-01"),
        _r("b1", "A 2 MG TABLET", "ETKEN", "2024-01-01"),
    ]
    assert generate_targets(record)["root"][0]["doc_id"] == "b1"


def test_generate_targets_empty_date_last():
    record = [
        _r("a", "A TABLET", "ETKEN", None),
        _r("b", "B TABLET", "ETKEN", "2010-01-01"),
    ]
    assert generate_targets(record)["root"][0]["doc_id"] == "b"
    assert generate_targets(record[:1])["root"][0]["doc_id"] == "a"
