# 2027-01 kontrol noktası raporu (K14)

## Sade özet

1. **Sonuç negatif.** Beş alandan ikisi (etkileşim %42,9; lab %22,2) %85 eşiğinin altında kaldı (`reports/kub-k14.md`, K135).
2. Ölçülen şey küçük modelimiz değil, Claude ajanlarının KÜB'den çıkarım kalitesidir (Qwen3.5-2B ile ilgisi yok).
3. Tezin yedek planı uygulandı: kapsam ~50 etkene indi ve kural tabanı elle/ajan+yazar onayıyla kodlandı; 50 etken onaylı tabanda (K152, K153).
4. Sınırlar önemli: altın tek yazar ve ajan onaylı (R9); tabanın etken kapsamı 43/1.461 (%2,9), etkenli ürünlerin yaklaşık %83'ünde böbrek bulgusu `RULE_MISSING` → DEVRET (`reports/kub-real-base.md`).
5. Üç karar kullanıcıda: kapsam ~50 ile devam mı, etkileşim partner eşleme iyileştirmesi, siprofloksasin kimlik çözümlemesi (bölüm 6).

## 1. Ölçüt, eşik ve sonuç

Eşik (K135, ölçümden önce yazıldı): 25 altın belgede beş grubun **her biri** için ayrı doğruluk; bir grup %85'in altındaysa "düşük". Doğruluk tanımı K151'de sabitlendi (`src/rxlab/parsers/kub_accuracy.py`). Altın: `data/gold/human_gold_25.json`; taslak: `rules/kub/taslak/` (K150).

| Grup | Eşleşen | Karşılaştırılan | Doğruluk | Durum |
|---|---|---|---|---|
| Böbrek | 80 | 94 | %85,1 | eşiğin hemen üstünde |
| Lab | 2 | 9 | %22,2 | **DÜŞÜK** |
| Gebelik | 25 | 25 | %100 | geçti |
| Aşırı duyarlılık | 26 | 30 | %86,7 | geçti |
| Etkileşim | 200 | 466 | %42,9 | **DÜŞÜK** |

(`reports/kub-k14.md`.) Ad yazımı normalize edilseydi etkileşim %66,5 olurdu (66 öğe yalnız yazım farkı); yine eşiğin altında, ve K151 normalize etmeden ölçüm der.

**Bu sonuç NEGATİF'tir.** İki grup eşiği tutturamadı; böbrek eşiğe çok yakın. Sonuç yumuşatılmadı (CLAUDE.md kural 11). Lab grubu n=9 olduğundan oynak; etkileşimdeki kayıp ise "hangi cümle çift sayılır" kararındaki okuyucu farkından geliyor (kılavuz yazılı olduğu halde).

## 2. Neyin ölçüldüğü

Ölçülen, Claude ajanlarının (5 sonnet okuyucu × 5 belge, kılavuz `src/rxlab/parsers/prompts/kub_extract.md`) KÜB metninden yapılandırılmış kural çıkarımıdır (K150). Qwen3.5-2B bu ölçümde yoktur; küçük modelin başarısı hakkında bir şey söylemez. Tezdeki K14, "büyük model taslağı" yoludur (§8, R2).

## 3. Tezin yedek planı ve uygulanan karar

- Tez §8 (`docs/thesis/thesis_klinik_triyad_v0.md`, 2027-01 satırı): K14 tutmazsa kapsam ~50 ilaca iner, elle kodlanır.
- Kullanıcı kararı K152 (2026-11-17): yedek aynen uygulanır; tam kapsam taslak çıkarımı (9.5 kalan) yapılmaz.
- K153 kapsam kuralı: 25 altın belgenin etkenleri; tez satırı ve HHR testlerinin etkenleri; kalanı sık listeden `product_count` sırasıyla 50'ye tamamlama. Kodlama K139 yolu: opus ön-dolum, sonnet inceleme, yazar onayı.
- Yapılanlar (`reports/kub-onay-k153/README.md`): onaylı tabanda 50 etken (17 altın + 33 ön-dolum). Ön-dolumdan 4'ü değişmeden onaylandı, 29'u düzeltildi, 0 reddedildi. Üç sonnet inceleme 18 Important ve 49 Minor bulgu verdi; üç opus karar ajanı ilk turda 168 maddeyi karara bağladı (95 ONAY, 14 DÜZELT, 59 UÇ); 59 uç durum ortak kurallara indirilip yazar karar verdi (K156-K159); kalan uç 0. Son denetim: şemadan geçen 33/33, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0.
- İlgili ek kararlar: K154 (esas KÜB), K155 (okuma kuralları), K158 (yazım hatası), K159 (sözel eşik, DEVRET), K160 (tez satırları).
- Sözel böbrek bandı: 4/50 etken (%8, alt sınır) (`reports/kub-real-base.md` d).

## 4. Sonuçlar ve sınırlar (R9)

- **Altın tek yazar ve ajan onaylı.** Altın ile taslak aynı kılavuz ve aynı model ailesinden geliyor; altın opus ön-dolum + yazar onayı, 90 madde ajan kararıdır (K148). Uyum yukarı yanlı olabilir; negatif sonuç buna rağmen çıktı (`reports/kub-k14.md`, Sınırlar).
- **Etken kapsamı:** 1.461 benzersiz etken kökünün 43'ünde kural var (%2,9). Etkenli 6.957 üründen tüm etkenleri kuralı olan 948 (%13,6); en az biri kuralı olan 1.202 (%17,3). Bu yüzden kimliği çözülen ürünlerin yaklaşık %83'ünde böbrek bulgusu `RULE_MISSING` → DEVRET olur (`reports/kub-real-base.md` b).
- **Etkileşim partnerleri:** 1.280 partnerin %9,1'i sınıf tablosuyla, %39,7'si etkenle eşleşti; **%51,3'ü (656) eşleşmiyor** (518 benzersiz). Çoğu KÜB'ün serbest sınıf ifadesi ya da pazarda ürünü olmayan etken; ayrıca KÜB yazım hataları var (`reports/kub-real-base.md` a).
- **Tez satırları:** gerçek tabanda 66 testten 9'u (T1 5, T2 12, T3 14 satırı içinden) tezin beklentisini vermiyor; bunlar fikstüre özgü sayıldı (strict xfail), beklentiler değiştirilmedi (K160-1, `reports/kub-real-base.md`). Sebepler: tezin örnek eşiği gerçek KÜB'le uyuşmuyor ya da satırda gerçek bandın istediği hasta verisi yok (CLAUDE.md kural 3). Dört siprofloksasin satırı ayrıca ad çözümlemesinden kaynaklanıyor (K160-2).
- K14 ölçümünde `kub_date` 25 belgenin 24'ünde null; tabanda da uydurulmadı (`reports/kub-k14.md`).

## 5. Maliyet

Ajanlar Claude Code alt ajanıdır (abonelik); **dolar maliyeti ölçülmedi.** Tezin ~$10-40 tahmini (§ bütçe) dolarla kıyaslanamaz; yalnız token ve süre verilebilir:

| Tur | Token | Süre |
|---|---|---|
| K150 taslak turu, 25 belge, 5 sonnet (`reports/kub-extract-cost.json`) | 868.810 | belge süreleri toplamı 1.173 sn; en uzun ajan 334 sn |
| İnceleme A/B/C, 3 sonnet | 909.404 | 1.330 sn |
| Karar A, opus | 335.504 | 1.429 sn |
| Karar B, opus | 81.610 (limit sonrası; önceki son değer 363.433) | 2.680 sn |
| Karar C, opus | 68.241 (limit sonrası; önceki son değer 360.787) | 1.706 sn |
| Birleştirici, sonnet | 86.110 | 104 sn |

Ön-dolum turunun (33 belge, opus) token ve süresi kurtarılamadı; **bu tur için kayıt yok**, yukarıdaki toplamlar eksiktir (`reports/kub-onay-k153/README.md`). Karar B ve C'deki token değerleri bağlam yenilenmesi nedeniyle yalnızca son bildirimi gösterir.

## 6. Tez ve plana etkisi, açık kararlar

Etki: tezde K14 negatif sonuç olarak yazılır (kural 11); KÜB kural tabanı ~200-300 ilaç yerine 50 etkenle kalır (tez bütçe tablosundaki "~200-300 ilaç" kalemi bu kapsamda karşılanmaz); T1-T3 ve sonraki kartlar bu tabanla ilerler. Kapsam düşme sırasına ilişkin karar (kural 9) bu rapordan bağımsızdır. Aşağıdakiler kullanıcının kararıdır; öneri verilmemiştir.

**(a) Kapsam**
- ~50 etkenle devam: ek iş yok; ürünlerin ~%83'ünde böbrek DEVRET kalır, sonuçlar dar kapsamda raporlanır.
- Taban genişletme turu: kapsam oranı artar; ajan+onay emeği (token, yazar onayı) ve R9 yanlılığı genişleyen kısımda da sürer.

**(b) %51,3 eşleşmeyen etkileşim partneri**
- Sınıf tablosu / ad eşleme iyileştirmesi kartı açılır: eşleşme oranı artar; yeni iş ve elle sınıf tablosu bakımı gerekir, serbest ifadelerin çoğu hiç etkene karşılık gelmez.
- Açılmaz: ek iş yok; etkileşim bulgularının yarısından fazlası etkene bağlanamadığından T3 kapsamı düşük kalır.

**(c) Siprofloksasin kimlik çözümlemesi (K160-2)**
- Ayrı küçük işte incelenip öneri getirilir: 4 antibiyogram satırı geri kazanılabilir; göz damlası ile tablet ayrımı için araç davranışı değişir.
- Fikstüre özgü kalır: araç değişmez; antibiyogram tez satırları gerçek tabanda sınanmaz.
