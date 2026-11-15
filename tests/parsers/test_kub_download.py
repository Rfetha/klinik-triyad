import hashlib
import json

import httpx

from rxlab.parsers.kub_download import dosya_adi, indir, url_izinli_mi, url_kodla

OK = "https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/a.pdf"
PDF = b"%PDF-1.4 govde"


def _hedef(tmp_path, *urls):
    kok = [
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
    p.write_text(json.dumps({"kok": kok, "kombinasyon": []}), encoding="utf-8")
    return p


def _calistir(tmp_path, handler, *urls):
    client = httpx.Client(transport=httpx.MockTransport(handler))
    m = tmp_path / "manifest.json"
    sayim = indir(
        _hedef(tmp_path, *urls),
        tmp_path / "pdf",
        m,
        aralik=0,
        client=client,
        sleep=lambda s: None,
    )
    return sayim, json.loads(m.read_text(encoding="utf-8"))


def test_url_izinli_mi_yalniz_titck_https_storage():
    assert url_izinli_mi(OK)
    assert url_izinli_mi(OK.replace("//titck", "//www.titck"))
    assert not url_izinli_mi(OK.replace("https", "http"))
    assert not url_izinli_mi("https://evil.example/storage/a.pdf")
    assert not url_izinli_mi("https://titck.gov.tr.evil.example/storage/a.pdf")
    assert not url_izinli_mi("https://titck.gov.tr/baska/a.pdf")


def test_dosya_adi_kok_slug_ve_doc_id():
    assert dosya_adi({"kok": "METFORMIN HCL", "doc_id": "x1"}) == "metformin-hcl_x1.pdf"


def test_indir_basarili_manifest_ve_sha256(tmp_path):
    sayim, m = _calistir(tmp_path, lambda r: httpx.Response(200, content=PDF), OK)
    assert sayim == {"indirilen": 1, "atlanan": 0, "basarisiz": 0}
    assert m["indirilen"][0]["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert m["indirilen"][0]["eski_2015_oncesi"] is False
    assert (tmp_path / "pdf" / m["indirilen"][0]["dosya"]).read_bytes() == PDF


def test_indir_izinsiz_url_istek_atmadan_reddedilir(tmp_path):
    cagri = []
    sayim, m = _calistir(
        tmp_path,
        lambda r: cagri.append(r) or httpx.Response(200, content=PDF),
        "https://evil.example/storage/a.pdf",
    )
    assert sayim["basarisiz"] == 1 and not cagri
    assert m["basarisiz"][0]["neden"] == "URL izinli değil"


def test_indir_gecici_hata_yeniden_dener(tmp_path):
    yanitlar = iter([503, 429, 200])
    sayim, _ = _calistir(
        tmp_path, lambda r: httpx.Response(next(yanitlar), content=PDF), OK
    )
    assert sayim["indirilen"] == 1


def test_indir_kalici_hata_ve_pdf_olmayan_basarisiz_listesine(tmp_path):
    _, m = _calistir(tmp_path, lambda r: httpx.Response(404), OK)
    assert m["basarisiz"][0]["neden"] == "HTTP 404"
    (tmp_path / "b").mkdir()
    _, m = _calistir(
        tmp_path / "b", lambda r: httpx.Response(200, content=b"<html>"), OK
    )
    assert m["basarisiz"][0]["neden"] == "PDF değil"


def test_indir_surekli_5xx_tukenince_basarisiz(tmp_path):
    sayim, m = _calistir(tmp_path, lambda r: httpx.Response(500), OK)
    assert sayim["basarisiz"] == 1 and "4 deneme" in m["basarisiz"][0]["neden"]


def test_indir_devam_edilebilir_ikinci_kosuda_atlar(tmp_path):
    _calistir(tmp_path, lambda r: httpx.Response(200, content=PDF), OK)
    cagri = []
    sayim, _ = _calistir(
        tmp_path, lambda r: cagri.append(r) or httpx.Response(200, content=PDF), OK
    )
    assert sayim == {"indirilen": 0, "atlanan": 1, "basarisiz": 0} and not cagri


TABAN = "https://titck.gov.tr/storage/Archive/2019/kubKtAttachments/"
YUZDELI = {
    "Fastjel %2,5 jel-KÜB.pdf_31b9.pdf": "Fastjel%20%252,5%20jel-K",
    "Zelass %0.05 Göz Damlası, Çözelti-küb.pdf_31b9.pdf": "Zelass%20%250.05%20",
    "foamix %2 küb.pdf_31b9.pdf": "foamix%20%252%20k",
    "ANTİMAX %5 KREM-KÜB.pdf_31b9.pdf": "ANT%C4%B0MAX%20%255%20KREM",
    "Anti-Skab %5 deri kremi KÜB.pdf_31b9.pdf": "Anti-Skab%20%255%20deri",
}


def test_url_kodla_yalin_yuzde_25_olur_kodlu_dokunulmaz():
    assert url_kodla(TABAN + "foamix %2 k.pdf") == TABAN + "foamix %252 k.pdf"
    assert url_kodla(TABAN + "%C3%96 a %5") == TABAN + "%C3%96 a %255"
    assert url_kodla(TABAN + "%2") == TABAN + "%252"


def test_url_kodla_izin_denetimi_ayni_sonucu_verir():
    for ad in YUZDELI:
        assert url_izinli_mi(TABAN + ad) == url_izinli_mi(url_kodla(TABAN + ad))
    kotu = "http://titck.gov.tr/storage/a %5.pdf"
    assert url_izinli_mi(kotu) == url_izinli_mi(url_kodla(kotu)) is False
    kotu = "https://evil.example/storage/a %5.pdf"
    assert url_izinli_mi(kotu) == url_izinli_mi(url_kodla(kotu)) is False


def test_indir_kodlanmamis_yuzde_istekte_25_gider(tmp_path):
    yollar = []

    def handler(r):
        yollar.append(r.url.raw_path.decode())
        return httpx.Response(200, content=PDF)

    sayim, _ = _calistir(tmp_path, handler, *(TABAN + ad for ad in YUZDELI))
    assert sayim["indirilen"] == 5
    for yol, parca in zip(yollar, YUZDELI.values()):
        assert parca in yol


def test_indir_zaten_kodlu_url_bozulmaz(tmp_path):
    yollar = []

    def handler(r):
        yollar.append(r.url.raw_path.decode())
        return httpx.Response(200, content=PDF)

    _calistir(tmp_path, handler, TABAN + "%C3%96rnek.pdf")
    assert yollar == ["/storage/Archive/2019/kubKtAttachments/%C3%96rnek.pdf"]
