"""K64 örneklemi: KÜB'üne ulaşılan "tutarlı" ürünlerden 100'lük rastgele örneklem ve "KÜB farklı" listesi.

Kullanım: `uv run python -m rxlab.parsers.kub_sampling` -> reports/2.8-kub-sampling.{json,md}.
Evren: KÜB öncesi "tutarlı" ürünlerden kendi KÜB'üne ulaşılanlar (K64'ün "tutarlı ürünlerden" evreninden dardır).
"""

import json
import math
import random
import sys
from pathlib import Path

from rxlab.parsers.drug_consistency import _titck_etkenler, karar, madde_sozlugu
from rxlab.parsers.kub_evidence import KubKaynagi
from rxlab.parsers.titck_match import titck_indeksi

TOHUM = 20261114
BOYUT = 100
Z = 1.96  # %95 Wilson

# Elle sınıflama (tur 5: "KÜB farklı" 18 ürünün Bölüm 2 metniyle okunması), barkod -> sınıf.
GERCEK_YANLIS, AYRISTIRICI, NORMALLESTIRME = (
    "gerçek yanlış",
    "ayrıştırıcı",
    "normalleştirme",
)
ELLE_SINIF = {
    8697927091604: GERCEK_YANLIS,  # AIRCOMB: levosetirizin / desloratadin
    8699680092218: GERCEK_YANLIS,  # FAMTREC: KÜB ibuprofen+famotidin
    8699591090112: GERCEK_YANLIS,  # ASEKET: parasetamol+kafein / parasetamol+deksketoprofen
    8697927094261: GERCEK_YANLIS,  # DEXPADU
    8699570570147: GERCEK_YANLIS,  # A-FERIN PLUS
    8699593950209: AYRISTIRICI,  # BYANNLI: cümle artığı
    8682983334048: AYRISTIRICI,  # CONTRA-K: "granül"
    8681026050969: AYRISTIRICI,  # DROSPERA: "biri"
    8697621220638: AYRISTIRICI,  # PICOPREP: "hafif magnezyum oksit" -> "hafif oksit"
    8699828090670: NORMALLESTIRME,  # DECAVIT: genel ad
    8699262090649: NORMALLESTIRME,  # IRDAPIN: KÜB yazım hatası "amlodopin"
    8699552090489: NORMALLESTIRME,  # COVERSYL PLUS: tert-butilamin
    8699228090096: NORMALLESTIRME,  # SEVIKAR: medoksomil
    8699525098238: NORMALLESTIRME,  # REVOPAG: olamin / seskietanolamin
    8699525096791: NORMALLESTIRME,  # REVOPAG
    8699552010630: NORMALLESTIRME,  # COVERAM: arjinin
    8697637750143: NORMALLESTIRME,  # TURKTIPSAN: epinefrin / adrenalin
    8699559210040: NORMALLESTIRME,  # PURINOL: hippurat / anhidrometilensitrat
}
# Aday işaretleri (inceleme tur 6 bulgu 4); elle sınıflama DEĞİL, yalnız okunacak liste.
ADAY_ATC = {
    "N02BE51": "kafein kalıbı (parasetamol+kafein)",
    "R03DC53": "levosetirizin / desloratadin",
}
ADAY_AD = (
    "AXIVOL PLUS",
    "DOPADEX SR",
    "ARTROPAN",
    "CAFERGOT",
    "IBUCOLD C",
    "COLDAWAY C",
    "FOSEMAZON",
    "TESROJECT",
)


def wilson(k: int, n: int) -> tuple[float, float]:
    p = k / n
    payda = 1 + Z**2 / n
    orta = (p + Z**2 / (2 * n)) / payda
    yari = Z * math.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / payda
    return orta - yari, orta + yari


def _aday(urun: dict) -> str:
    ad = " ".join(urun["ad"].split())
    nedenler = [ADAY_ATC[urun["atc"]]] if urun["atc"] in ADAY_ATC else []
    nedenler += [f"tek tek sayılan ({o})" for o in ADAY_AD if ad.startswith(o)]
    return "; ".join(nedenler)


def uret() -> dict:
    kimlik = json.loads(Path("rules/archive/drug_ilaclardb_raw.json").read_text(encoding="utf-8"))
    who = json.loads(Path("rules/atc_who.json").read_text(encoding="utf-8"))
    adlar = who["adlar"]
    liste = json.loads(
        Path("sources/kub/titck_liste/liste.json").read_text(encoding="utf-8")
    )["data"]
    indeks, sozluk = titck_indeksi(liste), madde_sozlugu(adlar)
    kub_dizini = Path("sources/kub")
    kub = KubKaynagi(
        [
            kub_dizini / f"{a}.json"
            for a in ("manifest", "manifest_guncel", "manifest_elle")
        ],
        kub_dizini / "txt",
    )
    tutarli = 0
    evren = []
    for u in kimlik["urunler"]:
        if not u["etkenler"] or len(u["atc"]) != 7 or u["atc"] not in adlar:
            continue
        titck, adim = _titck_etkenler(u["ad"], indeks)
        sinif, _, kanit = karar(u["etkenler"], adlar[u["atc"]], titck, adim, sozluk)
        if sinif != "tutarli":
            continue
        tutarli += 1
        k = kub.kanit(u["ad"], u["etkenler"], indeks)
        if k.durum != "ulasilamadi":
            evren.append((u, kanit, k))
    evren.sort(key=lambda x: x[0]["barkod"])
    erisilen = len(evren)

    def satir(u, kanit, k, sinif):
        return {
            "barkod": u["barkod"],
            "ad": " ".join(u["ad"].split()),
            "atc": u["atc"],
            "ilaclardb_etkenler": u["etkenler"],
            "kanit": kanit,
            "kub_kume": k.kume,
            "sonuc": k.durum,
            "elle_sinif": sinif,
        }

    orneklem = random.Random(TOHUM).sample(evren, BOYUT)
    ornek_satirlar = [
        satir(
            u,
            kn,
            k,
            ELLE_SINIF.get(
                u["barkod"], "" if k.durum != "kanit_disi" else "ölçüm dışı"
            ),
        )
        for u, kn, k in orneklem
    ]
    farkli = [
        {**satir(u, kn, k, ""), "aday": _aday(u)}
        for u, kn, k in evren
        if k.durum == "farkli"
    ]
    sonuc_sayim: dict[str, int] = {}
    for s in ornek_satirlar:
        sonuc_sayim[s["sonuc"]] = sonuc_sayim.get(s["sonuc"], 0) + 1
    evren_sayim: dict[str, int] = {}
    for _, _, k in evren:
        evren_sayim[k.durum] = evren_sayim.get(k.durum, 0) + 1
    gercek = sum(1 for s in ornek_satirlar if s["elle_sinif"] == GERCEK_YANLIS)
    karar_verilen = sonuc_sayim.get("esit", 0) + sonuc_sayim.get("farkli", 0)
    return {
        "tohum": TOHUM,
        "tutarli_evren": tutarli,
        "kube_ulasilan": erisilen,
        "kube_ulasilan_durum": evren_sayim,
        "orneklem_sonuc": sonuc_sayim,
        "gercek_yanlis": gercek,
        "wilson_100": wilson(gercek, BOYUT),
        "karar_verilen": karar_verilen,
        "wilson_karar_verilen": wilson(gercek, karar_verilen),
        "orneklem": ornek_satirlar,
        "kub_farkli": farkli,
    }


def _pct(x: float) -> str:
    return f"%{x * 100:.1f}".replace(".", ",")


def _hucre(x) -> str:
    return (", ".join(x) if isinstance(x, list) else str(x)).replace("|", "/")


def _tablo(satirlar: list[dict], sutunlar: list[str]) -> str:
    cikti = ["| " + " | ".join(sutunlar) + " |", "|" + "---|" * len(sutunlar)]
    cikti += [
        "| " + " | ".join(_hucre(s[c]) for c in sutunlar) + " |" for s in satirlar
    ]
    return "\n".join(cikti)


def yaz_md(o: dict) -> str:
    g, n = o["gercek_yanlis"], o["karar_verilen"]
    a1, a2 = o["wilson_100"], o["wilson_karar_verilen"]
    adaylar = [s for s in o["kub_farkli"] if s["aday"]]
    return f"""# 2.8 K64 KÜB örneklemi

Üretim: `uv run python -m rxlab.parsers.kub_sampling` (tohum {o["tohum"]}). Veri: `reports/2.8-kub-sampling.json`.

## Kapsam uyarısı

K64 örneklemi "tutarlı ürünlerden" istiyordu. Bu örneklem **yalnız KÜB'üne ulaşılan alt evrenden**
({o["kube_ulasilan"]} ürün) çekildi; ulaşılamayan {o["tutarli_evren"] - o["kube_ulasilan"]} tutarlı ürüne
genelleme **yapılmaz**. Aşağıdaki oranlar yalnız bu alt evren içindir.

## Yöntem

- Evren: KÜB öncesi "tutarlı" {o["tutarli_evren"]} ürün; kendi KÜB'üne ulaşılan {o["kube_ulasilan"]}
  (durumlar: {o["kube_ulasilan_durum"]}).
- Örneklem: barkoda göre sıralı {o["kube_ulasilan"]} ürün üzerinde `random.Random({o["tohum"]}).sample(..., {BOYUT})`.
- Örneklem sonucu: {o["orneklem_sonuc"]}.
- Elle sınıflama: "KÜB farklı" ürünlerin KÜB Bölüm 2 metniyle okunması (gerçek yanlış / ayrıştırıcı /
  normalleştirme). "eşit" ürünler elle okunmadı; "kanıt dışı" ürünler ölçüm dışıdır.
- Gerçek yanlış "tutarlı": {g}/{BOYUT} = {_pct(g / BOYUT)}, Wilson %95 [{_pct(a1[0])}; {_pct(a1[1])}].
  Yalnız karar verilen {n} üzerinden (eşit + farklı): {g}/{n} = {_pct(g / n)}, [{_pct(a2[0])}; {_pct(a2[1])}].

## 100 ürünlük örneklem

{_tablo(o["orneklem"], ["barkod", "ad", "atc", "ilaclardb_etkenler", "kub_kume", "sonuc", "elle_sinif"])}

## "Tutarlı ama KÜB farklı" ürünler ({len(o["kub_farkli"])})

`aday` sütunu elle sınıflama **değildir**: incelemenin (tur 6, bulgu 4) saptadığı kalıplara uyan ya da
tek tek sayılan ürünleri okunmak üzere işaretler ({len(adaylar)} aday). Boş satırlar incelenmemiştir.

{_tablo(o["kub_farkli"], ["barkod", "ad", "atc", "ilaclardb_etkenler", "kub_kume", "aday"])}
"""


if __name__ == "__main__":
    cikti = Path(sys.argv[1] if len(sys.argv) > 1 else "reports")
    o = uret()
    (cikti / "2.8-kub-sampling.json").write_text(
        json.dumps(o, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    (cikti / "2.8-kub-sampling.md").write_text(yaz_md(o), encoding="utf-8")
    print(o["kube_ulasilan_durum"], o["orneklem_sonuc"], o["gercek_yanlis"])
