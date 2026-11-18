# GRPO kümesi: 10.000 vaka şimdi mi, yoksa yalnız tohum aralığı mı? (repo içi kanıt)

Tarih: 2026-11-18. Konu: plan 10.10 ve Faz 10 karar 5 (`docs/plans/2026-11-12-card-1.5-1.4-shared.md`, satır 76 ve 88). Bu rapor yalnız repo içindeki metinlere ve aşağıdaki iki ölçüme dayanır. Kod ve veri değiştirilmedi.

## Kısa cevap

**Tavsiyem: yalnız tohum aralığı ayrılsın, dosya İP2'de üretilsin.** Bu, plandaki önerinin aynısıdır. Faz 10'da şunlar yazılır: GRPO aralık sabiti (10.5), ayrıklık testi (10.11) ve "GRPO içeriği = tohum + üretici commit'i + `kub.json` sha256" kuralı.

Gerekçenin özü:

1. Bu dosyayı İP2'den (2027-03) önce okuyacak kimse yok.
2. Dosyanın biçimini belirleyecek kararlar henüz verilmedi: öğretmen başına karışım, zor vaka payı, okumanın GRPO'da kalıp kalmayacağı (K27) ve ödülün ihtiyaç duyduğu yan kolonlar.
3. Taban hâlâ değişiyor. Taban değişince aynı tohum aralığı bambaşka vakalar üretiyor (ölçüm 1).

Kullanıcı 10k'yı yine de isterse, nasıl daha az riskle yapılacağı §5'te.

## Ölçümler (bu rapor için; geçici betik, repoya girmedi)

Kurulum: `generate_case` + `label_case`, varsayılan `GeneratorConfig`, bugünkü `rules/kub/kub.json` (249 etken; `13bc84a`). Eski taban `6a313ab:rules/kub/kub.json` (199 etken). Ölçülen yalnız normal üreticidir; zor vaka türleri ölçülmedi.

| Ölçüm | Sonuç |
|---|---|
| Hız (normal vaka; üretim + etiketleme), 1.000 tohum | **0,176 sn/vaka** → 10.000 vaka ≈ **29 dk** (planın "0,08 sn/vaka, ≈15 dk" değeri 50 etkenli tabanla ölçülmüştü ve bayattır) |
| Hata | 0/1.000 |
| Belirlenimcilik | Aynı tohumlarla iki koşu bayt bayt aynı çıktı verdi (sha256 eşit) |
| Boyut (5 alan: tohum, `note_text`, `reading_target`, `decision_target`, etiket) | ~1.567 bayt/vaka ham, ~243 bayt/vaka gzip → 10.000 vaka ≈ **15,7 MB ham**, ≈ 2,4 MB sıkışık. Plandaki tam kayıtta (10.5) ek alanlar var: vaka türü, kaynak tohum, `gold_reading`, `dataset_version`. Tam kaydın boyutu ölçülmedi. |
| Etiket dağılımı (249 etken, 1.000 vaka, doğal) | ASK 324, ADJUST_DOSE 147, DEFER 141, WARN 135, APPROVE 114, CONTRAINDICATED 109, REGULATORY_MISMATCH 30 |
| **Ölçüm 1:** aynı 1.000 tohum, 199 ve 249 etkenli taban | Not metni aynı kalan vaka **30/1.000**; etiketi aynı kalan 347/1.000. Üretici ilaçları tabandan çektiği için taban değişince aynı tohum başka bir vaka üretir. |
| **Ölçüm 2:** 199 etkenle üretilmiş 500 vaka, iki tabanla etiketlendi | Etiketi değişen **4/500**: DEFER→WARN 2, DEFER→CONTRAINDICATED 1, ASK→ADJUST_DOSE 1. Karar hedef metni değişen 5/500. |

Ölçüm 1 ve 2'nin anlamı:

- **Eski dosyanın etiketleri büyük ölçüde doğru kalıyor.** Eski bir dosyanın sorunu yanlış etiketten çok kapsamdır: eski dosyada yeni eklenen etkenler hiç geçmez. Bu ölçüm 199 → 249 etken geçişi için yapıldı; başka taban değişimine genellenmedi.
- **"Tohum aralığı" tek başına içeriği sabitlemez.** Aralıkla birlikte üretici commit'i ve `kub.json` sha256 da kaydedilmelidir. Bu iki seçenek için de geçerlidir.

## 1. GRPO bu dosyayı gerçekte ne zaman ve hangi biçimde tüketiyor

| Tüketici | Zaman | Ne istiyor | Kaynak |
|---|---|---|---|
| Kart 1.9.d kısa GRPO denemesi | 2027-02 (Faz 11) | Okuma ve karar istemlerinde sinyalli grup oranı. Pilot ayarı adım başına 1 soru × 4 cevap, 20 adım; yani birkaç düzine istem. | `epic1-data-tools-sft.md` 1.9.d; plan 11.3 |
| Kart 2.7 motoru (duman testi, 20 adım) | İP2 (2027-03 →) | TRL `GRPOTrainer` veri seti: istem + yan kolonlar (`etiket`, `okumalar`) | `epic2-verifiers-grpo.md` 2.1.i, 2.7 |
| Kart 2.8 dinamik örnekleme | İP2 | Sıfır varyanslı grup atılır, "yerine yeni soru çekilir". Zor vakalar şablonla üretilir. | tez §3.4, 2.8.a, 2.8.c |
| Kart 2.9 (K22, koşullu) | İP2, GRPO turları arasında | API'deki model yeni vaka yazar, etiketi doğrulayıcı verir. Havuz koşu sırasında büyür. | tez §3.4, 2.9 |
| Kart 2.10-2.12 öğretmenler | İP2 | **Öğretmen başına ayrı vaka seti**: T1 vakaları, T2 vakaları (zor vaka oranı raporlanır), T3 vakaları (bulgu türü dağılımı); hepsi okuma istemleriyle | 2.10.a, 2.11.a, 2.12.a |
| Kart 2.13 T2′ | İP2 | T2 ile aynı veri ve tohum | 2.13.b |
| Kart 3.2-3.5 (iz toplama, konsolidasyon, TABAN, GRPO'suz SFT) | İP3 (2027-07 →) | "GRPO vaka havuzu". 3.5.a "vaka kimlikleri GRPO havuzuyla birebir aynı" der. | `epic3-distillation.md` |

Tüketim biçimine dair üç sonuç:

- **Ödül etiketi koşu anında doğrulayıcıdan gelir** (K30, 2.1.b). Ödülün girdisi "geçerli okumalar kümesi"dir ve tek bir altın etiket yetmez (2.1 riskleri). Plandaki 10.5 kaydında bu küme yok, öğretmene özgü doğrulayıcı çıktısı da yok. Faz 10'da üretilecek dosya, İP2'de bu kolonlarla yine genişletilmek ya da yeniden üretilmek zorunda.
- **Kullanılan küme, statik bir dosya değil, örnekleme günlüğüdür.** Dinamik örnekleme ve K22 havuzu koşu sırasında değiştirir. RS1'in "birebir aynı vaka" şartını (3.5.a) karşılayan şey, koşuda çekilen tohumların ve sürüm bilgisinin kaydıdır.
- **Erken tüketici yalnız 1.9.d'dir** (2027-02) ve birkaç düzine istem ister. Bunu aralıktan anında üretmek yeter; 10k dosyası gerekmez.

## 2. Şimdi üretmenin kazancı ve riski; şimdi üretmemenin riski

### Şimdi üretmenin kazançları

- Faz 10 durağı tam görünür: plandaki beş kümenin hepsi dosya olarak durur. 10.11 kesişim testi GRPO'yu da gerçek dosya üzerinden denetler.
- GRPO havuzunun etiket ve bulgu dağılımı bugün raporlanabilir. Etiket dengesi kararlarına (K110, karar 1) erken girdi olur.
- İP2'de bir adım eksilir. Bu kazanç küçüktür: üretim ~29 dk sürer ve tek komutla yapılır.

### Şimdi üretmenin riskleri

- **Taban daha değişecek.** K166 d partisi henüz birleşmedi (son commit `6b0710c` yalnız taslak). K166'dan sonra devam/dur kararı yazarındır. Kart 1.10 (partner eşleme, %49,7 eşleşmeyen) bekliyor. K165 ayırıcısının Grafalon/Tioform hatası açık. Her değişiklikte aynı aralık başka vakalar üretir (ölçüm 1). Eski dosya yeni etkenleri hiç içermez; etiket kayması küçüktür (ölçüm 2).
- **Biçim belli değil.** Öğretmen başına karışım (2.10.a-2.12.a), zor vaka payı (2.11.a), okumanın GRPO'da kalması (K27; karar 2027-02'de), ödül yan kolonları (2.1.i) ve K110 hedef oranları için karar yok. Tez GRPO etiket dengesi için oran vermiyor (tezde belirtilmemiş). Bugün üretilen 10k büyük olasılıkla İP2'de yeniden üretilir.
- **Sürüm ve hash yükü.** Dosyanın değeri, `kub.json` sha256 ve üretici commit'iyle birlikte kaydedilmesine bağlı. 10.13'teki dondurma ve `v2` kuralı test kümeleri içindir (CLAUDE.md kural 7); eğitim kümesi için tanımlı değil. İki sürüm yan yana kalırsa İP3'te hangisinin "GRPO havuzu" olduğu karışabilir (3.5.a).
- **Repo boyutu.** `.gitignore` `data/*.jsonl`'i dışlamıyor, yani dosya git'e girer. Boyut ≈ 15,7 MB ham, ≈ 2,4 MB sıkışık (5 alanla ölçüldü; tam kayıt daha büyük). `.git` şu an 28 MB. Her yeniden üretim geçmişe bir kopya daha ekler.
- **Maliyet.** ~29 dk CPU, yalnız normal vaka için. Zor vaka payı eklenirse süre artar; zor vakanın bugünkü hızı ölçülmedi (planın "~0,35 sn" değeri 50 etkenli ölçümdür).

### Şimdi üretmemenin riskleri

- **GRPO aralığının test kümeleriyle not kesişimi bugün dosya üzerinden denetlenmez.** Ayrık tohum aralığı aynı not metnini dışlamaz; 10.11 bu yüzden `note_text` kesişimine de bakar. Önlem: İP2'de dosya üretilince 10.11 aynı testle koşar. Test zaten bütün `data/*.jsonl` üzerinde çalışacak şekilde tanımlı.
- **Aralık sabiti unutulabilir ya da tek yerde tutulmayabilir.** 2.7.d hâlâ pilotun "ilk 2.500 satır SFT; kalan GRPO ve test (`AYRIM=2500`)" düzenini anıyor; bu, plan 10.5'in ayrık aralık düzeniyle çelişiyor. Önlem: aralık 10.5'te tek sabit olarak yazılır, 2.7.d bu sabite bağlanır (pano notu).
- **"Faz 10'da beş kümenin hepsi var" görüntüsü eksik kalır.** Plan bunu zaten seçenek olarak kabul ediyor (10.10'un kabulü: "yoksa aralık sabiti yazılı ve ID/OOD/SFT aralıklarından ayrık").

## 3. 10.000 sayısı neye dayanıyor

- **Tez §4.4 veri bütçesi:** "GRPO \| Üretici + zor vakalar + pertürbasyon \| 10.000-50.000 (üretim bedava) \| Aşama 2-3". Yani 10.000, **aralığın alt ucudur**; ölçüme ya da hesaba dayanan bir hedef değildir. Tezde bu aralığın türetimi verilmiyor.
- **Pano 1.8.g:** "GRPO (10.000-50.000 hedefi, **İP2**; üretim bedava)". Panoya göre de üretim zamanı İP2'dir. Epic 3'ün 3.2 ve 3.5 kartları aynı aralığı "GRPO havuzu" diye anar.
- **Plan 10.10:** "ya 10.000 vaka ya da yalnız tohum aralığı rezervi". 10.000'in seçilmesinin gerekçesi yazılı değil; aralığın alt ucu olduğu anlaşılıyor.
- **Tezin başka sayılarından türetim** (benim hesabım; tezde böyle bir hesap yok): üretim ayarı adım başına 8 soru, 400 adım = öğretmen koşusu başına 3.200 istem (§5.3). Dinamik örneklemeyle "üretim 2-3,5 kat" (§5.3) → koşu başına ~6.400-11.200 çekilen istem. Üç öğretmen ayrık havuz kullanırsa toplam ~19.000-34.000 olur. Bu kaba hesapta 10.000, bir öğretmen koşusunun tavanına yakındır, üç öğretmenin toplamı için değil. Öğretmenlerin havuzu paylaşıp paylaşmayacağı tezde belirtilmemiş.
- **Tezde belirtilmeyenler:** GRPO etiket dengesi; zor vaka ve pertürbasyon payı; öğretmen başına vaka sayısı; havuzun paylaşılıp paylaşılmadığı; konsolidasyon GRPO'nun adım ve soru ayarı (Epic 3 3.3 notu); damıtma izi alt küme sayısı.

## 4. Tavsiye ve gerekçe

**Yalnız aralık ayrılsın (karar 5, plan önerisi).** Faz 10'da şunlar yapılsın:

1. 10.5'te GRPO tohum aralığı, öteki aralıklarla birlikte tek yerde sabit olarak yazılır (verify: aralıklar çakışmaz birim testi).
2. 10.11 dosya olmayınca GRPO'yu atlar; GRPO dosyası oluştuğu anda otomatik denetlenir (verify: İP2'de dosya üretilince test kesişim 0 verir).
3. Karar kaydına bir cümle: "GRPO içeriği = (aralık, üretici commit'i, `kub.json` sha256); dosya İP2'de 2.10.a-2.12.a karışım kararlarıyla üretilir; kullanılan tohumlar koşu günlüğüne yazılır (RS1, 3.5.a)."
4. Pano notu: 2.7.d'deki `AYRIM=2500` ifadesi 10.5 aralık sabitine bağlanır.

Gerekçe:

- İP2'den önce tüketici yok; 1.9.d'nin birkaç düzine istemi aralıktan anında üretilir.
- Dosyanın kolonları ve karışımı İP2 kararlarına bağlı.
- Taban en az bir partilik daha değişecek; Kart 1.10 ve K165 düzeltmeleri de bekliyor.
- Üretim ucuz (~29 dk) ve belirlenimci; bekletmenin bedeli düşük.
- RS1'in "aynı vakalar" şartı, havuz gerçekten kullanıldığı anda sürümle sabitlenince daha doğru karşılanır.

## 5. Kullanıcı yine de 10k'yı şimdi isterse: riski düşürmenin yolu

- Dosyayı K166 d birleşmesinden ve devam/dur kararından **sonra** üretin; mümkünse Kart 1.10'dan da sonra.
- Ad ve üst veride sürümü açık yazın: örn. `data/grpo_v1_10000.jsonl`; `dataset_version`, `kub.json` sha256 ve üretici commit'i her kayıtta ya da `test_hashes.json` benzeri bir yan dosyada.
- Karar kaydına "ön havuz; İP2'de öğretmen karışımı kararıyla yeniden üretilebilir, İP3'te RS1 için geçerli sürüm koşu günlüğünden okunur" yazın. Test kümelerinin dondurma kuralı (kural 7) bu dosyaya uygulanmaz.
- Zor vaka payı bugün belli değilse dosyanın yalnız normal vaka olduğunu üst veride belirtin (§4.4 "üretici + zor vakalar + pertürbasyon" der).
- Git'e ~15,7 MB+ ham dosya girer; her yeniden üretim ~2,4 MB+ sıkışık geçmiş ekler.

## Kaynaklar

- `docs/thesis/thesis_klinik_triyad_v0.md`: §3.4 (satır 550-607), §4.2 (730-738), §4.4 (780-790), §5.1 (806-840), §5.3 (890-897), K12/K22 (1170-1176)
- `docs/decisions.md`: K104, K105, K110, K137, K162, K165, K166
- `docs/plans/2026-11-12-card-1.5-1.4-shared.md`: satır 53-105 (Faz 10, 10.5, 10.10, 10.11, 10.13, karar 5 ve 8, riskler), 138 (11.3)
- `docs/board/epic1-data-tools-sft.md`: 1.4.c, 1.8.g-h, 1.8.j, 1.9.d-e
- `docs/board/epic2-verifiers-grpo.md`: 2.1 (2.1.b, 2.1.i, riskler), 2.7.c-d, 2.8, 2.9, 2.10.a, 2.11.a, 2.12.a, 2.13.b
- `docs/board/epic3-distillation.md`: 3.2 (satır 44, 60), 3.3.d, 3.4, 3.5.a
- `src/rxlab/generator/note_generator.py:383` (`generate_case`: `random.Random(seed)`; ilaçlar `rule_base`'den çekilir)
- `.gitignore` (`data/` dışlanmıyor)
