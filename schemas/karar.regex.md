# Karar çıktısı biçimi (2. çağrı, tez §3.5)

Ayrıştırıcı: `src/rxlab/sozlesme/karar.py` (`ayristir_karar`). Bu belge ile kod birlikte değişir.

```
<think> ≤ 250 token, Türkçe </think>          (isteğe bağlı; eğitimde her zaman yazılır)
[AKSIYON: <karar etiketi>]                    (zorunlu)
[GEREKÇE: <bütün bulgular ve kaynakları>]     (zorunlu, boş olamaz)
[LAB: <aralık dışı değerler>]                 (isteğe bağlı; yoksa boş sayılır)
[EKSİK: <istenen bilgi>]                      (SOR kararında zorunlu ve dolu)
```

Kurallar:

- Satırlar bu sırayla gelir; bir satır en fazla bir kez yazılır; boş satırlar yok sayılır.
- Satır deseni: `\A\[(AKSIYON|GEREKÇE|LAB|EKSİK):[ \t]*(.*)\]\Z`. Değer, satırın son `]` karakterine kadar alınır; gerekçenin içinde `]` geçebilir.
- Karar etiketi yedi değerden biridir: `ONAYLA`, `UYAR`, `DOZ_DÜZELT`, `KONTRENDİKASYON`, `MEVZUAT_UYUMSUZ`, `SOR`, `DEVRET`.
- `[AKSIYON]` en ağır klinik bulguyu gösterir: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA. Klinik bulgu yoksa ve mevzuat bulgusu varsa MEVZUAT_UYUMSUZ (K37, K42). Bu sıra ayrıştırıcının değil doğrulayıcının (`src/rxlab/dogrulayici/`) işidir.
- `LAB` ve `EKSİK` boşsa yazılmayabilir; tezin çok bulgulu örneği yalnız `AKSIYON` ve `GEREKÇE` satırlarıyla yazılmıştır.
- Düşünme uzunluğu (≤ 250 token) ayrıştırıcıda değil, tokenizer'ın olduğu yerde denetlenir.

Hata türleri (ödülde ayrı sayılır): `DUSUNME_KAPANMADI`, `SATIR_GECERSIZ`, `SIRA_HATALI`, `AKSIYON_GECERSIZ`, `GEREKCE_BOS`, `EKSIK_GEREKLI`.

Örnek (tez §3.5, çok bulgulu):

```
[AKSIYON: DOZ_DÜZELT]
[GEREKÇE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan alınır (MEVZUAT_UYUMSUZ)]
```
