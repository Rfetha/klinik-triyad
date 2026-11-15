"""WHO ATC/DDD dizininden (atcddd.fhi.no) ATC kodu adlarını indirir ve ayrıştırır (K60).

Ham HTML kod başına `sources/who_atc/<KOD>.html` altında önbelleklenir; var olan dosya yeniden istenmez.
Yanıt güvenilmez veridir: yalnız regex ile okunur, içindeki hiçbir şey yorumlanmaz.
Kullanım: python -I -m rxlab.parsers.atc_who [drug_ilaclardb_raw.json] [sources/who_atc] [rules/atc_who.json]
"""

import html
import json
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path

import httpx

from rxlab.contracts.atc_who import AtcWhoTablosu
from rxlab.contracts.table_meta import TabloUstVeri

URL = "https://atcddd.fhi.no/atc_ddd_index/?code={kod}"
DENEME_SAYISI = 4
KOD_DESENI = re.compile(r"[A-Z]\d\d[A-Z]{2}\d\d")
GRUP_DESENI = re.compile(r"[A-Z]\d\d[A-Z]{1,2}")


def ayristir(ham: bytes, kod: str) -> str | None:
    """Sayfadaki `kod` satırının adı; satır yoksa None. WHO sayfası ISO-8859-1'dir."""
    sayfa = ham.decode("latin-1")
    # Why: aynı kod birden çok satır olabilir (yol farkı); ilk satır adı taşır, sonrakilerin ad hücresi boştur
    m = re.search(
        rf"<tr><td>{kod}(?:&nbsp;)?</td><td>(?:<a [^>]*>)?([^<]+?)(?:</a>)?(?:&nbsp;)?</td>",
        sayfa,
    )
    return html.unescape(m.group(1)).strip().lower() if m else None


def ayristir_grup(ham: bytes, kod: str) -> str | None:
    """4./5. düzey `kod` WHO'da 5. düzeyi olmayan geçerli bir koddur: adı; alt kodlu ya da yoksa None."""
    sayfa = ham.decode("latin-1")
    m = re.search(rf"{kod} <b><a [^>]*>([^<]+)</a></b>", sayfa)
    if not m or re.search(rf"<td>{kod}\w|{kod}\w+ <b>", sayfa):
        return None
    return html.unescape(m.group(1)).strip().lower()


def _getir(client, kod, sleep) -> bytes:
    neden = ""
    for deneme in range(DENEME_SAYISI):
        if deneme:
            sleep(2**deneme)
        try:
            r = client.get(URL.format(kod=kod))
        except httpx.TransportError as e:
            neden = type(e).__name__
            continue
        if r.status_code == 429 or r.status_code >= 500:
            neden = f"HTTP {r.status_code}"
            continue
        r.raise_for_status()
        return r.content
    raise RuntimeError(f"{kod}: {neden} ({DENEME_SAYISI} deneme)")


def indir(kodlar, dizin, *, aralik=1.0, client=None, sleep=time.sleep) -> int:
    """Önbellekte olmayan kodları sırayla indirir; yapılan istek sayısını döndürür."""
    dizin = Path(dizin)
    dizin.mkdir(parents=True, exist_ok=True)
    client = client or httpx.Client(timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    istek = 0
    for kod in kodlar:
        yol = dizin / f"{kod}.html"
        if yol.exists():
            continue
        if istek:
            sleep(aralik)
        ham = _getir(client, kod, sleep)
        istek += 1
        yol.with_suffix(".tmp").write_bytes(ham)
        yol.with_suffix(".tmp").replace(yol)
    return istek


def uret(kimlik_yolu, dizin, cikti_yolu, *, istek_sayisi=0, bugun: date | None = None):
    kimlik = json.loads(Path(kimlik_yolu).read_text(encoding="utf-8"))
    kodlar = sorted(
        {u["atc"] for u in kimlik["urunler"] if KOD_DESENI.fullmatch(u["atc"])}
    )
    # Why: grup sayfaları yalnız önbellekteyse okunur (atc_tamamla'nın gereksindiği kodlar elle indirilir)
    grup_adlari = {}
    for kod in sorted(
        {u["atc"] for u in kimlik["urunler"] if GRUP_DESENI.fullmatch(u["atc"])}
    ):
        yol = Path(dizin) / f"{kod}.html"
        if yol.exists() and (ad := ayristir_grup(yol.read_bytes(), kod)):
            grup_adlari[kod] = ad
    adlar, yok = {}, []
    for kod in kodlar:
        ad = ayristir((Path(dizin) / f"{kod}.html").read_bytes(), kod)
        if ad is None:
            yok.append(kod)
        else:
            adlar[kod] = ad
    ust = TabloUstVeri(
        tablo="atc_who",
        kaynak="WHO ATC/DDD Index, atcddd.fhi.no",
        kural_surum_tarihi=bugun or date.today(),
        gecerlilik_son=None,
    )
    tablo = AtcWhoTablosu(
        ust=ust, adlar=adlar, bulunamayan=yok, grup_adlari=grup_adlari
    )
    Path(cikti_yolu).write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return tablo


def _kaynak_yaz(dizin, istek):
    yol = Path(dizin) / "KAYNAK.txt"
    onceki = 0
    if yol.exists():
        m = re.search(r"istek_sayisi: (\d+)", yol.read_text(encoding="utf-8"))
        onceki = int(m.group(1)) if m else 0
    yol.write_text(
        f"kaynak: {URL}\nson_cekim: {datetime.now().astimezone().isoformat()}\n"
        f"istek_sayisi: {onceki + istek}\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    kimlik, dizin, cikti = (sys.argv[1:] + [None] * 3)[:3]
    kimlik = kimlik or "rules/archive/drug_ilaclardb_raw.json"
    dizin = dizin or "sources/who_atc"
    cikti = cikti or "rules/atc_who.json"
    veri = json.loads(Path(kimlik).read_text(encoding="utf-8"))
    kodlar = sorted(
        {u["atc"] for u in veri["urunler"] if KOD_DESENI.fullmatch(u["atc"])}
    )
    n = indir(kodlar, dizin)
    _kaynak_yaz(dizin, n)
    t = uret(kimlik, dizin, cikti, istek_sayisi=n)
    print(f"istek={n} kod={len(kodlar)} bulunamayan={len(t.bulunamayan)}")
