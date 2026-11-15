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

from rxlab.contracts.atc_who import AtcWhoTable
from rxlab.contracts.table_meta import TableMeta

URL = "https://atcddd.fhi.no/atc_ddd_index/?code={kod}"
RETRY_COUNT = 4
CODE_PATTERN = re.compile(r"[A-Z]\d\d[A-Z]{2}\d\d")
GROUP_PATTERN = re.compile(r"[A-Z]\d\d[A-Z]{1,2}")


def parse(raw: bytes, code: str) -> str | None:
    """Sayfadaki `kod` satırının adı; satır yoksa None. WHO sayfası ISO-8859-1'dir."""
    page = raw.decode("latin-1")
    # Why: aynı kod birden çok satır olabilir (yol farkı); ilk satır adı taşır, sonrakilerin ad hücresi boştur
    m = re.search(
        rf"<tr><td>{code}(?:&nbsp;)?</td><td>(?:<a [^>]*>)?([^<]+?)(?:</a>)?(?:&nbsp;)?</td>",
        page,
    )
    return html.unescape(m.group(1)).strip().lower() if m else None


def parse_group(raw: bytes, code: str) -> str | None:
    """4./5. düzey `kod` WHO'da 5. düzeyi olmayan geçerli bir koddur: adı; alt kodlu ya da yoksa None."""
    page = raw.decode("latin-1")
    m = re.search(rf"{code} <b><a [^>]*>([^<]+)</a></b>", page)
    if not m or re.search(rf"<td>{code}\w|{code}\w+ <b>", page):
        return None
    return html.unescape(m.group(1)).strip().lower()


def _get(client, code, sleep) -> bytes:
    reason = ""
    for attempt in range(RETRY_COUNT):
        if attempt:
            sleep(2**attempt)
        try:
            r = client.get(URL.format(kod=code))
        except httpx.TransportError as e:
            reason = type(e).__name__
            continue
        if r.status_code == 429 or r.status_code >= 500:
            reason = f"HTTP {r.status_code}"
            continue
        r.raise_for_status()
        return r.content
    raise RuntimeError(f"{code}: {reason} ({RETRY_COUNT} deneme)")


def download(codes, directory, *, interval=1.0, client=None, sleep=time.sleep) -> int:
    """Önbellekte olmayan kodları sırayla indirir; yapılan istek sayısını döndürür."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    client = client or httpx.Client(timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    request = 0
    for code in codes:
        path = directory / f"{code}.html"
        if path.exists():
            continue
        if request:
            sleep(interval)
        raw = _get(client, code, sleep)
        request += 1
        path.with_suffix(".tmp").write_bytes(raw)
        path.with_suffix(".tmp").replace(path)
    return request


def generate(
    identity_path, directory, output_path, *, request_count=0, today: date | None = None
):
    identity = json.loads(Path(identity_path).read_text(encoding="utf-8"))
    codes = sorted(
        {u["atc"] for u in identity["urunler"] if CODE_PATTERN.fullmatch(u["atc"])}
    )
    # Why: grup sayfaları yalnız önbellekteyse okunur (complete_atc'nın gereksindiği kodlar elle indirilir)
    group_names = {}
    for code in sorted(
        {u["atc"] for u in identity["urunler"] if GROUP_PATTERN.fullmatch(u["atc"])}
    ):
        path = Path(directory) / f"{code}.html"
        if path.exists() and (name := parse_group(path.read_bytes(), code)):
            group_names[code] = name
    names, none = {}, []
    for code in codes:
        name = parse((Path(directory) / f"{code}.html").read_bytes(), code)
        if name is None:
            none.append(code)
        else:
            names[code] = name
    meta = TableMeta(
        tablo="atc_who",
        kaynak="WHO ATC/DDD Index, atcddd.fhi.no",
        kural_surum_tarihi=today or date.today(),
        gecerlilik_son=None,
    )
    table = AtcWhoTable(
        ust=meta, adlar=names, bulunamayan=none, grup_adlari=group_names
    )
    Path(output_path).write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return table


def _write_source(directory, request):
    path = Path(directory) / "KAYNAK.txt"
    previous = 0
    if path.exists():
        m = re.search(r"istek_sayisi: (\d+)", path.read_text(encoding="utf-8"))
        previous = int(m.group(1)) if m else 0
    path.write_text(
        f"kaynak: {URL}\nson_cekim: {datetime.now().astimezone().isoformat()}\n"
        f"istek_sayisi: {previous + request}\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    identity, directory, output = (sys.argv[1:] + [None] * 3)[:3]
    identity = identity or "rules/archive/drug_ilaclardb_raw.json"
    directory = directory or "sources/who_atc"
    output = output or "rules/atc_who.json"
    data = json.loads(Path(identity).read_text(encoding="utf-8"))
    codes = sorted(
        {u["atc"] for u in data["urunler"] if CODE_PATTERN.fullmatch(u["atc"])}
    )
    n = download(codes, directory)
    _write_source(directory, n)
    t = generate(identity, directory, output, request_count=n)
    print(f"istek={n} kod={len(codes)} bulunamayan={len(t.bulunamayan)}")
