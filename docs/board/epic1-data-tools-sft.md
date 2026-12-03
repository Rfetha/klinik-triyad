## 🟣 EPIC 1: İP1 - Veri, Araçlar ve SFT (Kasım 2026 - Şubat 2027)
*Temel altyapının, veri üretiminin ve ikili çağrı akışının kurulması (tez §5.1: İP1 = doğrulayıcı + üretici + SFT; çıktı ckpt1 `TR-RxLab-Instruct`).*

**Okuma kılavuzu.**
- Yol notasyonu: tezdeki `PILOT/` kısaltması = `pilots/`. Bütün yollar repo köküne görelidir. Ağaç ve `src/rxlab` alt paket haritası proje kökündeki `CLAUDE.md`'de; panonun ilk sürümündeki yolların karşılıkları `README.md` → Yol eşleme tablosunda.
- Ad notu (K97, K101): kod, dosya, JSON anahtarı ve enum adları İngilizcedir; tez adı ↔ kod adı eşlemesi `docs/thesis/mapping.md`'dedir. `data/altin/`, `rules/kub/{taslak,onayli}/`, `reports/kontrol/` ve kartlarda geçen `reports/<konu>/` alt klasörleri henüz yok; ilgili kart açılırken İngilizce yazılır (envanter önerisi, bağlayıcı değil: draft/approved, gold, checkpoint). Planlanan modül adlarından K97 adı belli olmayanlar (`zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`) kart açılırken adlandırılır.
- Biten kartlar kısa tutulur; tam metin: `git show de36efb:docs/board/epic1-data-tools-sft.md`.
- Kart 1.1-1.4 mevcut panodaki kimlikleri korur (EPIC 2 bağımlılıkları bozulmasın diye). Kart 1.5-1.9 tezde dayanağı olup panoda eksik olan işlerdir.
- **Önerilen yürütme sırası:** 1.5 (şemalar) → 1.6 (altın tablo; 1.1 ile paralel) → 1.1 → 1.7 → 1.8 + 1.2 → 1.3 → 1.4 → 1.11 → 1.9; 1.10 Epic 1 sonrası (K183).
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

### [x] 📝 KART 1.3: İkili Çağrı Motoru (Orchestrator) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-20, K185): 1.3.a-f `[x]` (Faz 5 durağı C; kanıt `reports/epic1-evidence.md` §Kart 1.3). 1.3.g (süre ölçümü) ve 1.3.h (20 vakalık duman testi) SFT'li model gerektirir; Kart 1.11'e taşındı.
- **Üretilen:** `src/rxlab/orchestrator/` (iki çağrı, araç köprüsü, `parse_decision`, yazım denetimi a, ASK → yeniden değerlendirme), `prompts/reading.txt`, `decision.txt`. Tez §3.1-§3.6, K25, K27, R15.
---

### [x] 📝 KART 1.4: SFT Isınması (Model Eğitimi) — ✅ BİTTİ (negatif)
- **Durum:** `[DONE]` negatif (2026-11-20, K184, K185): ilk SFT koşusu `runs/sft-20261120-1034/` K184 ölçütlerini geçmedi; karar 299/400 (%74,8 < %80), okuma şema hatası 2/400, think en fazla 269 > 250; kesilme 0. Kanıt `reports/egitim/sft_rapor.md`, `reports/epic1-evidence.md` §Kart 1.4 ve 1.3 kapanışı. 1.4.a-e `[x]`; 1.4.f (yeni sürüm) ve 1.4.g (ckpt1 + GGUF) Kart 1.11'e taşındı.
- **Üretilen:** `src/rxlab/training/` (`sft_data.py`, `train_sft.py`, `eval_sft.py`, `merge_sft.py`, `grpo_vram.py`). Kararlar K180-K184. Tez §3.1 Aşama 1, §3.4, §4.4, §3.7, R19, K27.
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
- **Durum:** `[DONE]` (2026-11-20, Faz 10 durağı): 1.8.a-i `[x]`. Veri `9b49668` (üretici `fbf11e2`): `data/sft/v1/sft_ilk.jsonl` 600, `data/dogrulama/v1/dogrulama_400.jsonl`, `data/test/v1/test_id_2500.jsonl`, `data/test/v1/test_ood_2500.jsonl` (veri ağacı küme/sürüm düzenine taşındı; `data/README.md`); test bileşimi ve hash `57d3eb2` (İP4'e kadar donmuş; değişiklik = v2, K170-8). Kararlar K170-K179. Kanıt `reports/epic1-evidence.md` §1.8.g-h.
- **Tez:** §4.2-§4.4, §3.3, §3.4, K4, K10, K12, K27, K30.
  - [ ] **1.8.j** (Koşullu; K22) Çekişmeli zor vaka üreteci yalnız 1.9 sonrası GRPO'da sinyalli adım oranı düşükse açılır (1.9.e karar verir); açılırsa metin–alan tutarlılık denetimi otomatik, etiketi doğrulayıcı verir, vaka başına API maliyeti ölçülür.
---

### [ ] 📝 KART 1.11: 2. SFT Eğitimi — 🔄 SÜRÜYOR
- **Durum:** `[IN PROGRESS]` (açıldı 2026-11-20, K185; başladı 2026-11-23, ön koşul K192 `34eea84` origin/main'de). İçerik ve adımlar kullanıcıdan gelecek; kart kart ilerlenir.
- **Önceki kartlardan açık kalan:** ikinci SFT sürümü (1.4.f), ckpt1 + GGUF Q4_0 + llama-server tek vaka (1.4.g), ÇK.4.b ckpt1 ile VRAM ölçümü (K181: 2.048 ve 3.072), 1.3.g süre ölçümü, 1.3.h 20 vakalık duman testi. Kabul ölçütü K184.
- **Dayanak:** ilk koşu `runs/sft-20261120-1034/`, rapor `reports/egitim/sft_rapor.md`; günlük `.is-gunlugu/sft-train-2.md` (git dışı).
- **Durum notu (2026-12-03):** v2 2 epok (`runs/sft-20261124-v2`) `dogrulama_400_v2`'de karar %92, ama K184'ün iki maddesi tam geçmedi (biçim 396/400, think en fazla 252; K203). Kullanıcı: veri düzelt, yeniden eğit → `[sft-veri-düzeltmesi]` (yazılmadı; eğik çizgili belirsiz eylem yazımı, think önlemi, v2 hata analizi bulguları ve K205 veri hijyeni tek yeniden üretimde; K206-1: şablonla, dil modeli yok). Önce `[test-v2-borcu]` kararı (Kart 1.9 notu). 1.3.g süre ölçümünün yöntemi `[hedef-cihaz]` ışığında B8'de sorulur.

---

### [ ] 📝 KART 1.9: Kontrol Noktası 2027-02 (ckpt1 Değerlendirme ve Karar) — ⏳ SIRADA
- **Durum:** `[TODO]` — Dayanak: kontrol noktası tezde tanımlı (§5.1 checkpoint tablosu, §8 2027-02 satırları, K27); P17 sinyalli grup oranı tek ölçüm (%30, pilot ayarı).
- **Tez referansı:** §5.1 (ckpt1), §8 (2027-02 kontrol noktaları, R15), K27, §3.4 (dinamik örnekleme, K22 eşiği).
- **Hedef:** SFT ısınması sonrası ckpt1'i iki ölçütle değerlendirip İP2'ye geçmeden kararları vermek: OOD doğruluğu / kesilme / uçtan uca akış, okuma GRPO'da kalacak mı.
- **Bağlam / Neden:** İP2 (GRPO) ckpt1'den başlar; ckpt1 kötüyse bütün zincir etkilenir. Sorun geç görülürse zinciri yeniden koşmaya vakit yok.
- **Girdiler:** ckpt1 (Kart 1.11; K185), OOD test seti (Kart 1.8), orkestratör (Kart 1.3), araç (Kart 1.2), P17 `pilots/pilot/grpo_smoke.py` ve `pilots/model_kiyas/grpo_secilen.json` (GRPO duman testi referansı).
- **Çıktılar** (önerilen yollar): `reports/kontrol/2027-02_rapor.md`, `reports/kontrol/ood_sonuc.json`, `reports/kontrol/grpo_sinyal_oran.json`.
- **Görevler:**
  - [ ] **1.9.a** ckpt1'i OOD test setinde (~2.500) çalıştır; doğruluk, kesilme oranı ve etiket başına dağılım raporla; hataları okuma hatası / karar hatası diye ayır (K30 ruhuyla). Test kümelerinde 6 vakanın altın karar metni `DECISION_MAX_TOKENS` 768'i aşıyor (ID 2, OOD 4; en fazla 906): koşudan önce ele alınır, rapora yazılır. → verify: OOD doğruluğu ve kesilme sayıları `ood_sonuc.json` içinde; ckpt1'in `dogrulama_400` (ID) sonucu ile yan yana (P16 32/40 eski tek çağrı biçimi, eşdeğer değil; K184). **Eşik (K186):** OOD karar doğruluğu ID'den en fazla 10 puan düşük.
  - Not: 1.9.b yok (harfler ilk sürümden; 1.9.d ve 1.9.e'ye başka kayıtlarda atıf var, kaydırılmadı).
  - [ ] **1.9.c** İki çağrılı akışı uçtan uca sına (R15): 1. çağrı JSON → araç → 2. çağrı → yazım denetimi; vaka başına süre. → verify: ID ve OOD örneklemi üzerinde uçtan uca zincir çalışır; çöken vaka türleri listelenir.
  - [ ] **1.9.d** Kısa GRPO denemesi (okuma istemleri dahil; TRL `GRPOTrainer`, dinamik örnekleme): okuma istemlerinde sinyalli grup oranını ölç (K27). Pilot ayarı (adım başına 1 soru × 4 cevap) referans: SFT sonrası %30 sinyalli (6/20); gerçek koşu ayarı 8 soru × 8 cevap, `max_completion_length` 768 (ÇK.4.b; vLLM bağlamı K181). → verify: `grpo_sinyal_oran.json` okuma ve karar istemleri için ayrı oran içerir; okuma sinyalli grup oranı düşükse okuma GRPO'dan çıkar, SFT'de kalır (K27); öğretmen sayısı değişmez; **eşik (K186): okuma sinyalli grup oranı < %10 → okuma GRPO'dan çıkar.**
  - [ ] **1.9.e** Sinyalli adım oranı karar-istemlerinde de düşükse K22 koşulunu değerlendir: dinamik örnekleme + şablon zor vakalardan sonra sinyalli adım oranı hâlâ düşükse Kart 1.8.j açılır (**eşik K186: sinyalli adım oranı < %30**, P17 düzeyi). → verify: gerekçeli karar (aç/açma) raporda.
  - [ ] **1.9.f** (K186: yeniden SFT gerekirse bu kartta yapılır) Karar kaydı: sorun varsa tez §8 yedeklerini uygula (üretici çeşitlendir, SFT örneği artır, okuma şemasını sadeleştir) ve ckpt1'i sabitle. → verify: `2027-02_rapor.md` sonunda "ckpt1 kabul / yeniden SFT" kararı ve tarih; ckpt1 hash'i/adaptör yolu kayıtlı.
- **Bağımlılıklar:** KART 1.11 (ckpt1; K185 ile 1.4'ten devraldı), 1.3, 1.2, 1.8; K27 kısa denemesi için TRL GRPO ortamı (Kart 1.4.a).
- **Kabul Kriteri (DoD):**
  - 2027-02 raporu §8 kontrol noktası iki sorusunu yanıtlar: (i) SFT sonrası OOD doğruluğu, kesilme, iki çağrılı akışın uçtan uca çalışması; (ii) okuma GRPO'da kalıyor mu (sinyalli grup oranı).
  - ckpt1 sabitlenmiş ve İP2 için başlangıç noktası olarak kayıtlı.
  - Tezde belirtilmemiş sayısal geçme eşikleri yazar tarafından önceden yazılı hale getirilmiş (3 eşik: OOD doğruluğu, okuma sinyal oranı, K22 eşiği; **K186 ile ölçümden önce yazıldı, 2026-11-20**).
- **Riskler / Notlar:**
  - Bu kart tezde ayrı saat kalemi içermez; kontrol noktası işi İP1 kalemlerine (SFT, iki çağrılı akış) ve İP2 dinamik örnekleme kalemine yayılmıştır.
  - Kapasite uyarısı (K34): 2027-06'daki saat kontrolü İP1-İP2 tahminini (~248-452 saat) aştıysa isteğe bağlı işler düşer; bu karttaki harcanan saat kaydı oraya girdi sağlar.
  - **Test v2 borcu (K200, 2026-11-24):** K200 azami doz düzeltmesinden sonra diskteki `test_id`/`test_ood` etiketleri araçla uyuşmayabilir (`dogrulama_400` için 10/384 ortak kayıtta etiket değişti); ayrıca zor vaka üreticisi araç kararına bağlı seçim yaptığından aynı tohumlar artık farklı zor vaka üretir (`tests/generator/test_excluded_styles.py` sha sabiti yenilendi, kullanıcı onayı). 1.9.a'dan önce test v2 (K170-8) ele alınır; kullanıcıya sorulur.
- **Tahmini efor:** Tezde belirtilmemiş (ilgili kalemler: SFT ısınması 5-10, iki çağrılı akış 5-10, dinamik örnekleme 5-10 saat).

---

### [ ] 📝 KART 1.10: Etkileşim partneri eşleme iyileştirmesi — ⏳ SIRADA
- **Durum:** `[TODO]` — açıldı (K161-4, 2026-11-17); **K183:** Epic 1 sonrasına ertelendi, Epic 2 verisi kurulmadan önce yapılır.
- **Hedef:** 296 etkenli tabanda etkileşim partnerlerinin 3.522/6.969'u (%50,5; `reports/kub-real-base-k166.md`) ne etkene ne sınıf tablosuna eşleşiyor. Sınıf tablosunu (`rules/drug_class_ingredient.json`), etken adı eşlemeyi ve yazım hatalı partner adlarını (ör. krizonitib, fostamatnib, febukstat, nevirafin, diflünizal, kolostiramin) iyileştirmek. Önceki ölçümler: 100 etkende 1.264/2.543 (%49,7, `reports/kub-real-base-k162.md`), 50 etkende 656/1.280 (`reports/kub-real-base.md`).
- **Görevler:**
  - [ ] **1.10.a** Eşleşmeyen partner oranını iyileştir. → verify: eşleşmeyen partner oranı `kub_base_measure` ile ölçülür, önce/sonra rapora yazılır; hedef sayı tezde yok; K186: kart başlarken eşleşmeyen partnerler veri dosyalarındaki sıklığa göre dökülür, hedef bu dökümle kullanıcıyla konur.
  - [ ] **1.10.b** (K183) K165 bileşen ayırıcısı (`tools/identity.py` `_COMPONENT_SEPARATOR`) "Insan T- Lenfosit" (Grafalon) adını böler; Tioform'un ham etken alanı sözlük dizgesi taşır. → verify: iki ürün doğru etkene çözülür (test); diğer ürünlerin çözümü değişmez.
- **Bağımlılıklar:** KART 1.7 `[DONE]`, KART 1.2. Partner eşlemesi araç bulgularını ve etiketleri değiştirir: SFT verisi, test v2 (K170-8) ve yeniden SFT ile birlikte yapılır (K183).
- **Kapanmış ilgili kalem:** teofilin ürünlerinin ham etkeni "Sefaklor Monohidrat" çalışma anında etkisiz (K183, regresyon testi `de36efb`).
