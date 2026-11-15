import hashlib
import json

import httpx

from rxlab.parsers.kub_download import download, encode_url, file_name, is_url_allowed

OK = "https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/a.pdf"
PDF = b"%PDF-1.4 govde"


def _hedef(tmp_path, *urls):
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


def _calistir(tmp_path, handler, *urls):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    m = tmp_path / "manifest.json"
    count = download(
        _hedef(tmp_path, *urls),
        tmp_path / "pdf",
        m,
        interval=0,
        client=client,
        sleep=lambda s: None,
    )
    return count, json.loads(m.read_text(encoding="utf-8"))


def test_url_izinli_mi_yalniz_titck_https_storage():
    assert is_url_allowed(OK)
    assert is_url_allowed(OK.replace("//titck", "//www.titck"))
    assert not is_url_allowed(OK.replace("https", "http"))
    assert not is_url_allowed("https://evil.example/storage/a.pdf")
    assert not is_url_allowed("https://titck.gov.tr.evil.example/storage/a.pdf")
    assert not is_url_allowed("https://titck.gov.tr/baska/a.pdf")


def test_dosya_adi_kok_slug_ve_doc_id():
    assert file_name({"kok": "METFORMIN HCL", "doc_id": "x1"}) == "metformin-hcl_x1.pdf"


def test_indir_basarili_manifest_ve_sha256(tmp_path):
    count, m = _calistir(tmp_path, lambda r: httpx.Response(200, content=PDF), OK)
    assert count == {"indirilen": 1, "atlanan": 0, "basarisiz": 0}
    assert m["indirilen"][0]["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert m["indirilen"][0]["eski_2015_oncesi"] is False
    assert (tmp_path / "pdf" / m["indirilen"][0]["dosya"]).read_bytes() == PDF


def test_indir_izinsiz_url_istek_atmadan_reddedilir(tmp_path):
    cagri = []
    count, m = _calistir(
        tmp_path,
        lambda r: cagri.append(r) or httpx.Response(200, content=PDF),
        "https://evil.example/storage/a.pdf",
    )
    assert count["basarisiz"] == 1 and not cagri
    assert m["basarisiz"][0]["neden"] == "URL izinli değil"


def test_indir_gecici_hata_yeniden_dener(tmp_path):
    yanitlar = iter([503, 429, 200])
    count, _ = _calistir(
        tmp_path, lambda r: httpx.Response(next(yanitlar), content=PDF), OK
    )
    assert count["indirilen"] == 1


def test_indir_kalici_hata_ve_pdf_olmayan_basarisiz_listesine(tmp_path):
    _, m = _calistir(tmp_path, lambda r: httpx.Response(404), OK)
    assert m["basarisiz"][0]["neden"] == "HTTP 404"
    (tmp_path / "b").mkdir()
    _, m = _calistir(
        tmp_path / "b", lambda r: httpx.Response(200, content=b"<html>"), OK
    )
    assert m["basarisiz"][0]["neden"] == "PDF değil"


def test_indir_surekli_5xx_tukenince_basarisiz(tmp_path):
    count, m = _calistir(tmp_path, lambda r: httpx.Response(500), OK)
    assert count["basarisiz"] == 1 and "4 deneme" in m["basarisiz"][0]["neden"]


def test_indir_devam_edilebilir_ikinci_kosuda_atlar(tmp_path):
    _calistir(tmp_path, lambda r: httpx.Response(200, content=PDF), OK)
    cagri = []
    count, _ = _calistir(
        tmp_path, lambda r: cagri.append(r) or httpx.Response(200, content=PDF), OK
    )
    assert count == {"indirilen": 0, "atlanan": 1, "basarisiz": 0} and not cagri


TABAN = "https://titck.gov.tr/storage/Archive/2019/kubKtAttachments/"
YUZDELI = {
    "Fastjel %2,5 jel-KÜB.pdf_31b9.pdf": "Fastjel%20%252,5%20jel-K",
    "Zelass %0.05 Göz Damlası, Çözelti-küb.pdf_31b9.pdf": "Zelass%20%250.05%20",
    "foamix %2 küb.pdf_31b9.pdf": "foamix%20%252%20k",
    "ANTİMAX %5 KREM-KÜB.pdf_31b9.pdf": "ANT%C4%B0MAX%20%255%20KREM",
    "Anti-Skab %5 deri kremi KÜB.pdf_31b9.pdf": "Anti-Skab%20%255%20deri",
}


def test_url_kodla_yalin_yuzde_25_olur_kodlu_dokunulmaz():
    assert encode_url(TABAN + "foamix %2 k.pdf") == TABAN + "foamix %252 k.pdf"
    assert encode_url(TABAN + "%C3%96 a %5") == TABAN + "%C3%96 a %255"
    assert encode_url(TABAN + "%2") == TABAN + "%252"


def test_url_kodla_izin_denetimi_ayni_sonucu_verir():
    for name in YUZDELI:
        assert is_url_allowed(TABAN + name) == is_url_allowed(encode_url(TABAN + name))
    bad = "http://titck.gov.tr/storage/a %5.pdf"
    assert is_url_allowed(bad) == is_url_allowed(encode_url(bad)) is False
    bad = "https://evil.example/storage/a %5.pdf"
    assert is_url_allowed(bad) == is_url_allowed(encode_url(bad)) is False


def test_indir_kodlanmamis_yuzde_istekte_25_gider(tmp_path):
    paths = []

    def handler(r):
        paths.append(r.url.raw_path.decode())
        return httpx.Response(200, content=PDF)

    count, _ = _calistir(tmp_path, handler, *(TABAN + name for name in YUZDELI))
    assert count["indirilen"] == 5
    for path, part in zip(paths, YUZDELI.values()):
        assert part in path


def test_indir_zaten_kodlu_url_bozulmaz(tmp_path):
    paths = []

    def handler(r):
        paths.append(r.url.raw_path.decode())
        return httpx.Response(200, content=PDF)

    _calistir(tmp_path, handler, TABAN + "%C3%96rnek.pdf")
    assert paths == ["/storage/Archive/2019/kubKtAttachments/%C3%96rnek.pdf"]
