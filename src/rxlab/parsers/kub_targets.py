"""Katalog (HF documents.parquet) -> KÜB hedef listesi: etken madde kökü başına 1 sistemik KÜB.

Yöntem pilots/kub_genis/scripts/orneklem.py'den uyarlandı (kopya; pilot import edilmez). İndirme yok.
Kullanım: uv run --with pyarrow python -m rxlab.parsers.kub_targets <documents.parquet> <hedef.json>
(pyarrow projenin bağımlılığı değildir; yalnız parquet okuyan CLI için.)
"""

import json
import os
import re
import sys
import unicodedata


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


def path(name):
    if re.search(PARENTERAL, name):
        return "systemic"
    for k, p in EXCLUDED.items():
        if re.search(p, name):
            return k
    return "systemic" if re.search(INCLUDED, name) else "uncertain"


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


def generate_targets(records):
    """kayitlar: dict listesi (documents.parquet satırları). Kök başına ve kombinasyon dizgesi başına
    en güncel KÜB'lü sistemik ürünü seçer (kub_url boşsa ürün elenir)."""
    root_product, combo_product, path_count = {}, {}, {}
    for r in records:
        ai, name = normalize(r["active_ingredient"]), normalize(r["titck_name"])
        y = path(name)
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
        if COMBINATION.search(ai):
            combo_product.setdefault(ai, []).append(u)
        else:
            root_product.setdefault(root(ai), []).append(u)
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


def main(parquet, output):
    import pyarrow.parquet as pq

    columns = [
        "doc_id",
        "titck_name",
        "active_ingredient",
        "titck_firm",
        "kub_date",
        "kub_url",
    ]
    records = pq.read_table(parquet, columns=columns).to_pylist()
    result = generate_targets(records)
    write_json_atomic(output, result)
    print(json.dumps(result["counts"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
