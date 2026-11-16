# Sıklık ağırlıklı KÜB örneklemi (Kart 1.7.a; K119, K123, K124, K126)

**Soru (tez §, "Sıklık ağırlıklı KÜB örneklemi"):** P10, etken maddeyi eşit olasılıkla seçti; nadir ilaçlar ve hastane ilaçları öne çıktı. Sık yazılan ilaçlarda sayısal böbrek eşiği oranı nedir?

**Kısa cevap:** Sık ilaçlarda sayısal böbrek eşiği P10'dakinden daha yaygın: **21/39 (%53,8; %95 GA %38,6-68,4)**. P10'da bu oran 15/40 (%37,5; GA %24-53) idi. Eşiğe bağlı eylem (i-E) farkı daha belirgin: **19/39 (%48,7; GA %33,9-63,8)**, P10'da 9/40 (%22,5). Güven aralıkları örtüşüyor; n=39 farkı kesinleştirmeye yetmez. Yön P10'un yanlılık beklentisiyle uyumlu: sık ilaçlarda eşik daha çok var.

## Yöntem
- **Evren:** sık ilaç listesi (`rules/kub/scope.json`, `in_frequent_list`). Tanım: sistemik tek etkenli kök, `product_count` ≥ 12 (K123), biyolojikler ATC ile ayıklanmış (K123, K124), ilaç adı olmayan kökler çıkarılmış (K124): 257 kök. Sıklık vekili jenerik ürün sayısıdır (K119); reçete hacmi verisi yok.
- **Örneklem:** `random.Random(42).sample(sorted(liste), 40)`, P10 ile aynı kalıp. Her kökün en güncel metinli KÜB'ü alındı (K8); 9 kökte hedeften daha yeni başka firma KÜB'ü seçildi.
- **Sınıflama:** P10'un 6 sınıf kılavuzu (`pilots/kub_genis/sonuc.md`). İki Claude Code alt ajanı okudu (K121), her biri 20 belge. Her karar birebir alıntı taşıyor; 40/40 alıntı 9.0 eşleşme kuralıyla (`kub_evidence_check`) metinde bulundu. 8 belge kılavuzda belirsiz kaldı. 40 kararın hepsi yazar tarafından onaylandı (K126).
- **Dışlanan:** oksimetazolin (burun damlası). Yol kuralı onu sistemik saymış; örneklem donuk kaldığı için oran dışında tutuldu (n=39).

## Sonuç (n=39)

| Sınıf | Sayı | P10 (n=40) |
|---|---|---|
| i-E sayısal eşik + eylem | 19 | 9 |
| i-B sayısal eşik, yalnız sınır | 2 | 6 |
| ii-E yalnız sözel eylem | 3 | 14 (ii-E + ii-U) |
| ii-U yalnız sözel uyarı | 10 | |
| iii "doz ayarı gerekmez" | 5 | 8 |
| iv böbrekten bahis yok | 0 | 3 |

**Sınırlar:**
- Vekil jenerik sayısıdır; reçete sıklığı değildir.
- Okuyucu tektir (alt ajan) ve yazar onayı verilmiştir; P18 gibi kör ikinci okuma yoktur.
- Kılavuzun ii-U/iii öncelik kuralı belirsiz kalıyor (Kart 1.6.b). Esomeprazol ve rokuronyum bu kurala bağlı.

Veri: `rules/kub/frequency_sample_classes.json`.
