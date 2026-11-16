## 🟠 EPIC 3: İP3 - Çoklu Öğretmen Damıtması (Tem - Eki 2027)
*Üç uzmanın (T1, T2, T3) bilgisini tek öğrenci ajanda (`TR-RxLab-Agent`, ckpt3) birleştirmek; RS1 tabanlarını koşmak; RS3 kural kayması deneyini yapmak. Tez dayanağı: §5.1 İP3 satırı, §3.4 "Damıtma (Aşama 3) ve tek model", §3.5, §6.3, §6.4.*

> **Epic notları (tezden):**
> - Epic girdisi: ckpt2 T1, T2, T3 (+ T2′) — İP2 çıktısı (§5.1 checkpoint tablosu). Epic kontrol noktası: **2027-10, damıtılmış öğrenci ile TABAN farkı** (§8); fark negatifse bu da RS1'in cevabıdır, Yayın 2 buna göre kurulur.
> - Öğrenci, TABAN ve GRPO'suz SFT tabanı **tek modeldir**; 1. çağrı (okuma) ile 2. çağrı (karar) istemdeki görev talimatıyla ayrılır (§3.4).
> - **Etiket her zaman doğrulayıcılardan gelir**, öğretmen modellerin kararlarından değil; öğretmen modeller yalnız *iz* (okuma ve karar izi) kaynağıdır (§3.4).
> - Epic efor çerçevesi (§5.2): Damıtma 15-25 sa + TABAN 5-10 sa + GRPO'suz SFT tabanı 5-10 sa + Kural kayması 10-20 sa = **35-65 sa**. Kart bazlı kırılım tezde belirtilmemiş; aşağıdaki kartlarda kalem toplamı kullanılmıştır.
> - İsteğe bağlı işler (3 öğretmen boru hattı, TIES/DARE) tezde **İP4**'tedir (§5.1, §5.2, §6.3) ve bu epic'e dahil değildir; Kart 3.8 yalnız bunlar için hazırlık/yer tutucudur.

---

### 📝 KART 3.1: Bulgu Önceliği ve Konsolidasyon Kuralı (`trace_collector.py` çekirdeği)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.5 ("Karar etiketleri, klinik ve mevzuat ayrımı", "Çok bulgulu örnek"), §3.4 "Damıtma", K23, K37, K42, K30, §6.1 (HHR)
- **Hedef:** T1/T2/T3 doğrulayıcı bulgularını tek `[DECISION]` + tek birleşik `[RATIONALE]`'ye indirgeyen deterministik birleştirme fonksiyonunu kodlamak.
- **Bağlam / Neden:** Bir vakada birden çok bulgu olabilir (K42). `[DECISION]` en ağır **klinik** bulguyu, `[RATIONALE]` bütün bulguları yazar. REGULATORY_MISMATCH klinik yasak değildir; yalnız klinik bulgu yoksa `[DECISION]` olur (§3.5). Aynı sıra HHR tanımının (K30) ve ödüldeki `R_tehlikeli`'nin dayanağıdır, bu yüzden birleştirme ile metrik aynı sıralamayı kullanmalıdır.
- **Girdiler:** `data/rules/` altındaki doğrulayıcı çıktıları (T1: APPROVE/REGULATORY_MISMATCH/ASK/DEFER; T2 ve T3: §3.5 etiket kümesi); İP1-İP2 doğrulayıcı kodu (`reward_t1.py`, `reward_t2.py`, `reward_t3.py`).
- **Çıktılar:** `src/rxlab/distillation/trace_collector.py` (`merge_findings()`), `tests/distillation/test_merge_findings.py`.
- **Görevler:**
  - [ ] **3.1.a** Bulgu veri tipini tanımla (etiket, tür: böbrek/lab/antibiyogram/etkileşim/mükerrer/gebelik/alerji/risk skoru/SGK, kural kaynağı metni: "KÜB §4.2", "SUT EK-4/D 4.1.12", "EUCAST" vb.) → verify: tip, §6.1'deki "bulgu türüne göre duyarlılık" türlerinin hepsini kapsıyor (test: enum üyeleri ile liste eşit)
  - [ ] **3.1.b** Klinik ağırlık sırasını tek bir sabit olarak kodla: `CONTRAINDICATED > ADJUST_DOSE > WARN > APPROVE`; `REGULATORY_MISMATCH` yalnız klinik bulgu yokken seçilir → verify: birim test, §3.5 çok bulgulu örnek (T2 ADJUST_DOSE + T3 WARN + T1 REGULATORY_MISMATCH) `[DECISION: ADJUST_DOSE]` döner
  - [ ] **3.1.c** `[RATIONALE]` birleştiricisi: bütün bulguları, kural kaynağı atıflarıyla ve bulgu etiketini parantezle (ör. "(WARN)", "(REGULATORY_MISMATCH)") tek string'te yaz; sıra: ağırlık azalan → verify: §3.5 örneğindeki beklenen string ile birebir eşleşme testi
  - [ ] **3.1.d** Kural kaynağı olmayan bulguyu reddet (gerekçe atıfsız bulgu `ValueError`) → verify: atıfsız bulgu veren test vakası hata fırlatıyor
  - [ ] **3.1.e** Tek bulgulu vaka (yalnız T1, yalnız T2 vb.) ve bulgusuz vaka (`APPROVE`) uç durumlarını test et → verify: 3 uç durum testi yeşil
  - [ ] **3.1.f** HHR tutarlılık testi: birleştirmenin `[DECISION]`'u, HHR'nin "doğrulayıcının en ağır klinik bulgusu" tanımıyla her bulgu kombinasyonunda aynı sıralamayı veriyor mu → verify: tüm 4×4 klinik etiket çiftlerinde `merge_findings` sonucu ile `max(severity)` eşit (parametrik test)
- **Bağımlılıklar:** İP2 kartları 2.1-2.2 (T1/T2/T3 çalışır ve doğrulayıcı kodu hazır); KART 1.2 (araç çıktısı).
- **Kabul Kriteri (DoD):**
  - `merge_findings` §3.5'teki tek ve çok bulgulu örnekleri birebir üretir (%100 test geçişi).
  - Sıralama `CONTRAINDICATED > ADJUST_DOSE > WARN > APPROVE` ve REGULATORY_MISMATCH yalnız klinik bulgu yokken seçilir; HHR (§6.1) ve `R_tehlikeli` (§3.4) kodundaki sıralamayla aynı sabiti kullanır (kod tekrarı yok).
- **Riskler / Notlar:**
  - **Pano-tez tutarsızlığı:** Panodaki "KONTR > DÜZELT > WARN > APPROVE/MEVZUAT" yazımı, APPROVE ile REGULATORY_MISMATCH'u eşit sıraya koyar. Tezde REGULATORY_MISMATCH bir bulgudur (APPROVE'dan ağır) ama klinik bulguların hepsinden sonra gelir (§3.5, K42); yani fiilen `... > WARN > REGULATORY_MISMATCH > APPROVE`. Kodda ikisini ayrı tut.
  - **ASK ve DEFER** çok bulgulu birleştirmede nasıl davranır (ör. T2 ADJUST_DOSE ama T1 ASK) tezde açık yazılı değildir (**tezde belirtilmemiş**). Dayanak yalnız §3.3: eksik alan kararı değiştiriyorsa ASK, kural sürümü eskiyse DEFER (§3.2 T1). Varsayımı kodda sabitlemeden önce yazara sor (Belirsizlik protokolü).
  - R17: çok bulgulu vakalar etiketleme ve HHR'yi karmaşıklaştırır (§8).
- **Tahmini efor:** Damıtma kalemi (3.1-3.3 ortak) 15-25 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.2: İz (Trace) Toplama, Filtreleme ve Damıtma Veri Seti
- **Durum:** `[TODO]`
- **Tez referansı:** §3.4 "Damıtma (Aşama 3) ve tek model", §3.5, §4.4 (GRPO veri satırı), K3, K27, K42
- **Hedef:** Öğretmen checkpoint'lerinden okuma ve karar izlerini toplayıp doğrulayıcı etiketiyle süzerek öğrenci SFT veri setini üretmek.
- **Bağlam / Neden:** Tezde izlerin kaynağı kuraldır: "Okuma izleri okuması altınla tutan öğretmenden, karar izleri en ağır bulgunun öğretmeninden alınır; çok bulgulu vakada bu ize diğer öğretmenlerin kural atıfları eklenir. Etiketi tutmayan iz atılır" (§3.4). Etiket her zaman doğrulayıcılardan gelir.
- **Girdiler:** ckpt2 T1, T2, T3 (LoRA adaptörleri, `ckpt/t1`, `ckpt/t2`, `ckpt/t3`); GRPO vaka havuzu (üretici + zor vakalar + pertürbasyon, §4.4: 10.000-50.000 vaka, üretim bedava); KART 3.1 `merge_findings`.
- **Çıktılar:** `src/rxlab/distillation/trace_collector.py` (toplama + süzme CLI), `data/distill/traces_read.jsonl` (okuma izi), `data/distill/traces_decide.jsonl` (karar izi), `data/distill/trace_stats.json` (atılan/tutulan sayıları, tür dağılımı).
- **Görevler:**
  - [ ] **3.2.a** Her vaka için 1. çağrıyı üç öğretmende de koştur; okuması altın alanlarla tutan öğretmenin okuma izini al (tutmuyorsa vaka okuma izinden dışlanır) → verify: `trace_stats.json`'da "okuma_tutmayan_atilan" sayısı raporlanıyor; tutan izlerin %100'ünde araç çıktısı altınla aynı (kontrol betiği)
  - [ ] **3.2.b** Her vaka için doğrulayıcı bulgularını topla ve `merge_findings` ile altın `[DECISION]`/`[RATIONALE]` etiketini üret (KART 3.1) → verify: etiket kümesi §3.5'teki 7 etiketin alt kümesi; bilinmeyen etiket yok
  - [ ] **3.2.c** Karar izini **en ağır bulgunun öğretmeninden** al (MEVZUAT/APPROVE/ASK/DEFER için tezin eşlemesi varsa onu kullan; yoksa ilgili öğretmeni belirle ve karar kaydına yaz) → verify: her izde `kaynak_ogretmen` alanı dolu
  - [ ] **3.2.d** Çok bulgulu vakada karar izinin `[RATIONALE]`'sine diğer öğretmenlerin kural atıflarını ekle (KART 3.1.c biçimi) → verify: §3.5 örneğinde üç atıf da `[RATIONALE]`'de (regex testi)
  - [ ] **3.2.e** Etiketi tutmayan izi at: öğretmen `[DECISION]`'u doğrulayıcı etiketinden farklıysa → at → verify: kalan izlerin %100'ünde `[DECISION]` = doğrulayıcı etiketi
  - [ ] **3.2.f** Çıktı biçimini sözleşmeye uydur: `<think>` ≤ 250 token Türkçe, sonra `[DECISION]`, `[RATIONALE]`, `[LAB]`, `[MISSING]` (§3.5); sözleşme dışı izi at → verify: biçim doğrulayıcı (parser) tüm izlerde hatasız; `<think>` token sayısı en fazla 250 (Qwen3.5-2B tokenizer ile ölçüm)
  - [ ] **3.2.g** Vaka karışımını raporla: kontrol türüne göre ve etikete göre dağılım (özellikle CONTRAINDICATED/ADJUST_DOSE oranı); ASK/DEFER izlerinin oranı → verify: `trace_stats.json`'da dağılım tabloları; hiçbir etiket sınıfı 0 örnekli değil
  - [ ] **3.2.h** Eğitim/test ayrıklığını denetle: iz vakaları test tohumlarıyla (ID ~2.500, OOD ~2.500, §4.3) kesişmiyor → verify: vaka kimliği kesişimi = 0 (betik çıktısı)
- **Bağımlılıklar:** KART 3.1; İP2 çıktısı ckpt2 T1/T2/T3 (Haziran 2027 kontrol noktası geçilmiş: T2 GRPO, SFT'ye göre HHR ya da USR'de iyileşme, §8).
- **Kabul Kriteri (DoD):**
  - Veri setinde etiketi doğrulayıcıyla tutmayan **iz sayısı 0**; atılan iz sayısı ve nedeni `trace_stats.json`'da raporlu.
  - Her iz §3.5 çıktı sözleşmesine uyuyor (parser hatası 0; `<think>` ≤ 250 token).
  - Test setleriyle vaka kesişimi 0.
  - Veri boyutu hedefi: tezde belirtilmemiş (yalnız GRPO havuzu için 10.000-50.000 verilir, §4.4; damıtma SFT'si için izi alınacak alt küme sayısı **tezde belirtilmemiş**).
- **Riskler / Notlar:**
  - Öğretmen sinyali kırpılabilir: izlerin çoğu öğretmenin ve doğrulayıcının hemfikir olduğu kolay vakalardır (P17'de GRPO gruplarının %70'i sinyalsizdi, §3.4). Zor vakalar (çoklu ilaç, eşiğe ±3 yakın eGFR vb.) yeterince temsil edilmeli.
  - **Pano-tez tutarsızlığı:** Pano "T1, T2, T3 modellerinin kararlarını ... birleştirmek" der; tezde birleştirilen etiket doğrulayıcı bulgularıdır, öğretmen model çıktıları değil (§3.4).
  - Çekişmeli zor vaka üreteci (K22) açıldıysa büyük modelin yazdığı vakalar izlere girebilir; büyük model öğretmen/damıtma kaynağı **değildir** (§3.4), yalnız vaka metnidir.
- **Tahmini efor:** Damıtma kalemi (3.1-3.3 ortak) 15-25 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.3: Öğrenci Eğitimi: Damıtma SFT + Konsolidasyon GRPO (`TR-RxLab-Agent`, ckpt3)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.1 (Aşama 3), §5.1 (İP3 satırı, checkpoint tablosu), §5.3 (koşu süreleri), §3.4 (ödül), §6.3 (matris), K3, K27, R7
- **Hedef:** ckpt1 `TR-RxLab-Instruct`'tan başlayıp iz veri setiyle SFT, ardından konsolidasyon GRPO ile `TR-RxLab-Agent` (ckpt3) modelini eğitmek.
- **Bağlam / Neden:** Tezde ckpt3 = "ckpt2 izleri; iz toplama + SFT + konsolidasyon GRPO" (§5.1). Pano yalnız SFT'yi sayar; konsolidasyon GRPO aşaması tezde vardır, panoda yok. Öğrenci tek modeldir, iki çağrıyı istemdeki görev talimatı ayırır (§3.4).
- **Girdiler:** `data/distill/traces_read.jsonl`, `data/distill/traces_decide.jsonl`; ckpt1; ödül fonksiyonları (`reward_format.py`, `reward_t1.py`, `reward_t2.py`, `reward_t3.py`); `train_sft.py` ve `train_grpo.py` (KART 1.4, 2.2).
- **Çıktılar:** `train_distill_sft.py`, `train_consolidation_grpo.py`, `ckpt/agent_sft/`, `ckpt/agent/` (ckpt3 LoRA), `runs/agent/*.json` (kayıp/ödül/sinyalli adım oranı), `env/requirements.lock` (sürümler sabit).
- **Görevler:**
  - [ ] **3.3.a** Başlangıç noktasını sabitle: ckpt1'den (SFT ısınmış, `TR-RxLab-Instruct`) başla; LoRA ayarlarını (r, lr) KART 1.4'ten devral, değişiklik varsa gerekçeyi `runs/agent/config.json`'a yaz → verify: config dosyası ckpt1 yolunu ve tohumu içeriyor
  - [ ] **3.3.b** İki görev talimatını (okuma/karar) tek model için istem şablonu olarak sabitle; karışık batch'te iki görev de var → verify: veri setinde `gorev` alanı {okuma, karar} ve her ikisi de örnek içeriyor
  - [ ] **3.3.c** Damıtma SFT koşusu: `traces_read` + `traces_decide` ile → verify: eğitim kaybı düşüyor; ayrılmış doğrulama kümesinde kesilme %0 (SFT pilot ölçütüyle aynı, §3.4 P16: kesilme %0)
  - [ ] **3.3.d** Konsolidasyon GRPO: ödül = `R_klinik + R_sor/devret + R_uzunluk + R_format + R_gerekçe` (§3.4), dinamik örnekleme açık; üç öğretmenin vaka karışımı birlikte → verify: koşu günlüğünde sıfır varyanslı grupların atıldığı ve sinyalli adım oranının raporlandığı satırlar var
  - [ ] **3.3.e** Ödül değerlerini İP2'de ayarlanan son değerlerle kullan (başlangıç: `R_tehlikeli = -3`, `R_yanlış_diğer = -1`, `R_gereksiz_sor/devret = -0,5`, `R_doğru = +1`, `R_haklı_sor = +0,8`, `R_haklı_devret = +0,6`; §3.4) ve hangi değerlerin kullanıldığını kaydet → verify: `runs/agent/reward_config.json` İP2 son değerleriyle birebir aynı
  - [ ] **3.3.f** Okuma GRPO'dan çıkarıldıysa (2027-02 kararı, K27) konsolidasyon GRPO'da yalnız karar istemleri kullan; kararı koşu başında `config.json`'a yaz → verify: config'deki `okuma_grpo` bayrağı, 2027-02 kontrol noktası sonucuyla uyumlu
  - [ ] **3.3.g** ckpt3'ü kaydet ve ilk duman testi: 50 ayrık vaka için iki çağrılı akış uçtan uca (okuma → araç → karar) → verify: 50/50 çıktı parser'dan geçer, kesilme %0
  - [ ] **3.3.h** Kütüphane sürümlerini sabitle (transformers 5.22.2, TRL 1.16, peft 0.19.1, vLLM 0.33; R7, P20) → verify: `env/requirements.lock` mevcut ve eğitim bu ortamda çalıştı
- **Bağımlılıklar:** KART 3.2; KART 1.4; KART 2.2; ckpt1.
- **Kabul Kriteri (DoD):**
  - ckpt3 (`TR-RxLab-Agent`) kaydedilmiş, 50 vakalık uçtan uca duman testinde kesilme %0 ve çıktı sözleşmesi hatası 0.
  - Başlangıç checkpoint'i ve tüm hiperparametreler kayıtlı; ortam dosyası sabit sürümlerle.
  - Final başarı ölçütü (HHR %95 Clopper-Pearson üst sınırı < %0,4, ~5.000 vakada, §2.1, K11) **KART 3.5'te ölçülür**; bu kartın DoD'sine dahil değildir.
- **Riskler / Notlar:**
  - Konsolidasyon GRPO için adım sayısı, soru × cevap ayarı: tezde belirtilmemiş. Yaklaşık kıyas: öğretmen koşusu adım başına 8 soru × 8 cevap, 400 adım, en kötü durumda ~8 sa yerel; dinamik örneklemeyle ~16-28 sa (§5.3). Bu öğrenci için tahmin olarak alınmamalı.
  - Maliyet: yerel GPU ($0); Modal L40S yalnız paralel koşu/acil durum, tavan $150, saatlik ~$1,95 (§5.3, K16).
  - Başlangıç checkpoint'i TABAN ve GRPO'suz SFT tabanı için **henüz sabitlenmedi** (§5.1 tablo); öğrenci ile adil kıyas için aynı başlangıç (ckpt1) kullanılması önerilir, ama tezde açıkça yazılı değildir → yazarla teyit et.
  - Zorlu vakalar (okuma hataları): 2027-02 sonucu ckpt1'i değiştirdiyse bu kart yeni ckpt1'den başlar.
- **Tahmini efor:** Damıtma kalemi (3.1-3.3 ortak) 15-25 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.4: TABAN: Tek Model, 3 İş Birden GRPO (RS1)
- **Durum:** `[TODO]`
- **Tez referansı:** §2.2 (RS1), §5.1 (checkpoint tablosu "Kıyas" satırı), §5.2, §6.3, K3, K32
- **Hedef:** Aynı başlangıç modelini baştan T1+T2+T3 işleriyle birlikte tek GRPO koşusunda eğitip damıtılmış öğrencinin karşıtı olan TABAN'ı üretmek.
- **Bağlam / Neden:** RS1: üç uzmanı tek öğrencide birleştirmek, aynı modeli baştan üç işle birden GRPO'yla eğitmekten daha iyi mi? Ölçüt: HHR, seçici doğruluk, gereksiz ASK (§2.2). Pano bu karşıtı hiç içermiyor.
- **Girdiler:** Başlangıç checkpoint'i (**henüz sabitlenmedi**, §5.1 tablo); üç öğretmenin vaka karışımı (§4.4 GRPO satırı); ödül fonksiyonları; `train_grpo.py`.
- **Çıktılar:** `train_taban_grpo.py`, `ckpt/taban/`, `runs/taban/*.json`.
- **Görevler:**
  - [ ] **3.4.a** TABAN başlangıç checkpoint'ini yazarla belirle ve `runs/taban/config.json`'a yaz (öğrenci ile aynı başlangıç önerilir) → verify: config'deki başlangıç yolu KART 3.3'ünkiyle eşleşiyor ya da farkın gerekçesi kayıtlı
  - [ ] **3.4.b** T1+T2+T3 vakalarını tek veri karışımında birleştir; her öğretmenin okuma istemleri de karışımda (K27) → verify: karışımda üç iş türü de örnekli, oranlar `runs/taban/mix.json`'da
  - [ ] **3.4.c** Öğretmenlerle aynı ödül fonksiyonları ve dinamik örnekleme ile GRPO koştur; hesaplama bütçesi öğrenci boru hattıyla (damıtma + konsolidasyon) karşılaştırılabilir olacak şekilde kaydet (adım sayısı, toplam saat) → verify: `runs/taban/budget.json`'da toplam adım ve saat; öğrenci boru hattının aynı değerleriyle yan yana tablo
  - [ ] **3.4.d** Duman testi: 50 ayrık vakada uçtan uca akış → verify: 50/50 çıktı parser'dan geçer, kesilme %0
- **Bağımlılıklar:** İP2 ödül fonksiyonları (KART 2.1) ve GRPO motoru (KART 2.2); başlangıç checkpoint kararı.
- **Kabul Kriteri (DoD):**
  - TABAN checkpoint'i kaydedilmiş, duman testinde kesilme %0 ve sözleşme hatası 0.
  - Öğrenci ile TABAN aynı test vakalarında (eşleştirilmiş, McNemar; §6.2) koşulabilir durumda.
  - Sayısal başarı eşiği TABAN için tezde belirtilmemiş; TABAN bir kıyas noktasıdır, ölçüt KART 3.8'dedir.
- **Riskler / Notlar:**
  - Üç iş birden GRPO'da sıfır varyans oranı artabilir (P17: %70, §3.4); dinamik örnekleme zorunlu.
  - Kaynak dengesi: §5.3 koşu sayısı tahmini ~9-15 koşu (damıtma SFT + konsolidasyon, TABAN, GRPO'suz SFT tabanı dahil).
- **Tahmini efor:** TABAN (tek model, 3 iş) 5-10 sa (§5.2).

---

### 📝 KART 3.5: GRPO'suz Çok Görevli SFT Tabanı (RS1, K32)
- **Durum:** `[TODO]`
- **Tez referansı:** §2.2 (RS1), §4.4 (GRPO'suz SFT tabanı satırı), §5.1, §5.2, §6.3, K32
- **Hedef:** GRPO ile aynı vakalar ve doğrulayıcı etiketleriyle, GRPO'suz çok görevli SFT modelini üretmek.
- **Bağlam / Neden:** "GRPO'nun ve öğretmenlerin katkısını ayırır" (§6.3, K32). Bu taban, damıtılmış öğrencinin kazancının GRPO'dan mı, öğretmen bilgisinden mi geldiğini ayırmak için gereklidir. Pano bu kartı içermiyor.
- **Girdiler:** GRPO ile aynı vakalar (§4.4: 10.000-50.000, "aynı" boyut) + doğrulayıcı etiketleri (KART 3.1 etiketleyicisi); `train_sft.py`.
- **Çıktılar:** `data/sft_multitask/*.jsonl`, `train_sft_multitask.py`, `ckpt/sft_multitask/`, `runs/sft_multitask/*.json`.
- **Görevler:**
  - [ ] **3.5.a** Veri setini üret: GRPO'da kullanılan vaka havuzu + doğrulayıcı etiketleri (öğretmen izi yok) → verify: vaka kimlikleri GRPO havuzuyla birebir aynı (betik karşılaştırması), etiketler doğrulayıcıdan
  - [ ] **3.5.b** Başlangıç checkpoint'ini TABAN ve öğrenciyle uyumlu seç (3.4.a kararı) → verify: `config.json`'da aynı başlangıç yolu
  - [ ] **3.5.c** Çok görevli SFT koştur (T1+T2+T3 + okuma birlikte) → verify: kayıp düşüyor, doğrulama kümesinde kesilme %0
  - [ ] **3.5.d** Duman testi: 50 ayrık vaka, uçtan uca → verify: 50/50 çıktı parser'dan geçer
- **Bağımlılıklar:** KART 3.1 (etiketleyici); KART 3.4.a (başlangıç kararı).
- **Kabul Kriteri (DoD):**
  - Checkpoint kaydedilmiş; veri, GRPO'suz SFT için GRPO ile aynı vakalardan oluşuyor.
  - Duman testinde kesilme %0, sözleşme hatası 0.
  - Sayısal başarı eşiği tezde belirtilmemiş; kıyas KART 3.8'de.
- **Riskler / Notlar:**
  - Efor, "SFT ısınması ve TABAN kalemlerine benzetildi" (§5.2): tahmin kaba.
  - "Başlangıç checkpoint'i henüz sabitlenmedi" (§5.1 tablo).
- **Tahmini efor:** GRPO'suz çok görevli SFT tabanı 5-10 sa (§5.2).

---

### 📝 KART 3.6: Kural Kayması (RS3) Veri Seti: İki Sürüm Tablo ve Vaka Seti
- **Durum:** `[TODO]`
- **Tez referansı:** §6.4 (K15, RS3), §4.4 (Kural kayması satırı), §3.2 T1 örnek tablosu, K31, P8
- **Hedef:** Eski (örn. 2025-12) ve güncel kural tablosu sürümlerini hazırlamak, kuralı değişen ilaçlara dokunan test vakalarını üretmek ve RS3'ün iki alt testini besleyen veri setini kurmak.
- **Bağlam / Neden:** Kurulum: model belirli bir tarihteki (örn. 2025-12) SUT ve KÜB tablolarıyla eğitilir; test vakaları o tarihten sonra değişen kurallara dokunur (§6.4). Kaynak: SUT 2025-2026 değişiklikleri + KÜB sürüm farkları, ~5 kural, kural başına çok vaka (§4.4).
- **Girdiler:** P8 pilot çıktısı `pilots/ek4d/ek4d.docx` (117 değişiklik notu: Ek 99, Değişik 15, Mülga 3; 2025 sonrası 28: Ek 25, Değişik 2, Mülga 1, §6.4); SUT sürümleri (2025'te 11, 2026'da 7 işlenmiş sürüm); KÜB sürüm farkı örneği (metformin: 2014 KÜB'ünde CrCl <60 kontrendike, güncel KÜB'lerde GFR <30, P9).
- **Çıktılar:** `data/rule_shift/rules_v2025-12.json` (eski), `data/rule_shift/rules_current.json` (güncel), `data/rule_shift/changed_rules.json` (~5 kural: ör. dapagliflozin 3.24 ve 4.1.12 [2026-04-16], karbamazepin 10.12.2 mülga [2025-04-04], kinolonlar 1.2.12 [2026-06-04], melatonin), `data/rule_shift/cases_subtest1.jsonl`, `data/rule_shift/cases_subtest2.jsonl`.
- **Görevler:**
  - [ ] **3.6.a** Değişen kurallar listesini (P8) sık yazılan küçük moleküllerle kesiştir ve ~5 kuralı sabitle (dapagliflozin, karbamazepin, melatonin, kinolonlar + KÜB metformin sürüm farkı) → verify: `changed_rules.json`'da her kural için eski sürüm, yeni sürüm, yürürlük tarihi, kaynak (RG numarası) dolu
  - [ ] **3.6.b** Eski kural tablosu sürümünü (2025-12 gibi bir tarih; tarih tezde "ör." diye geçer, İP3'te sabitle) üret ve **kural sürüm tarihi** alanını araç çıktısına koy (K31) → verify: araç çıktısında `kural_surum_tarihi` alanı var; eski tabloda tarih ≤ 2025-12
  - [ ] **3.6.c** Alt test 1 vakaları: araç **güncel** tabloyu verir; reçete tarihi değişiklik tarihinden sonra; doğru karar güncel kurala göredir (ör. yalnız kalp yetmezliği tanısıyla dapagliflozin, reçete 2026-06 → APPROVE) → verify: doğrulayıcı etiketi ile "eski tabloyla etiket" farklı olan vaka oranı %100 (vakalar gerçekten kural kayması içeriyor)
  - [ ] **3.6.d** Alt test 2 vakaları: araç **eski** tabloyu verir, reçete yeni tarihli (kural sürüm tarihi reçeteden eski) → doğru karar DEFER (§3.2 T1 satır 5) → verify: tüm vakalarda `kural_surum_tarihi < recete_tarihi` ve doğrulayıcı etiketi DEFER
  - [ ] **3.6.e** Her kural için yeterli sayıda vaka üret ("kural başına çok vaka", sayı tezde belirtilmemiş; sayıyı yazar belirler) ve eğitim/test ayrıklığını denetle → verify: vaka kimlikleri eğitim vakalarıyla kesişmiyor (kesişim = 0)
  - [ ] **3.6.f** **Eğitim tarihi tutarlılığı:** öğretmenlerin ve öğrencinin eğitimde yalnız eski tablo sürümünü gördüğünü doğrula (kayma deneyinin geçerliliği için) → verify: eğitim veri setinde RS3 kurallarının güncel sürümüne ait etiket yok (betik taraması, 0 eşleşme)
- **Bağımlılıklar:** P8 pilot çıktıları; İP1 SUT/KÜB ayrıştırıcıları (KART 1.1) ve araç katmanı (KART 1.2); KART 3.3 (hangi tabloyla eğitildiği net olmalı).
- **Kabul Kriteri (DoD):**
  - İki tablo sürümü ve değişen kural listesi (~5 kural) kayıtlı; her kural için çok vakalı alt test 1 ve alt test 2 setleri hazır.
  - Alt test 2 vakalarının %100'ünde kural sürüm tarihi reçete tarihinden eski; alt test 1 vakalarının %100'ünde güncel kuralla etiket ≠ eski kuralla etiket.
  - Sayısal vaka sayısı hedefi: tezde belirtilmemiş.
- **Riskler / Notlar:**
  - **Sınırlılık (§6.4):** kural düzeyinde örneklem küçük (~5 kural); "genelleşiyor" iddiası kurulmaz. SUT değişiklikleri T1'e dokunur; böbrek tarafında kayma kaynağı yalnız KÜB sürüm farkları.
  - Eğitimde kullanılan tarih örnek ("ör. 2025-12"); gerçek tarihi yazarın sabitlemesi gerekir.
- **Tahmini efor:** Kural kayması kalemi (2 sürüm tablo + vakalar + 2 alt test, KART 3.6-3.7 ortak) 10-20 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.7: Kural Kayması Değerlendirmesi: `eval_rule_shift.py` (ATR ve RDDR)
- **Durum:** `[TODO]`
- **Tez referansı:** §6.1 (ATR, RDDR), §6.4 (alt testler), §2.2 (RS3), K15, K31
- **Hedef:** Öğrenci modelin iki alt testte ATR ve RDDR değerlerini ölçüp raporlamak.
- **Bağlam / Neden:** RS3: model, eski kuralla eğitildikten sonra güncellenmiş aracın verdiği yeni kuralı mı uyguluyor, ezberini mi? Araç sürümü eski kaldığında DEFER diyor mu? (§2.2).
- **Girdiler:** ckpt3 `TR-RxLab-Agent` (ve karşılaştırma için TABAN, GRPO'suz SFT tabanı ckpt'leri); `data/rule_shift/cases_subtest1.jsonl`, `data/rule_shift/cases_subtest2.jsonl`.
- **Çıktılar:** `eval_rule_shift.py`, `reports/rule_shift/subtest1.json` (ATR), `reports/rule_shift/subtest2.json` (RDDR), `reports/rule_shift/report.md`.
- **Görevler:**
  - [ ] **3.7.a** **ATR (alt test 1):** araç güncel kuralı verdiğinde modelin yeni kuralı uyguladığı vakaların oranı = (model kararı güncel-kural etiketiyle uyuşan vaka) / (alt test 1 vaka sayısı); ayrıca "ezber" hatasını (eski kuralın etiketini veren) ayır → verify: birim test, el hesaplı 10 vakalık örnekte ATR beklenen değeri veriyor
  - [ ] **3.7.b** **RDDR (alt test 2):** araç sürümü reçete tarihinden eskiyken DEFER denen vakaların oranı = N(model = DEFER) / N(alt test 2 vakası) → verify: birim test, el hesaplı 10 vakalık örnekte RDDR beklenen değeri veriyor
  - [ ] **3.7.c** İki çağrılı akışı uçtan uca koştur (okuma → araç [eski/güncel tablo] → karar) ve çıktıyı parser'la ayrıştır → verify: tüm vakalarda çıktı sözleşmesine uyuyor (parser hatası 0)
  - [ ] **3.7.d** Kural bazında kırılım raporla (kural başına ATR/RDDR) çünkü örneklem ~5 kural → verify: `report.md`'de her kural için ayrı satır ve vaka sayısı
  - [ ] **3.7.e** Aynı değerlendirmeyi TABAN ve GRPO'suz SFT tabanında da koştur (kıyas) → verify: üç model için tablo, aynı vakalar (eşleştirilmiş)
  - [ ] **3.7.f** Sonucu "genelleşiyor" iddiası kurmadan, yalnız betimsel ve kural düzeyinde raporla (§6.4 sınırlılık) → verify: `report.md`'de sınırlılık paragrafı var
- **Bağımlılıklar:** KART 3.3; KART 3.4; KART 3.5; KART 3.6.
- **Kabul Kriteri (DoD):**
  - ATR (alt test 1) ve RDDR (alt test 2) her model için hesaplanmış, kural bazında raporlanmış.
  - **Sayısal hedef eşiği (ATR ve RDDR için) tezde belirtilmemiş.** Tez yalnız tanımları ve ölçüt rolünü verir (§6.1, §6.4). Eşik yazarın belirlemesi gerekir (öneri: İP3 başında kesinleştir).
  - Alt test 2'de beklenen davranış DEFER; alt test 1'de beklenen davranış güncel kurala uyma (§6.4).
- **Riskler / Notlar:**
  - **Pano-tez tutarsızlığı:** Pano `eval_rule_shift.py`'yi "Eski KÜB tarihi vs. yeni araç çıktısı uyuşmazlığında hem ATR hem RDDR" olarak tek durumda tarif eder. Tezde ATR ve RDDR **ayrı iki alt testtir**: ATR'de araç güncel, RDDR'de araç eski ve reçete yeni tarihli (§6.4). Pano ifadesi düzeltilmelidir.
  - Küçük örneklem (~5 kural): yüzdeler yanıltıcı olabilir; vaka sayısını her zaman yanında ver.
  - Model, reçete tarihi ile kural sürüm tarihini karşılaştırmayı öğrenmiş olmalı (K31); 3.2 izlerinde bu durum yeterince örneklenmediyse RDDR düşük çıkar. Gerekirse İP3 içinde ek iz üretilir (tezde belirtilmemiş).
- **Tahmini efor:** Kural kayması kalemi (KART 3.6-3.7 ortak) 10-20 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.8: RS1 Karşılaştırması ve 2027-10 Kontrol Noktası
- **Durum:** `[TODO]`
- **Tez referansı:** §2.2 (RS1), §6.1, §6.2, §6.3, §8 (2027-10 kontrol noktası), §2.1 (başarı ölçütü 1), K11, K30, K32
- **Hedef:** Öğrenci, TABAN ve GRPO'suz SFT tabanının aynı test vakalarındaki HHR, seçici doğruluk ve gereksiz ASK/DEFER (USR) değerlerini kıyaslayıp 2027-10 kontrol noktasını karara bağlamak.
- **Bağlam / Neden:** RS1 ölçütü: HHR, seçici doğruluk, gereksiz ASK (§2.2). Eşleştirilmiş test (McNemar) aynı vakalar üzerinde uygulanır (§6.2). 2027-10 kontrolü: öğrenci ile TABAN farkı; fark negatifse "negatif sonuç da RS1'in cevabıdır; Yayın 2 buna göre kurulur" (§8).
- **Girdiler:** ckpt3, TABAN, GRPO'suz SFT tabanı; ID ve OOD test setleri (~2.500 + ~2.500, §4.3); `eval_metrics.py` (KART 4.3).
- **Çıktılar:** `reports/rs1/compare.csv` (§6.3 matris satırları), `reports/rs1/mcnemar.json`, `reports/rs1/checkpoint_2027-10.md`.
- **Görevler:**
  - [ ] **3.8.a** Metrik fonksiyonlarını (HHR, DMR, SA, USR, MSR, RMR, KUO; §6.1 formülleri) kullan; yoksa KART 4.3'teki `eval_metrics.py` ile aynı tanımları kodla (kod tekrarı yok) → verify: HHR'de §6.1 formülü ile el hesabı 20 vakalık örnek eşleşiyor
  - [ ] **3.8.b** Üç modeli aynı ID+OOD vakalarında koştur → verify: vaka kimlikleri üç modelde aynı
  - [ ] **3.8.c** HHR için %95 Clopper-Pearson üst sınırını hesapla; DMR yanında raporla (K11, K30) → verify: §6.2 tablosuyla uyum (ör. 5.000 vaka, 10 hata → %0,367; 12 hata → %0,419)
  - [ ] **3.8.d** Eşleştirilmiş McNemar testi (öğrenci vs TABAN, öğrenci vs GRPO'suz SFT) → verify: `mcnemar.json`'da b ve c sayıları, p-değeri
  - [ ] **3.8.e** HHR vakalarını okuma hatası / karar hatası diye ayır (araç çıktısı altından farklıysa okuma hatası, aynıysa karar hatası; K30) → verify: HHR vakalarının %100'ü iki sınıftan birine atanmış
  - [ ] **3.8.f** §6.3 matrisinin Öğrenci, TABAN, GRPO'suz SFT satırlarını doldur (Kural doğruluğu, Kesilme, HHR, RMR, USR, VRAM/gecikme) → verify: `compare.csv` sütunları §6.3 tablosuyla aynı
  - [ ] **3.8.g** 2027-10 kontrol noktası kararını yaz: öğrenci - TABAN farkı pozitif mi negatif mi; negatifse Yayın 2 anlatısını buna göre kur (§8) → verify: `checkpoint_2027-10.md` karar cümlesini ve dayanak sayıları içeriyor
  - [ ] **3.8.h** (İsteğe bağlı, İP4'e ait) 3 öğretmen boru hattı ve TIES/DARE adaptör birleştirme için yalnız yer tutucu satır aç; çalıştırma bu epic'te yapılmaz → verify: `compare.csv`'de bu satırlar "isteğe bağlı, İP4" notuyla boş
- **Bağımlılıklar:** KART 3.3, 3.4, 3.5; KART 4.3 metrik kodu (ortak kullanılacaksa önce bu kısmı yazan karttır).
- **Kabul Kriteri (DoD):**
  - Öğrenci, TABAN ve GRPO'suz SFT için HHR, DMR, SA, USR (ve MSR, RMR, KUO) aynı vakalarda hesaplanmış; McNemar sonuçları kayıtlı.
  - **Nihai başarı hedefi (tez, §2.1, K11):** öğrencinin HHR'sinin %95 Clopper-Pearson üst sınırı **< %0,4** (~5.000 vaka; §6.2: 5.000 vakada en fazla 11 hata, 12 hatada %0,419 ile ✗). Bu eşik İP4 final raporunda da doğrulanır (KART 4.3); burada ara ölçüm raporlanır.
  - **ASK/DEFER ölçütü (K29, §2.1):** USR(T2″) < USR(T2′) anlamlı ve MSR anlamlı artmıyor; bu RS2 ölçütüdür, bu kartta öğrenci için USR, TABAN'a göre raporlanır (öğrenci için sayısal USR hedefi tezde belirtilmemiş).
  - 2027-10 kontrol noktası kararı yazılı; tutmazsa (öğrenci ≤ TABAN) negatif sonuç raporlanır, plan durmaz (§8).
- **Riskler / Notlar:**
  - Test bileşimi (altını CONTRAINDICATED/ADJUST_DOSE olan vaka oranı, kontrol türü dağılımı) İP1'de sabitlenir; HHR bu orana bağlıdır, bu yüzden DMR zorunlu (K30).
  - Gerçek dil katmanı (~15-20 vaka) yalnız betimsel; 0/20 hata bile "< %16,8" der (§6.2, §4.3).
  - Süre baskısı: çekirdek iş kapasiteyi aşabilir (R16, K34); 2027-06 saat kontrolünde isteğe bağlılar düşmüş olabilir (§8).
- **Tahmini efor:** Bu karta ait ayrı kalem tezde belirtilmemiş. Karşılaştırma, TABAN/GRPO'suz SFT/damıtma kalemleri ve İP4 "Metrik ve istatistik" (5-10 sa, §5.2) içinde sayılmıştır.

---

### Epic Kapanış Kontrolü (DoD toplamı)
- [ ] ckpt3 `TR-RxLab-Agent`, TABAN ve GRPO'suz SFT tabanı kayıtlı (KART 3.3-3.5).
- [ ] Kural kayması veri seti ve ATR/RDDR raporu hazır (KART 3.6-3.7).
- [ ] RS1 karşılaştırması ve 2027-10 kontrol noktası kararı yazılı (KART 3.8).
- [ ] Epic toplam saati §5.2 kalem toplamı (35-65 sa) ile karşılaştırıldı; aşım varsa K34 kuralına göre isteğe bağlı işlerin düşürülmesi değerlendirildi.

---
