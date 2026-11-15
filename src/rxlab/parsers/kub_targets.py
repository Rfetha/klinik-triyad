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


def norm(s):
    s = (s or "").replace("İ", "I").replace("ı", "i").upper()
    s = "".join(
        c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)
    )
    return re.sub(r"\s+", " ", s).strip()


HARIC = {
    "goz": r"\bGOZ\b|OFTALM",
    "deri/topikal": r"\bKREM|\bPOMAD|\bMERHEM|\bJEL\b|\bJELI\b|LOSYON|SAMPUAN|TOPIKAL|DERMAL|KUTANOZ|HARICEN|\bKOPUK|PUDRA|\bOJE\b|FLASTER|TRANSDERMAL|\bBANT\b|EMPLASTR|KOLODYON|POMAT|\bTTS\b|\bCILT",
    "kulak/burun/agiz": r"\bKULAK|\bBURUN|NAZAL|GARGARA|AGIZ (?:ICI|SPREY|GARGARA|BAKIM|YIKAMA)|\bDIS\b|PASTIL",
    "inhaler/sprey": r"INHALA|INHALER|HALER\b|AEROSOL|NEBUL|\bSPREY|\bSPRAY",
    "vajinal/rektal": r"VAJINAL|\bOVUL|REKTAL|SUPP?OZITU|LAVMAN|ENEMA",
    "diger yerel": r"PERITON|DIYALIZ|IRRIGASYON|\bMESANE|INTRAVEZIKAL|INTRAVITREAL|INTRAOKULER",
}
DAHIL = (
    r"TABLET|KAPSUL|DRAJE|SURUP|\bORAL\b|\bSASE|GRANUL|EFERVESAN|ENJEKS|ENJEKTABL|ENJEKTOR|INFUZYON|"
    r"\bAMPUL|FLAKON|SIRINGA|\bKALEM|LIYOFILIZE|\bI\.?V\.?\b|\bI\.?M\.?\b|\bS\.?C\.?\b|KARTUS|PELLET|SUSPANSIYON|"
    r"\bTOZ\b|\bTOZU\b|COZELTI|SOLUSYON|EMULSIYON|DAMLA|ELIKSIR|KONSANTRE|\bTB\b|TABLE|TABET|\bFILM\b|INJECTION|PEN\b|MIKROKURE|RADYOFARMASOTIK|JENERATOR"
)
TUZ = frozenset(
    """HIDROKLORUR HCL HIDROKLORID DIHIDROKLORUR HIDROBROMUR SODYUM POTASYUM KALSIYUM MAGNEZYUM LITYUM
MALEAT FUMARAT HEMIFUMARAT TARTARAT BITARTARAT HIDROJEN SUKSINAT BESILAT BEZILAT MESILAT METANSULFONAT SULFAT FOSFAT
ASETAT SITRAT MONOHIDRAT DIHIDRAT TRIHIDRAT TETRAHIDRAT SESKIHIDRAT HEMIHIDRAT HEPTAHIDRAT HIDRAT ANHIDR ANHIDRUS
BROMUR KLORUR IYODUR TOSILAT TOSILAT LAKTAT GLUKONAT KARBONAT BIKARBONAT OKSALAT NITRAT DISODYUM TRISODYUM MEGLUMIN
DIMEGLUMIN TROMETAMOL ARJININ LIZIN ERBUMIN TERT-BUTILAMIN KALIUM MONOSODYUM SILEKSETIL MEDOKSOMIL PROPIONAT
DIPROPIYONAT VALERAT BENZOAT PAMOAT EMBONAT ESILAT IZETIONAT LAURIL OLAMIN DIETILAMIN""".split()  # noqa: SIM905
)


def kok(ai):
    """Tuz/hidrat kelimelerini atıp molekül kökünü verir; hepsi tuz kelimesiyse (SODYUM KLORUR) dizgenin kendisi."""
    kelime = [w for w in re.split(r"[\s()]+", ai) if w and w not in TUZ]
    return " ".join(kelime) or ai


# Why: "IM/IV/REKTAL ENJEKSIYON", "I.M./I.V./INTRAOKULER" gibi çok yollu parenteral ürünler sistemik sayılır.
PARENTERAL = r"\bI\.?V\b|\bI\.?M\b|\bS\.?C\b|INTRAVENOZ|INTRAMUSKULER|SUBKUTAN"


def yol(ad):
    if re.search(PARENTERAL, ad):
        return "sistemik"
    for k, p in HARIC.items():
        if re.search(p, ad):
            return k
    return "sistemik" if re.search(DAHIL, ad) else "belirsiz"


KOMBINE = re.compile(r"[,+/;&]| VE | ILE | - ")


def _en_guncel(urunler):
    # Why: pilotla aynı sıra: en yeni tarih, eşitlikte en küçük doc_id; boş tarih en sonda.
    en_yeni = max(u["kub_tarihi"] or "" for u in urunler)
    return min(
        (u for u in urunler if (u["kub_tarihi"] or "") == en_yeni),
        key=lambda u: u["doc_id"],
    )


def sistemik(urunler):
    return [u for u in urunler if u["yol"] == "sistemik"]


def hedef_uret(kayitlar):
    """kayitlar: dict listesi (documents.parquet satırları). Kök başına ve kombinasyon dizgesi başına
    en güncel KÜB'lü sistemik ürünü seçer (kub_url boşsa ürün elenir)."""
    kok_urun, komb_urun, yol_sayim = {}, {}, {}
    for r in kayitlar:
        ai, ad = norm(r["active_ingredient"]), norm(r["titck_name"])
        y = yol(ad)
        yol_sayim[y] = yol_sayim.get(y, 0) + 1
        if not r["kub_url"]:
            continue
        u = {
            "doc_id": r["doc_id"],
            "urun": r["titck_name"],
            "etken": r["active_ingredient"],
            "firma": r["titck_firm"],
            "kub_tarihi": r["kub_date"],
            "url": r["kub_url"],
            "yol": y,
        }
        if KOMBINE.search(ai):
            komb_urun.setdefault(ai, []).append(u)
        else:
            kok_urun.setdefault(kok(ai), []).append(u)
    kok_hedef = [
        {**_en_guncel(sistemik(us)), "kok": k, "urun_sayisi": len(us)}
        for k, us in sorted(kok_urun.items())
        if sistemik(us)
    ]
    komb_hedef = [
        {**_en_guncel(sistemik(us)), "kombinasyon": k, "urun_sayisi": len(us)}
        for k, us in sorted(komb_urun.items())
        if sistemik(us)
    ]
    sayim = {
        "urun": len(kayitlar),
        "kok_toplam": len(kok_urun),
        "kok_sistemik": len(kok_hedef),
        "kombinasyon_sistemik": len(komb_hedef),
        "urun_yol": yol_sayim,
    }
    return {"kok": kok_hedef, "kombinasyon": komb_hedef, "sayim": sayim}


def yaz_json_atomik(yol_, veri):
    """Geçici dosyaya yazıp os.replace ile yerine koyar; yarım dosya kalmaz."""
    gecici = f"{yol_}.tmp"
    with open(gecici, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    os.replace(gecici, yol_)


def main(parquet, cikti):
    import pyarrow.parquet as pq

    sutunlar = [
        "doc_id",
        "titck_name",
        "active_ingredient",
        "titck_firm",
        "kub_date",
        "kub_url",
    ]
    kayitlar = pq.read_table(parquet, columns=sutunlar).to_pylist()
    sonuc = hedef_uret(kayitlar)
    yaz_json_atomik(cikti, sonuc)
    print(json.dumps(sonuc["sayim"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
