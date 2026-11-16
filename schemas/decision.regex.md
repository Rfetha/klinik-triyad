# Karar çıktısı biçimi (2. çağrı, tez §3.5; K106, K113)

Ayrıştırıcı: `src/rxlab/contracts/decision.py` (`parse_decision`); satır adları ve etiketler `src/rxlab/contracts/model_boundary.py`'den gelir. Bu belge ile kod birlikte değişir. Model Türkçe yazar; ayrıştırıcı İngilizce `DecisionLabel` döndürür.

```
<think> ≤ 250 token, Türkçe </think>          (isteğe bağlı; eğitimde her zaman yazılır)
[AKSIYON: <karar etiketi>]                    (zorunlu)
[GEREKÇE: <sorunlu bulgular ve kısa kaynakları>] (zorunlu, boş olamaz)
[LAB: <aralık dışı değerler>]                 (isteğe bağlı; yoksa boş sayılır)
[EKSİK: <istenen bilgi>]                      (SOR kararında zorunlu ve dolu)
```

Kurallar:

- Satırlar bu sırayla gelir; bir satır en fazla bir kez yazılır; boş satırlar yok sayılır.
- Satır deseni: `\A\[(AKSIYON|GEREKÇE|LAB|EKSİK):[ \t]*(.*)\]\Z`. Değer, satırın son `]` karakterine kadar alınır; gerekçenin içinde `]` geçebilir. İngilizce satır adları (`DECISION`, `RATIONALE`, `MISSING`) geçersizdir.
- Karar etiketi yedi değerden biridir (tezdeki yazım): `ONAYLA`, `UYAR`, `DOZ_DÜZELT`, `KONTRENDİKASYON`, `MEVZUAT_UYUMSUZ`, `SOR`, `DEVRET` (kodda sırasıyla `APPROVE`, `WARN`, `ADJUST_DOSE`, `CONTRAINDICATED`, `REGULATORY_MISMATCH`, `ASK`, `DEFER`).
- `[AKSIYON]` en ağır klinik bulguyu gösterir: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA. Klinik bulgu yoksa ve mevzuat bulgusu varsa MEVZUAT_UYUMSUZ (K37, K42). Bu sıra ayrıştırıcının değil doğrulayıcının (`src/rxlab/verifier/`) işidir.
- `[GEREKÇE]` yalnız sorunlu bulguları yazar (K109); her bulgu `<kısa kaynak>: <cümle> (<Türkçe etiket>)` biçimindedir, bulgular `; ` ile ayrılır; kaynak kısadır ("KÜB §4.2", "SUT EK-4/D 4.1.12", "EUCAST"; K107). Bütün kontroller sorunsuzsa `[GEREKÇE: sorun bulunmadı]`.
- Hesaplanan eGFR ve CrCl "~" ile tam sayı yazılır ("eGFR ~40"; K108); notta yazan değerler olduğu gibi kalır.
- `[LAB]` tez biçimindedir: `Na 148 mmol/L (yüksek); Ca 2,07 mmol/L (düşük)`; referans aralığı yazılmaz (K113).
- `[EKSİK]` içeriği Türkçe addır ("kilo", "gebelik durumu", "ICD-10 kodu"); tablo `MISSING_FIELD_TR`.
- `LAB` ve `EKSİK` boşsa yazılmayabilir; tezin çok bulgulu örneği yalnız `AKSIYON` ve `GEREKÇE` satırlarıyla yazılmıştır.
- Düşünme uzunluğu (≤ 250 token) ayrıştırıcıda değil, tokenizer'ın olduğu yerde denetlenir.

Hata türleri (kodda İngilizce; ödülde ayrı sayılır): `THINK_NOT_CLOSED`, `LINE_INVALID`, `ORDER_INVALID`, `DECISION_INVALID`, `RATIONALE_EMPTY`, `MISSING_REQUIRED` (`parse_decision`); `THINK_TOO_LONG` (düşünme > 250 token; tokenizer gerektirdiği için `orchestrator/decision_check.py` `check_decision` denetler). Model çıktısı `max_tokens`'ta kesilirse (`finish_reason == "length"`) istemci ayrı bir `TruncatedOutput` hatası yükseltir; bu biçim hatası değil kesilmedir (Kart 1.4 DoD "kesilme %0").

Örnek (tez §3.5, çok bulgulu, birebir):

```
[AKSIYON: DOZ_DÜZELT]
[GEREKÇE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan alınır (MEVZUAT_UYUMSUZ)]
```
