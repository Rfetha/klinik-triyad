# Kart 1.6 altın onay kaydı (goal `gold-1.6`, 2026-11-17)

`data/gold/human_gold_25.json`'ın nasıl onaylandığının kaydı (R9 sapması, K139, K148). Değerler altın dosyasındadır; buradakiler süreç kanıtıdır.

| Dosya | İçerik |
|---|---|
| `rules_round2.md` | okuma kuralları D1-D21 (decisions K140-K143, K146) |
| `review2.md`, `review3.md` | bağımsız sonnet incelemeleri (tur 2; tur 3 + 1.6.b) |
| `onay_noktalari.md` | ajanların yazara bıraktığı onay noktaları, belge belge |
| `evidence_all.py` | 25 belgenin alıntı denetimi (1.6.f, kaynak %100): `uv run python reports/gold-1.6/evidence_all.py data/gold/human_gold_25.json` → dolu alan 498, hata 0 (2026-11-20'de oturum kaydından geri kuruldu) |
| `onay_kararlari.md` | sorulmamış maddelerde opus ajan kararları (ONAY/DÜZELT/UÇ + gerekçe, K148); UÇ'lar yazarda (K149) |

Yazarın doğrudan verdiği kararlar: K146 (4 kural), K147 (17 seçim + K131 kapsamı), K149 (2 uç durum).
