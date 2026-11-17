# K153 onay turu (Kart 1.7.g-i, plan 9.8)

Kapsam: K153'ün 50 etkeni. Onaylı taban `rules/kub/onayli/` altında: 17'si altından (`data/gold/human_gold_25.json`, yazar onaylı, K139), 33'ü ön-dolumdan (`rules/kub/on_dolum/`). Kaynak seçimi K153 ve K159-2'ye göre yapılır, yeniden üretim komutu `uv run python -m rxlab.parsers.kub_approved build`.

## Akış (K139, K148)

1. Ön-dolum: opus okuyucular, kılavuz `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21, K155).
2. İnceleme: üç sonnet (`review-A.md`, `review-B.md`, `review-C.md`). Toplam 18 Important ve 49 Minor bulgu çıktı. Bulgusuz belgeler: montelukast, gabapentin, sefdinir, verapamil, asetilsistein.
3. Karar: üç opus karar ajanı (`A.md`, `B.md`, `C.md`). İlk turda 168 madde karara bağlandı: 95 ONAY, 14 DÜZELT, 59 UÇ.
4. Yazar: 59 UÇ ortak kurallara indirildi ve yazar bunlara karar verdi: K156 (12 kural), K157 (3), K158 (1), K159 (2). Ajanlar kuralları belgelerin tamamına uyguladı. Kalan UÇ 0.
5. Denetim: her turdan sonra `kub_extract validate --packets rules/kub/on_dolum/_packets.json` çalıştırıldı. Son sonuç: şemadan geçen 33/33, alıntısı eksik ya da yanlış alan 0, metinde bulunmayan alıntı 0.

## Sayılar (1.7.g)

| | belge |
|---|---|
| Onaylı tabana giren etken | 50 (17 altın + 33 ön-dolum) |
| Ön-dolum: değişmeden onaylanan | 4 |
| Ön-dolum: düzeltilen | 29 (incelemeden önceki `04d3317` ile karşılaştırma; JSON +537/−581 satır) |
| Reddedilen | 0 |
| Kapsam dışı etken | tabanda yok, araç `RULE_MISSING` → DEVRET üretir (K7, K159-1) |

Madde düzeyindeki kararlar ve gerekçeleri `A.md`, `B.md` ve `C.md` dosyalarında, her turun kendi bölümünde.

## Sözel eşik (1.7.h)

K159-1: K143 geçerlidir. Sözel derece KDIGO bandına çevrilir ve eylemi K131 belirler. "Doz ayarı gerekmez" `NO_ISSUE`, "veri sınırlı" `LIMITED_DATA` (→ DEVRET) olarak ayrı eylemle gelir. Senaryo testi ve sözel bant oranı `reports/kub-real-base.md`'de (9.10).

## Maliyet ve süre (1.7.i)

Ajanlar Claude Code alt ajanıdır (abonelik). API faturası olmadığı için dolar maliyeti ölçülmedi. Tez tahmini (~$10-40) yalnız token ve süreyle kıyaslanabilir; dolar karşılığı hesaplanmadı. Ölçülen değerler oturum bildirimlerinden alındı (`subagent_tokens`, bildirim başına duvar süresi):

| tur | ajan | token (son bildirim) | duvar süresi toplamı |
|---|---|---|---|
| İnceleme A/B/C | 3 sonnet | 292.268 + 281.759 + 335.377 = 909.404 | 376 + 437 + 517 = 1.330 sn |
| Karar A (4 tur) | opus | 335.504 | 1.429 sn |
| Karar B (6 tur) | opus | 81.610 (limit sonrası yeni bağlam; önceki son değer 363.433) | 2.680 sn |
| Karar C (4 tur) | opus | 68.241 (limit sonrası; önceki son değer 360.787) | 1.706 sn |
| Birleştirici (9.8) | sonnet | 86.110 | 104 sn |

Ön-dolum turunun (33 belge, opus okuyucular) token ve süresi bağlam özetlenmeden önceki bildirimlerdeydi ve kurtarılamadı. Bu yüzden bu tur için **kayıt yok**. K150 taslak turu `reports/kub-extract-cost.json`'da (25 belge, 868.810 token).
