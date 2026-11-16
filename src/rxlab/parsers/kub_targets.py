"""Katalog (HF documents.parquet) -> KÜB hedef listesi: etken madde kökü başına 1 sistemik KÜB.

Yöntem pilots/kub_genis/scripts/orneklem.py'den uyarlandı (kopya; pilot import edilmez). İndirme yok.
Kullanım: uv run --with pyarrow python -m rxlab.parsers.kub_targets <documents.parquet> <hedef.json>
         uv run --with pyarrow python -m rxlab.parsers.kub_targets routes <documents.parquet> <scope.json> <adaylar.json>
(pyarrow projenin bağımlılığı değildir; yalnız parquet okuyan CLI için.)
"""

import json
import os
import re
import sys
import unicodedata
from pathlib import Path

RULES_KUB = Path(__file__).resolve().parents[3] / "rules" / "kub"


def normalize(s):
    s = (s or "").replace("İ", "I").replace("ı", "i").upper()
    s = "".join(
        c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)
    )
    return re.sub(r"\s+", " ", s).strip()


EXCLUDED = {
    "eye": r"\bGOZ\b|OFTALM",
    "skin/topical": r"\bKREM|\bPOMAD|\bMERHEM|\bJEL\b|\bJELI\b|LOSYON|SAMPUAN|TOPIKAL|DERMAL|KUTANOZ|HARICEN|\bKOPUK|PUDRA|\bOJE\b|FLASTER|TRANSDERMAL|\bBANT\b|EMPLASTR|KOLODYON|POMAT|\bTTS\b|\bCILT",
    "ear/nose/mouth": r"\bKULAK|\bBURUN|NAZAL|GARGARA|AGIZ (?:ICI|SPREY|GARGARA|BAKIM|YIKAMA)|\bDIS\b|PASTIL",
    "inhaler/spray": r"INHALA|INHALER|HALER\b|AEROSOL|NEBUL|\bSPREY|\bSPRAY",
    "vaginal/rectal": r"VAJINAL|\bOVUL|REKTAL|SUPP?OZITU|LAVMAN|ENEMA",
    "other local": r"PERITON|DIYALIZ|IRRIGASYON|\bMESANE|INTRAVEZIKAL|INTRAVITREAL|INTRAOKULER",
}
INCLUDED = (
    r"TABLET|KAPSUL|DRAJE|SURUP|\bORAL\b|\bSASE|GRANUL|EFERVESAN|ENJEKS|ENJEKTABL|ENJEKTOR|INFUZYON|"
    r"\bAMPUL|FLAKON|SIRINGA|\bKALEM|LIYOFILIZE|\bI\.?V\.?\b|\bI\.?M\.?\b|\bS\.?C\.?\b|KARTUS|PELLET|SUSPANSIYON|"
    r"\bTOZ\b|\bTOZU\b|COZELTI|SOLUSYON|EMULSIYON|DAMLA|ELIKSIR|KONSANTRE|\bTB\b|TABLE|TABET|\bFILM\b|INJECTION|PEN\b|MIKROKURE|RADYOFARMASOTIK|JENERATOR"
)
SALT = frozenset(
    """HIDROKLORUR HCL HIDROKLORID DIHIDROKLORUR HIDROBROMUR SODYUM POTASYUM KALSIYUM MAGNEZYUM LITYUM
MALEAT FUMARAT HEMIFUMARAT TARTARAT BITARTARAT HIDROJEN SUKSINAT BESILAT BEZILAT MESILAT METANSULFONAT SULFAT FOSFAT
ASETAT SITRAT MONOHIDRAT DIHIDRAT TRIHIDRAT TETRAHIDRAT SESKIHIDRAT HEMIHIDRAT HEPTAHIDRAT HIDRAT ANHIDR ANHIDRUS
BROMUR KLORUR IYODUR TOSILAT TOSILAT LAKTAT GLUKONAT KARBONAT BIKARBONAT OKSALAT NITRAT DISODYUM TRISODYUM MEGLUMIN
DIMEGLUMIN TROMETAMOL ARJININ LIZIN ERBUMIN TERT-BUTILAMIN KALIUM MONOSODYUM SILEKSETIL MEDOKSOMIL PROPIONAT
DIPROPIYONAT VALERAT BENZOAT PAMOAT EMBONAT ESILAT IZETIONAT LAURIL OLAMIN DIETILAMIN""".split()  # noqa: SIM905
)


def root(ai):
    """Tuz/hidrat kelimelerini atıp molekül kökünü verir; hepsi tuz kelimesiyse (SODYUM KLORUR) dizgenin kendisi."""
    term = [w for w in re.split(r"[\s()]+", ai) if w and w not in SALT]
    return " ".join(term) or ai


# Why: "IM/IV/REKTAL ENJEKSIYON", "I.M./I.V./INTRAOKULER" gibi çok yollu parenteral ürünler sistemik sayılır.
PARENTERAL = r"\bI\.?V\b|\bI\.?M\b|\bS\.?C\b|INTRAVENOZ|INTRAMUSKULER|SUBKUTAN"


def route_match(name):
    """(yol, eşleşen ad parçası): path() kuralının kanıtı; eşleşme yoksa ("uncertain", "")."""
    if m := re.search(PARENTERAL, name):
        return "systemic", m.group()
    for k, p in EXCLUDED.items():
        if m := re.search(p, name):
            return k, m.group()
    m = re.search(INCLUDED, name)
    return ("systemic", m.group()) if m else ("uncertain", "")


def path(name):
    return route_match(name)[0]


def route_of(doc_id, name, route_overrides):
    """Onaylı yol düzeltmesi (K129 (4)) varsa o, yoksa ad kuralı."""
    return route_overrides.get(doc_id) or path(name)


# Why: K129 (4): WHO ATC'de yerel uygulama grupları (D dermatolojik, S01 göz, S02 kulak, S03 göz/kulak,
# R01A burun, R02 boğaz, A01 ağız, G01 jinekolojik antiinfektif, C05A hemoroid topikal, M02 eklem/kas topikal).
# Yazar gözden geçirecek; WHO'da olmayan grup eklenmez.
LOCAL_ATC_PREFIXES = (
    "D",
    "S01",
    "S02",
    "S03",
    "R01A",
    "R02",
    "A01",
    "G01",
    "C05A",
    "M02",
)
# Why: K129 (4): N01B lokal anestezik hem sistemik hem lokal kullanılır; işaretlenir, düzeltme önerilmez.
AMBIGUOUS_ATC_PREFIXES = ("N01B",)


def _is_local_atc(code):
    return code.startswith(LOCAL_ATC_PREFIXES)


def identify(ai, root_overrides):
    """Normalize etken dizgesi -> ("root"|"combination", anahtar); onaylı kök düzeltmesi (K129 (1)) önce gelir."""
    if (o := root_overrides.get(ai)) is not None:
        return next(iter(o.items()))
    return ("combination", ai) if COMBINATION.search(ai) else ("root", root(ai))


def _load_overrides(file, default):
    return json.loads((file or default).read_text(encoding="utf-8"))["overrides"]


def load_root_overrides(file=None):
    """rules/kub/root_overrides.json -> {normalize(etken): {"root"|"combination": anahtar}}; kanıtsız satır reddedilir."""
    out = {}
    for o in _load_overrides(file, RULES_KUB / "root_overrides.json"):
        if not o.get("evidence") or not o.get("decision"):
            raise ValueError(f"{o.get('ai')}: evidence ve decision zorunlu")
        out[o["ai"]] = {k: o[k] for k in ("root", "combination") if k in o}
    return out


def load_route_overrides(file=None):
    """rules/kub/route_overrides.json -> {doc_id: yol}; geçersiz yol ya da gerekçesiz satır reddedilir."""
    out = {}
    for o in _load_overrides(file, RULES_KUB / "route_overrides.json"):
        if o["route"] not in (*EXCLUDED, "systemic", "uncertain"):
            raise ValueError(f"{o['doc_id']}: geçersiz route {o['route']!r}")
        if not o.get("reason"):
            raise ValueError(f"{o['doc_id']}: reason zorunlu")
        out[o["doc_id"]] = o["route"]
    return out


def route_candidates(records, atc_by_key):
    """Ad kuralından çıkan yolu ürünün (kökünün/kombinasyonunun) ATC'siyle çapraz denetler (K129 (4)).
    atc_by_key: kök ya da kombinasyon anahtarı -> ATC listesi. Düzeltme uygulanmaz; yazara sunulur."""
    out = {
        "systemic_route_local_atc": [],
        "local_route_systemic_atc": [],
        "ambiguous_n01b": [],
    }
    for r in records:
        ai, name = normalize(r["active_ingredient"]), normalize(r["titck_name"])
        route, fragment = route_match(name)
        key = identify(ai, {})[1]
        codes = atc_by_key.get(key) or []
        if not codes or route == "uncertain":
            continue
        row = {
            "doc_id": r["doc_id"],
            "product": r["titck_name"],
            "root": key,
            "route": route,
            "atc": codes,
            "name_hint": fragment,
        }
        if any(c.startswith(AMBIGUOUS_ATC_PREFIXES) for c in codes):
            out["ambiguous_n01b"].append(row)
        elif route == "systemic" and any(_is_local_atc(c) for c in codes):
            out["systemic_route_local_atc"].append(row)
        elif route != "systemic" and not any(_is_local_atc(c) for c in codes):
            out["local_route_systemic_atc"].append(row)
    return out


COMBINATION = re.compile(r"[,+/;&]| VE | ILE | - ")


def _latest(products):
    # Why: pilotla aynı sıra: en yeni tarih, eşitlikte en küçük doc_id; boş tarih en sonda.
    newest = max(u["kub_date"] or "" for u in products)
    return min(
        (u for u in products if (u["kub_date"] or "") == newest),
        key=lambda u: u["doc_id"],
    )


def is_systemic(products):
    return [u for u in products if u["route"] == "systemic"]


def generate_targets(records, root_overrides=None, route_overrides=None):
    """kayitlar: dict listesi (documents.parquet satırları). Kök başına ve kombinasyon dizgesi başına
    en güncel KÜB'lü sistemik ürünü seçer (kub_url boşsa ürün elenir). Onaylı kök ve yol düzeltmeleri (K129) uygulanır."""
    root_overrides, route_overrides = root_overrides or {}, route_overrides or {}
    root_product, combo_product, path_count = {}, {}, {}
    for r in records:
        ai, name = normalize(r["active_ingredient"]), normalize(r["titck_name"])
        y = route_of(r["doc_id"], name, route_overrides)
        path_count[y] = path_count.get(y, 0) + 1
        if not r["kub_url"]:
            continue
        u = {
            "doc_id": r["doc_id"],
            "product": r["titck_name"],
            "active_ingredient": r["active_ingredient"],
            "firm": r["titck_firm"],
            "kub_date": r["kub_date"],
            "url": r["kub_url"],
            "route": y,
        }
        kind, key = identify(ai, root_overrides)
        (combo_product if kind == "combination" else root_product).setdefault(
            key, []
        ).append(u)
    root_target = [
        {**_latest(is_systemic(us)), "root": k, "product_count": len(us)}
        for k, us in sorted(root_product.items())
        if is_systemic(us)
    ]
    combo_target = [
        {**_latest(is_systemic(us)), "combination": k, "product_count": len(us)}
        for k, us in sorted(combo_product.items())
        if is_systemic(us)
    ]
    count = {
        "products": len(records),
        "root_total": len(root_product),
        "root_systemic": len(root_target),
        "combination_systemic": len(combo_target),
        "products_by_route": path_count,
    }
    return {"root": root_target, "combination": combo_target, "counts": count}


def write_json_atomic(path_, data):
    """Geçici dosyaya yazıp os.replace ile yerine koyar; yarım dosya kalmaz."""
    temp_path = f"{path_}.tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(temp_path, path_)


_COLUMNS = [
    "doc_id",
    "titck_name",
    "active_ingredient",
    "titck_firm",
    "kub_date",
    "kub_url",
]


def main(parquet, output):
    import pyarrow.parquet as pq

    records = pq.read_table(parquet, columns=_COLUMNS).to_pylist()
    result = generate_targets(records, load_root_overrides(), load_route_overrides())
    write_json_atomic(output, result)
    print(json.dumps(result["counts"], ensure_ascii=False, indent=1))


def routes_main(parquet, scope_json, output):
    """Yol denetimi aday listesi: kök/kombinasyon ATC'si scope.json'dan (KÜB metni ya da kimlik tablosu)."""
    import pyarrow.parquet as pq

    scope = json.loads(Path(scope_json).read_text(encoding="utf-8"))
    atc = {r["root"]: r["atc"] for r in scope["roots"] if r["atc"]}
    records = pq.read_table(parquet, columns=_COLUMNS).to_pylist()
    result = route_candidates(records, atc)
    write_json_atomic(output, result)
    print({k: len(v) for k, v in result.items()})


if __name__ == "__main__":
    if sys.argv[1] == "routes":
        routes_main(*sys.argv[2:5])
    else:
        main(sys.argv[1], sys.argv[2])
