# Karar çıktısı biçimi (2. çağrı, tez §3.5)

Ayrıştırıcı: `src/rxlab/contracts/decision.py` (`parse_decision`). Bu belge ile kod birlikte değişir.

```
<think> ≤ 250 token, Türkçe </think>          (isteğe bağlı; eğitimde her zaman yazılır)
[DECISION: <karar etiketi>]                   (zorunlu)
[RATIONALE: <bütün bulgular ve kaynakları>]   (zorunlu, boş olamaz)
[LAB: <aralık dışı değerler>]                 (isteğe bağlı; yoksa boş sayılır)
[MISSING: <istenen bilgi>]                    (ASK kararında zorunlu ve dolu)
```

Kurallar:

- Satırlar bu sırayla gelir; bir satır en fazla bir kez yazılır; boş satırlar yok sayılır.
- Satır deseni: `\A\[(DECISION|RATIONALE|LAB|MISSING):[ \t]*(.*)\]\Z`. Değer, satırın son `]` karakterine kadar alınır; gerekçenin içinde `]` geçebilir.
- Karar etiketi yedi değerden biridir: `APPROVE`, `WARN`, `ADJUST_DOSE`, `CONTRAINDICATED`, `REGULATORY_MISMATCH`, `ASK`, `DEFER`.
- `[DECISION]` en ağır klinik bulguyu gösterir: CONTRAINDICATED > ADJUST_DOSE > WARN > APPROVE. Klinik bulgu yoksa ve mevzuat bulgusu varsa REGULATORY_MISMATCH (K37, K42). Bu sıra ayrıştırıcının değil doğrulayıcının (`src/rxlab/verifier/`) işidir.
- `LAB` ve `MISSING` boşsa yazılmayabilir; tezin çok bulgulu örneği yalnız `DECISION` ve `RATIONALE` satırlarıyla yazılmıştır.
- Düşünme uzunluğu (≤ 250 token) ayrıştırıcıda değil, tokenizer'ın olduğu yerde denetlenir.

Hata türleri (ödülde ayrı sayılır): `THINK_NOT_CLOSED`, `LINE_INVALID`, `ORDER_INVALID`, `DECISION_INVALID`, `RATIONALE_EMPTY`, `MISSING_REQUIRED`.

Örnek (tez §3.5, çok bulgulu):

```
[DECISION: ADJUST_DOSE]
[RATIONALE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer NSAİİ (WARN); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan alınır (REGULATORY_MISMATCH)]
```
