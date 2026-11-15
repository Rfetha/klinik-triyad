import httpx

from rxlab.parsers.atc_who import ayristir, ayristir_grup, indir

SAYFA = (
    "<table><tr><td>ATC code&nbsp;&nbsp;</td><td>Name&nbsp;&nbsp;</td></tr>"
    '<tr><td>A10BK01&nbsp;</td><td><a href="./?code=A10BK01">dapagliflozin</a>&nbsp;</td>'
    '<td align="right">10&nbsp;</td></tr>'
    "<tr><td>A10BK01&nbsp;</td><td>&nbsp;</td></tr></table>"
).encode("latin-1")


def test_ayristir_kodlu_satir_adi_dondurur():
    assert ayristir(SAYFA, "A10BK01") == "dapagliflozin"


def test_ayristir_kod_satiri_yoksa_none():
    assert ayristir(SAYFA, "A10BK02") is None


def test_ayristir_latin1_ve_buyuk_harf_kucultulur():
    s = '<tr><td>X01AA01&nbsp;</td><td><a href="x">K\xf6k &amp; Test</a>&nbsp;</td>'
    assert ayristir(s.encode("latin-1"), "X01AA01") == "k\xf6k & test"


def test_indir_onbellekteki_kodu_istemez_ve_gecici_hatada_geri_ceker(tmp_path):
    (tmp_path / "A10BK01.html").write_bytes(SAYFA)
    cagrilar = []

    def isle(istek):
        cagrilar.append(istek.url.params["code"])
        if len(cagrilar) == 1:
            return httpx.Response(429)
        return httpx.Response(200, content=SAYFA)

    client = httpx.Client(transport=httpx.MockTransport(isle))
    bekle = []
    n = indir(["A10BK01", "A10BK02"], tmp_path, client=client, sleep=bekle.append)
    assert n == 1 and cagrilar == ["A10BK02", "A10BK02"]
    assert (tmp_path / "A10BK02.html").exists() and bekle == [2]


def _grup_sayfasi(kod, govde):
    return (
        f'<p>x</p><br/>\n{kod} <b><a href="./?code={kod}&showdescription=no">Antacids with sodium bicarbonate</a></b><br/>'
        f"\n{govde}"
    ).encode("latin-1")


def test_ayristir_grup_besinci_duzeyi_olmayan_kodun_adini_dondurur():
    ham = _grup_sayfasi("A02AH", "<p>No ATC 5th levels are assigned in this group.</p>")
    assert ayristir_grup(ham, "A02AH") == "antacids with sodium bicarbonate"


def test_ayristir_grup_alt_kodlu_ya_da_satirli_sayfa_none():
    satirli = _grup_sayfasi(
        "A01AD", "<tr><td>A01AD01&nbsp;</td><td>epinephrine</td></tr>"
    )
    cocuklu = _grup_sayfasi(
        "C05B", '<p>C05BA <b><a href="./?code=C05BA">Heparins</a></b>'
    )
    assert ayristir_grup(satirli, "A01AD") is None
    assert ayristir_grup(cocuklu, "C05B") is None


def test_ayristir_grup_baska_kodun_sayfasi_none():
    assert ayristir_grup(_grup_sayfasi("A02AH", ""), "A02AG") is None
