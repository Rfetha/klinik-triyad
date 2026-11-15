"""Merge hand-coded per-article fields with fetch metadata -> ornekler.json; print summary counts.
Usage: python -I -X utf8 build_outputs.py <sample.json> <fetch_meta.json> <ornekler_out.json>
Coding: b/c/f in {evet, kısmen, hayır, ölçülemedi}; f=evet needs a dosed drug WITH a renal dose rule
+ usable renal value (Cr+yaş+cinsiyet for CKD-EPI, or eGFR/CrCl, or dialysis); maintenance dose, not overdose amount."""
import json, sys
from collections import Counter
from pathlib import Path

# no: (dil, b, c, yas, cins, kilo, lisans, lisans_kaynak, f, metin_kaynagi, baglam, zamanlama, alinti, not)
C = {
 1: ("en", "evet", "hayır", 24, "E", None, "CC BY-NC 4.0", "PDF", "hayır", "pdf_metin", "kötüye kullanım/kesilme", None,
     "14 pregabalin tablets per day (4200 mg/day) | laboratory tests were within normal limits", "Türkçe yalnız başlık"),
 2: ("tr", "evet", "evet", 38, "E", None, "CC BY-NC-ND 4.0", "HTML (dergi düzeyi)", "evet", "pdf_metin", "yatışta tedavi", "eşzamanlı",
     "asiklovir 3x750 mg IV | kreatin: 0,6 mg/dL", "suçlu ilaç metoklopramid dozsuz; 'kreatin' yazım hatası"),
 3: ("tr", "kısmen", "evet", 43, "E", None, "belirtilmemiş", "-", "hayır", "taranmış (görüntüden okundu)", "intoksikasyon", None,
     "16 adet 300 mg Lithuril | Cr:0,99mg/dl", "yalnız intoksikasyon miktarı; idame dozu yok"),
 4: ("tr", "evet", "hayır", 54, "K", None, "CC BY-NC-ND 4.0", "HTML (dergi düzeyi)", "hayır", "pdf_metin", "yatışta tedavi", None,
     "vankomisin tedavisi 2x1 gr dozda i.v. | Biyokimyasal testleri normaldi", ""),
 5: ("tr", "evet", "evet", 46, "K", None, "CC BY-NC 4.0", "PDF", "evet", "pdf_metin", "idame tedavi", "eşzamanlı",
     "günde 1200 mg lityum | kreatinin 0.68 mg/dL ve GFR 105 mL/dk/1.73 m²", "makale tipi: editöre mektup"),
 6: ("tr", "evet", "evet", 32, "E", 80, "belirtilmemiş", "-", "evet", "pdf_metin", "kontrolsüz kullanım + yatışta tedavi", "eşzamanlı (pip-tazo)",
     "eGFR düzeyine göre uygun dozda piperasilin+tazobaktam 2x2.25 | eGFR:17", "metinde gerçek böbrek doz ayarı var; kreatinin sayısı yok, eGFR var"),
 7: ("tr", "evet", "ölçülemedi", None, None, None, "belirtilmemiş", "-", "hayır", "yalnız özet (DergiPark'ta tam metin yok)", "idame tedavi", None,
     "günde 600 mg gemfibrozil ... kronik böbrek yetmezliği hastası", "özet tek kaynak; yaş/cinsiyet özetten okunamadı"),
 8: ("tr", "evet", "hayır", 40, "E", None, "tüm hakları saklı", "PDF", "hayır", "pdf_metin", "intoksikasyon", None,
     "10000 mg parasetamol, 1000 mg diklofenak | böbrek fonksiyon testlerinde bozulma görülmedi", "2 olgu (40 E, 23 E)"),
 9: ("tr", "hayır", "hayır", 55, "E", None, "belirtilmemiş", "-", "hayır", "pdf_metin (bozuk font kodlaması)", "idame tedavi", None,
     "20 yıldan uzun süredir lityum almaktaydı | laboratuar tetkiklerinde anormallik saptanmayan", "ı/ş/ğ harfleri bozuk (›, ﬂ, ¤)"),
 10: ("tr", "evet", "evet", 44, "K", None, "NC (BY-NC metin / BY-NC-ND link, çelişkili)", "HTML (dergi düzeyi)", "evet", "pdf_metin", "idame + intoksikasyon", "eşzamanlı",
      "metformin 1000 mg 2x1 kullandığı | kreatinin: 0.84 mg/dL", ""),
 11: ("tr", "hayır", "hayır", None, None, None, "belirtilmemiş", "-", "hayır", "pdf_metin", "retrospektif seri (17 hasta)", None,
      "Olguların ortalama kreatinin değerleri 1,27± 0.87 mg/dL", "olgu sunumu değil; yalnız grup ortalamaları"),
 12: ("tr", "hayır", "evet", 82, "K", None, "belirtilmemiş", "-", "hayır", "pdf_metin", "idame tedavi", None,
      "digoksin tablet kullanmakta olduğu | kreatin;1.7mg/dl", "hiçbir ilaçta doz yok"),
 13: ("en", "hayır", "hayır", 41, "K", None, "belirtilmemiş", "-", "hayır", "pdf_metin", "idame tedavi", None,
      "lithium level 1.1 mmol/L (kreatinin yok)", "Türkçe yalnız başlık"),
 14: ("tr", "evet", "evet", 83, "K", None, "CC BY-NC 4.0", "HTML (dergi düzeyi)", "evet", "görüntüden okundu (gövde metin katmanında yok)", "idame tedavi (HD hastası)", "eşzamanlı",
      "dabigatran 110 mg 1x1 peroral | Kreatinin: 8,67 mg/dl", "rutin hemodiyaliz programında"),
 15: ("en", "evet", "hayır", 68, "E", None, "belirtilmemiş", "-", "hayır", "pdf_metin", "idame tedavi", None,
      "ibuprofen 600 mg/day for two days", "varfarin dozsuz; Türkçe yalnız özet"),
 16: ("tr", "evet", "hayır", 71, "K", None, "CC BY 4.0", "HTML (dergi düzeyi)", "hayır", "pdf_metin", "yatışta tedavi", None,
      "piperasilin/tazobactam 4*2,25 gr/gün ve daptomisin 1*350 mg/gün", "yalnız 'kronik böbrek hastası' tanısı, değer yok; allopurinol dozsuz"),
 17: ("tr", "evet", "evet", 37, "E", None, "CC BY-NC-ND 4.0", "HTML (dergi düzeyi)", "evet", "taranmış (görüntüden okundu)", "idame tedavi", "olay sonrası",
      "streptomisin 1gr + rifampisin 600 mgr | Kreatinin klirensi 28 ml/dk", "1996 makalesi; kreatinin 6,5 mg/dl"),
 18: ("tr", "evet", "hayır", 27, "K", None, "CC BY-NC 4.0", "HTML (dergi düzeyi)", "hayır", "pdf_metin", "idame tedavi", None,
      "lityum 900 mg/gün, ketiapin 900 mg/gün | biyokimyasal değerler normal", "BKİ 31,8 var, kilo yok"),
 19: ("en", "hayır", "evet", 55, "K", None, "CC BY 4.0", "HTML (dergi düzeyi)", "hayır", "pdf_metin", "idame tedavi (nakil)", None,
      "metformin and glimepiride for the last 7 years | Creatinine admission 7.95", "hiçbir ilaçta doz yok"),
 20: ("tr", "evet", "hayır", 24, "E", None, "belirtilmemiş", "-", "hayır", "pdf_metin", "idame tedavi", None,
      "lityum 900 mg/gün | böbrek ... fonksiyon testleri ... normal idi", ""),
 21: ("tr", "evet", "evet", 63, None, None, "CC BY-NC 4.0", "HTML + PDF", "kısmen", "pdf_metin", "yatışta tedavi", "eşzamanlı",
      "Tazobaktam sodyum flk 3X2,25 gr | Kreatinin 4,02 mg/dL", "cinsiyet yok (diyaliz hastası olduğu için eşik kararı muhtemelen değişmez); suçlu aminoglikozit adsız"),
 22: ("tr", "evet", "evet", 72, "K", None, "belirtilmemiş", "-", "kısmen", "pdf_metin", "yatışta tedavi", "eşzamanlı",
      "400mg/gün dozunda intravenöz moksifloksasin | Kreatinin 1,6 mg/dl", "dozlu ilaçlarda böbrek kuralı yok; suçlu allopurinol dozsuz; 'GFR 50ml/sn' birim hatası"),
 23: ("en", "evet", "evet", 29, "K", None, "telif saklı (©)", "PDF", "evet", "pdf_metin", "reçetesiz tek doz", "eşzamanlı",
      "a single 1000 mg metformin tablet | Cr 1,0 (Tablo 1)", "Türkçe yalnız başlık"),
 24: ("tr", "evet", "evet", 21, "K", None, "CC BY-NC-SA 4.0 (sayfada CC BY linkiyle çelişkili)", "HTML + PDF", "evet", "pdf_metin", "idame tedavi + etkileşim", "eşzamanlı",
      "günde üç kez 0,5 mg kolşisin | kreatinin: 0,97 mg/dl", "asıl sorun verapamil etkileşimi; böbrek doğrulayıcısı bunu yakalamaz"),
 25: ("en", "evet", "hayır", 72, "K", None, "CC BY 4.0", "PDF (sayfa: 2026-09-12 sonrası BY-NC)", "hayır", "pdf_metin", "idame + anestezi", None,
      "the use of 800 mg gabapentin | laboratory tests were normal", "gabapentin sıklığı yok"),
 26: ("tr", "evet", "evet", 51, None, None, "CC BY-NC 4.0", "HTML (dergi düzeyi)", "kısmen", "pdf_metin", "idame + intoksikasyon", "eşzamanlı",
      "metformin 2x850 mg tablet kullandığı | kreatinin 2,32 mg/dL", "cinsiyet yok: Cr 2,32'de eGFR metformin eşiğinin iki yanına düşebilir"),
 27: ("tr", "evet", "evet", 39, "K", None, "belirtilmemiş", "-", "evet", "pdf_metin", "idame tedavi (doz artışı)", "olay sonrası",
      "lityum dozu 900 mg/gün den 1200 mg/güne çıkılmış | kreatinin 5.26 mg/dl", "2 hafta önceki böbrek testleri 'normal' (değer yok)"),
 28: ("tr", "kısmen", "hayır", 56, "E", None, "belirtilmemiş", "-", "hayır", "taranmış (görüntüden okundu)", "yanlış kullanım", None,
      "günde 3 tablet kullanmış | kan üresi ... normaldi", "1973 makalesi; Digimerck mg'si yazılmamış"),
 29: ("tr", "kısmen", "evet", 46, "K", None, "belirtilmemiş", "-", "hayır", "pdf_metin", "intoksikasyon", None,
      "Lithuril 300 mg tablet 50 tane (15000 mg) | kreatin:0.91 mL/dk", "idame dozu yok; kreatinin birimi hatalı"),
 30: ("tr", "evet", "evet", 50, "E", None, "belirtilmemiş", "-", "evet", "pdf_metin", "idame tedavi", "olay sonrası",
      "atorvastatin 20 mg, fenofibrat 250 mg | Kreatinin (mg/dl) 1.79", "kreatinin rabdomiyoliz sonrası"),
}
KEYS = ["dil", "b_ilac_doz", "c_bobrek", "yas", "cinsiyet", "kilo_kg", "lisans", "lisans_kaynagi", "f_etiketlenebilir",
        "metin_kaynagi", "baglam", "bobrek_degeri_zamanlamasi", "alinti", "not"]


def main(sample_p, meta_p, out_p):
    sample = json.loads(Path(sample_p).read_text(encoding="utf8"))
    meta = {r["no"]: r for r in json.loads(Path(meta_p).read_text(encoding="utf8"))}
    out = []
    for i, s in enumerate(sample, 1):
        rec = {"no": i, "baslik": s["title"], "yil": s.get("year"), "konular": s["topics"], "doi": s["dois"],
               "sayfa_url": meta[i].get("landing_url"), "pdf_url": meta[i].get("pdf_url")}
        rec.update(dict(zip(KEYS, C[i])))
        out.append(rec)
    Path(out_p).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    for grp, rows in (("TÜMÜ", out), ("TR", [r for r in out if r["dil"] == "tr"]), ("EN", [r for r in out if r["dil"] == "en"])):
        bc = sum(r["b_ilac_doz"] == "evet" and r["c_bobrek"] == "evet" for r in rows)
        bc2 = sum(r["b_ilac_doz"] in ("evet", "kısmen") and r["c_bobrek"] == "evet" for r in rows)
        print(grp, "n", len(rows), "b", Counter(r["b_ilac_doz"] for r in rows), "c", Counter(r["c_bobrek"] for r in rows),
              "b+c", bc, "b(kısmen dahil)+c", bc2, "f", Counter(r["f_etiketlenebilir"] for r in rows))
    print("yas+cins", sum(r["yas"] is not None and r["cinsiyet"] is not None for r in out), "kilo", sum(r["kilo_kg"] is not None for r in out))
    print("lisans", Counter(r["lisans"] for r in out))
    print("f=evet lisans", [(r["no"], r["lisans"]) for r in out if r["f_etiketlenebilir"] != "hayır"])
    print("f zamanlama", Counter(r["bobrek_degeri_zamanlamasi"] for r in out if r["f_etiketlenebilir"] == "evet"))
    assert len(out) == 30 and all(len(C[i]) == len(KEYS) for i in C)


if __name__ == "__main__":
    main(*sys.argv[1:4])
