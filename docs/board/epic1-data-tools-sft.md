## 🟣 EPIC 1: İP1 - Veri, Araçlar ve SFT (Kasım 2026 - Şubat 2027)
*Temel altyapının, veri üretiminin ve ikili çağrı akışının kurulması (tez §5.1: İP1 = doğrulayıcı + üretici + SFT; çıktı ckpt1 `TR-RxLab-Instruct`).*

**Okuma kılavuzu.**
- Yol notasyonu: tezdeki `PILOT/` kısaltması = `pilots/`. Bütün yollar repo köküne görelidir. Ağaç ve `src/rxlab` alt paket haritası proje kökündeki `CLAUDE.md`'de; panonun ilk sürümündeki yolların karşılıkları `README.md` → Yol eşleme tablosunda.
- Ad notu (K97, K101): kod, dosya, JSON anahtarı ve enum adları İngilizcedir; tez adı ↔ kod adı eşlemesi `docs/thesis/mapping.md`'dedir. `data/altin/`, `rules/kub/{taslak,onayli}/`, `reports/kontrol/` ve kartlarda geçen `reports/<konu>/` alt klasörleri henüz yok; ilgili kart açılırken İngilizce yazılır (envanter önerisi, bağlayıcı değil: draft/approved, gold, checkpoint). Planlanan modül adlarından K97 adı belli olmayanlar (`zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`) kart açılırken adlandırılır.
- Kart 1.1-1.4 mevcut panodaki kimlikleri korur (EPIC 2 bağımlılıkları bozulmasın diye). Kart 1.5-1.9 tezde dayanağı olup panoda eksik olan işlerdir.
- **Önerilen yürütme sırası:** 1.5 (şemalar) → 1.6 (altın tablo; 1.1 ile paralel) → 1.1 → 1.7 → 1.8 + 1.2 → 1.3 → 1.4 → 1.9.
- **Kontrol noktaları (tez §8):** 2027-01 = K14 taslak doğruluğu (Kart 1.7); 2027-02 = SFT sonrası OOD, kesilme, uçtan uca akış, okuma sinyalli grup oranı (Kart 1.9).
- **İP1 saat kalemi toplamı (tez §5.2, tahmin):** altın tablo 2-4 + KÜB kural tabanı 45-90 + SUT ayrıştırıcıları 5-10 + lab aracı 8-15 + lab bacağı 8-15 + lab→ilaç kuralları 20-40 + gebelik/aşırı duyarlılık 10-20 + mükerrer 3-5 + etkileşim 20-40 + antibiyogram 50-80 + risk skorları 15-25 + not üreticisi 15-25 + değişmezlik etiketleyicisi 5-10 + iki çağrılı akış 5-10 + SFT 5-10 = **~216-399 saat**. Taşma önlemi (K34): antibiyogram (K40) süre taşarsa ilk düşen, risk skorları (K41) ikinci düşen çekirdek kalemdir.

---

### [x] 📝 KART 1.1: Veri Ayrıştırıcılar (Parsers) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, Faz 9 durağı, K161) — 1.1.a-n bitti (1.1.n Faz 9.9 ile kapandı, kalan tek ürün POLIVIT DEVRET). Kanıt (`reports/faz9-durak-kanit.md`): `uv run pytest tests/parsers -q` 784 geçti; `validate_rules` 18 OK, 0 HATA, 3 ATLA; `ruff check` temiz. Notlarla kabul (K161-1): DoD'deki "78 sınıf" gerçekte 126 sınıf maddesi (440 satır; DoD metni düzeltildi); 3 şemasız elle girdi (`ek4e_manual`, `atc_ingredient_manual`, `drug_kub_mismatch_approved`) ve `rule_version_date` taşımayan 2 elle girdi "kabul"; `not_audited` 1.905 ve etkensiz 1.043 ürün DEVRET. İlaç kimliği `data/drug_identity.json` (7.987 ürün, K89/K96); 1.7'ye devredilen KÜB işleri 1.7.b notunda. Ayrıntı: `reports/epic1-evidence.md` §Pano metinleri (2026-11-16), §Kart 1.1 geçmiş ve git geçmişi.
- **Tez referansı / Hedef:** §3.2, §4.1, §5.2, P4-P7, K28, K39, K40: SUT EK-4/D, EK-4/E, EK-4/A, ilaclardb, Özarda 2014 ve EUCAST kaynaklarını sürüm tarihli, şemaya uyan JSON kural tabanlarına dönüştürmek (`rules/`, `src/rxlab/parsers/`).
  - [x] **1.1.a** EK-4/D → `rules/ek4d.json` · kanıt: `epic1-evidence.md` §1.1.a
  - [x] **1.1.b** EK-4/E → `rules/ek4e.json`, `ek4e_manual.json` · kanıt: `epic1-evidence.md` §1.1.b
  - [x] **1.1.c** EK-4/A → `rules/ek4a.json` · kanıt: `epic1-evidence.md` §1.1.c
  - [x] **1.1.d** ilaclardb → `rules/archive/drug_ilaclardb_raw.json` · kanıt: `epic1-evidence.md` §1.1.d
  - [x] **1.1.e** EK-4/D yaprak → ATC: `rules/ek4d_atc.json`, `ek4d_unmatched.json` · kanıt: `epic1-evidence.md` §1.1.e
  - [x] **1.1.f** 126 sınıf maddesi → `rules/drug_class_mapping_ek4d.json` · kanıt: `epic1-evidence.md` §1.1.f
  - [x] **1.1.g** Özarda → `rules/ozarda.json` · kanıt: `epic1-evidence.md` §1.1.g
  - [x] **1.1.h** EUCAST sürümü (v16.1) ve sık 10 etken için kural sayısı · kanıt: `epic1-evidence.md` §1.1.h
  - [x] **1.1.i** EUCAST → `rules/eucast.json`, `eucast_name_mapping.json`, `expected_resistance_manual.json` · kanıt: `epic1-evidence.md` §1.1.i
  - [x] **1.1.j** `rules/spectrum_table.json` · kanıt: `epic1-evidence.md` §1.1.j
  - [x] **1.1.k** `rules/score_guideline.md` · kanıt: `epic1-evidence.md` §1.1.k
  - [x] **1.1.l** `validate_rules.py` · kanıt: `epic1-evidence.md` §1.1.l
  - [x] **1.1.m** Birleşik ilaç kimlik veri seti `data/drug_identity.json` (K89, K96) · kanıt: `epic1-evidence.md` §1.1.m
  - [x] **1.1.n** 'Denetlenmedi' etken zenginleştirme (K86, K100, K102; Faz 9.9 K124, K128, K132): 815 + 60 etken; etkeni boş 2.072 ürünün 2.071'i ele alındı (POLIVIT DEVRET), no_ingredient 1.448 → 1.043 · kanıt: `4c83a13`, `30269ba`, `32833ee`, `9ba6c5f`, `37c1989`, `baf70c1`, `135d18b`, `f85c9ac`, `fe39c1f`, `bdfa9e4`

---

### [x] 📝 KART 1.2: Python Araç Katmanı (Tool Layer) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, Faz 9 durağı, K161) — 1.2.a-l `[x]`. Kanıt (`reports/faz9-durak-kanit.md`): `uv run pytest tests/tools tests/verifier tests/contracts -q -rx` 869 geçti, 9 xfail; `ruff check` temiz. Tez örnek satırları fikstürle 31/31; gerçek tabanda 24/33, 9 strict xfail negatif bulgu (K160, K161-1; `reports/kub-real-base.md`, `a75fdd8`). Sonraki kimlik düzeltmeleri: K163 topikal ATC önekleri (`227a1e1`), K165 kombinasyon ayırıcısı + D01B (`f8117e5`; belirsiz etken 7 → 3); K165 yan etkisi EK-4/E ampisilin-sulbaktam onarımı `9e3eb3f`, doğrulandı 2026-11-19 (`pytest tests/tools -k "ek4e or sulbact or ampi or combination or tarka or verap"` 77 geçti, 1 xfail). Ayrıntı: `reports/epic1-evidence.md` §Kart 1.2 ve git geçmişi.
- **Tez referansı / Hedef:** §3.1, §3.2, §3.3 (b), §3.5, §5.2, K25, K26: kararı değil değerleri ve kuralı döndüren deterministik Python araç motoru (`src/rxlab/tools/`, `tests/tools/`; tek giriş `run_checks`).
  - [x] **1.2.a** `lab_engine.py` birim çevirici · kanıt: `epic1-evidence.md` §1.2.a
  - [x] **1.2.b** `lab_engine.py` CKD-EPI 2021 · kanıt: `epic1-evidence.md` §1.2.b
  - [x] **1.2.c** `lab_engine.py` Cockcroft-Gault · kanıt: `epic1-evidence.md` §1.2.c
  - [x] **1.2.d** Değişmezlik (b), böbrek alanları · kanıt: `epic1-evidence.md` §1.2.d
  - [x] **1.2.e** Değişmezlik (b), böbrek dışı alanlar (gebelik K43, risk skoru K41, kültür K40) · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
  - [x] **1.2.f** `rule_checks.py` KÜB bant uygulayıcı · kanıt: `epic1-evidence.md` §1.2.f
  - [x] **1.2.g** `rule_checks.py` lab → ilaç · kanıt: `epic1-evidence.md` §1.2.g
  - [x] **1.2.h** `rule_checks.py` T3 kontrolleri · kanıt: `epic1-evidence.md` §1.2.h
  - [x] **1.2.i** `antibiogram_engine.py` (K40) · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
  - [x] **1.2.j** `score_engine.py` · kanıt: `epic1-evidence.md` §1.2.j
  - [x] **1.2.k** `tool_output.py` (`run_checks`), §3.5'in 13 öğesi · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
  - [x] **1.2.l** Tez T1-T3 örnek satırları 31/31 testli · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı

---

### [~] 📝 KART 1.3: İkili Çağrı Motoru (Orchestrator) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` (2026-11-16: 1.3.a-f bitti, Faz 5 durağı C; 1.3.g-h Kart 1.4.g'yi (ckpt1) bekler. Ham ckpt0 düşünme ON'da max_tokens içinde bitmiyor, gerçek model karar testleri xfail. Faz 5 başlangıcı: adlar ve adımlar K113-K114 onaylı; ilk adım 5.0 K106-K109: model sınırı Türkçe — çıktı satırları tez §3.5 adlarıyla `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]`, etiketler ONAYLA … DEVRET, okuma JSON anahtarları Türkçe; kod İngilizce, eşleme tek katmanda. Aşağıdaki 1.3.d ve 1.3.f metinlerindeki İngilizce satır adları K97 dönemindendir, K106 ile Türkçe olur.) — Dayanak: üretim akışı yok; P13'te araç yolu betikte simüle edildi (`pilots/pilot/lab_pilot.py`); tez R15: "İki çağrılı araç akışı pilotlanmadı".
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

### [ ] 📝 KART 1.4: SFT Isınması (Model Eğitimi) — ⏳ SIRADA
- **Durum:** `[TODO]` (2026-11-14: üretim işi başlamadı; aşağıdaki pilot dayanağı not olarak kalır) — Dayanak: pilot SFT çalıştı: `pilots/pilot/sft_isinma.py`, `pilots/model_kiyas/sft_secilen.json`, `sft_secilen.log` (P16: 600 örnek, 1 epok, lr 2e-4, 234 sn, %0 kesilme, 32/40 doğru); `pilots/degismezlik/sft.jsonl` (5.000 satır, P11). Pilot **eski tek-çağrı biçimiyle** (`<think>…</think>` + `KARAR: <etiket>`, yalnız böbrek kuralları) yapıldı; §3.5 sözleşmesi (1. çağrı JSON okuma + 2. çağrı 4 etiketli çıktı, 7 etiket) için üretim SFT'si yok.
- **Tez referansı:** §3.1 Aşama 1, §3.4 (P15-P17, ortam notu), §3.3 (P12), §4.4 (SFT 600-3.000), §5.1 (ckpt1), §5.2 (5-10 saat), §3.7 (zorunlu ayarlar), R19, K27.
- **Hedef:** Qwen3.5-2B'ye (ckpt0) LoRA ile (a) 1. çağrıda alanları JSON olarak okumayı, (b) 2. çağrıda kısa Türkçe `<think>` + etiketli karar çıktısını vermeyi öğretmek (ckpt1 `TR-RxLab-Instruct`).
- **Bağlam / Neden:** P15 (SFT'siz GRPO) seçilen modelle koşulmadı; SFT sonrası %0 kesilme, ~64 token ve GRPO'da sinyal çıktı (6/20 adım, P17). Hedef düşünme uzunluğu Qwen3.5-2B tokenizer'ıyla ortalama 49,9 / p95 57 / en fazla 63 token (P12); ham modelin düşünme açıkken kendi düşünme uzunluğu ölçülmedi. Okuma SFT'de öğretilir (K27).
- **Girdiler:** Kart 1.8 veri seti (SFT: üretici + değişmezlik etiketi, 600-3.000 örnek, §4.4); Kart 1.3 istem şablonları; pilot referansı `sft_isinma.py`.
- **Çıktılar** (önerilen yollar): `src/rxlab/training/train_sft.py`, `reports/environment.md` (sabit paket sürümleri), `ckpt/ckpt1/` (LoRA adaptörü + birleştirilmiş model), `reports/egitim/sft_rapor.json` (kesilme, token, doğruluk, hata dökümü).
- **Görevler:**
  - [ ] **1.4.a** Ortamı sabitle: transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0 (P20 ortamı; WSL venv); sürümleri `reports/environment.md`/lock dosyasına yaz. → verify: `python -c "import trl, peft, transformers"` sabit sürümlerle çalışır; pilot `sft_isinma.py` bu ortamda yeniden koşar.
  - [ ] **1.4.b** `train_sft.py`: TRL `SFTTrainer` + LoRA (r=16, lora_alpha=32, hedef dil modelinin doğrusal katmanları — `all-linear` görsel kuleye de takılır, R19 —, lr=2e-4, bf16, gradient checkpointing; pilot ayarları). Prompt-completion biçimi: 1. çağrı örneği (not → JSON) ve 2. çağrı örneği (alanlar + araç çıktısı → `<think>` + `[DECISION]`/`[RATIONALE]`/`[LAB]`/`[MISSING]`). → verify: eğitim hatasız tamamlanır; eğitim süresi raporlanır (pilot 234 sn / 600 örnek).
  - [ ] **1.4.c** SFT veri karışımı: etiket başına dengeli örnek (pilot: etiket başına 150); 7 etiket + okuma örnekleri; SFT ve GRPO vakaları **ayrık** tutulur (pilot: ilk 2.500 satır SFT'ye, kalanı GRPO ve teste). → verify: SFT ile GRPO/test tohumları kesişmez (otomatik çakışma kontrolü, 0 ortak not).
  - [ ] **1.4.d** İlk deneme: 1 epok, ~600 örnek (tez §3.1: 600-3.000 örnek aralığı). → verify: kesilme %0 ve ortalama cevap uzunluğu ~60 token düzeyinde (pilot P16: 64 token); P16 ile kıyaslı rapor.
  - [ ] **1.4.e** Değerlendirme: ayrık tutulmuş testte etiket başına doğruluk; hata dökümü. → verify: `sft_rapor.json` etiket başına doğruluk + okuma alanı doğruluğu (marka → etken madde ve günlük doz alanları dahil; pilotta 8/8) + hata dökümü.
  - [ ] **1.4.f** Sorun görülürse örnek sayısını artır (tez §8 2027-02 yedek yolu: "üretici çeşitlendirilir, SFT örneği artırılır; okuma şeması sadeleştirilir"); gerekirse 600 → 3.000. → verify: her artışta 1.4.e raporu yeniden üretilir; en iyi koşu ckpt1 olarak işaretlenir.
  - [ ] **1.4.g** ckpt1'i `llama.cpp` ile Q4_0 GGUF'a dönüştürmeye uygunluğunu sına (yalnız dönüştürme denemesi; ckpt4 İP4'te). → verify: GGUF üretilir ve `llama-server` ile tek vakalık istek yanıt verir (Kart 1.3.h'yi beklemez; 1.3.h bu GGUF'a bağlıdır).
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
- **Durum:** `[DONE]` (2026-11-12; adlar K97 ile İngilizce, 2026-11-16) — Modeller `src/rxlab/contracts/`, 22 şema `schemas/*.schema.json` (`generate_schemas.py`, eşitlik testi var), `schemas/examples/`, `schemas/decision.regex.md`, `validate.py`. Kanıt: `uv run pytest` 1.392 geçti (2026-11-16); `uv run pytest -m slow tests/contracts/test_reading_llama.py` 1 passed (2026-11-12, ckpt0 Q4_0); `uv run ruff check` temiz. Tezden sapmalar: K47, K52.
- **Tez referansı / Hedef:** §3.2, §3.5, K26, K27, K31, K38: bütün bileşenlerin ortak kullandığı JSON Schema dosyalarını tek yerde tanımlamak (bağımlılık yok, ilk iş; ayrı saat kalemi yok, iki çağrılı akış kalemi 5-10 saat içinde).
  - [x] **1.5.a** `kub.schema.json` · kanıt: `epic1-evidence.md` §1.5.a
  - [x] **1.5.b** `reading.schema.json` · kanıt: `epic1-evidence.md` §1.5.b
  - [x] **1.5.c** `tool_output.schema.json` · kanıt: `epic1-evidence.md` §1.5.c
  - [x] **1.5.d** karar biçimi `schemas/decision.regex.md` · kanıt: `epic1-evidence.md` §1.5.d
  - [x] **1.5.e** doğrulama komutu `rxlab.contracts.validate` · kanıt: `epic1-evidence.md` §1.5.e

---

### [x] 📝 KART 1.6: İnsan Altın Standardı Tablosu (K24) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, goal `gold-1.6`; DoD K139 + K148). Kanıt: `data/gold/human_gold_25.json` (25 belge, `gold_selection validate` çıkış 0), `human_gold_25.notes.json` (211 not), kaynak %100 (498 alan, `kub_evidence_check` hata 0), `data/gold/p18_comparison.md`; `ab0bc7f`, kod `1fe8cfc`. 1.6.b: 4 belge tek sınıfa düşmüyor (emicizumab, pembrolizumab; risdiplam, etanersept bantsız; P18 kural 1 açık). Ayrıntı: `reports/epic1-evidence.md` §Kart 1.6 ve git geçmişi.
- **Tez referansı / Hedef:** §3.2, §5.1, §5.2, K14, K24, K38, P18: yazarın 25 KÜB'ü elle doldurduğu insan altını (K139: opus ön-dolum + üç sonnet incelemesi + yazar onayı, K146-K149); büyük model taslağının doğruluğunu ölçer (K150: K14 bu altınla ölçüldü).
  - [x] **1.6.a** 25 belge seçimi (5 P18 + tohumlu 20) ve boş şablon `data/gold/` (K115, K116) · kanıt: `epic1-evidence.md` §1.6.a
  - [x] **1.6.b** (K143, D17) Kılavuza iii/ii-U sınır kuralı (`kub_extract.md` §5; sözel derece → KDIGO) · kanıt: kural kılavuzda; 4 tür-sınırı belgesi için Kapanış kanıtı
  - [x] **1.6.c** Böbrek alanları 25/25 dolu ya da notlu null (K139, K144) · kanıt: `data/gold/human_gold_25.json`, `.notes.json`
  - [x] **1.6.d** K38 alanları (lab, gebelik, aşırı duyarlılık, etkileşim) dolu ya da notlu boş; K144 denetimi temiz · kanıt: `data/gold/human_gold_25.json`
  - [x] **1.6.e** Her alan için kaynak (`field_sources`, K122) · kanıt: kaynak %100, 498 alan, hata 0
  - [x] **1.6.f** Şema doğrulaması + P18 karşılaştırması (K145) · kanıt: `gold_selection validate data/gold/human_gold_25.json` çıkış 0; `parsers/gold_compare.py` → `data/gold/p18_comparison.md`

---

### [x] 📝 KART 1.7: KÜB Kural Tabanı (Büyük Model Taslak + Onay, K14/K38) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-17, Faz 9 durağı, K161; taban K162 ile 100, K166 ile 296 etken, 2026-11-18) — 1.7.a-i `[x]`. Kanıt: `validate_rules` `kub.json` OK; `rules/kub/onayli/` 296 etken, `kub.json` 296 kural; ürün kapsamı %17,3 → %31,8 (K162, `4c9b1bb`, `reports/kub-real-base-k162.md`) → %56,0 (K166, `4bb6857`, `reports/kub-real-base-k166.md`; uç kararları K167-K169). İlk 50 etkenli taban (`5d515d9`, `a75fdd8`, `13eb244`; `reports/faz9-durak-kanit.md`): `kub_extract validate` 33/33 şema, metinde bulunmayan alıntı 0, 4 senaryo testi geçti. K14 negatif (etkileşim %42,9, lab %22,2; `reports/kub-k14.md`) → kapsam elle (K152, K153). `reports/2.8-kub-sampling.*` tarihsel kayıt (K103). Ayrıntı: `reports/epic1-evidence.md` §Kart 1.7 ve git geçmişi.
- **Tez referansı / Hedef:** §3.2 (P9, P10, P18), §4.1, §5.2, §8 2027-01, K7, K8, K14, K35, K38, R14: sık yazılan sistemik etkenler için KÜB'den böbrek bantları, lab eşikleri, gebelik, aşırı duyarlılık ve etkileşim çiftlerini içeren JSON kural tabanı (büyük model taslağı + yazar onayı; hedef ~200-300, K152 ile ~50, K162 ile 100, K166 ile 296).
  - [x] **1.7.a** Kapsam listesi + sıklık örneklemi (K123, K124, K126, K129, K130) · kanıt: `rules/kub/scope.json` (254 kök), `frequency_sample.json` (40 kök); sayısal eşik 21/39 (%54), `reports/kub-frequency-sample.md`
  - [x] **1.7.b** İndirme + metin hattı: TİTCK 15.858 kayıt, eksik 12.956'nın 12.950'si indi (6 kalıcı eksik), metinli 14.674, taranmış 1.067, hatalı 27; Kart 1.1'den devralınanlar DEVRET (K161-2) · kanıt: `sources/kub/manifest_birlesik.json`, `c958948`
  - [x] **1.7.c** Esas KÜB seçimi + firma çelişkileri (K8, K133) · kanıt: `rules/kub/primary.json`, `textless.json` (DEVRET 69), `conflicts.json`
  - [x] **1.7.d** Taslak çıkarım istemi ve 25 altın belgede taslak (K121, K122, K131, K133) · kanıt: `src/rxlab/parsers/prompts/kub_extract.md` (`d13438b`), `rules/kub/taslak/` (`9c1bc45`); şemadan geçen 25/25, metinde bulunmayan alıntı 0
  - [x] **1.7.e** Sınıf → etken tablosu `rules/drug_class_ingredient.json` (59 sınıf; K138) · kanıt: `517d382`, `ccb11bf`; `reports/kub-real-base.md`
  - [x] **1.7.f** K14 ölçümü, 2027-01 kontrol noktası: negatif · kanıt: `reports/kub-k14.md`, `06fea48`
  - [x] **1.7.g** Yazar onay turu: `rules/kub/onayli/` 50 etken (K153-K159) · kanıt: `5d515d9`
  - [x] **1.7.h** Sözel eşikli ilaç → DEVRET (K159-1, K143) · kanıt: senaryo testi `a75fdd8`
  - [x] **1.7.i** API maliyeti ve süre (token + süre; dolar ölçülmedi, K161-2) · kanıt: `reports/kub-onay-k153/README.md`

---

### [x] 📝 KART 1.8: Not Üreticisi, Zor Vakalar, Pertürbasyon ve Değişmezlik Etiketleyicisi — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-20, Faz 10 durağı) — 1.8.a-i `[x]`; 1.8.j koşullu `[ ]` kalır (K22, 1.9.e karar verir). Faz 10: dört veri dosyası (`data/sft_ilk.jsonl` 600, `dogrulama_400.jsonl` 400, `test_id_2500.jsonl`, `test_ood_2500.jsonl`; `9b49668`, üretici `fbf11e2`), test bileşimi ve hash `57d3eb2`; kararlar K172-K179; kanıt `reports/epic1-evidence.md` §1.8.g, §1.8.h. Eski durum metni: 1.8.a-f ve 1.8.i `[x]` (Faz 4 kod işi). 1.8.g-h veri üretimiyle (plan 4.5, `data/sft_*`) Kart 1.7 KÜB onaylarını bekler (K76); 1.8.j koşullu. Üretici ve etiketleyici şimdilik KÜB fikstürüyle çalışır (`tests/fixtures/kub/kub_fixture.json`, K104-2); dağılım sayıları fikstüre özgüdür. Adlar K104 (`docs/thesis/mapping.md` §7-8); tanı ↔ ilaç uyumu K105. Durak B kararları: K106-K109 Faz 5.0'da uygulanır (1.8.e hedef biçimi Türkçe satır ve etikete, kısa kaynağa, yalnız sorunlu bulgulara geçer, etiket kararları değişmez; 1.8.f token ölçümü yeniden yapılır); K110 denge 4.5'te. Faz 10 10.0 kararları K170 (2026-11-18): SFT 7 etikette ≈86'şar, 600 vaka → 1.200 örnek (karışık); OOD için bir stil SFT/GRPO'dan dışlanır; GRPO yalnız tohum aralığı (havuz GRPO başlarken); ad belirsiz etkenler havuz dışı; test tam dengeli ~357'şer + T3/T2/alerji asgari 100 (K171); hash Faz 10 durağında donar. Faz 10 başladı (2026-11-19, goal `epic1-faz10`): 1.8.e dağılım testi K165'ten (`f8117e5`) beri kırmızıydı; neden Tarka/Verapin'in verapamil + trandolapril çözülüp fikstür havuzundan çıkması (76 not değişti, aynı notta etiket değişimi 0); beklenti kullanıcı onayıyla güncellendi `6307eb7` (ADJUST_DOSE 45, APPROVE 223, ASK 212, CONTRAINDICATED 163, DEFER 261, REGULATORY_MISMATCH 60, WARN 36). Pilot dayanağı ve eski durum: `reports/epic1-evidence.md` §Pano metinleri (2026-11-16).
- **Tez referansı:** §4.2 (Sentetik üretim), §3.3 (değişmezlik a/b), §3.4 (zor vakalar K12; K22 koşullu), §4.3 (test katmanları), §4.4 (veri bütçesi), §5.2 (15-25 + 5-10 saat), K4, K10, K12, K27, K30.
- **Hedef:** Şablon Türkçe not üreticisini genişletip altın okuma alanlarıyla birlikte vaka üretmek; zor vaka ve pertürbasyon motorlarını kurmak; etiketleyiciyi (doğrulayıcı + değişmezlik b) tamamlamak ve test bileşimini sabitlemek.
- **Bağlam / Neden:** Üreticinin kendi alanları 1. çağrının altın okuma etiketidir (okuma ödülü, K27; "altın alanlar şablon üreticisinden bedava gelir"). P17'de GRPO gruplarının %70'i sıfır varyanslıydı, çünkü şablon vakalar SFT'den sonra kolay geliyor; çözüm olarak zor vaka (K12) ve (koşullu) çekişmeli vaka (K22) planlanıyor. Test bileşimi İP1'de sabitlenir ve raporlanır (§4.3).
- **Girdiler:** Kart 1.1 (EK-4/D tanı adları, ilaclardb, Özarda aralıkları, EUCAST), Kart 1.2 (doğrulayıcı/araç mantığı), Kart 1.7 (KÜB kural tabanı), DergiPark yazım tarzı örnekleri `pilots/dergipark/ornekler.json` (P19; makale metni yayımlanmaz, §4.1).
- **Çıktılar** (önerilen yollar): `src/rxlab/generator/note_generator.py`, `zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`, `data/sft_*.jsonl`, `data/grpo_*.jsonl`, `data/test_id_2500.jsonl`, `test_ood_2500.jsonl`, `data/test_bilesim.md`.
- **Görevler:**
  - [x] **1.8.a** Not üreticisi ve altın okuma (`generate_case`); tekil not 5.000/5.000 · kanıt: `epic1-evidence.md` §1.8.a
  - [x] **1.8.b** Yazım tarzı (3 format, birim çeşitliliği); 20 notta okuma hatası 0 · kanıt: `epic1-evidence.md` §1.8.b
  - [x] **1.8.c** Zor vaka üreteci (K12), 9 tür; çelişkili KÜB 1.7.c sonrasına (K104-3) · kanıt: `epic1-evidence.md` §1.8.c
  - [x] **1.8.d** Pertürbasyon motoru (4 tür); kararı değişen ek yazım atılır, 1.000 tohumda atılan 0 · kanıt: `epic1-evidence.md` §1.8.d
  - [x] **1.8.e** Etiketleyici (`label_case`); tez §3.5 çok bulgulu örneği geçer; K137: etiket `gold_reading`'ten türetilir (`e33e5db`), 1.000 tohumda 46 etiket değişti (ADJUST_DOSE 46, APPROVE 222, ASK 211, CONTRAINDICATED 162, DEFER 258, REGULATORY_MISMATCH 68, WARN 33) · kanıt: `epic1-evidence.md` §1.8.e
  - [x] **1.8.f** Eğitim hedefleri (`reading_target`, `decision_target`); token 78,9 / 103 / 161, 250 üstü 0 · kanıt: `epic1-evidence.md` §1.8.f
  - [x] **1.8.g** Veri bölünmesi: SFT (600-3.000), GRPO (10.000-50.000 hedefi, İP2; üretim bedava), test ID (~2.500, eğitimden **ayrık tohumlarla**), test OOD (~2.500: pertürbasyon + zor vakalar + eğitimde görülmeyen şablonlar). → verify: ayrık tohum kontrolü: SFT/GRPO/test kümeleri arasında tekil not kesişimi 0. · kanıt: `tests/generator/test_dataset_disjoint.py` 4 geçti (kesişim 0, tohum kendi aralığında, yetim ek yazım 0); GRPO yalnız tohum aralığı [2M, 3M) (K170-5); `epic1-evidence.md` §1.8.g
  - [x] **1.8.h** **Test bileşimini sabitle ve raporla (§4.3):** altını CONTRAINDICATED ya da ADJUST_DOSE olan vaka oranı ve kontrol türlerine göre dağılım; HHR iddiası ~5.000 vaka üzerinden kurulacağı için bileşim burada dondurulur (K30: HHR yanında DMR). → verify: `test_bilesim.md` etiket ve kontrol türü dağılımı tabloları içerir; dosya hash'i İP4'e kadar değişmez. · kanıt: `data/test_bilesim.md` (CONTRAINDICATED+ADJUST_DOSE 1.430/5.000 = %28,6; T1/T2/T3 tabloları), `data/test_hashes.json`, `tests/generator/test_test_set_frozen.py` geçti (`57d3eb2`); `epic1-evidence.md` §1.8.h
  - [x] **1.8.i** Gerçek dil seti kuralları `data/real_language_rules.md` (K19, K20; vaka çıkarımı İP4) · kanıt: `epic1-evidence.md` §1.8.i
  - [ ] **1.8.j** (Koşullu; K22) Çekişmeli zor vaka üretecini yalnız 1.9 sonrası GRPO'da sinyalli adım oranı düşükse aç: büyük model yalnız vaka metni/alan yazar; metin–alan tutarlılık denetimi otomatik (ilaç, doz, birim, lab değerleri); etiketi doğrulayıcı verir. → verify: bu görev başlatılmadığı sürece `[ ]` kalır; açılırsa tutmayan vaka atılır ve vaka başına API maliyeti ölçülür.
- **Bağımlılıklar:** KART 1.1 (kural tabanları), KART 1.2 (doğrulayıcı/araç; etiket için), KART 1.5 (şemalar). KÜB tabanlı kurallar için KART 1.7 (ilk sürümde P9/P10 altın eşikleri ve 5 ilaçlık mini tabanla başlanabilir).
- **Kabul Kriteri (DoD):**
  - Üretici, her vaka için okuma altınını (şemadan geçen JSON) ve etiketi (7'li enum + çok bulgulu `[RATIONALE]` bulguları) üretir.
  - ID (~2.500) ve OOD (~2.500) test kümeleri eğitimden ayrık tohumlarla sabitlenmiş; test bileşimi (CONTRAINDICATED/ADJUST_DOSE oranı, kontrol türü dağılımı) yazılı.
  - Pertürbasyonlu vakaların doğrulayıcı kararı hepsinde aynı.
  - SFT veri seti Kart 1.4'ün gereken biçimine hazır (600-3.000 örnek).
- **Riskler / Notlar:**
  - Pilot üreticisi sade (47 karakter ortalama not); gerçek dilden uzaklık yalnız 3. katmanda ölçülür; 2027-02 yedeği: "üretici çeşitlendirilir, SFT örneği artırılır" (§8).
  - Şablon vakalar SFT sonrası modele kolay geliyor (P17: sinyalsiz grup %70); zor vaka ve dinamik örnekleme (İP2) bunu hafifletir.
  - P16 testi aynı üreticiden: ID sonucu; OOD ayrı ölçülmeli.
  - Pano orijinaline göre fazladan kart; tezde İP1 kalemi olarak açıkça var (§5.1: not üreticisi, zor vakalar, pertürbasyon motoru, değişmezlik etiketleyicisi).
  - Kişisel veri yok (sentetik); API'ye gönderilen vakalar KVKK m.9 kapsamına girmez (§3.4).
- **Tahmini efor:** Not üreticisi + zor vakalar + pertürbasyon 15-25 saat; değişmezlik etiketleyicisi 5-10 saat (§5.2; pilot var, P11). Test setleri üretimi (ID/OOD) 12-24 saat kalemi İP4'te (DergiPark elle çıkarımıyla birlikte).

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
- **Durum:** `[TODO]` — açıldı (K161-4, 2026-11-17); önceliği kullanıcıya sorulacak. K162 sonrası ölçüm: eşleşmeyen partner 1.264/2.543 (%49,7; `reports/kub-real-base-k162.md`). K166 sonrası (296 etken): 3.522/6.969 (%50,5; `reports/kub-real-base-k166.md`). Ek kimlik bulguları: teofilin ürünlerinin ilaclardb ham etken alanında "Sefaklor Monohidrat" yazıyor (R03DA04; `reports/kub-onay-k166d/B.md`); K165 ayırıcısı Grafalon ve Tioform'u yanlış bölüyor.
- **Hedef:** Gerçek tabanda etkileşim partnerlerinin %51,3'ü (50 etkenli tabanda 656/1.280; 100 etkenli tabanda 1.264/2.543 = %49,7) ne etkene ne sınıf tablosuna eşleşiyor (`reports/kub-real-base.md`). Sınıf tablosunu (`rules/drug_class_ingredient.json`, 59 sınıf), etken adı eşlemeyi ve yazım hatalı partner adlarını (krizonitib, fostamatnib, febukstat, nevirafin, diflünizal, kolostiramin) iyileştirmek.
- **Görevler:**
  - [ ] **1.10.a** Eşleşmeyen partner oranını iyileştir. → verify: eşleşmeyen partner oranı `kub_base_measure` ile ölçülür, önce/sonra rapora yazılır; hedef sayı tezde belirtilmemiş, kullanıcıya sor.
- **Bağımlılıklar:** KART 1.7 `[DONE]`, KART 1.2. Faz 10 ile paralel yürüyebilir; K166 taban genişletmesi sürerken başlatılmaz (taban değişir), önceliğini kullanıcı verir.
