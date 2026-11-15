import hashlib
import json

import httpx

from rxlab.parsers.kub_download import download, encode_url, file_name, is_url_allowed

OK = "https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/a.pdf"
PDF = b"%PDF-1.4 govde"


def _target(tmp_path, *urls):
    root = [
        {
            "kok": f"ETKEN {i}",
            "doc_id": f"d{i}",
            "urun": "U",
            "firma": "F",
            "kub_tarihi": "2025-01-01",
            "url": u,
        }
        for i, u in enumerate(urls)
    ]
    p = tmp_path / "hedef.json"
    p.write_text(json.dumps({"kok": root, "kombinasyon": []}), encoding="utf-8")
    return p


def _run(tmp_path, handler, *urls):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    m = tmp_path / "manifest.json"
    count = download(
        _target(tmp_path, *urls),
        tmp_path / "pdf",
        m,
        interval=0,
        client=client,
        sleep=lambda s: None,
    )
    return count, json.loads(m.read_text(encoding="utf-8"))


def test_is_url_allowed_only_titck_https_storage():
    assert is_url_allowed(OK)
    assert is_url_allowed(OK.replace("//titck", "//www.titck"))
    assert not is_url_allowed(OK.replace("https", "http"))
    assert not is_url_allowed("https://evil.example/storage/a.pdf")
    assert not is_url_allowed("https://titck.gov.tr.evil.example/storage/a.pdf")
    assert not is_url_allowed("https://titck.gov.tr/baska/a.pdf")


def test_file_name_root_slug_and_doc_id():
    assert file_name({"kok": "METFORMIN HCL", "doc_id": "x1"}) == "metformin-hcl_x1.pdf"


def test_download_success_manifest_and_sha256(tmp_path):
    count, m = _run(tmp_path, lambda r: httpx.Response(200, content=PDF), OK)
    assert count == {"indirilen": 1, "atlanan": 0, "basarisiz": 0}
    assert m["indirilen"][0]["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert m["indirilen"][0]["eski_2015_oncesi"] is False
    assert (tmp_path / "pdf" / m["indirilen"][0]["dosya"]).read_bytes() == PDF


def test_download_disallowed_url_rejected_without_request(tmp_path):
    call = []
    count, m = _run(
        tmp_path,
        lambda r: call.append(r) or httpx.Response(200, content=PDF),
        "https://evil.example/storage/a.pdf",
    )
    assert count["basarisiz"] == 1 and not call
    assert m["basarisiz"][0]["neden"] == "URL izinli değil"


def test_download_transient_error_retries(tmp_path):
    responses = iter([503, 429, 200])
    count, _ = _run(
        tmp_path, lambda r: httpx.Response(next(responses), content=PDF), OK
    )
    assert count["indirilen"] == 1


def test_download_permanent_error_and_non_pdf_go_to_failed_list(tmp_path):
    _, m = _run(tmp_path, lambda r: httpx.Response(404), OK)
    assert m["basarisiz"][0]["neden"] == "HTTP 404"
    (tmp_path / "b").mkdir()
    _, m = _run(tmp_path / "b", lambda r: httpx.Response(200, content=b"<html>"), OK)
    assert m["basarisiz"][0]["neden"] == "PDF değil"


def test_download_persistent_5xx_fails_when_exhausted(tmp_path):
    count, m = _run(tmp_path, lambda r: httpx.Response(500), OK)
    assert count["basarisiz"] == 1 and "4 deneme" in m["basarisiz"][0]["neden"]


def test_download_resumable_skips_on_second_run(tmp_path):
    _run(tmp_path, lambda r: httpx.Response(200, content=PDF), OK)
    call = []
    count, _ = _run(
        tmp_path, lambda r: call.append(r) or httpx.Response(200, content=PDF), OK
    )
    assert count == {"indirilen": 0, "atlanan": 1, "basarisiz": 0} and not call


RULE_BASE = "https://titck.gov.tr/storage/Archive/2019/kubKtAttachments/"
PERCENT_ENCODED = {
    "Fastjel %2,5 jel-KÜB.pdf_31b9.pdf": "Fastjel%20%252,5%20jel-K",
    "Zelass %0.05 Göz Damlası, Çözelti-küb.pdf_31b9.pdf": "Zelass%20%250.05%20",
    "foamix %2 küb.pdf_31b9.pdf": "foamix%20%252%20k",
    "ANTİMAX %5 KREM-KÜB.pdf_31b9.pdf": "ANT%C4%B0MAX%20%255%20KREM",
    "Anti-Skab %5 deri kremi KÜB.pdf_31b9.pdf": "Anti-Skab%20%255%20deri",
}


def test_encode_url_bare_percent_becomes_25_encoded_untouched():
    assert encode_url(RULE_BASE + "foamix %2 k.pdf") == RULE_BASE + "foamix %252 k.pdf"
    assert encode_url(RULE_BASE + "%C3%96 a %5") == RULE_BASE + "%C3%96 a %255"
    assert encode_url(RULE_BASE + "%2") == RULE_BASE + "%252"


def test_encode_url_allow_check_gives_same_result():
    for name in PERCENT_ENCODED:
        assert is_url_allowed(RULE_BASE + name) == is_url_allowed(
            encode_url(RULE_BASE + name)
        )
    bad = "http://titck.gov.tr/storage/a %5.pdf"
    assert is_url_allowed(bad) == is_url_allowed(encode_url(bad)) is False
    bad = "https://evil.example/storage/a %5.pdf"
    assert is_url_allowed(bad) == is_url_allowed(encode_url(bad)) is False


def test_download_unencoded_percent_goes_as_25_in_request(tmp_path):
    paths = []

    def handler(r):
        paths.append(r.url.raw_path.decode())
        return httpx.Response(200, content=PDF)

    count, _ = _run(tmp_path, handler, *(RULE_BASE + name for name in PERCENT_ENCODED))
    assert count["indirilen"] == 5
    for path, part in zip(paths, PERCENT_ENCODED.values()):
        assert part in path


def test_download_already_encoded_url_not_broken(tmp_path):
    paths = []

    def handler(r):
        paths.append(r.url.raw_path.decode())
        return httpx.Response(200, content=PDF)

    _run(tmp_path, handler, RULE_BASE + "%C3%96rnek.pdf")
    assert paths == ["/storage/Archive/2019/kubKtAttachments/%C3%96rnek.pdf"]
