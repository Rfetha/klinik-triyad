## 🟢 EPIC 4: İP4 - Dağıtım ve Arayüz (Kas 2027 - Şub 2028)
*Modelin son kullanıcıya açılması, üç katmanlı testin koşulması ve tezin başarı metriklerinin kanıtlanması. Takvim: Kasım 2027 - Şubat 2028; Ocak-Şubat 2028 tampondur ve planın parçasıdır (§5.1, K34). Epic çekirdek eforu (§5.2): 4.1+4.2 = 10-15, 4.3 = 12-24, 4.4 = 5-10, 4.5 = 5-10, 4.6 = 2-4 saat; 4.7-4.9 tezde ayrı efor kalemi yok ya da isteğe bağlıdır.*

> Ön koşul (EPIC 3 çıktısı): ckpt3 `TR-RxLab-Agent` (öğrenci) hazır ve TABAN / GRPO'suz SFT tabanları eğitilmiş olmalı (§5.1 checkpoint tablosu). Test bileşimi (KONTR/DÜZELT oranı, kontrol türü dağılımı) İP1'de sabitlenmiş olmalı (§4.3).

---

### 📝 KART 4.1: llama.cpp / GGUF Q4_0 Entegrasyonu
- **Durum:** `[TODO]`
- **Tez referansı:** §3.6 (Birincil çalışma zamanı), §5.1 (ckpt4), §6.3 (VRAM / gecikme sütunu)
- **Hedef:** ckpt3 `TR-RxLab-Agent`'ı GGUF Q4_0 formatına çevirip `llama-server` ile yerel, OpenAI uyumlu bir uç nokta olarak çalıştırmak.
- **Bağlam / Neden:** Tezin birincil çalışma zamanı llama.cpp `llama-server` + GGUF Q4_0'dır; KVKK nedeniyle çıkarım yerelde ve internetsiz olmalıdır (§1, §3.6). P3'te ham model (Qwen3.5-2B, safetensors'tan dönüştürülen Q4_0) `llama-bench` ile ölçüldü: 1,14 GiB, tepe RAM ~2,1 GB, CPU'da (Ryzen 9 9955HX, 16 iş parçacığı) üretim 17-23 tok/s ≈ 43-59 ms/token, istem işleme 276-313 tok/s. Uçtan uca çevrimdışı demo denenmedi (§3.6). ONNX Runtime/DirectML kapsam dışıdır (K33).
- **Girdiler:** ckpt3 `TR-RxLab-Agent` (LoRA birleştirilmiş HF ağırlıkları, yol: tezde belirtilmemiş; öneri `models/ckpt3/`); `orchestrator.py` (EPIC 1.3); JSON şeması (§3.5).
- **Çıktılar:**
  - `ckpt/TR-RxLab-Q4_0.gguf` (ckpt4, §5.1 / §7 adlandırması)
  - `scripts/start_server.sh` (Windows için `start_server.ps1` eşdeğeri gerekirse; geliştirme ortamı Windows)
  - `reports/dagitim/bench_q4_0.md` (llama-bench çıktısı + bellek ölçümü)
- **Görevler:**
  - [ ] **4.1.a** Öğrenci LoRA'sını tabana birleştir (merge) ve HF ağırlıklarını diske yaz; eğitimdeki sınıfla yükle (`Qwen3_5ForConditionalGeneration`; eşleşmeyen anahtar uyarısı = hata, R19). → verify: birleştirilmiş modelde 10 vakalık duman testi, ID doğruluğu birleştirme öncesiyle aynı kararlar.
  - [ ] **4.1.b** llama.cpp `convert_hf_to_gguf.py` ile GGUF'a çevir ve Q4_0 quantize et (`TR-RxLab-Q4_0.gguf`). → verify: dosya `llama-cli` ile yüklenir; boyut ham model Q4_0 (1,14 GiB) ile aynı mertebede (tez eşik koymuyor).
  - [ ] **4.1.c** Q4_0 ile quantize öncesi (bf16) modelin ID test alt kümesinde (örn. 200 vaka; sayı tezde belirtilmemiş) karar uyumunu karşılaştır. → verify: karar farkı raporlandı; fark HHR'yi etkiliyorsa not düşüldü (Q4_0 nihai çalışma biçimi, §3.6).
  - [ ] **4.1.d** `start_server.sh` yaz: `llama-server -m ...Q4_0.gguf --port 8080`, 16 iş parçacığı (P3 ayarı) ve JSON schema / grammar zorlaması (1. çağrı için, §3.5). → verify: `curl http://localhost:8080/v1/chat/completions` geçerli yanıt döner.
  - [ ] **4.1.e** 1. çağrıyı schema zorlamasıyla, 2. çağrıyı serbest metinle `orchestrator.py` üzerinden uçtan uca çalıştır. → verify: 20 vakada 1. çağrı çıktısı §3.5 JSON şemasına %100 uyar; 2. çağrı `<think>` + `[DECISION]` ayrıştırılır, kesilme %0.
  - [ ] **4.1.f** Çevrimdışı çalışmayı doğrula (ağ bağlantısı kapalı, uçtan uca bir vaka). → verify: ağ kapalıyken tam bir vaka kararı üretilir (§3.6: "denenmedi" notu kapatılır).
  - [ ] **4.1.g** Çalışma sırasındaki toplam belleği ölç (RSS). → verify: değer `reports/dagitim/bench_q4_0.md`'ye yazıldı; P3 ham model tepe RAM'iyle (~2,1 GB) yan yana.
- **Bağımlılıklar:** KART 1.3 (orchestrator), KART 3.2 (ckpt3).
- **Kabul Kriteri (DoD):** `TR-RxLab-Q4_0.gguf` `llama-server` ile `http://localhost:8080/v1/chat/completions` üzerinden yanıt verir; 20 vakalık duman testinde 1. çağrı JSON şemasına %100 uyar; Q4_0 ile bf16 arasındaki karar farkı ölçülüp raporlanmış; çevrimdışı çalışma ve toplam bellek ölçülmüş.
- **Riskler / Notlar:** Q4_0 quantizasyonu LoRA ince ayarlı modelde karar kalitesini düşürebilir; HHR ölçümleri hangi biçimde (bf16 mı Q4_0 mı) koşulduğunu açıkça yazmalı. Tez test koşusunu GPU'da toplu çıkarımla öngörüyor (§3.6); hangi biçimin final HHR'yi taşıdığı tezde belirtilmemiş, karar kaydına yazılmalı. Pano eski sürümde "Q4_0" diyor: tezle uyumlu.
- **Tahmini efor:** §5.2'de "Yerel llama-server + Streamlit demo" tek kalem, 10-15 saat (4.1 + 4.2 birlikte); ayrı pay tezde belirtilmemiş.

---

### 📝 KART 4.2: Streamlit "Poliklinik Güvenlik Kalkanı" ve Değişmezlik Düğmesi
- **Durum:** `[TODO]`
- **Tez referansı:** §3.6 (Yerel demo), §3.3 (a) pertürbasyon tutarlılığı, §3.5 (çıktı sözleşmesi), §4.2 (pertürbasyon motoru)
- **Hedef:** Hekim/eczacı için yerel demo: reçete girdisi, araç + 2 çağrılı karar, çıktı kartı ve etkileşimli değişmezlik düğmesi.
- **Bağlam / Neden:** Demo savunmada gerektiği için çekirdek işte (§5.2). Ajan reçeteyi değiştirmez; karar, gerekçe ve eksik bilgi önerir, son karar hekimde/eczacıdadır (§1.1). Yazım denetimi (a) her vakada çalışır; düğme yazımları ve kararları tek tek gösterir (§3.6).
- **Girdiler:** KART 4.1 uç noktası; `orchestrator.py`; araç katmanı (`lab_engine.py`, `skor_engine.py`, KÜB/SUT JSON'ları); pertürbasyon motoru (§4.2, EPIC 1 çıktısı).
- **Çıktılar:** `src/rxlab/demo/app.py` (§7: açık dağıtımda `src/rxlab/demo/` dizini), `pyproject.toml` `demo` grubu, `src/rxlab/demo/README.md` (çalıştırma adımları).
- **Görevler:**
  - [ ] **4.2.a** Girdi paneli: serbest metin anamnez, ICD-10 ön tanı, lab değerleri, varsa kültür raporu, gebelik, alerji, reçete (§3.6). → verify: her alan `orchestrator` girdisine eşleniyor; boş alan `null` geçiyor (model hesap yapmaz, §3.5).
  - [ ] **4.2.b** Orchestrator entegrasyonu: 1. çağrı JSON okuma → Python araç katmanı → 2. çağrı karar. → verify: §3.5 örneği ("72 y E, kre 1,8 ... Glifor + Arveles + Voltaren") ADJUST_DOSE + WARN + REGULATORY_MISMATCH bulgularını `[RATIONALE]`'de listeler.
  - [ ] **4.2.c** Çıktı kartı: `<think>` adımları, renk kodlu `[DECISION]` rozeti, `[RATIONALE]` atıfları, `[LAB]` satırı, ASK ise `[MISSING]`. → verify: 7 `[DECISION]` etiketinin (APPROVE, WARN, ADJUST_DOSE, CONTRAINDICATED, REGULATORY_MISMATCH, ASK, DEFER) hepsi ayrı rozetle render ediliyor.
  - [ ] **4.2.d** Kapsam dışı kontroller için sabit not (listede olmayan ilaç, karaciğer dozu, emzirme, gıda ve bitkisel etkileşim). → verify: her kartta not görünür.
  - [ ] **4.2.e** Canlı değişmezlik düğmesi: tek tıkla pertürbasyon motoru çalışsın; aynı vaka eşdeğer marka adı (Glifor ↔ Matofin ↔ metformin), kısaltma ("kr: 2.1") ve steno gürültüsüyle yeniden gönderilsin (§3.6). → verify: yazımlar ve kararlar yan yana listelenir.
  - [ ] **4.2.f** DEFER kuralı: kararlar farklıysa sonuç otomatik DEFER (§3.3 (a)). → verify: kasıtlı çelişen bir stub yanıtla DEFER rozeti çıkar.
  - [ ] **4.2.g** Ek yazım sayısını yapılandırılabilir yap (varsayılan: İP2'de seçilen değer; tez ör. 2 → 6 çağrı veriyor). → verify: sayı değişince çağrı sayısı `2 × (1 + n)` olur.
  - [ ] **4.2.h** Demo senaryoları: 3-5 hazır örnek vaka (ör. tek bulgulu, çok bulgulu, ASK, DEFER; sayı tezde belirtilmemiş). → verify: her senaryo kayıtlı beklenen etiketi üretir.
  - [ ] **4.2.i** Gecikme: vaka başına süreyi arayüzde göster. → verify: değer 4.7'deki ölçümle tutarlı.
- **Bağımlılıklar:** KART 4.1, KART 1.2 (araç katmanı), KART 1.3, pertürbasyon motoru (§4.2).
- **Kabul Kriteri (DoD):** Demo yalnızca yerel uç noktayı kullanarak (ağ kapalı) çalışır; her `[DECISION]` etiketi doğru renk/rozetle gösterilir; değişmezlik düğmesi `2 × (1 + n)` çağrı yapıp kararları karşılaştırır ve çelişkide DEFER üretir; vaka başına süre ölçülmüş (tez tahmini: ek yazım 2 iken ~22-29 sn, §3.6).
- **Riskler / Notlar:** Tez "Streamlit ya da Gradio" der (§3.6); Streamlit seçimi pano kararıdır. Vaka başına ~22-29 sn bir tahmindir (1. çağrının JSON'u ya da düşünme uzarsa artar). 5.000 vakalık test demo yoluyla değil, GPU'da toplu çıkarımla koşulur (CPU'da ~30-40 saat, tahmin). Hekim yetkisi: araç bir öneri aracıdır, reçeteyi değiştirmez.
- **Tahmini efor:** 10-15 saat (4.1 ile birlikte, §5.2).

---

### 📝 KART 4.3: Test Setleri ve Toplu Çıkarım (3 Katman)
- **Durum:** `[TODO]`
- **Tez referansı:** §4.3, §4.4, §5.2, §6.4 (kayma testi İP3'te), P19
- **Hedef:** ID (~2.500) + OOD (~2.500) test setini üretip sabitlemek, ~15-20 DergiPark vakasını elle kodlamak ve tüm konfigürasyonlarla toplu çıkarım koşmak.
- **Bağlam / Neden:** HHR iddiası 1. + 2. katmanın toplamı (~5.000) üzerinden kurulur; 3. katman küçük olduğu için yalnız betimseldir (0/20 hata "< %16,8" der). Gerçek-dil havuzu 50 vakaya yetmiyor; hedef ~15-20 vaka (P19, K19, R13). Pano "~5000 sentetik vaka" diyor: tezle uyumlu ama eksik; tez 3. katmanı ve isteğe bağlı 4. dilimi de içerir.
- **Girdiler:** Şablon üreticisi + pertürbasyon motoru (§4.2); eğitimden ayrık tohumlar; `pilots/dergipark/sonuc.md`, `ornekler.json`; ckpt3, TABAN, GRPO'suz SFT tabanı, T2/T2′/T2″ (§6.3).
- **Çıktılar:**
  - `data/test/id_2500.jsonl`, `data/test/ood_2500.jsonl` (altın etiketler: doğrulayıcı + değişmezlik (b))
  - `data/test/gercek_dil_15_20.jsonl` (künye + etiket; metin yok, P19/§7)
  - `data/test/COMPOSITION.md` (KONTR/DÜZELT oranı, kontrol türü dağılımı)
  - `reports/raw/<konfigürasyon>.jsonl` (vaka başına model kararı, okuma çıktısı, araç çıktısı)
- **Görevler:**
  - [ ] **4.3.a** ID seti (~2.500): şablon üretici, eğitim tohumlarından ayrık tohumlar. → verify: eğitim setiyle vaka kimliği/tohum kesişimi 0.
  - [ ] **4.3.b** OOD seti (~2.500): pertürbasyon motoru + zor vakalar + eğitimde görülmeyen şablonlar. → verify: eğitimde görülmeyen şablon sayısı raporlandı; eğitim vakasıyla birebir metin kesişimi 0.
  - [ ] **4.3.c** Test bileşimini sabitle ve raporla (altı KONTR/DÜZELT olan vaka oranı, kontrol türlerine göre dağılım). → verify: `COMPOSITION.md` toplam ~5.000 ve oranları içerir; sonuç görülmeden dondurulmuş (commit hash'i kayıtlı).
  - [ ] **4.3.d** DergiPark: P19'da kodlanan 30 makale + kalan 15 makaleyi kodla; reçete anındaki değeri bilinmeyen vakaları alma (K20); "böbrek fonksiyonları normal" vakaları K21'e göre etiketle. → verify: ~15-20 vaka, her biri doğrulayıcı etiketli; `etiketlenebilir` ve `ASK` sınıfı ayrı sayıldı.
  - [ ] **4.3.e** Gerçek-dil setini yalnız künye + etiketle paylaşılabilir biçimde hazırla (lisans: etiketlenebilir 13 vakada CC BY/CC BY-SA yok, P19). → verify: dosyada makale metni yok.
  - [ ] **4.3.f** Toplu çıkarım (GPU; vLLM/HF, araç tezde belirtilmemiş) ile ~5.000 vakayı koştur: ckpt3, TABAN, GRPO'suz SFT, T2, T2′, T2″ (§6.3 matrisi). → verify: her konfigürasyon için 5.000 satır, kesilme oranı ve ayrıştırma hatası sayısı kayıtlı.
  - [ ] **4.3.g** Her vakada çıkarımda yazım denetimi (a) açık ve kapalı koş (bkz. 4.6). → verify: iki çalıştırma ayrı dosyalar.
  - [ ] **4.3.h** 3. katman çıkarımı: 15-20 vaka; okuma, ASK ve DEFER betimsel. → verify: vaka başına çıktı + hata tablosu.
- **Bağımlılıklar:** KART 3.2 (öğrenci, TABAN, GRPO'suz SFT, T2/T2′), KART 4.1 (isteğe bağlı Q4_0 koşusu), EPIC 1 (üretici/pertürbasyon).
- **Kabul Kriteri (DoD):** ID + OOD toplamı ~5.000 vaka ve bileşim raporu dondurulmuş; 3. katman ~15-20 vaka etiketlenmiş; §6.3 matrisindeki her konfigürasyon aynı vakalarla koşulmuş (McNemar için eşleştirilebilir, §6.2); metin içermeyen DergiPark künyesi yayınlanabilir.
- **Riskler / Notlar:** Havuz 50 vakaya yetmez (P19: net 7 karar vakası + ASK sınıfı); 50-100 için başlıktan ~670-1.340 aday taramak gerekir (tahmin, yalnız vakit kalırsa, K19). Gerçek notlarda kilo neredeyse hiç yazılmıyor (1/30): ASK oranı artabilir. DergiPark lisansı NC'li verilerde paylaşım hukuken doğrulanmadı. Pano "~5000 sentetik vaka"nın tezdeki karşılığı ID ~2.500 + OOD ~2.500'dür.
- **Tahmini efor:** 12-24 saat (test setleri ID/OOD üretimi + ~15-20 DergiPark vakası elle; §5.2). Toplu çıkarımın GPU süresi ayrı bir saat kalemi olarak tezde belirtilmemiş.

---

### 📝 KART 4.4: Metrikler ve İstatistik (HHR, DMR, USR, RMR, MSR, KUO, McNemar)
- **Durum:** `[TODO]`
- **Tez referansı:** §6.1, §6.2, §2.1 (başarı ölçütleri), §5.2
- **Hedef:** Bütün §6.1 metriklerini ve §6.2 istatistiğini `eval_metrics.py` içinde kodlayıp §6.3 matrisini doldurmak.
- **Bağlam / Neden:** Ana hipotez: ~5.000 vakada HHR'nin %95 Clopper-Pearson üst sınırı < %0,4; yanında DMR raporlanır. RS2 ana ölçütü USR'dir. Pano yalnız HHR ve USR'yi sayıyor; tez ayrıca DMR, MSR, RMR, KUO, SA, C_res/CR/AR, bulgu türüne göre duyarlılık, okuma/karar hatası ayrımı, pertürbasyon tutarlılığı, okuma doğruluğu, ATR/RDDR (EPIC 3'te) tanımlar.
- **Girdiler:** `reports/raw/*.jsonl` (KART 4.3), altın etiketler, `data/test/COMPOSITION.md`.
- **Çıktılar:** `src/rxlab/evaluation/eval_metrics.py`, `tests/evaluation/test_eval_metrics.py`, `reports/metrics_<konfigürasyon>.json`, `reports/comparison_matrix.csv` (§6.3 sütunları), `reports/clopper_pearson.json`.
- **Görevler:**
  - [ ] **4.4.a** Kapsama metrikleri: C_res = N_karar/N_toplam, CR, AR (C_res + CR + AR = 1), C, SA. → verify: birim test, toplam = 1.
  - [ ] **4.4.b** **HHR**: model ∈ {APPROVE, WARN, MEVZUAT} ve en az bir geçerli okumada altın ∈ {KONTR, DÜZELT}; ya da model = DÜZELT ve en az bir okumada altın = KONTR. ASK ve DEFER tehlikeli hata değildir; mevzuat/WARN kaçırma HHR'ye girmez (§6.1). → verify: elle yazılmış 12 vakalık birim test (her sınır durumu) bire bir geçer.
  - [ ] **4.4.c** **DMR** = HHR payı / N(∃ okuma: altın ∈ {KONTR, DÜZELT}). → verify: payda test bileşiminden (4.3.c) gelen sayıyla eşit.
  - [ ] **4.4.d** **USR** = N(model ∈ {ASK, DEFER} ∧ altın tekil karar) / N(altın tekil karar). → verify: birim test; altın ASK olan vakalar paydaya girmiyor.
  - [ ] **4.4.e** MSR, RMR (altın REGULATORY_MISMATCH ve model APPROVE), KUO (altın WARN ve model ∈ {APPROVE, MEVZUAT}). → verify: tanım başına birim test.
  - [ ] **4.4.f** Okuma/karar hatası ayrımı: her HHR vakasında okunan alanların araç çıktısını altınla karşılaştır; farklıysa 1. çağrı, aynıysa 2. çağrı hatası. → verify: HHR vakalarının toplamı = okuma + karar hatası.
  - [ ] **4.4.g** Bulgu türüne göre duyarlılık (böbrek, lab, antibiyogram, etkileşim, mükerrer, gebelik, alerji, risk skoru, SGK) ve okuma doğruluğu; pertürbasyon tutarlılığı. → verify: her tür için rapor satırı üretildi.
  - [ ] **4.4.h** Clopper-Pearson iki yönlü %95 üst sınır fonksiyonu. → verify: tez tablosunu yeniden üretir: (1.000, 0) = %0,368; (1.000, 1) = %0,556; (5.000, 10) = %0,367; (5.000, 11) = %0,393; (5.000, 12) = %0,419; (20, 0) = %16,8.
  - [ ] **4.4.i** McNemar eşleştirilmiş testi (aynı vakalar) RS1 (öğrenci vs TABAN vs GRPO'suz SFT) ve RS2 (T2″ vs T2′ USR, MSR) için. → verify: sentetik 2×2 tablolarla bilinen p-değeri; yöntem (exact/asimptotik) tezde belirtilmemiş, seçim açıkça yazıldı.
  - [ ] **4.4.j** §6.3 karşılaştırma matrisini doldur (Kural doğruluğu, Kesilme, HHR, RMR, USR, VRAM/gecikme). → verify: pilot değerleri (ham Qwen3.5-2B %65 / %2,5; SFT ısınması %80 ID / %0) matriste korunmuş, "—" hücre kalmamış (ya da gerekçeli).
- **Bağımlılıklar:** KART 4.3.
- **Kabul Kriteri (DoD):** HHR için ~5.000 vakada %95 Clopper-Pearson üst sınırı hesaplanmış ve < %0,4 olup olmadığı raporlanmış (tezdeki eşikler: 5.000 vakada ≤ 11 hata → < %0,4; 12 hata ✗); DMR yanında verilmiş; RS2 için USR farkı McNemar ile; tüm §6.1 metriklerinin birim testleri yeşil.
- **Riskler / Notlar:** Eşik tutmazsa negatif sonuç raporlanır (kontrol noktaları: §8 / 2027-06 ve 2027-10 satırları). HHR ödüldeki `R_tehlikeli` ile aynı tanımı kullanır (§6.1): tanımın iki yerde ayrışmaması gerekir. 3. katman için güven aralığı ancak betimseldir.
- **Tahmini efor:** 5-10 saat ("Metrik ve istatistik", §5.2).

---

### 📝 KART 4.5: LLM'siz Kural Motoru Tabanı ("Neden LLM?" kıyası)
- **Durum:** `[TODO]`
- **Tez referansı:** R11 (§8), K32, §5.2, §6.3
- **Hedef:** Regex okuyucu + aynı araç katmanıyla LLM'siz bir kıyas tabanı yazıp aynı test setinde ölçmek.
- **Bağlam / Neden:** R11: e-reçete ve lab sonuçları yapılandırılmışsa LLM'siz kural motoru işin çoğunu yapabilir; LLM'in payı serbest metni okumak ve ASK/DEFER kararıdır. Çekirdekte iki taban var: GRPO'suz çok görevli SFT ve LLM'siz kural motoru (K32).
- **Girdiler:** Araç katmanı ve doğrulayıcılar (EPIC 1), test setleri (KART 4.3).
- **Çıktılar:** `src/rxlab/baseline/rule_engine.py`, `reports/raw/rule_engine.jsonl`, matrise satır.
- **Görevler:**
  - [ ] **4.5.a** Regex tabanlı okuyucu (1. çağrının yerine) yaz: yaş, cinsiyet, ilaç, doz, kreatinin, lab. → verify: ID setinde okuma doğruluğu ölçüldü ve raporlandı.
  - [ ] **4.5.b** Okuyucu çıktısını aynı araç katmanı + doğrulayıcıya ver; karar sözleşmesini (§3.5) aynen üret. → verify: kural motoru 5.000 vaka için karar üretir.
  - [ ] **4.5.c** Gerçek-dil (3. katman) ve OOD setlerinde ayrı ölç. → verify: LLM'li sistemle yan yana tablo (HHR, USR, okuma doğruluğu).
  - [ ] **4.5.d** CPU gecikmesini ölç (matriste "ms düzeyi" beklentisi). → verify: ms/vaka değeri matriste.
- **Bağımlılıklar:** KART 4.3, KART 4.4.
- **Kabul Kriteri (DoD):** Kural motoru aynı test vakalarında aynı metriklerle (HHR, USR, okuma doğruluğu, gecikme) raporlanmış; matriste LLM'li sistemle kıyası ve LLM'in katkısı (serbest metin okuma, ASK/DEFER) yazılı.
- **Riskler / Notlar:** Sentetik şablonlu vakalarda regex okuyucu yapay biçimde güçlü çıkabilir; bu yüzden OOD ve gerçek-dil dilimi ayrı raporlanmalı. Sayısal başarı eşiği tezde belirtilmemiş.
- **Tahmini efor:** 5-10 saat (§5.2).

---

### 📝 KART 4.6: Yazım Denetimi (a) Açık/Kapalı Değerlendirmesi
- **Durum:** `[TODO]`
- **Tez referansı:** §3.3 (a), §5.2, §6.3 (T2″), §2.2 RS2
- **Hedef:** Çıkarımda pertürbasyon tutarlılığı kontrolünün (DEFER) etkisini ölçmek.
- **Bağlam / Neden:** RS2: (b) katkısı T2″ ile T2′ arasında (ikisinde (a) kapalı), (a) katkısı T2 ile T2″ arasında ölçülür. T2″ ayrı bir eğitim değildir; T2, (a) kapatılarak koşulur. Eğitimde ayrı tutarlılık cezası yoktur.
- **Girdiler:** T2, T2′ modelleri; OOD seti ve pertürbasyon motoru; `eval_metrics.py`.
- **Çıktılar:** `reports/rs2_ablation.json` (T2, T2″, T2′: HHR, USR, MSR, pertürbasyon tutarlılığı).
- **Görevler:**
  - [ ] **4.6.a** Her test vakasını ek yazımlarla yeniden koş (sayı İP2'de seçildi) ve kararlar çelişirse DEFER ata. → verify: aynı vaka yazımlarının karar çelişki oranı hesaplandı.
  - [ ] **4.6.b** (a) açık / kapalı iki çalıştırmayı karşılaştır (T2 vs T2″). → verify: HHR ve USR farkı, McNemar p-değeri.
  - [ ] **4.6.c** (b) katkısını T2″ vs T2′ ile ölç. → verify: USR anlamlı düşük mü, MSR anlamlı artmadı mı (§2.1 ölçüt 2).
- **Bağımlılıklar:** KART 4.3, KART 4.4.
- **Kabul Kriteri (DoD):** RS2 için T2′, T2″, T2 sonuçları aynı vakalarla McNemar ile raporlanmış; başarı ölçütü §2.1 ölçüt 2'ye göre yorumlanmış (USR anlamlı düşük, MSR anlamlı artmıyor); sonuç olumsuzsa negatif sonuç olarak yazılmış (§8).
- **Riskler / Notlar:** "Anlamlılık" eşiği (α) tezde sayısal verilmemiş: α seçimi açıkça yazılmalı (tezde belirtilmemiş).
- **Tahmini efor:** 2-4 saat (§5.2).

---

### 📝 KART 4.7: Gecikme ve Kaynak Ölçümü (CPU/GPU)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.6, §6.3 (VRAM / gecikme sütunu), §5.3
- **Hedef:** Matristeki "VRAM / gecikme" hücrelerini ve §3.6'daki tahminleri ölçümle değiştirmek.
- **Bağlam / Neden:** Ölçülmüş tek değerler P3 ham model: 1,14 GiB (Q4_0), tepe RAM ~2,1 GB, 17-23 tok/s, 276-313 tok/s. Vaka başına ~22-29 sn ve CPU'da 5.000 vaka ~30-40 saat birer tahmindir; gerçek koşu ayarının (8×8) VRAM'i ölçülmedi.
- **Girdiler:** KART 4.1 sunucusu, demo, test alt kümesi.
- **Çıktılar:** `reports/latency.md`.
- **Görevler:**
  - [ ] **4.7.a** `llama-bench` ile ckpt4 Q4_0'ı aynı CPU'da ölç (tok/s, ms/token). → verify: P3 ham model değeriyle (17-23 tok/s ≈ 43-59 ms/token) yan yana tablo.
  - [ ] **4.7.b** Uçtan uca vaka süresi (2 çağrı; ek yazım 2 iken 6 çağrı) 50 vakada ölç; ortalama ve p95. → verify: ~22-29 sn tahminiyle karşılaştırıldı.
  - [ ] **4.7.c** Çalışma bellek ölçümü (RSS) ve GPU'da bf16 VRAM. → verify: matristeki "VRAM / gecikme" hücreleri dolu.
  - [ ] **4.7.d** Kural motoru gecikmesi (4.5.d) ile birleştir. → verify: tek tablo.
- **Bağımlılıklar:** KART 4.1, 4.2, 4.5.
- **Kabul Kriteri (DoD):** §3.6 ve §6.3'teki tahminli değerlerin hepsi ölçümle değiştirilmiş ya da "tahmin" etiketi korunarak gerekçelendirilmiş.
- **Riskler / Notlar:** Tezde ayrı bir eşik yok. Ölçüm donanımı P3 ile aynı değilse (Ryzen 9 9955HX, 16 iş parçacığı) karşılaştırılamaz. `[hedef-cihaz]` (2026-12-03): kurgusal demo hedefi 8 GB Jetson sınıfı kart (cihazda deneme yok; geliştirme RTX 5070 Ti Laptop 12 GB); ölçüm yöntemi (CPU Q4_0 mı, 8 GB bütçeli GPU Q4 mü) Kart 1.11 B8'de karara bağlanır, bu kart ona uyar.
- **Tahmini efor:** Tezde ayrı kalem olarak belirtilmemiş (4.1/4.2 demo kalemine yakın; tahmin yok).

---

### 📝 KART 4.8: İsteğe Bağlı İşler (vakit kalırsa; sondan düşer)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.2 (yapılma sırası), §6.3, §4.3 (Ek), K6, K33
- **Hedef:** Kalan payda, sırasıyla: 3 öğretmen boru hattı kıyası → TIES/DARE adaptör birleştirme → örneklem kontrolü → FHIR mock demo.
- **Bağlam / Neden:** Kapasite tamponla ~330-470 saat; çekirdek ~317-580. İsteğe bağlı işler yalnız kalan payda yapılır; hepsi birlikte sığmaz. Vakit daralırsa sondan düşer, önce FHIR mock (K33). Kontrol noktası: 2027-06'da harcanan saat İP1-İP2 tahminini (~248-452) aştıysa hepsi düşer (K34).
- **Girdiler:** T1/T2/T3 adaptörleri, ckpt3, test setleri.
- **Çıktılar:** `reports/pipeline3_teachers.json`, `reports/ties_dare.json`, `reports/expert_review.csv`, `src/rxlab/demo/fhir_mock/` (hepsi isteğe bağlı).
- **Görevler:**
  - [ ] **4.8.a** (Sıra 1, 3-5 saat) 3 öğretmen boru hattı: her öğretmen kendi kararını verir, bulgular §3.5 kuralına göre birleştirilir; damıtılmış öğrenciyle kıyas (tavan referansı). → verify: aynı test vakalarında HHR/USR matriste.
  - [ ] **4.8.b** (Sıra 2, 3-5 saat) TIES/DARE adaptör birleştirme (eğitim koşusu yok). → verify: birleştirilmiş adaptör RS1 kıyasında (HHR, SA, USR) raporlandı.
  - [ ] **4.8.c** (Sıra 3, 5-10 saat) Hekim ya da klinik eczacı örneklem kontrolü: 1. ve 2. katmandan rastgele 50-100 vaka; kural aktarımı ve DEFER vakalarının klinik makullüğü. → verify: kontrolör uyum oranı raporlandı; erişim yoksa atlanıp nedeni yazıldı (K6).
  - [ ] **4.8.d** (Sıra 4, 0-30 saat) FHIR mock demo. → verify: mock FHIR kaynağından alınan vaka demoda çalışır.
- **Bağımlılıklar:** KART 4.3, 4.4.
- **Kabul Kriteri (DoD):** Yapılanların her biri matriste/raporda yer alır; yapılmayanlar gerekçeyle (saat/erişim) listelenir.
- **Riskler / Notlar:** Çekirdek zaten tamponlu kapasiteyi üst tahminde ~110 saat aşıyor; bu kartlar çoğunlukla düşecektir. FHIR mock kritik yolda değildir.
- **Tahmini efor:** 3-5 + 3-5 + 5-10 + 0-30; isteğe bağlı toplam ~31-90 saat (§5.2).

---

### 📝 KART 4.9: Açık Dağıtım, Tez Yazımı ve Yayın 2
- **Durum:** `[TODO]`
- **Tez referansı:** §7, §5.1 (2028), §8
- **Hedef:** Modelleri/GGUF'u/test setini/kodu yayına hazırlamak; tez yazımı ve Yayın 2 (gönderim 2028 baharı).
- **Bağlam / Neden:** Yayın 2 (ana yayın): RS1 (damıtma), RS3 (kural kayması), üç katmanlı test (gerçek dil dahil), tam sonuçlar; gerçekçi hedef ikincil dergi (ör. JAMIA Open). Ocak-Şubat 2028 tampon planın parçası (K34).
- **Girdiler:** KART 4.1-4.7 çıktıları.
- **Çıktılar:** Hugging Face: `Rfetha/TR-RxLab-Instruct`, `Rfetha/TR-RxLab-Agent`, `TR-RxLab-Q4_0.gguf`, test seti (DergiPark: künye + etiket), doğrulayıcı ve pertürbasyon kodu, `src/rxlab/demo/` Streamlit kodu; tez metni; Yayın 2 taslağı.
- **Görevler:**
  - [ ] **4.9.a** Apache 2.0 koşullarını kontrol et (yayından önce; taban model Apache 2.0, türetilmiş model ve adaptörler aynı lisansla yayınlanabilir, §7). → verify: lisans notu repoda; kısıt varsa model kartına yazıldı.
  - [ ] **4.9.b** Modelleri, GGUF'u, test setini (DergiPark'ta metin yok), doğrulayıcı/pertürbasyon kodunu ve `src/rxlab/demo/`'yu Hugging Face'e yükle. → verify: temiz bir ortamda `src/rxlab/demo/README.md` adımlarıyla demo çalışır.
  - [ ] **4.9.c** Tez yazımı (2028 Ocak-Şubat tampon). → verify: her §6 metriği için sonuç tablosu ve RS1/RS2/RS3 yanıtı var.
  - [ ] **4.9.d** Yayın 2 taslağı ve gönderim (2028 baharı). → verify: gönderim yapıldı ya da hedef dergi/tarih kararı kayıtlı.
  - [ ] **4.9.e** (İsteğe bağlı) Yayın 1 yazılmadıysa içeriği (sentetik test seti + değişmezlik, RS2) Yayın 2'ye al. → verify: Yayın 2 taslağında bölüm var (§7).
- **Bağımlılıklar:** KART 4.3, 4.4, 4.6; EPIC 3 (RS1, RS3 sonuçları).
- **Kabul Kriteri (DoD):** Açık dağıtım içeriği (§7 madde 3) yayında; tez metni RS1-RS3 sonuçlarını içerir; Yayın 2 gönderilmiş ya da planlanmış.
- **Riskler / Notlar:** DergiPark lisansları: NC'li veri setinde paylaşım izni hukuken doğrulanmadı (P19). Dergi/workshop son başvuru tarihleri doğrulanmadı (§7). Tez yazımı ve Yayın 2 için ayrı saat kalemi §5.2'de yok (Yayın 1 yazımı 20-40 saat, isteğe bağlı).
- **Tahmini efor:** Tezde belirtilmemiş (Yayın 1 için 20-40 saat tahmini isteğe bağlı kalem olarak verilmiş).

---


---
