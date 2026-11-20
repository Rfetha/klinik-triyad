## 🟣 EPIC 1: İP1 - Veri, Araçlar ve SFT (Kasım 2026 - Şubat 2027)
*Temel altyapının, veri üretiminin ve ikili çağrı akışının kurulması (tez §5.1: İP1 = doğrulayıcı + üretici + SFT; çıktı ckpt1 `TR-RxLab-Instruct`).*

**Okuma kılavuzu.**
- Yol notasyonu: tezdeki `PILOT/` kısaltması = `pilots/`. Bütün yollar repo köküne görelidir. Ağaç ve `src/rxlab` alt paket haritası proje kökündeki `CLAUDE.md`'de; panonun ilk sürümündeki yolların karşılıkları `README.md` → Yol eşleme tablosunda.
- Ad notu (K97, K101): kod, dosya, JSON anahtarı ve enum adları İngilizcedir; tez adı ↔ kod adı eşlemesi `docs/thesis/mapping.md`'dedir. `data/altin/`, `rules/kub/{taslak,onayli}/`, `reports/kontrol/` ve kartlarda geçen `reports/<konu>/` alt klasörleri henüz yok; ilgili kart açılırken İngilizce yazılır (envanter önerisi, bağlayıcı değil: draft/approved, gold, checkpoint). Planlanan modül adlarından K97 adı belli olmayanlar (`zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`) kart açılırken adlandırılır.
- Biten kartlar kısa tutulur; tam metin: `git show de36efb:docs/board/epic1-data-tools-sft.md`.
- Kart 1.1-1.4 mevcut panodaki kimlikleri korur (EPIC 2 bağımlılıkları bozulmasın diye). Kart 1.5-1.9 tezde dayanağı olup panoda eksik olan işlerdir.
- **Önerilen yürütme sırası:** 1.5 (şemalar) → 1.6 (altın tablo; 1.1 ile paralel) → 1.1 → 1.7 → 1.8 + 1.2 → 1.3 → 1.4 → 1.9.
- **Kontrol noktaları (tez §8):** 2027-01 = K14 taslak doğruluğu (Kart 1.7); 2027-02 = SFT sonrası OOD, kesilme, uçtan uca akış, okuma sinyalli grup oranı (Kart 1.9).
- **İP1 saat kalemi toplamı (tez §5.2, tahmin):** altın tablo 2-4 + KÜB kural tabanı 45-90 + SUT ayrıştırıcıları 5-10 + lab aracı 8-15 + lab bacağı 8-15 + lab→ilaç kuralları 20-40 + gebelik/aşırı duyarlılık 10-20 + mükerrer 3-5 + etkileşim 20-40 + antibiyogram 50-80 + risk skorları 15-25 + not üreticisi 15-25 + değişmezlik etiketleyicisi 5-10 + iki çağrılı akış 5-10 + SFT 5-10 = **~216-399 saat**. Taşma önlemi (K34): antibiyogram (K40) süre taşarsa ilk düşen, risk skorları (K41) ikinci düşen çekirdek kalemdir.

---

### [x] 📝 KART 1.1: Veri Ayrıştırıcılar (Parsers) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, Faz 9 durağı, K161): 1.1.a-n `[x]` (POLIVIT DEVRET). Kanıt `reports/faz9-durak-kanit.md` (`pytest tests/parsers` 784 geçti; `validate_rules` 18 OK); ayrıntı `reports/epic1-evidence.md` §Kart 1.1.
- **Üretilen:** EK-4/D, EK-4/E, EK-4/A, ilaclardb, Özarda, EUCAST kural tabanları (`rules/`), `validate_rules.py`, birleşik ilaç kimliği `data/drug_identity.json` (7.987 ürün). Tez §3.2, §4.1, P4-P7, K28, K39, K40.
---

### [x] 📝 KART 1.2: Python Araç Katmanı (Tool Layer) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, Faz 9 durağı, K161): 1.2.a-l `[x]`. Kanıt `reports/faz9-durak-kanit.md` (869 geçti, 9 xfail); tez satırları fikstürle 31/31, gerçek tabanda 24/33 (9 strict xfail, K160); sonraki düzeltmeler K163 `227a1e1`, K165 `f8117e5`, EK-4/E `9e3eb3f`. Ayrıntı `reports/epic1-evidence.md` §Kart 1.2.
- **Üretilen:** `src/rxlab/tools/` (lab, değişmezlik b, KÜB bant, T1-T3, antibiyogram, skor; tek giriş `run_checks`). Tez §3.1-§3.5, K25, K26.
---

### [~] 📝 KART 1.3: İkili Çağrı Motoru (Orchestrator) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` (2026-11-20: 1.3.a-f bitti, Faz 5 durağı C; 1.3.g-h Kart 1.4.g'yi (ckpt1) bekler, Faz 7). Ham ckpt0 düşünme ON'da max_tokens içinde bitmiyor, gerçek model karar testleri xfail (Kart 1.4 düzeltir). Model sınırı Türkçe (K106-K109): çıktı satırları `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]`, etiketler ONAYLA … DEVRET, okuma JSON anahtarları Türkçe; kod İngilizce, eşleme tek katmanda. Aşağıdaki 1.3.d ve 1.3.f metinlerindeki İngilizce satır adları K97 dönemindendir, K106 ile Türkçe olur. Dayanak: tez R15: "İki çağrılı araç akışı pilotlanmadı"; P13'te araç yolu betikte simüle edildi (`pilots/pilot/lab_pilot.py`).
- **Tez referansı:** §3.1 (çıkarım akışı, ajan tanımı K25), §3.2 (JSON güvencesi, K27), §3.3 (yazım denetimi), §3.5 (çıktı sözleşmesi), §3.6, R15; §5.2 (5-10 saat).
- **Hedef:** Model (1. çağrı: not → JSON) → Python araç → model (2. çağrı: karar) → yazım denetimi akışını yöneten, `llama-server` ile konuşan orkestratörü kurmak.
- **Bağlam / Neden:** Ajan tezde tam bu sistemdir: sıra sabit, model araç seçmez (K25). Tez, uçtan uca sınamanın 2027-02 kontrol noktasında yapılmasını ister (R15 önlemi). Aynı orkestratör GRPO ödülü, test koşusu ve demo tarafından yeniden kullanılır.
- **Girdiler:** Kart 1.2 `tool_output.run_checks`, Kart 1.5 şemaları (1. çağrı JSON Schema, 2. çağrı biçimi), ckpt0 veya ckpt1 GGUF/HF modeli, llama.cpp `llama-server` (P3: Q4_0 GGUF 1,14 GiB, CPU üretim 17-23 tok/s, istem 276-313 tok/s).
- **Çıktılar** (önerilen yollar): `src/rxlab/orchestrator/orchestrator.py`, `parse_decision.py`, `spell_check.py`, `prompts/okuma.txt`, `prompts/karar.txt`, `tests/orchestrator/`.
- **Görevler:**
  - [x] **1.3.a** `orchestrator.py` 1. çağrı (not → §3.5 JSON, `json_schema` zorlaması): 100 sentetik notta sözdizimi/şema hatası 0 · kanıt (2026-11-17, K134, K137): HEAD `ccb11bf`, GPU `build-cuda`, `test_reading_call.py -m slow -k 100_generated` → `hata: 0/100`, `kesilme: 2/100 [10, 44]` (serbest metin `tani`, K134), 1 passed, 427 s; ham ckpt0 CPU 0 hata `0a81722`; K127 ICD enum `6454059`, `bb65d3f`; K137 `e33e5db`, `e8fe6a5`; inceleme APPROVED. Kesilme 0 ölçütü ckpt1'de (1.4.g / 1.3.g). Ayrıntı `epic1-evidence.md` §1.3.
  - [x] **1.3.b** Tek model, iki istem (okuma / karar; `prompts/reading.txt`, `decision.txt`, §3.4) · kanıt: `7b2fd9d`, `3ea0d4c` (`epic1-evidence.md` §1.3)
  - [x] **1.3.c** Araç köprüsü (okuma JSON → `run_checks` → karar istemi): P13 12/12 eGFR doğru; araç çıktılı istem ort 1.112 / p95 1.397 / en fazla 1.862 token, tez tahmini 300-400 AŞILDI, raporlandı (K118) · kanıt: `a5f094c`
  - [x] **1.3.d** `parse_decision.py` (§3.5 4 etiket + `<think>`, 7'li enum, ayrık hata türleri, `THINK_TOO_LONG`, `TruncatedOutput`) · kanıt: `fecad68`, `4a42536` (`epic1-evidence.md` §1.3)
  - [x] **1.3.e** Yazım denetimi (a): çelişkili yazım → DEVRET; KAPALI'da 2 çağrı, AÇIK n=2'de 6 (K117) · kanıt: `1fe7bdc`, `10e0632`
  - [x] **1.3.f** ASK → hekim cevabı → yeniden değerlendirme: ASK [diagnosis_icd10] → "Tip 2 DM" ile APPROVE; geçersiz ICD K66/K41'e göre · kanıt: `315dd58`, `5c0ce56`
  - [ ] **1.3.g** Süre ölçümü: vaka başına uçtan uca süre (CPU Q4_0 GGUF). → verify: ölçülen süre `reports/orkestrator/sure_olcum.md` içinde; tez tahmini ~22-29 sn/vaka (ek yazım 2 → 6 çağrı) ile karşılaştırılır (tahmin doğrulandı/yanlışlandı).
  - [ ] **1.3.h** Uçtan uca duman testi: 20 sentetik vakada (Kart 1.8 üretici) not → karar zinciri hatasız tamamlanır. → verify: 20/20 vaka çıktı üretir; hata olanlar (kesilme, geçersiz biçim) listelenir.
- **Bağımlılıklar:** KART 1.2 (araçlar), KART 1.5 (şemalar), KART 1.8 (test vakaları için üretici), llama.cpp kurulumu. 1.3.a-1.3.f ham ckpt0 ile geliştirilir; 1.3.g ve 1.3.h için KART 1.4.g (ckpt1 GGUF) gerekir. KART 1.4, bu karttan yalnız 1.3.b'ye (istem şablonları) bağlıdır.
- **Kabul Kriteri (DoD):**
  - Not → JSON → araç → karar zinciri tek komutla çalışır; 1. çağrı çıktısı şemadan %100 geçer.
  - 2. çağrı parser'ı §3.5 sözleşmesinin 4 satırını ve 7'li enum'u doğrular; yazım denetimi (a) açılıp kapatılabilir.
  - Vaka başına süre ölçülmüş ve raporlanmış (tahmin ~22-29 sn ile kıyas).
  - 2027-02 kontrol noktasında "iki çağrılı akışın uçtan uca çalışması" (tez §8) gösterilebilir.
- **Riskler / Notlar:**
  - R15: akış pilotlanmadı; çöküş modları (JSON şeması + küçük model, uzun düşünme) ilk kez burada görülecek.
  - Yazım denetimi vaka başına çağrıyı (1 + ek yazım sayısı) kat artırır; CPU'da 5.000 vakalık test ~30-40 saat (tahmin), bu yüzden test koşusu GPU'da toplu çıkarımla yapılır (§3.6) — orkestratör toplu mod için oturum nesnesi almalı.
  - Pano orijinalinde parser yalnız `<think>`/`[DECISION]` sayılıyordu; tez sözleşmesi dört etiket + `<think>` ister (§3.5).
  - Araç çağırma sırası sabit: model araç seçmez (K25); "function calling" altyapısı kurmayın.
- **Tahmini efor:** İki çağrılı akış (JSON şeması, araç katmanı, okuma ödülü) 5-10 saat (§5.2; "pilotlanmadı"). Yerel llama-server + demo (10-15 saat) İP4'tedir, bu karta dahil değil.

---

### [~] 📝 KART 1.4: SFT Isınması (Model Eğitimi) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` (2026-11-20, Faz 6; plan `docs/plans/2026-11-12-card-1.5-1.4-shared.md`) — SFT eğitildi: `runs/sft-20261120-1034/` (1.200 örnek, 150 adım, 1.624,5 sn, tepe VRAM 8,67 GB, kesilen 0; `train_sft.py` `627d287`, `ac7076e`; K180 max_length 3.072). Sürüyor: değerlendirme `dogrulama_400` (1.4.e), ardından 1.4.f kararı, ckpt1 birleştirme + GGUF (1.4.g; `merge_sft.py` `502d41f` hazır). Önceki — Dayanak: pilot SFT çalıştı: `pilots/pilot/sft_isinma.py`, `pilots/model_kiyas/sft_secilen.json`, `sft_secilen.log` (P16: 600 örnek, 1 epok, lr 2e-4, 234 sn, %0 kesilme, 32/40 doğru); `pilots/degismezlik/sft.jsonl` (5.000 satır, P11). Pilot **eski tek-çağrı biçimiyle** (`<think>…</think>` + `KARAR: <etiket>`, yalnız böbrek kuralları) yapıldı; §3.5 sözleşmesi (1. çağrı JSON okuma + 2. çağrı 4 etiketli çıktı, 7 etiket) için üretim SFT'si yok.
- **Tez referansı:** §3.1 Aşama 1, §3.4 (P15-P17, ortam notu), §3.3 (P12), §4.4 (SFT 600-3.000), §5.1 (ckpt1), §5.2 (5-10 saat), §3.7 (zorunlu ayarlar), R19, K27.
- **Hedef:** Qwen3.5-2B'ye (ckpt0) LoRA ile (a) 1. çağrıda alanları JSON olarak okumayı, (b) 2. çağrıda kısa Türkçe `<think>` + etiketli karar çıktısını vermeyi öğretmek (ckpt1 `TR-RxLab-Instruct`).
- **Bağlam / Neden:** P15 (SFT'siz GRPO) seçilen modelle koşulmadı; SFT sonrası %0 kesilme, ~64 token ve GRPO'da sinyal çıktı (6/20 adım, P17). Hedef düşünme uzunluğu Qwen3.5-2B tokenizer'ıyla ortalama 49,9 / p95 57 / en fazla 63 token (P12); ham modelin düşünme açıkken kendi düşünme uzunluğu ölçülmedi. Okuma SFT'de öğretilir (K27).
- **Girdiler:** Kart 1.8 veri seti (SFT: üretici + değişmezlik etiketi, 600-3.000 örnek, §4.4); Kart 1.3 istem şablonları; pilot referansı `sft_isinma.py`.
- **Çıktılar** (önerilen yollar): `src/rxlab/training/train_sft.py`, `reports/environment.md` (sabit paket sürümleri), `ckpt/ckpt1/` (LoRA adaptörü + birleştirilmiş model), `reports/egitim/sft_rapor.json` (kesilme, token, doğruluk, hata dökümü).
- **Görevler:**
  - [x] **1.4.a** (kanıt: Faz 6.1 `72fbce0`, ÇK.4.a `b65ea1b`, `reports/environment.md`) Ortamı sabitle: transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0 (P20 ortamı; WSL venv); sürümleri `reports/environment.md`/lock dosyasına yaz. → verify: `python -c "import trl, peft, transformers"` sabit sürümlerle çalışır; pilot `sft_isinma.py` bu ortamda yeniden koşar.
  - [x] **1.4.b** (kanıt: `627d287`, `ac7076e`; LoRA 186 dil modeli katmanı, görsel kule 0, `tests/training/test_train_sft.py`) `train_sft.py`: TRL `SFTTrainer` + LoRA (r=16, lora_alpha=32, hedef dil modelinin doğrusal katmanları — `all-linear` görsel kuleye de takılır, R19 —, lr=2e-4, bf16, gradient checkpointing; pilot ayarları). Prompt-completion biçimi: 1. çağrı örneği (not → JSON) ve 2. çağrı örneği (alanlar + araç çıktısı → `<think>` + `[DECISION]`/`[RATIONALE]`/`[LAB]`/`[MISSING]`). → verify: eğitim hatasız tamamlanır; eğitim süresi raporlanır (pilot 234 sn / 600 örnek).
  - [x] **1.4.c** (kanıt: `sft_data.py` `f1c4e36`, 600 kayıt → 1.200 örnek, doğrulayıcı etiketi uyuşmazlığı 0; ayrık tohum `tests/generator/test_dataset_disjoint.py`; dağılım K174) SFT veri karışımı: etiket başına dengeli örnek (pilot: etiket başına 150); 7 etiket + okuma örnekleri; SFT ve GRPO vakaları **ayrık** tutulur (pilot: ilk 2.500 satır SFT'ye, kalanı GRPO ve teste). → verify: SFT ile GRPO/test tohumları kesişmez (otomatik çakışma kontrolü, 0 ortak not).
  - [ ] **1.4.d** (sürüyor: eğitim bitti, kesilen 0; cevap uzunluğu ve P16 kıyası 6.4 raporunda) İlk deneme: 1 epok, ~600 örnek (tez §3.1: 600-3.000 örnek aralığı). → verify: kesilme %0 ve ortalama cevap uzunluğu ~60 token düzeyinde (pilot P16: 64 token); P16 ile kıyaslı rapor.
  - [ ] **1.4.e** (sürüyor: `eval_sft.py` `78702ea` `dogrulama_400` üzerinde koşuyor) Değerlendirme: ayrık tutulmuş testte etiket başına doğruluk; hata dökümü. → verify: `sft_rapor.json` etiket başına doğruluk + okuma alanı doğruluğu (marka → etken madde ve günlük doz alanları dahil; pilotta 8/8) + hata dökümü.
  - [ ] **1.4.f** Sorun görülürse örnek sayısını artır (tez §8 2027-02 yedek yolu: "üretici çeşitlendirilir, SFT örneği artırılır; okuma şeması sadeleştirilir"); gerekirse 600 → 3.000. → verify: her artışta 1.4.e raporu yeniden üretilir; en iyi koşu ckpt1 olarak işaretlenir.
  - [ ] **1.4.g** (sırada: `merge_sft.py` `502d41f` hazır, GGUF dumanı geçti; gerçek ckpt1 1.4.f'ten sonra) ckpt1'i `llama.cpp` ile Q4_0 GGUF'a dönüştürmeye uygunluğunu sına (yalnız dönüştürme denemesi; ckpt4 İP4'te). → verify: GGUF üretilir ve `llama-server` ile tek vakalık istek yanıt verir (Kart 1.3.h'yi beklemez; 1.3.h bu GGUF'a bağlıdır).
- **Bağımlılıklar:** KART 1.8 (SFT verisi), KART 1.5 (çıktı biçimi), KART 1.3.b (istem şablonları), KART 1.2 (araç çıktısı örnek bağlamı için).
- **Kabul Kriteri (DoD):**
  - Kesilme **%0** (pano DoD'si; tez P16 ve P17: %0); çıkış `<think>` ≤ 250 token (ödül sınırı §3.4) ve ortalama cevap uzunluğu ~60 token düzeyinde (P16: 64).
  - 2. çağrı çıktısı Kart 1.3 parser'ından %100 geçer (biçim); 1. çağrı JSON'u şemadan geçer.
  - Ayrık test doğruluğu raporlanır; kıyas tabanı P16 ID sonucu 32/40 (tezde bu yeni biçim için sayısal geçme eşiği belirtilmemiş; kontrol noktası "OOD doğruluğu, kesilme, iki çağrılı akış" — Kart 1.9).
  - ckpt1 adaptörü ve eğitim ortamı sürümleri kayıtlı (tekrarlanabilirlik).
- **Riskler / Notlar:**
  - **K134 (2026-11-16):** "Kesilme 0" ölçütü (100 okuma notunda hiç kesilme olmaması) ham ckpt0'da kabul değil, raporlanır (2/100); SFT sonrası ckpt1'in kabul ölçütüdür (1.4.g / 1.3.g). Sözdizimi ve şema hatası 0 ckpt0'da da sıkı kalır.
  - **Durak C bulgusu (2026-11-16, kullanıcı kararı):** ham ckpt0 GPU'da (`build-cuda`) 100 okumanın 1'inde `tani_icd10` listesine bitmeyen "N10.00.00…" dizisi yazıp 1.280 token sınırında kesildi; CPU'da aynı not geçiyor. Kart 1.4 içinde: okuma şemasında liste ve metin uzunluğuna üst sınır (`maxItems`, `maxLength`; llama-server dilbilgisi yalnız `[0-9]` ve yakalayan grubu destekler) konur ve okuma testi CPU ile GPU'da ölçülür. 1.3.a kabulü CPU koşusuna dayanır (`reports/epic1-evidence.md` §1.3.a).
  - **R19:** seçilen modelde dört ayar hata vermeden sonucu bozar (§3.7): `enable_thinking=True` hem tokenizer'da hem processor'da verilmeli (unutulunca SFT testi 21/40); adaptör `Qwen3_5ForConditionalGeneration` anahtarlarıyla kaydedilir, metin sınıfıyla yüklenince 568 anahtar eşleşmez ve SFT sessizce atlanır; LoRA dil modeline daraltılır. Önlem: her koşunun başında otomatik kontrol, eşleşmeyen ağırlık uyarısı = hata (koşu durur).
  - Pilotta (P16) 8 hatanın hepsi eGFR okuma ya da hesabı ve bant karışmasıydı; hesap artık araçta (K26).
  - P16 test vakaları da şablon üreticisinden: sonuç ID sonucudur (§4.3); OOD sonucu Kart 1.9'da.
  - Pano orijinali "model JSON formatında cevap versin" diyordu; tezde yalnız **1. çağrı JSON**, 2. çağrı etiketli metindir (§3.5).
- **Tahmini efor:** 5-10 saat (§5.2; P16: eğitim 4 dk).

---

### [x] 📝 KART 1.5: Şema Sözleşmeleri (JSON Schema) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-12; adlar K97 ile İngilizce): 1.5.a-e `[x]`. Kanıt `reports/epic1-evidence.md` §Kart 1.5; sapmalar K47, K52.
- **Üretilen:** `src/rxlab/contracts/`, 22 şema `schemas/*.schema.json` (`generate_schemas.py`), `schemas/decision.regex.md`, `validate.py`. Tez §3.2, §3.5, K26, K27, K31, K38.
---

### [x] 📝 KART 1.6: İnsan Altın Standardı Tablosu (K24) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, goal `gold-1.6`; DoD K139 + K148): 1.6.a-f `[x]`. Kanıt `data/gold/human_gold_25.json` (25 belge, kaynak %100, 498 alan, hata 0), `data/gold/p18_comparison.md`; süreç `reports/gold-1.6/`; ayrıntı `reports/epic1-evidence.md` §Kart 1.6.
- **Not:** 4 belge tek sınıfa düşmüyor (emicizumab, pembrolizumab; risdiplam, etanersept bantsız; P18 kural 1 açık). Tez §3.2, §5.1, K14, K24, P18.
---

### [x] 📝 KART 1.7: KÜB Kural Tabanı (Büyük Model Taslak + Onay, K14/K38) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, Faz 9 durağı, K161; taban K162 ile 100, K166 ile 296 etken): 1.7.a-i `[x]`. `rules/kub/kub.json` 296 kural; ürün kapsamı %56,0 (`reports/kub-real-base-k166.md`, K167-K169). K14 negatif → kapsam elle (`reports/kub-k14.md`, K152, K153). Ayrıntı `reports/epic1-evidence.md` §Kart 1.7.
- **Tez:** §3.2 (P9, P10, P18), §4.1, §8 2027-01, K7, K8, K14, K35, K38, R14.
---

### [x] 📝 KART 1.8: Not Üreticisi, Zor Vakalar, Pertürbasyon ve Değişmezlik Etiketleyicisi — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-20, Faz 10 durağı): 1.8.a-i `[x]`. Veri `9b49668` (üretici `fbf11e2`): `data/sft_ilk.jsonl` 600, `dogrulama_400.jsonl`, `test_id_2500.jsonl`, `test_ood_2500.jsonl`; test bileşimi ve hash `57d3eb2` (İP4'e kadar donmuş; değişiklik = v2, K170-8). Kararlar K170-K179. Kanıt `reports/epic1-evidence.md` §1.8.g-h.
- **Tez:** §4.2-§4.4, §3.3, §3.4, K4, K10, K12, K27, K30.
  - [ ] **1.8.j** (Koşullu; K22) Çekişmeli zor vaka üreteci yalnız 1.9 sonrası GRPO'da sinyalli adım oranı düşükse açılır (1.9.e karar verir); açılırsa metin–alan tutarlılık denetimi otomatik, etiketi doğrulayıcı verir, vaka başına API maliyeti ölçülür.
---

### [ ] 📝 KART 1.9: Kontrol Noktası 2027-02 (ckpt1 Değerlendirme ve Karar) — ⏳ SIRADA
- **Durum:** `[TODO]` — Dayanak: kontrol noktası tezde tanımlı (§5.1 checkpoint tablosu, §8 2027-02 satırları, K27); P17 sinyalli grup oranı tek ölçüm (%30, pilot ayarı).
- **Tez referansı:** §5.1 (ckpt1), §8 (2027-02 kontrol noktaları, R15), K27, §3.4 (dinamik örnekleme, K22 eşiği).
- **Hedef:** SFT ısınması sonrası ckpt1'i iki ölçütle değerlendirip İP2'ye geçmeden kararları vermek: OOD doğruluğu / kesilme / uçtan uca akış, okuma GRPO'da kalacak mı.
- **Bağlam / Neden:** İP2 (GRPO) ckpt1'den başlar; ckpt1 kötüyse bütün zincir etkilenir. Sorun geç görülürse zinciri yeniden koşmaya vakit yok.
- **Girdiler:** ckpt1 (Kart 1.4), OOD test seti (Kart 1.8), orkestratör (Kart 1.3), araç (Kart 1.2), P17 `pilots/pilot/grpo_smoke.py` ve `pilots/model_kiyas/grpo_secilen.json` (GRPO duman testi referansı).
- **Çıktılar** (önerilen yollar): `reports/kontrol/2027-02_rapor.md`, `reports/kontrol/ood_sonuc.json`, `reports/kontrol/grpo_sinyal_oran.json`.
- **Görevler:**
  - [ ] **1.9.a** ckpt1'i OOD test setinde (~2.500) çalıştır; doğruluk, kesilme oranı ve etiket başına dağılım raporla; hataları okuma hatası / karar hatası diye ayır (K30 ruhuyla). → verify: OOD doğruluğu ve kesilme sayıları `ood_sonuc.json` içinde; pilot P16 ID sonucu (32/40) ile yan yana.
  - [ ] **1.9.c** İki çağrılı akışı uçtan uca sına (R15): 1. çağrı JSON → araç → 2. çağrı → yazım denetimi; vaka başına süre. → verify: ID ve OOD örneklemi üzerinde uçtan uca zincir çalışır; çöken vaka türleri listelenir.
  - [ ] **1.9.d** Kısa GRPO denemesi (okuma istemleri dahil; TRL `GRPOTrainer`, dinamik örnekleme): okuma istemlerinde sinyalli grup oranını ölç (K27). Pilot ayarı (adım başına 1 soru × 4 cevap) referans: SFT sonrası %30 sinyalli (6/20). → verify: `grpo_sinyal_oran.json` okuma ve karar istemleri için ayrı oran içerir; okuma sinyalli grup oranı düşükse okuma GRPO'dan çıkar, SFT'de kalır (K27); öğretmen sayısı değişmez; "düşük" sayısal eşiği tezde belirtilmemiş (yazar önceden yazmalı).
  - [ ] **1.9.e** Sinyalli adım oranı karar-istemlerinde de düşükse K22 koşulunu değerlendir: dinamik örnekleme + şablon zor vakalardan sonra sinyalli adım oranı hâlâ düşükse Kart 1.8.j açılır (eşik §3.4 "sıradaki pilot" ile kesinleşir; sayı tezde belirtilmemiş). → verify: gerekçeli karar (aç/açma) raporda.
  - [ ] **1.9.f** Karar kaydı: sorun varsa tez §8 yedeklerini uygula (üretici çeşitlendir, SFT örneği artır, okuma şemasını sadeleştir) ve ckpt1'i sabitle. → verify: `2027-02_rapor.md` sonunda "ckpt1 kabul / yeniden SFT" kararı ve tarih; ckpt1 hash'i/adaptör yolu kayıtlı.
- **Bağımlılıklar:** KART 1.4, 1.3, 1.2, 1.8; K27 kısa denemesi için TRL GRPO ortamı (Kart 1.4.a).
- **Kabul Kriteri (DoD):**
  - 2027-02 raporu §8 kontrol noktası iki sorusunu yanıtlar: (i) SFT sonrası OOD doğruluğu, kesilme, iki çağrılı akışın uçtan uca çalışması; (ii) okuma GRPO'da kalıyor mu (sinyalli grup oranı).
  - ckpt1 sabitlenmiş ve İP2 için başlangıç noktası olarak kayıtlı.
  - Tezde belirtilmemiş sayısal geçme eşikleri yazar tarafından önceden yazılı hale getirilmiş (bu kartta "tezde belirtilmemiş" notlu 3 eşik: OOD doğruluğu, okuma sinyal oranı, K22 eşiği).
- **Riskler / Notlar:**
  - Bu kart tezde ayrı saat kalemi içermez; kontrol noktası işi İP1 kalemlerine (SFT, iki çağrılı akış) ve İP2 dinamik örnekleme kalemine yayılmıştır.
  - Kapasite uyarısı (K34): 2027-06'daki saat kontrolü İP1-İP2 tahminini (~248-452 saat) aştıysa isteğe bağlı işler düşer; bu karttaki harcanan saat kaydı oraya girdi sağlar.
- **Tahmini efor:** Tezde belirtilmemiş (ilgili kalemler: SFT ısınması 5-10, iki çağrılı akış 5-10, dinamik örnekleme 5-10 saat).

---

---

---

### [ ] 📝 KART 1.10: Etkileşim partneri eşleme iyileştirmesi — ⏳ SIRADA
- **Durum:** `[TODO]` — açıldı (K161-4, 2026-11-17). **K183 (2026-11-20, kullanıcı):** Epic 1 sonrasına ertelendi; SFT verisi + test v2 + yeniden SFT ile birlikte, Epic 2 verisi kurulmadan önce yapılır; K165 ayırıcısı (Grafalon, Tioform) bu karta eklendi; teofilin "Sefaklor" kalemi kapandı (çalışma anında doğru, regresyon testi). K162 sonrası ölçüm: eşleşmeyen partner 1.264/2.543 (%49,7; `reports/kub-real-base-k162.md`). K166 sonrası (296 etken): 3.522/6.969 (%50,5; `reports/kub-real-base-k166.md`). Ek kimlik bulguları: teofilin ürünlerinin ilaclardb ham etken alanında "Sefaklor Monohidrat" yazıyor (R03DA04; `reports/kub-onay-k166d/B.md`); K165 ayırıcısı Grafalon ve Tioform'u yanlış bölüyor.
- **Hedef:** Gerçek tabanda etkileşim partnerlerinin %51,3'ü (50 etkenli tabanda 656/1.280; 100 etkenli tabanda 1.264/2.543 = %49,7) ne etkene ne sınıf tablosuna eşleşiyor (`reports/kub-real-base.md`). Sınıf tablosunu (`rules/drug_class_ingredient.json`, 59 sınıf), etken adı eşlemeyi ve yazım hatalı partner adlarını (krizonitib, fostamatnib, febukstat, nevirafin, diflünizal, kolostiramin) iyileştirmek.
- **Görevler:**
  - [ ] **1.10.a** Eşleşmeyen partner oranını iyileştir. → verify: eşleşmeyen partner oranı `kub_base_measure` ile ölçülür, önce/sonra rapora yazılır; hedef sayı tezde belirtilmemiş, kullanıcıya sor.
- **Bağımlılıklar:** KART 1.7 `[DONE]`, KART 1.2. Faz 10 ile paralel yürüyebilir; K166 taban genişletmesi sürerken başlatılmaz (taban değişir), önceliğini kullanıcı verir.
