## 🧪 Çapraz Kesen İşler

Bu kartlar belirli bir Epic'e ait değildir; birden çok Epic'te ilerler. Yalnız tezde bulunan işler alınmıştır.

### 📝 KART ÇK.1: Değerlendirme Setleri ve İnsan Altın Standardı
- **Durum:** `[TODO]`
- **Tez referansı:** §4.3, §4.4, §3.2 (K24), P19, K6, K19, K20, R9, R10, R13
- **Hedef:** Üç katmanlı değerlendirme setini kurmak ve test bileşimini sabitlemek.
- **Bağlam / Neden:** HHR iddiası 1. ve 2. katmanın toplamı (~5.000 vaka) üzerinden kurulur; test bileşimi İP1'de sabitlenir ve raporlanır (§4.3, K30).
- **Girdiler / Çıktılar:**
  - Girdi: şablon üreticisi, pertürbasyon motoru, DergiPark havuzu (P19, 45 makale).
  - Çıktı: Katman 1 ID ~2.500 vaka (eğitimden ayrık tohum); Katman 2 OOD ~2.500 vaka (pertürbasyon + zor vakalar + eğitimde görülmeyen şablonlar); Katman 3 gerçek dil ~15-20 vaka (DergiPark, elle); İnsan Altın Standardı Tablosu (25 KÜB: P18'de iki okumanın ayrıştığı 5 belge + rastgele 20, K24); isteğe bağlı örneklem kontrolü 50-100 vaka (hekim ya da klinik eczacı).
- **Görevler:**
  - [ ] ÇK.1.a İnsan Altın Standardı Tablosunu kur (25 KÜB; K38'deki alanlar dahil). Tahmini 2-4 saat (tahmin).
  - [ ] ÇK.1.b Test bileşimini sabitle: altını CONTRAINDICATED ya da ADJUST_DOSE olan vaka oranı ve kontrol türlerine göre dağılım (İP1'de).
  - [ ] ÇK.1.c ID (~2.500) ve OOD (~2.500) test setlerini üret; eğitimden ayrık tohum kullan.
  - [ ] ÇK.1.d Gerçek dil katmanını kur: P19 havuzundan ~15-20 vaka; böbrek değeri ilaçtan sonra ölçülmüş vakaları alma (K20). Arama genişletilmez (K19); vakit kalırsa genişletilir (§4.3 "sıradaki pilot").
  - [ ] ÇK.1.e (isteğe bağlı) Örneklem kontrolü: 1. ve 2. katmandan rastgele 50-100 vaka (K6, kritik yolda değil).
- **Bağımlılıklar:** KART 1.1 ve 1.2 (kural tabanı ve araç çıktısı etiketleme için); ÇK.1.a tüm KÜB taslağından önce yapılır (K24).
- **DoD:**
  - Test bileşimi belgelenmiş ve sabitlenmiş.
  - ID/OOD setleri eğitim tohumlarından ayrık.
  - Altın Standardı Tablosu kural taslağıyla alan bazında kıyaslanmış (2027-01 kontrol noktası için).
  - Gerçek dil katmanında yalnız künye (DOI) + etiket saklanmış, metin yayın paketine girmemiş (R10).
- **Riskler / Notlar:** R3, R9, R10, R13. Gerçek dil katmanı yalnız betimsel raporlanır; "0/20 hata" bile ancak "< %16,8" der (§4.3, §6.2). Veri bütçesi: Test ~5.000 + ~15-20 + 50-100 (§4.4).
- **Tahmini efor:** Test setleri (ID/OOD üretimi + DergiPark vakaları elle) 12-24 saat; Altın Standardı 2-4 saat; örneklem kontrolü 5-10 saat (isteğe bağlı) (§5.2, tahmin).

### 📝 KART ÇK.2: İstatistik ve Metrik Raporlama
- **Durum:** `[TODO]`
- **Tez referansı:** §6.1, §6.2, §6.3, K11, K29, K30
- **Hedef:** HHR hipotezini Clopper-Pearson üst sınırı ve eşleştirilmiş testlerle raporlamak.
- **Bağlam / Neden:** Başarı ölçütü ~5.000 vakada HHR'nin %95 güven üst sınırının < %0,4 olmasıdır (K11).
- **Girdiler / Çıktılar:**
  - Girdi: ÇK.1 test setleri, model çıktıları.
  - Çıktı: HHR, DMR, USR, MSR, RMR, KUO, bulgu türüne göre duyarlılık, okuma/karar hatası ayrımı, ATR, RDDR, pertürbasyon tutarlılığı, okuma doğruluğu; §6.3 karşılaştırma matrisi.
- **Görevler:**
  - [ ] ÇK.2.a HHR için Clopper-Pearson iki yönlü %95 üst sınır hesabını kodla; tez §6.2 tablosundaki değerlerle (örn. 5.000 vakada 11 hata → %0,393 geçer, 12 hata → %0,419 geçmez) birim test yap.
  - [ ] ÇK.2.b RS1 ve RS2 karşılaştırmalarında aynı test vakalarıyla eşleştirilmiş test (McNemar) uygula.
  - [ ] ÇK.2.c Her HHR vakasında okuma hatası (1. çağrı; araç çıktısı farklı) ile karar hatası (2. çağrı) ayrımını raporla.
  - [ ] ÇK.2.d §6.3 karşılaştırma matrisini doldur; ölçülmeyen hücreleri doldurma, "—" bırak.
- **Bağımlılıklar:** ÇK.1 (test seti sabit), KART 4.3 (`eval_metrics.py`), KART 3.2 (RS1, RS3 çıktıları), KART 2.2 (RS2: T2, T2′, T2″).
- **DoD:**
  - Üst sınır hesabı tez §6.2 tablosuyla uyuşuyor.
  - Tüm metrikler tek HHR tanımını kullanıyor (§6.1, K30).
  - Hipotez tutmuyorsa sonuç negatif olarak raporlanmış.
- **Riskler / Notlar:** HHR paydası bütün vakalar olduğu için değer test bileşimine bağlıdır; bu yüzden DMR de verilir (K30). Altın WARN iken hafif karar HHR değil, KUO'dur (K30).
- **Tahmini efor:** Metrik ve istatistik 5-10 saat; yazım denetimi değerlendirmesi ((a) açık/kapalı) 2-4 saat (§5.2, tahmin).

### 📝 KART ÇK.3: Yayın, Tez Yazımı ve Açık Dağıtım
- **Durum:** `[TODO]`
- **Tez referansı:** §7, K18, K34, §5.1, R12, R10
- **Hedef:** Yayın 1 (isteğe bağlı), Yayın 2 (ana) ve Hugging Face açık dağıtımını hazırlamak.
- **Bağlam / Neden:** Yayın 2 ana yayındır; gönderim 2028 baharı (K18).
- **Girdiler / Çıktılar:**
  - Girdi: RS1, RS2, RS3 sonuçları; test setleri; modeller.
  - Çıktı: Yayın 1 (workshop: ClinicalNLP ya da ML4H; sentetik test seti + değişmezlik etiketli SOR/DEVRET, RS2); Yayın 2 (dergi, ör. JAMIA Open; RS1, RS3, üç katmanlı test, tam sonuçlar); Hugging Face paketi.
- **Görevler:**
  - [ ] ÇK.3.a (isteğe bağlı) Yayın 1: RS2 sonuçları İP2 bitince (Haziran 2027) hazır; Temmuz-Eylül 2027'de, İP3 ile paralel yaz. Hedef workshop'un son başvuru tarihi o yılın çağrısına göre seçilir (doğrulanmadı). Yazılmazsa içerik Yayın 2'ye girer.
  - [ ] ÇK.3.b Hugging Face yayını: `Rfetha/TR-RxLab-Instruct`, `Rfetha/TR-RxLab-Agent`, test seti (DergiPark kısmında metin yok; künye + etiket), doğrulayıcı ve pertürbasyon kodu, `TR-RxLab-Q4_0.gguf`, `src/rxlab/demo/` Streamlit kodu. Yayından önce Apache 2.0 koşullarını kontrol et.
  - [ ] ÇK.3.c Yayın 2 (ana): 2028 baharında gönderim.
  - [ ] ÇK.3.d Tez yazımı ve savunma (2028).
- **Bağımlılıklar:** Yayın 1: KART 2.2 (RS2) ve ÇK.2. Yayın 2: KART 3.2, 4.3, ÇK.2. HF paketi: KART 4.1, 4.2.
- **DoD:** Tezde belirtilmemiş (kart DoD'si yazar tarafından belirlenmeli). Asgari: yukarıdaki çıktılar mevcut ve lisans kontrolü yapılmış.
- **Riskler / Notlar:** R10, R12. Yayın 1, 2027-06 saat kontrolünde taşma varsa yazılmaz (K34). RS3 ve gerçek dil dilimi Yayın 1'e yetişmez.
- **Tahmini efor:** Yayın 1 yazımı 20-40 saat (isteğe bağlı); Yayın 2 ve tez yazımı için ayrı saat kalemi tezde belirtilmemiş (§5.2).

### 📝 KART ÇK.4: Ortam ve Tekrarlanabilirlik
- **Durum:** `[IN PROGRESS]` (2026-11-20) — ÇK.4.a `[x]`; SFT ortam dosyasıyla çalıştı (`runs/sft-20261120-1034/`, DoD'nin ana koşulu). Kalan ÇK.4.b (ckpt1 ile VRAM ölçümü) Kart 1.11'de yapılır (K185); kart onunla kapanır. ÇK.4.b sürüyor: `grpo_vram.py` `e8a3872` (K181 iki bağlam, K182 vLLM ek yükü kısılır); taban modelle 2.048 dumanı geçti (kart tepesi 11,91 / 11,91 GB), ckpt1 ile 2.048 ve 3.072 ölçümü sırada.
- **Güncel (2026-11-23, Pre Kart 1.11 kapandı):** Yerel GPU düzeni K187-K192 ile kilitlendi: fla eğitimde, eval HF referans yolunda batch 8, GC açık (kapalıyken OOM), `padding_free` kapalı (denk değil); kanıt `reports/egitim/sft_probe/`, `reports/egitim/fla_denklik/`. Kart 1.11 eğitim ve eval Modal L40S'te (K193); ÇK.4.b (ckpt1 VRAM) yerel kartta ölçülür (Kart 1.11 B7).
- **Güncel (2026-11-17):** 6.1 tamam (`72fbce0`): `ml` grubu, peft 0.19.1, causal-conv1d 1.7.0 kaynaktan (sm_120, CUDA 13.0); duman testi 2 geçti, 1 atlandı; temiz ortam kurulumu önbellekle 1,1 s'de geçti (önbelleksiz derleme ~9 dk denenmedi). Bağımsız inceleme: Critical yok; açık: duman testi GPU makinesinde fail etmeli ve torch/CUDA sürümünü doğrulamalı (Important), environment.md'de ölçülmemiş iddialar işaretlenmeli (Minor). ÇK.4 kapanışı (DoD: temiz ortamda SFT çalışıyor) Kart 1.4'ü bekler; altın gelene kadar duraklatıldı; `epic1-final` Faz 6'yı Faz 10 veri kümelerinden sonra koşar (sıra: plandaki "Final koşu sırası").
- **Güncel (2026-11-17 gece):** Goal `gold-1.6` bitti (Kart 1.6 `[DONE]`); ÇK.4'te bu goal'de iş yapılmadı; 6.1'in açık bulguları ve 6.2 `epic1-final`'in 1. sırasında kalır.
- **Tez referansı:** R7, R19, P20, §3.7, §5.3, K16
- **Hedef:** Kütüphane sürümlerini sabitlemek ve ortam dosyasını tezle birlikte vermek.
- **Bağlam / Neden:** Seçilen model transformers 5.22.2, TRL 1.16, vLLM 0.33 ve kaynaktan derlenen causal-conv1d ile çalıştı; vLLM resmî olarak transformers < 5.21 istiyor (R7, P20). Zorunlu model ayarları tek dosyada (`selected_config.py`, R19).
- **Girdiler / Çıktılar:** Çıktı: sabitlenmiş ortam dosyası (ör. requirements/lock); yerel (RTX 5070 Ti Laptop, 12 GB) ve Modal L40S koşuları için aynı sürümler.
- **Görevler:**
  - [x] ÇK.4.a Sürümleri sabitle ve ortam dosyasını repoya koy.
    - Kanıt (2026-11-16, K136): `b65ea1b`. Sürümler: torch 2.14.0+cu130 (yalnız torch için açık pytorch-cu130 index), transformers 5.22.2, trl 1.16.0, vllm 0.33.0. vLLM'in `transformers<5.21` kısıtı `override-dependencies` ile geçersiz kılındı (gerekçe `# Why:` ile yazılı). Önceden kurulu 27 paketin sürümü değişmedi; `uv sync --locked` temiz. Ortam dosyası: `uv.lock` ve `reports/environment.md` ML bölümü. Duman testi `tests/test_ml_environment.py` (slow) RTX 5070 Ti'da 2 geçti, 1 atlandı (HF checkpoint yok). Bağımsız inceleme APPROVED; küçük düzeltmeler `49beb72`: torchvision PyPI sürümü, GPU yoksa test atlanıyor, Modal L40S için aynı kilit henüz doğrulanmadı. SFT koşulmadı; DoD'nin SFT ısınması kısmı Kart 1.4'e bağlı.
  - [ ] ÇK.4.b (Kart 1.11'de: ckpt1 ile ölçüm) Gerçek koşu ayarının (8 soru × 8 cevap) VRAM'ini ölç; tezde ölçülmedi (§5.3).
- **Bağımlılıklar:** Yok (KART 1.4'ten önce yapılmalı).
- **DoD:** Temiz ortamda ortam dosyasıyla SFT ısınması çalışıyor.
- **Riskler / Notlar:** R7. Bu kart tezde ayrı bir iş kalemi olarak sayılmamıştır; saat tahmini tezde belirtilmemiş.
- **Tahmini efor:** Tezde belirtilmemiş.

---
