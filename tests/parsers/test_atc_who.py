import httpx

from rxlab.parsers.atc_who import download, parse, parse_group

PAGE = (
    "<table><tr><td>ATC code&nbsp;&nbsp;</td><td>Name&nbsp;&nbsp;</td></tr>"
    '<tr><td>A10BK01&nbsp;</td><td><a href="./?code=A10BK01">dapagliflozin</a>&nbsp;</td>'
    '<td align="right">10&nbsp;</td></tr>'
    "<tr><td>A10BK01&nbsp;</td><td>&nbsp;</td></tr></table>"
).encode("latin-1")


def test_parse_coded_row_returns_name():
    assert parse(PAGE, "A10BK01") == "dapagliflozin"


def test_parse_no_code_row_returns_none():
    assert parse(PAGE, "A10BK02") is None


def test_parse_latin1_and_uppercase_lowercased():
    s = '<tr><td>X01AA01&nbsp;</td><td><a href="x">K\xf6k &amp; Test</a>&nbsp;</td>'
    assert parse(s.encode("latin-1"), "X01AA01") == "k\xf6k & test"


def test_download_cached_code_not_requested_and_backs_off_on_transient_error(tmp_path):
    (tmp_path / "A10BK01.html").write_bytes(PAGE)
    calls = []

    def process(request):
        calls.append(request.url.params["code"])
        if len(calls) == 1:
            return httpx.Response(429)
        return httpx.Response(200, content=PAGE)

    client = httpx.Client(transport=httpx.MockTransport(process))
    wait = []
    n = download(["A10BK01", "A10BK02"], tmp_path, client=client, sleep=wait.append)
    assert n == 1 and calls == ["A10BK02", "A10BK02"]
    assert (tmp_path / "A10BK02.html").exists() and wait == [2]


def _group_page(code, body):
    return (
        f'<p>x</p><br/>\n{code} <b><a href="./?code={code}&showdescription=no">Antacids with sodium bicarbonate</a></b><br/>'
        f"\n{body}"
    ).encode("latin-1")


def test_parse_group_returns_name_of_code_without_fifth_level():
    raw = _group_page("A02AH", "<p>No ATC 5th levels are assigned in this group.</p>")
    assert parse_group(raw, "A02AH") == "antacids with sodium bicarbonate"


def test_parse_group_page_with_subcodes_or_rows_none():
    with_rows = _group_page(
        "A01AD", "<tr><td>A01AD01&nbsp;</td><td>epinephrine</td></tr>"
    )
    pediatric = _group_page(
        "C05B", '<p>C05BA <b><a href="./?code=C05BA">Heparins</a></b>'
    )
    assert parse_group(with_rows, "A01AD") is None
    assert parse_group(pediatric, "C05B") is None


def test_parse_group_other_codes_page_none():
    assert parse_group(_group_page("A02AH", ""), "A02AG") is None
