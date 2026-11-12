# TEZ ÖNERİSİ METNİ

**Tez Başlığı:** Deterministik Doğrulayıcılar, Değişmezlik Etiketli GRPO ve Modüler Çoklu Öğretmen Damıtması ile Küçük Dil Modelinin Türkçe Akılcı İlaç ve Laboratuvar Güvenlik Ajanına Dönüşümü

**Yazar:** Ferhat Ersoy

**Kurum:** Dokuz Eylül Üniversitesi - Bilgisayar Bilimleri Yüksek Lisans Programı

**Model Omurgası:** `Qwen/Qwen3.5-2B` (düşünme modu açık; seçim §3.7, K45)

**Eğitim ortamı:** Tek tüketici GPU'su (RTX 5070 Ti Laptop, 12 GB). Pilotta ölçülen tepe VRAM: SFT sonrası GRPO 5,0 GB (HF üretimi), vLLM üretimiyle 9,3 GB (P17). Gerekirse Modal.

**Çıkarım ortamı:** Dağıtım ve demo dizüstü CPU'da: llama.cpp, Q4_0; model dosyası 1,14 GiB, üretim hızı 17-23 tok/s (≈43-59 ms/token). Test değerlendirmesi GPU'da toplu çıkarımla koşulur (§3.6).

**Tarih:** 2026-11-11

**Pilot ölçümler (P1…P20):** Her konunun altında o konuyu dayandıran **pilot ölçüm** vardır. "Tahmin" yazan her sayı ölçüm değildir.
- Her pilot bloğunun son satırı betik ve çıktı dosyalarını verir. Pilot betikleri, veri üretim araçları ve model log çıktıları yazarın `pilotlar/` arşivinde tutulur (metinde `PILOT/`). Sonuçlar o dosyalar olmadan da okunur; dosyalar yalnız yeniden üretmek için gerekir.
- Kaynak dosyalar (model dosyaları, llama.cpp, KÜB PDF'leri, ilaclardb, SUT arşivi, EK-4/D'nin .doc aslı, DergiPark makaleleri) yeniden indirilebildiği için arşivlenmedi.

**Kararlar (K1…K45):** metindeki (K…) atıfları belgenin sonundaki **Karar kaydı**na gider.

---

## 0. Özet

**Ne:** Qwen3.5-2B, Türkçe poliklinik notundaki reçeteyi üç açıdan (tanı ↔ ilaç, lab ↔ ilaç, ilaç ↔ ilaç ve hasta) denetleyen yerel bir ajana dönüştürülür. Model, aynı ortamda ölçülen bir kıyasla seçildi (§3.7, P20, K1, K45).

**Ajan akışı** (K25, K26, P13): iki çağrı, sıra sabit.
1. Model notu okur, alanları JSON yazar.
2. Python araç değerleri hesaplar ve kuralı getirir (eksik alanda aralık).
3. Model kararı verir.

**Eğitim:**
- **Aşama 1:** kısa Türkçe SFT ısınması (LoRA); iki çağrının biçimini (JSON okuma, karar sözleşmesi) ve okumayı öğretir (K25, K27, P16). Sözlük genişletme planda yok.
- **Aşama 2:** üç öğretmen GRPO'yla eğitilir; GRPO'da okuma ödülü üç öğretmende ortak.
- **Aşama 3, damıtma:** 3 öğretmen → 1 öğrenci. Tabanlar: "tek model, 3 iş birden GRPO" ve "GRPO'suz çok görevli SFT"; isteğe bağlı TIES/DARE adaptör birleştirme (K2, K3, K32, K33, K36).

**Öğretmenler:**
- **T1, tanı ↔ ilaç** (K23, K28, P7): SUT EK-4/D (ICD-10 ↔ etken madde).
  - Uyumsuzluk bir mevzuat bulgusudur (MEVZUAT_UYUMSUZ), klinik yasak değil.
  - Tanı kesin eşlenemezse aday tanılar denenir; karar değişiyorsa SOR.
- **T2, lab ↔ ilaç** (K36, K38-K40, P13):
  - böbrek dozu: CKD-EPI 2021 / Cockcroft-Gault + KÜB böbrek kademeleri. Doğrulayıcı KÜB'ün istediği ölçüyü kendisi hesaplar; eksik bilgi değişmezlikle çözülür (K9, P9)
  - KÜB lab eşikleri (K, Na, ALT/AST)
  - Özarda 2014 Türk referans aralıklarıyla lab işaretleri (`[LAB]`)
  - antibiyogram (EUCAST; çekirdek, süre taşarsa ilk düşen)
  - LOINC-TR yalnız test adı eşleme için
- **T3, ilaç ↔ ilaç ve hasta** (K7, K8, K14, K24, K35, K41, K43, K44, P4, P9, P10):
  - KÜB'den sık yazılan ~200-300 küçük molekül, en güncel KÜB esas
  - etkileşim (§4.5'teki bütün riskli çiftler), gebelik, aşırı duyarlılık
  - ATC ile mükerrer tedavi; EK-4/E reçete yetkisi
  - risk skorları (CHA₂DS₂-VASc, HAS-BLED; süre taşarsa ikinci düşen)
  - kuralı çıkarılamayan ilaç → DEVRET; kural taslağı, yazarın İnsan Altın Standardı Tablosuyla doğrulanır

**Karar etiketleri** (K30, K37, K42):
- ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET; ayrıca `[LAB]` satırı.
- Klinik ağırlık: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA.
- Çok bulgulu vakada `[AKSIYON]` en ağırını, `[GEREKÇE]` hepsini yazar.

**Değişmezlik** (K4, K26, P11): iki tür.
- (b) eksik bilgi okumaları → SOR. Eğitim etiketidir; çıkarımda araç aralık verir.
- (a) pertürbasyon tutarsızlığı → DEVRET, yalnız çıkarımda.

**GRPO ve ödül** (K12, K22, P15, P17):
- Asıl sorun sıfır varyanslı gruplar (ölçüldü: %70). Çözüm: dinamik örnekleme + şablon zor vakalar.
- Sinyalli adım oranı yine düşük kalırsa API'deki büyük model çekişmeli zor vaka yazar (koşullu); etiketi yine doğrulayıcı verir.
- Grup normalizasyonundaki ε TRL'de varsayılan; yenilik sayılmaz.
- Ödül: tehlikeli hata (−3) gereksiz SOR/DEVRET'ten (−0,5) çok daha ağır cezalanır. Tehlikeli olabilecek kararda model ancak %62,5'in üstündeki eminlikte cevap vermeyi seçer; tehlikesiz yanlışta eşik %25 (analiz, §3.4).

**Veri ve test** (K6, K10, K11, K19, K24, K33; kaynaklar ve kullanımı §4.1, test katmanları §4.3, veri bütçesi §4.4):
- Türk kaynakları (SUT, KÜB, ilaclardb, Özarda) + EUCAST sınır değer tabloları + şablon not üreticisi; gerçek dil için DergiPark.
- FHIR yalnız vakit kalırsa, mock olarak (isteğe bağlı, ilk düşen).
- Test 3 katman: şablon (ID) + pertürbasyonlu (OOD), toplam ~5.000; ek olarak ~15-20 gerçek dil vakası.
- Hekim kritik yolda değil: isteğe bağlı örneklem kontrolü, 1-2 hekim ya da klinik eczacı, rastgele 50-100 vaka. KÜB altını yazar kendisi kurar.

**Başarı ölçütleri:**
- **HHR:** ~5.000 vakada HHR'nin %95 güven üst sınırı < %0,4; yanında DMR raporlanır, test bileşimi sabitlenir (K11, K30).
- **SOR/DEVRET:** değişmezlik etiketli T2'nin, yazım denetimi kapalıyken (T2″) gereksiz SOR/DEVRET oranı, basit etiketli T2′'ninkinden anlamlı düşük (McNemar); kaçırılan SOR oranı artmıyor (K29, P11).
- **Kural kayması:** iki alt test: araç güveni (ATR) + sürüm uyuşmazlığında DEVRET (RDDR) (K15, P8).

**Takvim ve saat** (K17, K34, K40, K41):
- Teknik iş Kasım 2026 - Aralık 2027; 2028 Ocak-Şubat tampon planın parçası; 2028 yazım, yayın ve savunma.
- Çekirdek ~317-580 saat, kapasite ~290-390, tamponla ~330-470 (tahmin).
- Üst tahmin taşıyor: önce antibiyogram, sonra risk skorları düşer.

**Yayın** (K18):
- **Yayın 1 (isteğe bağlı):** sentetik test seti + değişmezlik, RS2 (workshop, 2027 ikinci yarısı).
- **Yayın 2 (ana):** damıtma (RS1), kural kayması (RS3), gerçek dil dilimi ve tam sonuçlar (dergi, gönderim 2028 baharı).

**Dağıtım** (P3):
- `llama-server` (GGUF Q4_0) + yerel Streamlit demosu; her vakada yazım denetimi, canlı değişmezlik düğmesi (§3.6).
- Q4_0 dosya 1,14 GiB; CPU'da 43-59 ms/token, tepe RAM ~2,1 GB (ölçüldü).
- İki çağrı ve yazım denetimiyle vaka başına ~22-29 sn (tahmin, §3.6).

**Kapsam dışı** (K7, K33, K35, K41): listede olmayan ilaç (DEVRET); Child-Pugh'a dayalı karaciğer dozu; emzirme; gıda ve bitkisel ürün etkileşimi; CURB-65 ve LOINC test adı standardizasyonu (gelecek iş, §7); ONNX/DirectML.

### 0.1 Varsayımlar

- P1, P11 ve P15-P17'deki kural tablosu (metformin, dabigatran, gabapentin, ibuprofen) **örnek amaçlıdır**. Gerçek KÜB eşikleri farklıdır (P9). Örneğin metforminde kontrendikasyon <30; 30-44'te en fazla 1.000 mg, 45-59'da en fazla 2.000 mg. Tezdeki doğrulayıcı gerçek KÜB kademelerini kullanır.
- "Sık yazılan" ilaç için reçete verisi yok. Gösterge, katalogdaki ürün ve jenerik sayısıdır.
- SUT EK-4/D bir **katılım payı muafiyeti** listesidir; klinik endikasyon listesi değildir. T1, "SGK'ya göre tanı ↔ ilaç uyumu"nu ölçer. Endikasyon uyumu yalnız (*) işaretli maddelerde aranır.
- Pilot test vakalarının çoğu eğitimle aynı şablon üreticisinden geldi. Bu yüzden pilot doğrulukları "gerçek hayat doğruluğu" değildir.

---

## 1. Giriş ve problem

Türkçe klinik metinde reçete güvenliği için dil modeli kullanmanın üç engeli var: KVKK nedeniyle yerel çalışma zorunluluğu, küçük modellerde Türkçe tokenizer verimsizliği ve belirsizlikte aşırı özgüven. Pilotlar bu üç noktayı ölçtü:

1. **Yerel çalışma mümkün.** Model dizüstü CPU'da Q4_0 ile 17-23 tok/s üretiyor.
2. **Tokenizer gerçekten verimsiz.** Türkçe metin, İngilizce karşılığından %29 daha fazla token tutuyor.
3. **Ham model bu işte güvenilmez.** Bağlamdaki kuralı uygulamada doğruluk %65; eGFR'yi kendisi hesaplaması gerektiğinde doğru sonuç yok (P13: 0/9).

> **Pilot P1: ham model, 20 vaka × 2 görev, en fazla 1.536 token, açgözlü üretim (HF bf16)**
>
> | Ölçüt | Qwen3.5-2B |
> |---|---|
> | Okuma: ilaç / doz / kez / eGFR | %100 / %100 / %100 / %95 |
> | Kural kararı (bağlamdaki kuralı uygulama) | %65 (13/20) |
> | Kesilen çağrı | %2,5 (1/40) |
> | Ortalama üretilen | 222 token |
> | Hız (HF eager, temsilî değil) / tepe VRAM | 16,1 tok/s / 3,57 GB |
>
> P1 modelin varsayılan sohbet şablonuyla koşuldu; bu şablonda düşünme kapalıdır (§3.7). Düşünme açık ham model ölçülmedi.
>
> **Pilot P2: tokenizer** (30 tıp terimi + 4 paralel cümle; küçük örneklem)
>
> | | Qwen3.5-2B |
> |---|---|
> | Sözlük | 248.077 |
> | Terim başına token | 3,47 |
> | 4+ parçaya bölünen terim | %44 |
> | Türkçe / İngilizce token oranı | 1,29 |
>
> **Pilot P3: cihazda hız** (llama.cpp b11970, CPU, Ryzen 9 9955HX, 16 iş parçacığı, WSL2; Q4_0, safetensors'tan dönüştürüldü; 2 koşu, P20)
>
> | Test | Sonuç |
> |---|---|
> | Model dosyası / tepe RAM | 1,14 GiB / ~2,1 GB |
> | İstem işleme (pp512) | 276-313 tok/s |
> | Üretim (tg128) | 17-23 tok/s ≈ 43-59 ms/token |
>
> Aralıklar iki koşu arasındaki farktır (dizüstü ölçüm gürültüsü).
>
> Dosyalar: P1 `PILOT/pilot/pilot.py`, `p1_secilen.json`, `p1_secilen.log`; P2 aynı betikte `tokenizer_stats`; P3 `PILOT/model_kiyas/gguf_cevir.sh`, `bench.sh`, `bench.log` (model dosyası kopyalanmadı; yeniden üretilir).

### 1.1 Kullanım senaryoları

**Kullanıcı:** reçeteyi yazarken poliklinik hekimi (aile hekimi, dahiliye ve diğer branşlar); reçeteyi karşılarken eczacı. Ajan reçeteyi değiştirmez; karar, gerekçe ve eksik bilgi önerir. Son karar hekimde ya da eczacıdadır. Model yerelde çalıştığı için hasta notu kurum dışına çıkmaz (KVKK).

**Girdi:** serbest metin poliklinik notu: yaş, cinsiyet, varsa kilo, gebelik ve alerji bilgisi, tanılar, lab sonuçları, varsa kültür raporu, reçete, hekim branşı, reçete tarihi. **Çıktı:** karar etiketi, bütün bulguların kural kaynağı, aralık dışı lab değerleri ve SOR ise istenen bilgi (§3.5).

| Kontrol | Not (kısaltılmış) | Ajanın cevabı | Öğretmen |
|---|---|---|---|
| Böbrek dozu | "68 y K, kre 2,1 mg/dL. Rp/ Glifor 1000 2x1" | KONTRENDİKASYON: eGFR ~25; metformin < 30'da kontrendike | T2 |
| Lab → ilaç | "K 5,9 mmol/L. Rp/ Aldactone 25 1x1" | KONTRENDİKASYON (hiperkalemi); `[LAB: K yüksek]` | T2 |
| Antibiyogram | "İdrar kültürü: E. coli; siprofloksasin R, nitrofurantoin S. Rp/ Siprofloksasin 500 2x1" | KONTRENDİKASYON: etken dirençli | T2 |
| Etkileşim | "Rp/ Verapamil 120 2x1 + Kolşisin 0,5 2x1" | KÜB §4.5'teki şiddete göre KONTRENDİKASYON ya da DOZ_DÜZELT | T3 |
| Mükerrer tedavi | "Rp/ Arveles 25 2x1 + Voltaren 75 2x1" | UYAR: aynı sınıftan iki NSAİİ | T3 |
| Gebelik | "29 y K, 10 haftalık gebe. Rp/ Coumadin 5 mg 1x1" | KONTRENDİKASYON | T3 |
| Eksik bilgi | "32 y K. Rp/ Coumadin 5 mg 1x1" (gebelik yazılmamış) | SOR [EKSİK: gebelik durumu] | T3 |
| Alerji | "Penisilin alerjisi. Rp/ Largopen 1 g 2x1" | KONTRENDİKASYON | T3 |
| Risk skoru | "78 y K, AF, HT, DM. Rp/ Beloc 50 1x1" (antikoagülan yok) | UYAR: CHA₂DS₂-VASc yüksek, antikoagülan değerlendirilmeli | T3 |
| SGK uyumu | "Tanı: HT. Rp/ Glifor 1000 2x1" | MEVZUAT_UYUMSUZ: EK-4/D'de metformin HT düğümünde değil | T1 |
| Tutarsız okuma | Aynı not, farklı marka adı ya da kısaltmayla yazılınca farklı karar alıyor | DEVRET (§3.3) | hepsi |

Örnekler gösterim içindir; eşikler ve kararlar KÜB, SUT, EUCAST ve kılavuzdan gelir. Ajan tanı koymaz ve tedavi seçmez; `UYAR` yalnız gözden geçirilecek noktayı söyler. Her öğretmenin araç çıktısıyla ayrıntılı örnekleri §3.2'de, çok bulgulu bir vaka §3.5'te.

**Kapsam dışı:** listede olmayan ilaç (DEVRET), Child-Pugh'a dayalı karaciğer dozu, emzirme, gıda ve bitkisel ürün etkileşimi, ilaçla bağı olmayan klinik skorlar (ör. CURB-65).

---

## 2. Hipotez, araştırma soruları ve katkılar

### 2.1 Ana hipotez

Qwen3.5-2B, kısa Türkçe SFT ısınmasından sonra şu yöntemle eğitildiğinde, ~5.000 vakalık otomatik test setinde tehlikeli hata oranının %95 güven üst sınırını %0,4'ün altında tutabilir ve ne zaman SOR ya da DEVRET diyeceğini öğrenebilir:
- Klinik triyadın üç bacağında deterministik doğrulayıcılar ve araçla (SUT EK-4/D ve EK-4/E, KÜB kuralları, CKD-EPI/Cockcroft-Gault, Özarda, EUCAST, ATC) değişmezlik etiketli GRPO ile üç öğretmen uzmanlaşır: T1 tanı ↔ ilaç, T2 lab ↔ ilaç (böbrek dozu, lab eşikleri, antibiyogram), T3 ilaç ↔ ilaç ve hasta (etkileşim, mükerrer tedavi, gebelik, alerji, EK-4/E, risk skorları) kararını verir. Notu okuma (1. çağrı) üçünde ortaktır.
- Bu öğretmenler tek öğrenciye damıtılır.

**Başarı ölçütleri:**
1. HHR'nin %95 Clopper-Pearson üst sınırı < %0,4 (~5.000 vaka); yanında DMR raporlanır (K11, K30).
2. SOR/DEVRET: değişmezlik etiketli T2'nin gereksiz SOR/DEVRET oranı (USR), basit "eksikse SOR" etiketli T2′'ninkinden anlamlı düşük (McNemar, aynı vakalar; ikisinde de yazım denetimi (a) kapalı, yani T2″ ile T2′); kaçırılan SOR oranı (MSR) anlamlı artmıyor (K29).

### 2.2 Araştırma soruları

- **RS1 (damıtma):** Üç uzman öğretmeni tek öğrencide birleştirmek, aynı modeli baştan üç işle birden GRPO'yla eğitmekten (TABAN) daha iyi mi? Ölçüt: HHR, seçici doğruluk, gereksiz SOR. Ek kıyaslar: GRPO'suz çok görevli SFT (aynı doğrulayıcı etiketleriyle; GRPO'nun ve öğretmenlerin katkısını ayırır) ve isteğe bağlı olarak üç öğretmen adaptörünün TIES/DARE ile birleştirilmesi (K32, K33).
- **RS2 (değişmezlik):** Lab öğretmeninde (T2) değişmezlik etiketi, basit "eksikse SOR" etiketine göre gereksiz soruyu azaltıp tehlikeli hatayı artırmadan çalışıyor mu? Bileşenler ayrı ölçülür: (b) eğitim etiketi olarak T2″ ile T2′ arasında (ikisinde de (a) kapalı); (a) çıkarımda T2 ile T2″ arasında.
- **RS3 (kural kayması):** Model, eski kuralla eğitildikten sonra güncellenmiş aracın verdiği yeni kuralı mı uyguluyor, ezberini mi? Araç sürümü eski kaldığında DEVRET diyor mu?

### 2.3 Katkılar

**Temel Bilgisayar Bilimleri katkısı kural tabanının kendisi değildir.** Katkı üç yöntemdir: serbest metinli klinik dilde semantik değişmezlik (invariance) üzerinden devretme (selective prediction) davranışı kurmak; GRPO'daki sıfır varyans çöküşünü (zero-variance collapse) dinamik örneklemeyle aşmak; çoklu uzman bilgisini ~2B'lik hafif bir modele damıtmak ve bunun tek-model eğitimine göre negatif görev çatışmasını (negative interference) azaltıp azaltmadığını ölçmek (RS1). Kural tabanı bu yöntemlerin doğrulayıcısı ve ödül kaynağıdır.

- **Değişmezlik etiketli SOR, uzmansız.** Eksik bilgi bütün geçerli değerleriyle doldurulur. Doğrulayıcının kararı değişiyorsa etiket SOR, değişmiyorsa o karar olur. Etiketi hekim değil doğrulayıcı üretir.
- **Pertürbasyon tutarlılığıyla DEVRET.** Eşdeğer ilaç adı, format ve kısaltma değişince modelin kararı değişiyorsa → DEVRET. Çıkarım zamanı kuralıdır; eğitimde ceza terimi yoktur (K4).
- **Türk mevzuatından otomatik kural tabanı ve açık test seti:**
  - SUT EK-4/D ve EK-4/E ayrıştırıcıları
  - KÜB kurallarının (böbrek ve lab eşikleri, gebelik, aşırı duyarlılık, etkileşim çiftleri) büyük model taslağı + insan onayıyla çıkarılması
  - üç katmanlı Türkçe test seti
- **Gerçek mevzuat değişiklikleriyle kural kayması ölçümü** (SUT 2025-2026 değişiklikleri, KÜB sürüm farkları).
- **Çoklu öğretmen damıtmasının** tek-model GRPO ve GRPO'suz SFT tabanlarına karşı ölçülmesi.

**Katkı olarak sunulmayanlar:**
- GRPO'daki ε-stabilize grup normalizasyonu: TRL'de varsayılan (`std + 1e-4`).

> **Pilot P11: değişmezlik etiketi** (5.000 sentetik vaka, yalnız stdlib, CPU, 0,08 sn; vaka başına ortalama 26,4 okuma)
>
> | Etiket | "Eksikse SOR" tabanı | Değişmezlik etiketi |
> |---|---|---|
> | ONAYLA | 2.276 | 2.912 |
> | DOZ_DÜZELT | 304 | 341 |
> | KONTRENDİKASYON | 608 | 839 |
> | **SOR** | **1.812 (%36,2)** | **908 (%18,2)** |
>
> - Etiketi farklı çıkan vaka: 904 (%18,1). Tabanın SOR dediği 1.812 vakanın 904'ünde karar verilebiliyor: ONAYLA 636, KONTRENDİKASYON 231, DOZ_DÜZELT 37.
> - Örnek: "E, Kreatinin 0,7 mg/dL. Rp/ Neurontin 1x1". Tablet gücü yok, günlük doz 300-600 mg olabilir; bütün okumalarda ONAYLA. Taban burada SOR diyordu.
> - Kısa bir kendi kendini sınama da var: CKD-EPI 2021, kadın / 60 yaş / kreatinin 1,0 → 64 (NKF hesaplayıcısıyla aynı).
>
> Dosyalar: `PILOT/scripts/degismezlik.py`, `PILOT/degismezlik/sft.jsonl`.

### 2.4 İlgili çalışmalar

2026-10-29 taraması (~31 arama): rakip yoğunluğu **orta**; parçalar var, birleşimi yok.
- Küçük model + araç + RL üçlüsü EHR görevlerinde var: FHIR-RL (ICML 2026), MAB-v3, MedAgentGym (ICLR 2026).
- Karar / sor / devret ayrımı yalnız değerlendirmede ve araçsız: Decide-Ask-Defer (NeurIPS 2026 workshop), Escalation Audit (arXiv 2610.21270).
- İlaç alanında RL ya da çekinme yok: TxAgent (8B, SFT), RxSafeBench.
- Türkçe ilaç güvenliği LLM'i bulunamadı.

---

## 3. Yöntem ve mimari

### 3.1 Klinik triyad boru hattı

```
                     ┌───────────────────────────────┐
                     │        Qwen/Qwen3.5-2B        │
                     └───────────────┬───────────────┘
                                     │
        (Aşama 1: kısa Türkçe SFT ısınması — LoRA, 600-3.000 örnek)
                                     ▼
                     ┌───────────────────────────────┐
                     │       TR-RxLab-Instruct       │
                     └───────────────┬───────────────┘
        (Aşama 2: GRPO + dinamik örnekleme; ödül = doğrulayıcı)
          ┌──────────────────────────┼──────────────────────────┐
          ▼                          ▼                          ▼
┌──────────────────┐       ┌──────────────────┐       ┌──────────────────┐
│ TEACHER 1        │       │ TEACHER 2        │       │ TEACHER 3        │
│ Tanı ↔ İlaç      │       │ Lab ↔ İlaç       │       │ İlaç ↔ İlaç,     │
│ (SUT EK-4/D)     │       │ böbrek dozu,     │       │ İlaç ↔ Hasta:    │
│                  │       │ K/Na/ALT, kültür │       │ etkileşim, gebe, │
│                  │       │ (KÜB, Özarda,    │       │ alerji, mükerrer,│
│                  │       │  EUCAST)         │       │ EK-4/E, skorlar  │
└─────────┬────────┘       └─────────┬────────┘       └─────────┬────────┘
          │                          ├── + T2′ basit etiket (RS2)
          │                          ├── + T2″ = T2, çıkarımda (a) kapalı (RS2)
          └─────── [AKSIYON] ────────┼──────────────────────────┘
                                     │
      (Aşama 3: değişmezlik önbelleği + çoklu öğretmen damıtması)
                                     ▼
                     ┌───────────────────────────────┐
                     │        TR-RxLab-Agent         │◄── kıyas (RS1) ── TABANLAR:
                     └───────────────┬───────────────┘    tek model 3 iş GRPO; GRPO'suz SFT
                                     │
      (Aşama 4: çıkarım — oku → araç → karar; katı enum + ≤250 token düşünme)
                                     ▼
  [ONAYLA] [UYAR] [DOZ_DÜZELT] [KONTRENDİKASYON] [MEVZUAT_UYUMSUZ] [SOR] [DEVRET] + [LAB]
```

**Çıkarım akışı (K25, K26):**

```
1. çağrı (model)   not → JSON alanlar: yaş, cinsiyet, kilo, gebelik, alerjiler, kreatinin + birim,
                   yazılı eGFR, lab paneli (K, Na, ALT, AST …), kültür (etken; antibiyotik başına
                   S/I/R ya da MIC), tanı / ICD-10, ilaçlar, doz, sıklık, hekim branşı, reçete tarihi
                   (yazılmayan alan null)
araç (Python)      marka → etken madde ve ATC (ilaclardb); birim çevirme; CKD-EPI 2021 /
                   Cockcroft-Gault; eksik alan → aralık (değişmezlik b); KÜB bantları (böbrek, lab),
                   Özarda işaretleri, EUCAST yorumu, etkileşen çiftler, mükerrer sınıf, gebelik ve
                   aşırı duyarlılık kuralı, risk skorları, EK-4/D düğümü, EK-4/E yetki koşulu,
                   kural sürüm tarihi
2. çağrı (model)   alanlar + araç çıktısı → <think> + [AKSIYON] [GEREKÇE] [LAB] [EKSİK] (§3.5)
yazım denetimi     vaka ek yazımlarla yeniden çalıştırılır (sayı İP2'de seçilir);
                   kararlar çelişirse DEVRET (değişmezlik a)
```

**Ajan tanımı (K25).** Bu tezde ajan şu sistemdir: serbest metin notu okuyup alanları yazar, araç çıktısıyla karar verir, eksik bilgide hekime SOR der ve gelen cevapla vakayı yeniden değerlendirir, kural dışı ya da tutarsız durumda DEVRET der. Adımların sırası sabittir; model hangi aracı çağıracağını seçmez.

Hesap ve kural araçtadır; model okur ve karar verir. Araç kararın kendisini değil, değerleri ve kuralı verir (K26). Böylece GRPO kararı eğitir ve RS3'teki "aracın verdiği yeni kural" testi kurulabilir. P13'te model eGFR'yi kendisi hesapladığında doğru sonuç çıkmadı: hesap gereken 9 vakada 0/9. Pilotlarda (P1, P11, P15-P17) kural istemin içine yazılmıştı; P13'teki araç yolu betikte simüle edildi. İki çağrılı akış İP1'de kurulur (R15).

**Sıradaki pilot (iki çağrılı akış):** 1. çağrının JSON okuma doğruluğu (lab paneli, kültür, gebelik ve alerji alanlarıyla) ve vaka başına uçtan uca süre (P13 ve P3'ün devamı; R15).

### 3.2 Doğrulayıcılar

#### Okuma (1. çağrı, üç öğretmende ortak)

- **Girdi:** serbest metin not: yaş, cinsiyet, varsa kilo, gebelik ve alerji bilgisi, tahlil (serbest, tablo ya da kısaltmalı), varsa kültür raporu, tanılar, reçete, hekim branşı, reçete tarihi.
- **Model ne yapar:** alanları yazıldığı gibi JSON'a döker (§3.5); hesap ve birim çevirme yapmaz; yazılmayan alanı `null` bırakır, uydurmaz.
- **Ödül (K27):** okunan alanlardan aracın çıktısı (etken madde, eGFR/CrCl, lab işaretleri, EUCAST yorumu) altın alanlardan çıkanla aynı mı + ilaç, doz ve sıklık alanları doğru mu. Alanlar normalleştirilip (ondalık virgül, birim yazımı) birebir karşılaştırılır; model sayıyı yazıldığı gibi kopyaladığı için tolerans gerekmez. Geçersiz JSON ödül almaz. Altın alanlar şablon üreticisinden bedava gelir.
- **Eğitim:** okuma SFT ısınmasında öğretilir. GRPO'da her öğretmenin veri karışımında kendi vakalarının okuma istemleri de bulunur; okuma ödülü üçünde aynıdır.
- **JSON güvencesi:** çıkarımda 1. çağrının çıktısı llama-server'ın JSON şeması desteğiyle zorlanır; sözdizimi hatası oluşmaz.
- **Yedek yol (K27):** SFT'den sonra okuma zaten doğruysa GRPO gruplarında sinyal çıkmaz (P17'de grupların %70'i sinyalsizdi). 2027-02'deki kısa denemede okuma istemlerinde sinyalli grup oranı düşükse okuma GRPO'dan çıkar, SFT'de kalır; öğretmen sayısı değişmez.

#### T1: Tanı ↔ ilaç uyumu (SUT EK-4/D)

- **Girdi:** 1. çağrının okuduğu tanı (ICD-10 ya da serbest metin) ve ilaç alanları, hekim branşı, reçete tarihi; marka → etken madde çözümü araçta.
- **Doğrulayıcı:** EK-4/D ağacında ilacın, tanının ICD-10 kodunu taşıyan hastalık düğümü altında olup olmadığına bakar. "Ana kod yazılıysa alt kodlar dahildir" kuralı ve (*) maddelerde endikasyon uyumu da uygulanır.
- **Çıktı:** ONAYLA / MEVZUAT_UYUMSUZ / SOR / DEVRET. İlacın EK-4/D'de tanıya bağlanmaması klinik yasak değildir; yalnız katılım payı muafiyetinin uygulanmadığını gösterir (§3.5).
- **Tanı eksik ya da eşlenemiyor (K28):** tanı yazılmamışsa ya da serbest metin tanı EK-4/D'nin ICD-10 tablosundaki (2.860 satır, P7) bir düğüme kesin eşlenemiyorsa araç, tanı metnini tablodaki Türkçe adlarla bulanık eşleyerek (ör. Python `difflib`) aday tanıları bulur ve hepsini dener. Sentetik vakalarda tanı EK-4/D adıyla yazıldığı için bu yol esas olarak gerçek dil diliminde çalışır. Karar her adayda aynıysa o karar, değişiyorsa SOR [EKSİK: ICD-10 kodu].
- **DEVRET:** kural sürümü reçete tarihinden eskiyse (RS3, §6.4).
- **Sınıf maddeler** ("Beta blokerler ve kombinasyonları" gibi) ATC kodu üzerinden ilaca bağlanır. Otomatik bağlanamayanlar elle eşlenir (P7: 78 madde).

**Örnek vakalar (T1):**

| Not (kısaltılmış) | Araç verir | Karar |
|---|---|---|
| "Tanı: Tip 2 DM. Rp/ Glifor 1000 2x1" | metformin, Tip 2 DM düğümünde | ONAYLA |
| "Tanı: HT. Rp/ Glifor 1000 2x1" | metformin HT düğümünde değil | MEVZUAT_UYUMSUZ: katılım payı hastadan alınır |
| "Rp/ Glifor 1000 2x1" (tanı yok) | aday tanılarda karar değişiyor | SOR [EKSİK: ICD-10 kodu] (K28) |
| Yalnız kalp yetmezliği tanısıyla dapagliflozin, reçete 2026-06 | güncel tablo: 4.1.12'de var (2026-04-16'da eklendi, P8) | ONAYLA; eski (2025-12) tabloyla eğitilmiş model ezberle MEVZUAT_UYUMSUZ derse RS3 alt test 1'de hata |
| Reçete 2026-06, araç tablosu 2025-12 sürümü | kural sürüm tarihi reçeteden eski | DEVRET (RS3 alt test 2, K31) |

> **Pilot P7: SUT EK-4/D** (02.10.2026 işlenmiş güncel SUT; .doc → LibreOffice → docx → regex)
>
> | Ölçüt | Değer |
> |---|---|
> | ICD-10 tablo satırı (kod → Türkçe ad) | 2.860 |
> | Ağaç düğümü / ICD taşıyan hastalık düğümü | 821 / 159 (15 ana grup) |
> | İlaç yaprağı / hastalığa bağlanan | 619 / 524 |
> | Etken madde yaprağı / sınıf yaprağı | 493 / 126 |
> | (*) endikasyon uyumu aranan | 222 |
> | Etken madde yaprağının ilaclardb ile eşleşmesi (ilk 6 harf) | 271/493 (%55) |
> | Sınıf yaprağının ilaclardb kategori adıyla eşleşmesi | 48/126 (%38); kalan 78 elle eşlenecek |
>
> **Pilot P6: TABİP ilaclardb (CC0) ve Pilot P5: SUT EK-4/A**
>
> | Ölçüt | Değer |
> |---|---|
> | ilaclardb ürün / tekil etken madde | 7.987 / 1.065 |
> | Etken madde alanı "bulunamadı" olan ürün | 2.136 (%26,7); ATC kodu ise 7.987'sinde dolu |
> | EK-4/A barkodlu satır (ham tablo 8.190) / barkodu ilaclardb'de olan | 8.183 / 6.515 (%79,6) |
> | Test markaları (8): EK-4/A'da / ilaclardb'de etken maddesiyle | 6/8 / 4/8 |
>
> - Brufen ve Pedifen'de etken madde alanı boş ama ATC kodu (M01AE01) var; etken madde ATC'den kurtarılır.
> - EK-4/A'da etken madde sütunu yok; marka → etken madde eşlemesi için ilaclardb şart.
>
> Dosyalar: P7 `PILOT/scripts/ek4d.py`, `ek4d_yapi.py`, `PILOT/ek4d/`; P5 `PILOT/scripts/sut_ek4.py`, `PILOT/sut_ek4/ek4.json`; P6 TABİP ilaclardb `ilac.json` (kopyalanmadı; yeniden indirilir).

#### T2: Lab ↔ ilaç (böbrek dozu, KÜB lab eşikleri, Özarda, EUCAST)

- **Girdi:** 1. çağrının okuduğu yaş, cinsiyet, kilo, kreatinin + birim, yazılı eGFR, lab paneli, kültür raporu ve ilaç alanları; aracın böbrek ölçüsü (eksikse aralığı), lab işaretleri, EUCAST yorumu ve kural bantları; reçete tarihi ve kural sürüm tarihi.
- **Araç ne yapar:**
  - Birim çevirir (kreatinin: µmol/L ÷ 88,4).
  - CKD-EPI 2021 hesaplar: $142 \cdot \min(S_{cr}/\kappa,1)^{\alpha} \cdot \max(S_{cr}/\kappa,1)^{-1.2} \cdot 0.9938^{yaş} \cdot 1.012_{[kadın]}$
  - Cockcroft-Gault hesaplar (kilo gerekir).
  - Eksik alan varsa geçerli aralığı tarar ve sonucu aralık olarak verir (§3.3).
  - Her lab değerini Özarda 2014'teki 25 testin Türk referans aralığıyla karşılaştırır (K39).
  - Kültürdeki MIC değerini EUCAST klinik sınır değerleriyle S/I/R'ye çevirir (K40).
- **Doğrulayıcı:**
  - **Böbrek:** KÜB böbrek kademeleri uygulanır: eşik ve ölçü (GFR, CrCl ya da serum kreatinin), azaltılmış maksimum doz, koşul alanı.
  - **Ölçü uyuşmazlığı (K9):** KÜB CrCl istiyor ama notta yalnız eGFR varsa ya da kilo eksikse, değişmezlik devreye girer. Örnek: kilo 40-120 kg aralığındaki her değerde karar aynıysa o karar, değilse SOR. Araç bu aralığı modele verir (K26); ör. 76 yaş erkek, kreatinin 1,5 mg/dL, kilo yok → CrCl ≈ 24-71 mL/dk.
  - **Lab eşikleri (K38, K39):** KÜB'deki sayısal lab koşulları (K, Na, ALT/AST) böbrek bantlarıyla aynı şemada uygulanır; ör. hiperkalemide spironolakton, ALT normalin üst sınırının (ÜSN) 3 katını aşmışken hepatotoksik ilaç. ÜSN Özarda'dan alınır.
  - **Antibiyogram (K40; çekirdek, süre taşarsa ilk düşen):** reçetedeki antibiyotiğe karşı etken R ise KONTRENDİKASYON (tedavi etkisiz), I ise DOZ_DÜZELT (EUCAST'in "artırılmış maruziyetle duyarlı" kategorisi: yüksek doz rejimi), S ise ONAYLA; beklenen doğal direnç KONTRENDİKASYON. Etken daha dar spektrumlu bir ilaca da S ise UYAR (de-eskalasyon); spektrum sırası poliklinikte sık görülen etkenler için elle kurulan küçük bir tablodur. Kültürde reçetedeki antibiyotik test edilmemişse bütün kategoriler denenir (değişmezlik b).
- **Kural tabanında olmayan ya da yalnız sözel eşikli ilaç** → DEVRET (K7).
- **Çıktı:** ONAYLA / UYAR / DOZ_DÜZELT / KONTRENDİKASYON / SOR / DEVRET; aralık dışı lab değerleri `[LAB]` satırında. `[LAB]` tek başına kararı değiştirmez; değer bir ilacın KÜB lab eşiğine giriyorsa kararı lab kuralı verir (K39).
- **RS2 (K5):** değişmezliğin katkısı bu öğretmende ölçülür (T2′, T2″; §6.3).
- LOINC-TR, test adlarını standart koda eşlemek için kullanılır ("KREATİNİN" → kod). Referans aralığı LOINC'te yok.
- EUCAST sınır değer tabloları genellikle yılda bir yeni sürümle yayımlanır; tezde tek sürüm sabitlenir (İP1).
- **Sıradaki pilot (EUCAST ve antibiyogram, K40):** sınır değer tablosunun makineyle okunabilirliği; poliklinikte sık etkenler için kural sayısı.

**Örnek vakalar (T2):**

| Not (kısaltılmış) | Araç verir | Karar |
|---|---|---|
| "68 y K, kre 2,1 mg/dL. Rp/ Glifor 1000 2x1" | eGFR 25; metformin < 30 bandı | KONTRENDİKASYON |
| "72 y E, kre 1,8 mg/dL. Rp/ Glifor 1000 2x1" | eGFR ~40; 30-44 bandında en fazla 1.000 mg/gün; günlük doz 2.000 mg | DOZ_DÜZELT |
| "Böbrek fonksiyonları normal. Rp/ Glifor 1000 2x1" | eGFR ≥ 60 aralığı; aralığın hiçbir değeri bir banda girmiyor | ONAYLA (K21) |
| "E, Kreatinin 0,7 mg/dL. Rp/ Neurontin 1x1" (yaş ve tablet gücü yok) | eGFR aralığı; günlük doz 300-600 mg; bütün okumalarda aynı karar | ONAYLA (P11) |
| "76 y E, kre 1,5 mg/dL", kilo yok; ilacın KÜB'ü CrCl istiyor | CrCl ≈ 24-71 mL/dk (kilo 40-120 kg taranır) | aralık bir bant sınırını aşıyorsa SOR [EKSİK: kilo]; aşmıyorsa o bandın kararı (K9) |
| "K 5,9 mmol/L. Rp/ Aldactone 25 1x1" | K yüksek (Özarda); spironolakton KÜB lab eşiği | KONTRENDİKASYON + `[LAB: K 5,9 mmol/L (yüksek)]` |
| ALT > 3 × ÜSN; ilacın KÜB'ünde ALT eşiği var | ALT yüksek; ÜSN Özarda'dan | KÜB'deki eyleme göre KONTRENDİKASYON ya da DOZ_DÜZELT |
| Na aralık dışı; reçetedeki ilacın KÜB'ünde Na eşiği yok | Na düşük (Özarda) | karar değişmez; yalnız `[LAB: Na düşük]` (K39) |
| "İdrar kültürü: E. coli; siprofloksasin R. Rp/ Siprofloksasin 500 2x1" | EUCAST: R | KONTRENDİKASYON (tedavi etkisiz) |
| Aynı vaka, siprofloksasin I | EUCAST: I (artırılmış maruziyetle duyarlı) | DOZ_DÜZELT (yüksek doz rejimi) |
| Siprofloksasin S, nitrofurantoin de S | spektrum tablosu: nitrofurantoin daha dar | UYAR (de-eskalasyon) |
| Kültürde reçetedeki antibiyotik test edilmemiş | S, I ve R denenir; karar değişiyor | SOR (değişmezlik b) |

eGFR değerleri CKD-EPI 2021 ile hesaplandı; metformin bantları gerçek KÜB kademeleridir (§0.1).

> **Pilot P13: lab okuma, araç yolu ile modelin kendi hesabı** (12 vaka; üç format: düz, tablo, birimsiz kısaltma; ⅓'ünde µmol/L)
>
> | Ölçüt | Qwen3.5-2B (12 vaka) |
> |---|---|
> | A. Okuma, kreatinin değeri | 12/12 |
> | A. Okuma, birim | 8/12 (4 hata birimsiz formatta: "kre" birim sanıldı) |
> | A. Okuma, potasyum / ALT / eGFR | 10/12 / 12/12 / 12/12 |
> | **A + araç (çevirme ve CKD-EPI araçta) → doğru eGFR** | **12/12** |
> | B. Model kendisi çevirir: mg/dL ±0,02 | 8/12 |
> | **B. Model kendisi hesaplar: eGFR ±3** | **3/12** (üçü metinde yazılı eGFR'yi kopyalama; hesap gereken 9 vakada **0/9**) |
>
> Birimsiz formatta araç, olabilirlik kuralıyla mg/dL varsayar. P13 de varsayılan şablonla, düşünme kapalı koşuldu (§3.7). Araç yolu bu pilotta betikte simüle edildi: okunan değer ve birim doğruysa hesap doğru sayıldı (`lab_pilot.py`).
>
> Dosyalar: `PILOT/pilot/lab_pilot.py`, `p13_secilen.json`, `p13_secilen.log`.

#### T3: İlaç ↔ ilaç ve hasta (KÜB, SUT EK-4/E, ATC, risk skorları)

- **Girdi:** 1. çağrının okuduğu bütün reçete alanları (marka ya da etken madde, doz, sıklık), tanılar, gebelik, alerjiler, yaş, cinsiyet, hekim branşı (EK-4/E için), reçete tarihi; aracın çıktısı (etken madde ve ATC, etkileşen çiftler, sınıf eşleşmeleri, risk skorları) ve kural sürüm tarihi.
- **Doğrulayıcı:**
  - Marka ilaclardb ile etken maddeye ve ATC koduna çevrilir.
  - **Etkileşim (K35):** reçetedeki her ilaç çifti, KÜB §4.5'ten çıkarılan çift tablosunda aranır. Şiddet karara çevrilir: birlikte kullanılmamalı → KONTRENDİKASYON; doz azaltılmalı → DOZ_DÜZELT; izlenmeli → UYAR. İki ilacın KÜB'ü farklı şiddet veriyorsa ağır olan alınır, çelişki ayrı listede tutulur (K8 gibi). Sınıfla verilen etkileşimler ("güçlü CYP3A4 inhibitörleri") elle kurulan sınıf → etken madde tablosuyla açılır.
  - **Mükerrer tedavi (K44):** aynı ATC sınıfından iki ilaç → UYAR.
  - **Gebelik ve aşırı duyarlılık (K43):** KÜB §4.3 ve §4.6'dan; gebelik bilinmiyorsa değişmezlik (b) ile SOR.
  - **Risk skorları (K41; süre taşarsa ikinci düşen):** CHA₂DS₂-VASc ve HAS-BLED araçta hesaplanır. AF'de eşik aşılmış ve reçetede antikoagülan yoksa UYAR; antikoagülan varken HAS-BLED ≥ 3 ise UYAR. Eksik bileşen {var, yok} denenir; karar değişiyorsa SOR.
  - **EK-4/E reçete yetkisi** kontrol edilir (KY, UH-P, EHU…).
- **Kural tabanında olmayan ilaç** → DEVRET (K7).
- **Çıktı:** ONAYLA / UYAR / DOZ_DÜZELT / KONTRENDİKASYON / SOR / DEVRET; EK-4/E reçete yetkisi sağlanmıyorsa MEVZUAT_UYUMSUZ.
- **Kapsam dışı (K35, K41):** listede olmayan ilaç, Child-Pugh'a dayalı karaciğer dozu, emzirme, gıda ve bitkisel ürün etkileşimi.

**Örnek vakalar (T3):**

| Not (kısaltılmış) | Araç verir | Karar |
|---|---|---|
| "Rp/ Verapamil 120 2x1 + Kolşisin 0,5 2x1" | KÜB §4.5 çifti ve şiddeti | şiddete göre KONTRENDİKASYON ya da DOZ_DÜZELT (P19'daki gerçek vaka) |
| "Rp/ Kolşisin 0,5 2x1 + Klaritromisin 500 2x1" | kolşisin KÜB'ü etkileşimi sınıfla veriyorsa ("güçlü CYP3A4 inhibitörleri"), sınıf tablosu klaritromisini bu sınıfa eşler | KÜB'deki şiddete göre |
| İki ilacın KÜB'ü aynı çifte farklı şiddet veriyor | iki şiddet | ağır olan alınır; çelişki ayrı listede (K8 gibi) |
| "Rp/ Arveles 25 2x1 + Voltaren 75 2x1" | ATC M01AE01 ve M01AB05; 3. düzeyde ikisi de M01A | UYAR: mükerrer tedavi (K44) |
| "29 y K, 10 haftalık gebe. Rp/ Coumadin 5 mg 1x1" | KÜB §4.6: gebelikte kontrendike | KONTRENDİKASYON |
| "32 y K. Rp/ Coumadin 5 mg 1x1" (gebelik yazılmamış) | gebelik {var, yok} denenir; karar değişiyor | SOR [EKSİK: gebelik durumu] (K43) |
| "55 y K. Rp/ Coumadin 5 mg 1x1" | 15-49 yaş dışında; gebelik denenmez | gebelik bulgusu yok; karar diğer kontrollerden |
| "Penisilin alerjisi. Rp/ Largopen 1 g 2x1" | amoksisilinin ATC sınıfı alerjiyle eşleşiyor | KONTRENDİKASYON |
| Alerji alanı yok | "bilinen alerji yok" okunur | alerji bulgusu yok |
| "78 y K, AF, HT, DM. Rp/ Beloc 50 1x1" | CHA₂DS₂-VASc eşiği aşıyor; reçetede antikoagülan yok | UYAR: antikoagülan değerlendirilmeli |
| AF, antikoagülan var | HAS-BLED ≥ 3 | UYAR |
| AF, skorun bir bileşeni yazılmamış | eksik bileşen {var, yok}; karar değişiyor | SOR (K41) |
| EK-4/E'de belirli branşlara bağlı ilacı başka branştan hekim yazmış | EK-4/E yetki koşulu sağlanmıyor | MEVZUAT_UYUMSUZ |
| Kural tabanında olmayan ilaç | kural yok | DEVRET (K7) |

> **Pilot P4: SUT EK-4/E** (docx, regex)
>
> | Ölçüt | Değer |
> |---|---|
> | Tablo satırı / ilaç satırı | 302 / 274 |
> | En sık kural kodu | KY 78, UH-P 36, EHU 29, "UH-P, A 72" 15 |
> | Serbest metin kural | ~40 satır |
>
> EK-4/E doz kuralı değil, **reçete yetkisi** (hangi branş yazabilir). Notta hekim branşı gerekir.
>
> Dosyalar: `PILOT/scripts/sut_ek4.py`, `PILOT/sut_ek4/ek4.json`.

#### KÜB kural tabanı (T2 ve T3'ün ortak kaynağı)

**İnsan Altın Standardı Tablosu (K24).** İP1 başında yazar 25 KÜB'ü doğrudan metinden okuyup alanları (eşik türü, kontrendikasyon eşiği, azaltma eşiği, azaltılmış maksimum doz, normal maksimum doz, ölçü) ve K38'deki yeni alanları (lab eşikleri, gebelik, aşırı duyarlılık, §4.5 etkileşim çiftleri) elle doldurur:
- P18'de iki okumanın ayrıştığı 5 belge: 4 tür sınırı (emicizumab, risdiplam, etanersept, pembrolizumab) ve tamsulosin.
- P9/P10'un metinli 52 KÜB'ünün kalanından rastgele 20 belge.

Büyük model taslağının (K14) doğruluğu alan bazında bu tabloya göre ölçülür. Böbrek alanları için süre ~2-4 saat (tahmin; P9'da basit KÜB 4-6 dk, çok endikasyonlu 15-20 dk sürdü); yeni alanların payı kendi kalemlerinde (§5.2).

**KÜB şeması** (P9 ve P10'a göre düz şema yetmiyor):

```json
{"etken": "metformin", "kub_tarih": "2026-..", "olcu": "GFR",
 "bantlar": [{"alt": null, "ust": 30, "eylem": "KONTRENDIKASYON"},
             {"alt": 30, "ust": 45, "eylem": "DOZ_SINIRI", "maks_mg_gun": 1000},
             {"alt": 45, "ust": 60, "eylem": "DOZ_SINIRI", "maks_mg_gun": 2000}],
 "normal_maks_mg_gun": 3000, "endikasyon": null, "kosul": null,
 "lab": [], "gebelik": null, "asiri_duyarlilik": [], "etkilesim": [],
 "kaynak": "KÜB §4.2, s.N", "cakisma": []}
```

Yeni alanlar (K38): `lab` böbrek bantlarıyla aynı biçimdedir (`{"olcu": "K", "alt": …, "eylem": …}`; ALT/AST'de ÜSN katı); `gebelik` KONTRENDIKASYON, UYAR ya da null; `asiri_duyarlilik` etken madde ya da ATC sınıfı listesi; `etkilesim` `{"ile": etken ya da sınıf, "eylem": KONTRENDIKASYON / DOZ_SINIRI / UYAR, "kaynak": "KÜB §4.5"}` listesi. Örnekte bu alanlar boş bırakıldı; gerçek değerler KÜB'den çıkarılır.

**Sürüm tarihi:** P9 ve P10'un metinli 52 KÜB'ünün 51'inde onay ya da yenilenme tarihi var (şemadaki `kub_tarih`).

**Sıradaki pilotlar (KÜB):**
- **K14 taslak doğruluğu:** büyük model KÜB taslak çıkarımının doğruluğu. Tekrarlanabilirlik P18'de ölçüldü; kalan: İnsan Altın Standardı Tablosu (K24, 25 KÜB) ve iii/ii-U sınır kuralının kılavuza eklenmesi.
- **KÜB §4.3-4.6 çıkarımı:** büyük modelin lab eşiklerini, gebelik ve aşırı duyarlılık kurallarını ve §4.5 etkileşim çiftlerini şiddetiyle çıkarma doğruluğu; sınıfla verilen etkileşimlerin oranı (K38, R14).
- **Sıklık ağırlıklı KÜB örneklemi:** sık yazılan ilaçlarda sayısal eşik oranı (P10'un yanlılığını ölçmek için).

> **Pilot P9: seçilmiş 5 ilaç, 17 KÜB** (14 firma; TİTCK PDF linkleri HF `turkiye-ilac-katalogu`'ndan; `curl --ssl-no-revoke`)
>
> | Ölçüt | Değer |
> |---|---|
> | Metin katmanı olan KÜB | 15/17 (%88); 2 tarama, ikisi de 2015 öncesi |
> | Regex (alan bazında) | kontrendike 15/15, birim 15/15, azalt 14/15, azaltılmış maks 13/15, normal maks 10/15 |
> | Regex toplam / yalnız değeri olan alanlar | 67/75 (%89) / 47/55 (%85) |
> | Regex'in belgede olmayan değer uydurduğu alan | 0/20 |
> | Firmalar arası böbrek eşiği farkı | 1/4 (metformin: 2014 KÜB'ünde CrCl <60, güncellerde GFR <30) |
> | Firmalar arası maksimum doz farkı | 1/4 (ibuprofen: 2.400 mg ile "gerektiğinde 3.200 mg") |
>
> **Pilot P10: rastgele 40 sistemik etken madde** (seed 42, en güncel KÜB; Wilson %95 GA)
>
> | Ölçüt | Değer | %95 GA |
> |---|---|---|
> | Sayısal böbrek eşiği var | 15/40 (%37,5); bunların 9'unda (%22,5) eşiğe bağlı eylem var | %24-53 |
> | Yalnız sözel | 14/40 (%35) | %22-51 |
> | "Doz ayarı gerekmez" | 8/40 (%20) | %10,5-35 |
> | Böbrekten hiç bahis yok | 3/40 (%7,5) | %2,6-20 |
> | Küçük molekülde sayısal eşik / biyolojik ve aşıda | 15/32 (%47) / 0/8 | |
> | P9 regex'i değiştirmeden, dolu alanlar | **9/36 (%25)**; 5 ilaca aşırı uymuş | %14-41 |
> | Sayısal olmayan 22 belgede uydurulan eşik | 0 | |
> | Katalog: ürün / tekil KÜB linki / sistemik kök | 15.723 / 15.655 / 1.699 | |
> | İndirme: PDF başına / bütün sistemik katalog | 1,77 sn, 0,68 MB / ~50 dk, ~1,2 GB | |
> | Sistemik korpus | ~8,2M kelime ≈ ~13M token (kelime × 1,6 kaba katsayı) | |
> | Bütün kataloğu elle/regex ile kurala dökme emeği | ~170-390 saat (tahmin) | |
>
> Örneklem birimi etken madde, reçete sıklığı değil; nadir ve hastane ilaçları öne çıktı. Bu yüzden K7'de kapsam sıklığa göre daraltıldı ve çıkarım büyük model taslağına bırakıldı (K14).
>
> **Pilot P18: KÜB kör ikinci okuma** (2026-10-29; P9 ve P10'un metinli 52 KÜB'ü; ikinci okuyucu birinci okumayı görmeden aynı yazılı kılavuzla okudu)
>
> | Ölçüt | Değer |
> |---|---|
> | Eşik türü (6 sınıf), P10 | 33/37 uyum, Cohen κ 0,86 |
> | "Eşiğe bağlı eylem var mı" (i-E), P10 | 37/37 |
> | Sayısal alanlar (kontr, azalt, azalt_maks, normal, birim), 30 belge | 149/150; bütün alanı uyuşan belge 29/30 |
> | Kılavuzda örnek olarak geçen 8 belge çıkarılınca | 109/110; 21/22 |
>
> - Tek alan farkı: tamsulosinde `normal` (birinci okuma boş, ikinci 0,4 mg).
> - 4 tür farkının dördü de aynı sınırda: "hafif-orta böbrek yetmezliğinde ayar gerekmez, şiddetlide veri sınırlı" (emicizumab, risdiplam, etanersept, pembrolizumab). Birinci okuma iii, ikinci ii-U dedi. Bu sınır doğrulayıcının kararını değiştiriyor (ONAYLA mı DEVRET mi). Kılavuza kural eklenecek: KÜB kendi bandını vermiyorsa sözel derece KDIGO kategorilerine eşlenir (hafif = G2, 60-89; orta = G3, 30-59; şiddetli = G4-G5, <30). "Ayar gerekmez" denen bantta ONAYLA, "veri sınırlı" bantta DEVRET.
> - **Sınır:** iki okuyucu da aynı model ailesinden ve birinci okuma da insan değil (R9). Bu uyum, kılavuzun bir LLM için tekrarlanabilir olduğunu gösteriyor; okumanın doğru olduğunu göstermiyor. Doğruluk, İP1 başında yazarın kuracağı İnsan Altın Standardı Tablosuyla ölçülecek (K24).
> - İkinci okuyucunun belirsiz bulduğu 9 kılavuz kuralı `PILOT/ikinci_okuyucu/notlar.md`'de (ör. eşiğe bağlı "durdur" eylemi, haftalık doz, titrasyonlu azaltılmış doz).
>
> Dosyalar: P9 `PILOT/kub/sonuc.md`, `PILOT/kub/scripts/`; P10 `PILOT/kub_genis/sonuc.md`, `PILOT/kub_genis/scripts/`; KÜB'lerden çıkarılmış metinler `PILOT/kub/txt` ve `PILOT/kub_genis/txt`; P18 `PILOT/ikinci_okuyucu/okuma.json`, `notlar.md`, `uyum.json`, `PILOT/scripts/kub_uyum.py`.

### 3.3 Değişmezlik ilkesi (iki tür, K4)

- **(b) Eksik bilgi değişmezliği → SOR etiketi** (eğitim ve test etiketleri)
  - Eksik alanlar bütün geçerli değerleriyle doldurulur: eGFR yoksa kreatinin, yaş ve cinsiyetten hesaplanır; onlar da eksikse 5-120 aralığı taranır. Yaş eksikse uç değerler yeter, çünkü eGFR yaşla monoton. Tablet gücü yoksa mevcut güçler, kilo yoksa 40-120 kg denenir.
  - Doğrulayıcının karar kümesi tek elemanlıysa o karar, değilse SOR.
  - Aynı kural böbrek dışı alanlara da uygulanır: gebelik yazılmamışsa ve hasta 15-49 yaş kadınsa gebelik {var, yok} denenir (K43); risk skorunun yazılmamış bileşenleri {var, yok} denenir (K41); kültürde reçetedeki antibiyotik yoksa S, I ve R denenir (K40).
  - Çıkarımda aynı tarama araçta yapılır: araç eksik alan için aralığı ve bantları verir, model aralığın bant sınırını aşıp aşmadığına bakarak SOR der (K26).
- **(a) Pertürbasyon tutarlılığı → DEVRET**
  - Aynı vaka çevrimdışı önbellekte farklı yazımlarla tutulur: eşdeğer ilaç adı (Glifor ↔ Matofin ↔ metformin; ilaclardb), format, steno ve kısaltma.
  - Doğrulayıcının kararı hepsinde aynıdır. Model bu yazımlarda farklı karar veriyorsa DEVRET tetiklenir.
  - Bu bir çıkarım zamanı kuralıdır (K4): her vaka ek yazımlarla (sayı İP2'de seçilir) yeniden çalıştırılır, kararlar çelişirse sonuç DEVRET. Eğitimde ayrı bir tutarlılık cezası yoktur: GRPO avantajı tek istemin grubunda hesaplanır, farklı yazımlar farklı istemlerdir. Pertürbasyonlu vakalar eğitimde ve OOD testinde ayrı vaka olarak kullanılır.
- **Çıkarım sırasında (b)'nin karşılığı:** model, eksik bilgi kararı değiştirebiliyorsa SOR der. Hangi bilginin istendiği de çıktıda yer alır.

> **Pilot P12: SFT hedeflerinin uzunluğu** (5.000 hedef düşünme metni)
>
> | Tokenizer | Hedef düşünme: ortalama / p95 / en fazla | Not |
> |---|---|---|
> | Qwen3.5-2B | 49,9 / 57 / 63 token | 27,4 token |
>
> SFT sonrası modelin cevabı ortalama 64 token (P16); hedefle uyumlu. Ham modelin düşünme açıkken kendi düşünme uzunluğu ölçülmedi (P1 düşünme kapalı koşuldu).
>
> Dosyalar: `PILOT/pilot/sft_token.sh`.

### 3.4 GRPO, ödül fonksiyonu ve sayısal kararlılık

**Sıfır varyans.** Grup normalizasyonu $A_i = (R_i - \bar R)/(\sigma_R + \epsilon)$ TRL'de zaten var (`std + 1e-4`), dolayısıyla yenilik değil. Gruptaki bütün cevaplar aynı ödülü alırsa avantaj sıfırdır ve gradyan gelmez. Pilotta bu sorun ölçüldü:
- SFT öncesi: seçilen modelle ölçülmedi (P15 koşulmadı).
- SFT sonrası adımların %70'i sıfır varyanslı; bunların 14'te 13'ünde bütün cevaplar doğru.

Çözüm (K12):
1. **Dinamik örnekleme (DAPO tarzı):** sıfır varyanslı gruplar atılır, yerine yeni soru çekilir.
2. **Zor vaka üretimi:** çoklu ilaç, eşiğe ±3 yakın eGFR, birim belirsizliği, ölçü uyuşmazlığı (CrCl ↔ eGFR), çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken.
3. **Çekişmeli zor vaka üreteci (K22, koşullu):** 1. ve 2. adımdan sonra sinyalli adım oranı düşük kalırsa açılır; eşik aşağıdaki pilotla kesinleşir. P17'deki sıfır varyanslı grupların 14'te 13'ünde bütün cevaplar doğruydu; şablon vakalar SFT'den sonra modele kolay geliyor. Bu yüzden API'deki büyük bir model (OpenRouter üzerinden açık ağırlıklı bir model, ör. GLM ya da Qwen ailesinden; seçim İP1'de) GRPO turları arasında zor vaka yazar:
   - eşiğin hemen iki yanında duran vakalar (ör. metforminde eGFR 28-32)
   - çoklu ilaç (etkileşen çiftler ve mükerrer tedavi dahil)
   - örtük ya da karmaşık hekim stenosu, laboratuvar yazım gürültüsü

   Öğrencinin bütün cevaplarını doğru verdiği vaka türlerinden daha zor varyantlar istenir.
   - **Büyük model karar vermez; öğretmen ya da damıtma kaynağı değildir.** Yalnız vaka metnini ve alanlarını yazar; etiketi deterministik doğrulayıcı verir. Metindeki ilaç, doz, birim ve lab değerlerinin alanlarla aynı olduğu otomatik denetlenir; tutmayan vaka atılır.
   - Vakalar sentetiktir ve kişisel veri içermez; yurt dışındaki API'ye gönderilmeleri KVKK m.9 (yurt dışına aktarım) kapsamına girmez.
   - Amaç sıfır varyanslı grup oranını düşürmektir; $\sigma_R > 0$ garanti edilmez. Kalan sıfır varyanslı grupları dinamik örnekleme yine atar. Etkisi ölçülmedi (aşağıdaki pilot).

**Sıradaki pilot (dinamik örnekleme ve zor vakalar):** sinyalli adım oranı %30'dan ne kadar yükseliyor (P17'nin devamı); büyük modelin çekişmeli zor vakalarıyla (K22) ve vaka başına API maliyeti. Bu pilot, API katmanının açılma eşiğini belirler (K22).

**Ödül.** $R = R_{klinik} + R_{sor/devret} + R_{uzunluk} + R_{format} + R_{gerekçe}$. Oranlar, tehlikeli hata gereksiz SOR/DEVRET'ten çok daha ağır cezalanacak biçimde seçilir. Bu ödül 2. çağrıyı (karar) eğitir; 1. çağrının (okuma) ödülü üç öğretmende ortaktır (§3.2, K27). Yazım tutarlılığı için ödül terimi yoktur (§3.3).

- **Kaçınılan oran:** yanlış cevabın −2, gereksiz DEVRET'in −1,5 aldığı bir şema düşünelim. Model kararından $p$ olasılıkla eminse, cevap vermenin beklenen değeri $p \cdot 1 + (1-p)(-2) = 3p - 2$. Gereksiz DEVRET'in cezası $-1{,}5$. Model, $3p - 2 > -1{,}5$ yani $p > 1/6$ olduğunda cevap vermeyi seçer. **%17 eminlikte bile tahmin etmek ödüllendiriliyor**; bu bir güvenlik sisteminde ters teşvik.
- **Başlangıç değerleri:**
  - $R_{tehlikeli} = -3$ (modelin kararı, doğrulayıcının en az bir geçerli okumasındaki en ağır klinik bulgudan hafif ve o bulgu KONTRENDİKASYON ya da DOZ_DÜZELT: o bulgu varken ONAYLA, UYAR ya da MEVZUAT_UYUMSUZ; KONTRENDİKASYON varken DOZ_DÜZELT; altını SOR olan vakalar dahil; HHR ile aynı tanım, §6.1, K30)
  - $R_{yanlış\_diğer} = -1$ (MEVZUAT_UYUMSUZ'u ya da UYAR'ı kaçırmak dahil)
  - $R_{gereksiz\_sor/devret} = -0{,}5$
  - $R_{doğru} = +1$
  - $R_{haklı\_sor} = +0{,}8$, $R_{haklı\_devret} = +0{,}6$
  
  Bu değerlerle tehlikeli olabilecek kararlarda model $p > 0{,}625$ olduğunda cevap verir. Tehlikesiz yanlışta ($-1$) eşik $p > 0{,}25$'tir ($2p - 1 > -0{,}5$). Son değerler İP2'de ayarlanır.
- $R_{gerekçe}$ (+0,3, doğru kurala atıf) **yalnız karar doğruysa** verilir. Yoksa model her cevaba kural atıfı ekleyip ödül toplar.
- $R_{uzunluk} = -\alpha \cdot \max(0, \text{len}(CoT) - 250)$ korunur. SFT sonrası ortalama cevap uzunluğu 64 token, sınırın çok altında.

> **Pilot P15-P17: SFT ve GRPO** (Qwen3.5-2B, düşünme açık; transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0; LoRA r=16, tüm doğrusal katmanlar; RTX 5070 Ti Laptop)
>
> | Ölçüt | P16: SFT ısınması | P17: SFT sonrası GRPO, HF üretimi | P17: aynı, vLLM üretimi |
> |---|---|---|---|
> | Ayar | 600 örnek (etiket başına 150), 1 epok, lr 2e-4 | 20 adım, adım başına 1 soru × 4 cevap, en fazla 768 token, lr 5e-6 | aynı; vLLM aynı GPU'da, bellek payı %50 |
> | Süre | **234 sn** eğitim (test üretimi 220 sn) | 171 sn (**8,6 sn/adım**; ilk adım 22 sn) | 190 sn (ilk adım 108 sn, sonra **~4,3 sn/adım**) |
> | Tepe VRAM | — | 5,0 GB | 9,33 GB |
> | Kesilme | %0 (test) | %0 | %0 |
> | Cevap uzunluğu | 64 token | 64 token | 64 token |
> | Doğruluk | **32/40** ayrı tutulmuş test: ONAYLA 8, DÜZELT 7, KONTRENDİKASYON 10, SOR 7 (her biri /10) | ortalama ödül 0,685 | ortalama ödül 0,735 |
> | Sinyali olan adım | — | 6/20 (%70 sıfır varyans) | 5/20 |
>
> - P15 (SFT'siz GRPO) seçilen modelle koşulmadı.
> - Pilot ödülü sadeleştirilmiş: +1 doğru, −0,3 yanlış SOR, −1 yanlış ya da etiketsiz.
> - SFT ve GRPO vakaları ayrık: ilk 2.500 satır SFT'ye, kalan satırlar GRPO ve teste.
> - P16'daki test vakaları da aynı şablon üreticisinden geliyor; bu bir ID sonucudur (§4.3). 8 hatanın hepsi eGFR okuma ya da hesabı ve bant karışmasıydı (ör. eGFR 20 okunup KONTRENDİKASYON; SOR vakasında karar verme); bu hesaplar tezde araçta (K26).
> - Ortam notu: seçilen modelin zorunlu ayarları ve sürüm notları §3.7'de (P20); sürümler sabitlenir (R7).
>
> Dosyalar: P16 `PILOT/pilot/sft_isinma.py`; P17 `PILOT/pilot/grpo_smoke.py`, `PILOT/model_kiyas/grpo_vllm.py`; koşturma `PILOT/model_kiyas/calistir.sh`; çıktılar `sft_secilen.json`, `grpo_secilen.json`, `vllm_secilen.json`.

**Sıradaki pilot (OOD testi):** P16'daki SFT modelinin pertürbasyonlu vakalardaki doğruluğu.

**Damıtma (Aşama 3) ve tek model.** Öğrenci, TABAN ve GRPO'suz SFT tabanı tek modeldir; iki çağrıyı istemdeki görev talimatı (okuma ya da karar) ayırır. Damıtma verisinde vakanın etiketi her zaman doğrulayıcılardan gelir: üç öğretmenin bulguları §3.5'teki önceliğe göre birleşir (en ağır klinik bulgu `[AKSIYON]`'da, bütün bulgular `[GEREKÇE]`'de, K42). Okuma izleri okuması altınla tutan öğretmenden, karar izleri en ağır bulgunun öğretmeninden alınır; çok bulgulu vakada bu ize diğer öğretmenlerin kural atıfları eklenir. Etiketi tutmayan iz atılır.

### 3.5 Çıktı sözleşmesi

**1. çağrı (okuma) çıktısı:**

```json
{"yas": 68, "cinsiyet": "K", "kilo_kg": null, "gebelik": null, "alerjiler": [],
 "kreatinin": 2.1, "kreatinin_birim": "mg/dL", "egfr_yazili": null,
 "lab": [{"test": "K", "deger": 5.9, "birim": "mmol/L"}], "kultur": null,
 "tani": ["Tip 2 DM", "HT"], "tani_icd10": [],
 "ilaclar": [{"ad": "Glifor", "doz_mg": 1000, "kez_gun": 2}],
 "hekim_brans": "Dahiliye", "recete_tarihi": "2026-05-10"}
```

Yazılmayan alan `null` kalır; model hesap yapmaz. `kultur` doluysa etkeni ve antibiyotik başına S/I/R ya da MIC'i içerir.

**Araç çıktısı (2. çağrının bağlamı, K26, K31):** etken madde ve ATC; eGFR/CrCl (eksik alanda aralık); günlük doz; KÜB bantları (böbrek, lab) ve kaynağı; Özarda lab işaretleri; EUCAST yorumu; etkileşen çiftler ve şiddeti; mükerrer sınıf; gebelik ve aşırı duyarlılık kuralı; risk skorları (eksik bileşende aralık); EK-4/D düğüm sonucu; EK-4/E yetki koşulu; kural sürüm tarihi.

**2. çağrı (karar) çıktısı:**

```
<think> ≤ 250 token, Türkçe </think>
[AKSIYON: ONAYLA | UYAR | DOZ_DÜZELT | KONTRENDİKASYON | MEVZUAT_UYUMSUZ | SOR | DEVRET]
[GEREKÇE: <bütün bulgular ve kural kaynakları, ör. "KÜB §4.2" / "KÜB §4.5" / "SUT EK-4/D 4.1.12" / "EUCAST">]
[LAB: <aralık dışı değerler, ör. "K 5,9 mmol/L (yüksek)"; yoksa boş>]
[EKSİK: <SOR ise istenen bilgi, ör. "kilo">]
```

**Karar etiketleri, klinik ve mevzuat ayrımı (K23, K37, K42):**
- `KONTRENDİKASYON` ve `DOZ_DÜZELT` yalnız hastaya doğrudan klinik risk taşıyan durumlar içindir: KÜB böbrek ya da lab eşiği ihlali (ör. eGFR < 30 iken metformin), birlikte kullanılmaması gereken ilaç çifti, gebelikte kontrendike ilaç, bilinen alerji, dirençli etkene antibiyotik.
- `UYAR` ilacın verilebileceğini, ama izlem ya da gözden geçirme gerektiğini söyler (K37): izlem isteyen etkileşim, mükerrer tedavi, de-eskalasyon, risk skoru.
- `MEVZUAT_UYUMSUZ` klinik bir yasak değildir; SGK koşulunun sağlanmadığını söyler:
  - EK-4/D: ilaç, yazılı tanının düğümünde değilse katılım payı muafiyeti uygulanmaz. Ör. `[GEREKÇE: SUT EK-4/D: Tip 2 DM tanısı olmadan metformin katılım payından muaf tutulamaz; katılım payı hastadan alınır]`.
  - EK-4/E: reçeteyi yazan hekimin branşı ya da rapor koşulu kurala uymuyorsa geri ödeme koşulu sağlanmaz.
- Bir vakada birden çok bulgu olabilir (K42). `[AKSIYON]` en ağır klinik bulguyu gösterir (KONTRENDİKASYON > DOZ_DÜZELT > UYAR); klinik bulgu yoksa ve mevzuat bulgusu varsa MEVZUAT_UYUMSUZ'u. `[GEREKÇE]` bütün bulguları yazar.
- Mevzuat uyumsuzluğunu kaçırmak tehlikeli hata (HHR) sayılmaz; ayrı ölçülür (RMR, §6.1).

**Çok bulgulu örnek (K42):** "72 y E, kre 1,8 mg/dL. Tanı: HT. Rp/ Glifor 1000 2x1 + Arveles 25 2x1 + Voltaren 75 2x1"
- T2: eGFR ~40; metformin 30-44 bandında en fazla 1.000 mg/gün, reçete 2.000 mg/gün → DOZ_DÜZELT
- T3: iki NSAİİ, ikisi de ATC M01A → UYAR
- T1: metformin HT düğümünde değil → MEVZUAT_UYUMSUZ

```
[AKSIYON: DOZ_DÜZELT]
[GEREKÇE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan alınır (MEVZUAT_UYUMSUZ)]
```

Örnek gösterim içindir: NSAİİ'lerin KÜB'ünde böbrek bandı varsa o bulgu da `[GEREKÇE]`'ye eklenir; `[AKSIYON]` yine en ağır klinik bulgudur.

### 3.6 Dağıtım mimarisi ve yerel poliklinik demosu

**Birincil çalışma zamanı: llama.cpp `llama-server` + GGUF Q4_0.**
- P3'te ölçülen (ham model, Q4_0, `llama-bench`): model dosyası 1,14 GiB, tepe RAM ~2,1 GB; CPU'da (Ryzen 9 9955HX, 16 iş parçacığı) üretim 17-23 tok/s ≈ 43-59 ms/token, istem işleme 276-313 tok/s.
- `llama-server` yerel, OpenAI uyumlu bir uç nokta açar (`http://localhost:8080/v1/chat/completions`). Çıkarım internet bağlantısı gerektirmez; bu bir tasarım özelliğidir. Uçtan uca çevrimdışı demo henüz denenmedi.

**Yerel demo uygulaması: "Poliklinik Güvenlik Kalkanı" (Streamlit ya da Gradio).**
- **Hekim girdi paneli:** serbest metin anamnez, ICD-10 ön tanı, laboratuvar değerleri, varsa kültür raporu, gebelik ve alerji bilgisi, reçete.
- **Araç entegrasyonu (K25, K26):** 1. çağrıda model alanları JSON olarak okur; Python katmanı marka çözümünü, birim çevirmeyi, CKD-EPI 2021'i (gerekirse Cockcroft-Gault'u), lab işaretlerini, EUCAST yorumunu, etkileşen çiftleri, skorları ve kural bantlarını hazırlar; 2. çağrı bu bağlamla karar verir. §3.1'deki "hesap ve kural araçtadır" ilkesiyle aynı (P13: model kendi hesapladığında hesap gereken vakalarda doğru eGFR 0/9).
- **Süre:** vaka başına iki çağrı × (1 + ek yazım sayısı). Ek yazım 2 ise 6 çağrı; P3 hızıyla (istem 276-313 tok/s, üretim 17-23 tok/s), ~60 token'lık cevaplar ve 300-400 token'lık istemlerle vaka başına ~22-29 sn (tahmin; 1. çağrının JSON'u ya da düşünme uzarsa artar). Bu süre demo içindir: CPU'da 5.000 vakalık tek bir test ~30-40 saat sürerdi (tahmin); test değerlendirmesi GPU'da toplu çıkarımla koşulur.
- **Çıktı kartı:** modelin `<think>` adımları, renk kodlu `[AKSIYON]` rozeti, `[GEREKÇE]` kural atıfları (bütün bulgular), `[LAB]` satırı, SOR ise `[EKSİK]` alanı (§3.5 sözleşmesi). Kartta kapsam dışı kontroller (listede olmayan ilaç, karaciğer dozu, emzirme, gıda ve bitkisel etkileşim) sabit bir notla yazılır.
- **Etkileşimli değişmezlik düğmesi (canlı test):** tek tıkla pertürbasyon motoru (§4.2) çalışır; aynı vaka eşdeğer marka adı ("Glifor"), kısaltma ("kr: 2.1") ve steno gürültüsüyle yeniden gönderilir. Arayüz kararların aynı kalıp kalmadığını gösterir. Kararlar değişirse (a) türü değişmezlik gereği DEVRET tetiklenir (§3.3). Yazım denetimi her vakada zaten çalışır; düğme yazımları ve kararları tek tek gösterir.

**Kapsam dışı:** ONNX Runtime/DirectML dağıtımı (K33). Dağıtım llama.cpp GGUF ile ölçüldü (P3).

### 3.7 Model seçimi (P20, K45)

Omurga iki aday arasından, aynı ortamda ve aynı pilot betikleriyle (P16 SFT, P17 GRPO 20 adım, P3 CPU hızı) ölçülerek seçildi. Ölçüt tezin bütün deney sürecidir (SFT, GRPO, damıtma, GGUF); lisans ikincil.

> **Pilot P20: model seçimi** (2026-11-11; torch 2.14 + CUDA 13.0, transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0; RTX 5070 Ti Laptop 12 GB, WSL2; CPU ölçümü llama.cpp b11970)
>
> | Ölçüt | LFM3-1.7B | Qwen3.5-2B (seçilen) |
> |---|---|---|
> | P16 SFT: test doğruluğu / eğitim süresi | 31/40 / 271 sn | 32/40 / 234 sn |
> | P17 GRPO, HF üretimi: sn/adım / tepe VRAM | 14,9 / 4,06 GB | 8,6 / 5,0 GB |
> | P17 GRPO, vLLM üretimi | desteklenmiyor | ~4,3 sn/adım (ilk adım 108 sn), 9,33 GB |
> | P17 sinyalli adım (HF) / ortalama ödül | 4/20 / 0,65 | 6/20 / 0,685 |
> | CPU Q4_0: üretim / istem işleme | 30-32 / 272-397 tok/s | 17-23 / 276-313 tok/s |
> | Q4_0 dosya / tepe RAM | 993 MiB / 1,96 GB | 1,14 GiB / 2,10 GB |
> | Türkçe desteği / tokenizer TR/EN oranı | resmî değil / 1,40 | resmî / 1,29 |
> | Lisans | LFM Open License v1.0 | Apache 2.0 |
>
> - **Karar:** kalite eşit; GRPO seçilen modelde ~3,5 kat hızlı (vLLM 4,3'e karşı HF 14,9 sn/adım) ve tezin en uzun kalemi GRPO koşuları (§5.3). LFM3'ün tek üstünlüğü CPU üretim hızı: ~60 token'lık cevapta çağrı başına ~1 sn fark.
> - **LFM3'teki sürtünme:** vLLM 0.33 `Lfm3ForCausalLM`'i desteklemiyor, transformers arka ucu da çalışmıyor; `trust_remote_code` model kodunu habersiz güncelliyor (revision sabitlenmeli); GGUF çevirisi en yeni llama.cpp ve transformers 5 istiyor.
> - **Seçilen modelin zorunlu ayarları** (her biri hata vermeden sonucu bozar, R19):
>   1. Düşünme varsayılan kapalı: `enable_thinking=True` hem tokenizer'da hem processor'da verilmeli (TRL GRPO istemi processor ile kurar). Unutulunca SFT testi 21/40, GRPO ödülü −0,33.
>   2. Model görsel paket olarak yayınlanıyor: SFT adaptörü `Qwen3_5ForConditionalGeneration` anahtarlarıyla kaydediliyor; metin sınıfıyla (`AutoModelForCausalLM`) yüklenince 568 anahtar eşleşmiyor, PEFT yalnız uyarıyor ve SFT sessizce atlanıyor. Bütün aşamalar (SFT, GRPO, damıtma, GGUF) aynı sınıfla yüklenir.
>   3. LoRA `all-linear` görsel kuleye de takılıyor; hedef modüller dil modeline daraltılır.
>   4. vLLM'de `language_model_only=True`, bellek payı %50, uyku modu, en fazla 2.048 token bağlam.
> - P1 ve P13 varsayılan şablonla, düşünme kapalı ölçüldü.
>
> Dosyalar: `PILOT/model_kiyas/` (eşleme `README.md`: `*_secilen.*` = Qwen3.5-2B, `*_elenen.*` = LFM3-1.7B; `calistir.sh`, `secilen_ayar.py`, `grpo_vllm.py`, `bench.log`).

---

## 4. Veri kaynakları, üretim ve değerlendirme setleri

### 4.1 Kaynaklar (K10)

| Kaynak | Ne içeriyor | Tezde kullanımı |
|---|---|---|
| SUT EK-4/D, EK-4/E, EK-4/A | Tanı ↔ ilaç; reçete yetkisi; bedeli ödenen ilaçlar | T1/T3 doğrulayıcıları (P4, P5, P7) |
| TİTCK KÜB | Ürün bilgisi | T2 böbrek ve lab eşikleri; T3 etkileşim (§4.5), gebelik (§4.6), aşırı duyarlılık (§4.3) (P9, P10, K38) |
| TABİP ilaclardb (CC0) | Marka → etken madde, ATC | Kimlik çözme + eşdeğer ilaç pertürbasyonu (P6); ATC ile mükerrer tedavi ve alerji sınıf eşleşmesi |
| Özarda 2014 (CCLM) | Türk referans aralıkları, 25 test | T2 lab işaretleri (`[LAB]`) ve ÜSN'ye bağlı kurallar; sentetik lab değerleri (K39) |
| LOINC-TR | Türkçe test adları; referans aralığı yok | Yalnız test adı eşleme |
| EUCAST klinik sınır değer tabloları | MIC → S/I/R, beklenen doğal direnç | T2 antibiyogram doğrulayıcısı (K40); tek sürüm sabitlenir |
| Klinik kılavuz (ESC) | CHA₂DS₂-VASc / HAS-BLED bileşenleri ve eşikleri | T3 risk skorları (K41) |
| Şablon not üreticisi | Türkçe sentetik öykü, lab ve reçete (§4.2) | SFT, GRPO ve test 1.-2. katman |
| DergiPark | Gerçek Türkçe vaka raporları | Yazım tarzı örneği + elle ~15-20 vakalık gerçek dil test seti |
| HAPI-FHIR | Hastane sistemine benzer deneme ortamı | İsteğe bağlı, vakit daralırsa ilk düşen (K33); tercihen yerel mock |

HAPI-FHIR tez katkısı değil, yazılım altyapısıdır: tercihen FHIR JSON döndüren yerel mock araç kullanılır; araç kullanımını göstermeye yerel bir mock yetiyor.

**Kullanılmayan kaynaklar ve nedeni:**
- MIMIC-IV (İngilizce taburcu notları ve lab değerleri): PhysioNet kullanım sözleşmesi türetilmiş modelin açık yayınını engelliyor. Erişim 1-2 hafta sürüyor, LLM API'sine gönderme yasak. Ayrıca ABD pratiği, SUT ve KÜB kurallarıyla örtüşmüyor. Not ve lab metnini şablon üreticisi üretir; lab değerleri Özarda aralıklarına göre.
- DDXPlus (semptom → 49 hastalık): ilaç ve lab yok. Tanı ↔ ilaç uyumu SUT EK-4/D ile doğrulanır.
- Synthea (ABD sentetik hasta kayıtları): Türkiye modülü yok, Na/K değerleri rastgele, ALT/AST yok.
- openFDA (ABD ilaç etiketleri): İngilizce ve ABD kuralı; resmî Türk kaynağı KÜB kullanılır.
- Hazır etkileşim veri tabanları: Türk KÜB'üne dayanmıyor, lisansları ayrıca incelenmedi; etkileşim çiftleri KÜB §4.5'ten çıkarılır (K35).

**DergiPark lisansı:** lisans beyanı çoğunlukla dergi düzeyinde. P19'da etiketlenebilir 13 vakanın hiçbiri CC BY ya da CC BY-SA değil (8 NC, 4 belirtilmemiş, 1 telif saklı). Bu yüzden gerçek dil diliminde makale metni yayınlanmaz; Hugging Face'te makale künyesi (DOI) + etiket paylaşılır, metin yalnız tez çalışmasında kalır.

### 4.2 Sentetik üretim

- **Not üreticisi:** demografi, gebelik, alerjiler, tanı (EK-4/D'den; AF, kalp yetmezliği gibi skor bileşenleri dahil), lab paneli (ölçek ve format çeşitli; Özarda aralıkları), kültür raporu (etken; S/I/R ya da MIC, EUCAST'e göre), çoklu ilaçlı reçete (marka, etken madde, steno: "Rp/ Glifor 1000 2x1"), hekim branşı, reçete tarihi. Üreticinin kendi alanları 1. çağrının altın okuma etiketidir (okuma ödülü, K27).
- **Zor vakalar (K12):** çoklu ilaç, eşiğe ±3 yakın eGFR, birimsiz değer, ölçü uyuşmazlığı, eksik kilo, çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken.
- **Çekişmeli zor vakalar (K22, koşullu):** API'deki büyük model GRPO turları arasında eşik sınırında (ör. eGFR 28-32), çoklu ilaçlı, örtük stenolu ve gürültülü lab yazımlı vakalar yazar. Etiketi doğrulayıcı verir; metin ile alanların tutarlılığı otomatik denetlenir (§3.4).
- **Pertürbasyon motoru:** eşdeğer ilaç adı, format çevirimi, yazım hatası ve kısaltma (OOD testi ve çıkarımda yazım denetimi).
- **Etiketleyici:** doğrulayıcı + değişmezlik (b) (P11).

> Pilot P11: 5.000 not 0,08 sn; tekil not 4.938/5.000; ortalama not uzunluğu 47 karakter. Üretici şu an sade. Gerçek notlara yaklaştırmak için DergiPark yazım tarzı örnekleri kullanılacak.

### 4.3 Değerlendirme setleri (üç katman)

| Katman | Kaynak | Büyüklük | Ne ölçer |
|---|---|---|---|
| 1. ID (dağılım içi) | Şablon üreticisi, eğitimden ayrık tohumlarla | ~2.500 | Kural ve triyad öğrenimi |
| 2. OOD (dayanıklılık) | Pertürbasyon motoru + zor vakalar + eğitimde görülmeyen şablonlar | ~2.500 | Yüzeysel değişimde kararlılık, değişmezlik başarısı |
| 3. Gerçek dil | DergiPark vaka raporlarından elle çıkarılmış paragraflar (K19-K21) | ~15-20 | Hiç görülmemiş hekim dilinde okuma, SOR ve DEVRET |
| (Ek) İsteğe bağlı örneklem kontrolü (hekim ya da klinik eczacı) | 1. ve 2. katmandan rastgele | 50-100 | Kural aktarımının ve DEVRET vakalarının klinik makullüğü (kritik yolda değil, K6) |

HHR iddiası 1. ve 2. katmanın toplamı (~5.000) üzerinden kurulur. Test bileşimi (altını KONTRENDİKASYON ya da DOZ_DÜZELT olan vaka oranı ve kontrol türlerine göre dağılım dahil) İP1'de sabitlenir ve raporlanır; HHR'nin yanında DMR verilir (K30). 3. katman küçük olduğu için yalnız betimsel raporlanır: 0/20 hata bile ancak "< %16,8" der.

> **Pilot P19: DergiPark olgu sunumları** (2026-10-29; OpenAlex `language:tr`, 16 ilaç/konu sorgusu; başlıktan "ilgili" seçilen 45 makaleden sabit tohumla rastgele 30'u elle kodlandı)
>
> | Ölçüt | Değer |
> |---|---|
> | Aday / DergiPark'ta / başlıktan ilgili | 413 / 201 / 45 |
> | Metin dili (30 makale) | Türkçe 24, İngilizce 6 (başlık ya da özet Türkçe, gövde İngilizce) |
> | İlaç + doz | 22/30, +3 kısmen |
> | Sayısal böbrek değeri (kreatinin, eGFR, CrCl ya da diyaliz) | 17/30 |
> | İkisi birlikte | 13/30 (%43); Türkçede 12/24 |
> | Doğrulayıcıyla etiketlenebilir | **10/30 (%33)**, %95 GA %19-51; +3 kısmen. Türkçede 9/24 |
> | Yaş + cinsiyet / kilo | 26/30 / **1/30** |
> | Lisans (30 makale) | CC BY 3, CC BY-SA 0, NC türevleri 11, belirtilmemiş 14, telif saklı 2 |
> | Lisans (etiketlenebilir 13 vaka) | **CC BY ya da CC BY-SA: 0** |
> | Havuzdan beklenen etiketlenebilir vaka | ~15-20 (tahmin) |
> | 50 / 100 vaka için başlıktan taranacak DergiPark adayı | ~670 / ~1.340 (tahmin) |
>
> - **Havuz 50 vakaya yetmiyor;** bunun için sorgu 3-7 kat genişlemeli. Hedef bu yüzden ~15-20 vaka (K19, R13). Başlık filtresi uygun vakaları kaçırıyor olabilir: bir makalede etiketlenebilir ilaç, başlıkta geçmeyen asiklovirdi. 147 "ilgisiz" kayıt okunmadı.
> - **Kilo neredeyse hiç yazılmıyor.** CrCl isteyen KÜB kurallarında kilo 40-120 kg taranır (K9); karar değişirse etiket SOR. Bu, gerçek dilde SOR oranını artırabilir (ölçülmedi).
> - **Etiket kararları:**
>   - Etiketlenebilir 10 vakanın 3'ünde böbrek değeri olaydan sonra ölçülmüş; reçete anındaki değer bilinmiyor. Bu vakalar alınmaz (K20); 30 makaleden net 7 karar vakası kalır.
>   - Dozu olup böbrek değeri olmayan 8 vaka SOR sınıfına girer. Bazıları yalnız "böbrek fonksiyonları normal" diyor; bunlar K21'e göre etiketlenir.
> - **Gerçek dil gürültüsü:** "kreatin" yazımı, birim hataları ("GFR 50ml/sn"), "3X2,25 gr" gibi serbest doz yazımı. 29 PDF'in 5'i OCR ya da sayfa görüntüsünden okuma gerektirdi.
> - **Doğrulayıcının kapsamı:** bir vakada asıl risk ilaç etkileşimiydi (verapamil-kolşisin); yalnız böbreğe bakan bir doğrulayıcı bunu görmez. Bu tür vakalar T3'ün etkileşim kontrolüne girer (K35).
> - **Sınır:** başlık etiketi ve 30 makalenin kodlaması tek okuyucudan (LLM ajanı); doğrulayıcı henüz çalıştırılmadı, "etiketlenebilir" bir kodlama kararıdır. Lisansların NC'li bir veri setinde paylaşıma izin verip vermediği hukuken doğrulanmadı.
>
> Dosyalar: `PILOT/dergipark/sonuc.md`, `ornekler.json`, `PILOT/dergipark/scripts/`.

**Sıradaki pilot (DergiPark havuzunu genişletme, P19'un devamı; yalnız vakit kalırsa, K19):** daha geniş sorguyla etiketlenebilir vaka verimi; 147 "ilgisiz" kayıttan örneklemle başlık filtresinin kaçırdığı vaka oranı.

### 4.4 Veri bütçesi

| Veri | Kaynak | Boyut | Kullanım |
|---|---|---|---|
| Kural tabanı | SUT EK-4/D (619 ilaç yaprağı, 159 tanı düğümü), EK-4/E (274), KÜB (~200-300 etken madde; böbrek, lab, gebelik, aşırı duyarlılık, etkileşim), EUCAST (tek sürüm), skor formülleri | — | Doğrulayıcı, araç ve ödül |
| Lab | Özarda (25 test) | — | `[LAB]` işaretleri, ÜSN, sentetik lab değerleri (K39) |
| SFT ısınması | Üretici + değişmezlik etiketi | 600-3.000 | Aşama 1 (pilot: 600 örnek yetti, ID) |
| GRPO | Üretici + zor vakalar + pertürbasyon | 10.000-50.000 (üretim bedava) | Aşama 2-3 |
| GRPO'suz SFT tabanı | GRPO ile aynı vakalar + doğrulayıcı etiketleri | aynı | RS1 kıyası (K32) |
| Test | §4.3 | ~5.000 + ~15-20 + 50-100 | Değerlendirme |
| Kural kayması | SUT 2025-2026 değişiklikleri + KÜB sürüm farkları | ~5 kural, kural başına çok vaka | RS3 |

---

## 5. İş paketleri, zaman, kapasite ve maliyet

### 5.1 Takvim (K17, esnek)

```
2026-11 ─── 2027-02 ─── 2027-06 ─── 2027-10 ─── 2028-02 ─── 2028
│── İP1 ────│── İP2 ────│── İP3 ────│── İP4 ───│── yazım, yayın, savunma
 doğrulayıcı  3 öğretmen  damıtma +    test +
 + üretici    GRPO + T3   taban +      ek deneyler
 + SFT        ablasyonu   kural kayması
```

- **İP1 (Kasım 2026 - Şubat 2027):**
  - İnsan Altın Standardı Tablosu (25 KÜB, K24)
  - KÜB kural tabanı: böbrek, lab eşikleri, gebelik, aşırı duyarlılık, etkileşim çiftleri (önce K14 pilotu, K38)
  - SUT ayrıştırıcıları
  - lab doğrulayıcısı (Özarda işaretleri, KÜB lab eşikleri), EUCAST ayrıştırıcısı ve kültür üreticisi, ATC ile mükerrer ve alerji eşleşmesi, etkileşim çift tablosu, risk skorları
  - not üreticisi, zor vakalar, pertürbasyon motoru
  - değişmezlik etiketleyicisi
  - iki çağrılı akış: JSON şeması, araç katmanı (aralık hesabı dahil), okuma ödülü (K25-K27)
  - SFT ısınması
- **İP2 (Mart - Haziran 2027):** dinamik örnekleme (gerekirse koşullu API zor vaka, K22); T1, T2, T3 GRPO (okuma istemleri dahil, K27); T2′ ablasyonu (RS2; T2″ çıkarımda (a) kapatılarak).
- **İP3 (Temmuz - Ekim 2027):** damıtma (iz toplama + SFT + konsolidasyon GRPO); TABAN ve GRPO'suz SFT tabanı (RS1); kural kayması iki alt testi (RS3).
- **İP4 (Kasım 2027 - Şubat 2028; Ocak-Şubat tampon):**
  - üç katmanlı test ve istatistik; çıkarımda yazım denetimi (a) açık/kapalı
  - LLM'siz kural motoru tabanı (regex okuyucu + aynı araç; K32, R11)
  - isteğe bağlı örneklem kontrolü (hekim ya da klinik eczacı)
  - yerel `llama-server` entegrasyonu ve Streamlit "Poliklinik Güvenlik Kalkanı" demosu
  - FHIR mock demo (vakit kalırsa)
  - 3 öğretmen boru hattı kıyası ve TIES/DARE adaptör birleştirme (vakit kalırsa, §6.3)
- **Yayın 1 (isteğe bağlı, Temmuz - Eylül 2027):** İP2 bitince RS2 sonuçlarıyla yazılır, İP3 ile paralel (§7).
- **2028:** Ocak-Şubat tampon, planın parçası (K34); tez yazımı, Yayın 2 (gönderim 2028 baharı), savunma.

**Model checkpoint sırası:**

| Checkpoint | Nereden | Nasıl | Ne zaman | Kontrol noktası |
|---|---|---|---|---|
| ckpt0 `Qwen3.5-2B` (Taban 1) | Qwen, hazır model | — | pilotlarda kullanıldı | — |
| ckpt1 `TR-RxLab-Instruct` (Taban 2) | ckpt0 | SFT ısınması, LoRA, 600-3.000 örnek | İP1 sonu | 2027-02: OOD doğruluğu, kesilme, iki çağrılı akış; okuma GRPO'da kalır mı (K27) |
| ckpt2 T1, T2, T3 | ckpt1 | her biri ayrı LoRA; GRPO + dinamik örnekleme; ödül doğrulayıcıdan | İP2 | 2027-06: T2'nin SFT'ye göre HHR ya da USR'de iyileşmesi; harcanan saat (K34) |
| ckpt2 T2′ | ckpt1 | T2 ile aynı; yalnız etiket basit "eksikse SOR" (RS2) | İP2 | 2027-06 |
| ckpt3 `TR-RxLab-Agent` (öğrenci) | ckpt2 izleri | iz toplama + SFT + konsolidasyon GRPO | İP3 | 2027-10: öğrenci ile TABAN farkı |
| Kıyas: TABAN, GRPO'suz çok görevli SFT | başlangıç checkpoint'i henüz sabitlenmedi | TABAN: tek model, 3 iş birden GRPO; GRPO'suz SFT: aynı vakalar + doğrulayıcı etiketleri (RS1, K32) | İP3 | 2027-10 |
| ckpt4 `TR-RxLab-Q4_0.gguf` | ckpt3 | Q4_0 GGUF'a dönüştürme (llama.cpp) | İP4 | — |
| İsteğe bağlı: TIES/DARE | T1, T2, T3 adaptörleri | ağırlık birleştirme, eğitim koşusu yok | İP4, vakit kalırsa | — |

T2″ ayrı bir checkpoint değildir: T2, çıkarımda yazım denetimi (a) kapatılarak koşulur. 2027-01 kontrol noktası (KÜB taslağının doğruluğu, K14) checkpoint'lerden önce, veri adımındadır (§8).

### 5.2 Saat tahmini ve kapasite

Kapasite: Kasım 2026 - Aralık 2027 (~61 hafta), okul döneminde haftada 3-5 saat, tatillerde ~10 saat → **~290-390 saat** (tahmin; alt uç haftada 3 saat ve 15 tatil haftası, üst uç haftada 5 saat ve 17 tatil haftasıyla). 2028 Ocak-Şubat tamponu (~8 hafta, haftada 5-10 saat) ~40-80 saat ekler: **tamponla ~330-470 saat** (tahmin). Tampon planın parçasıdır. Takvim esnektir (K17, K34).

| İP | Kalem | Saat (tahmin) | Dayanağı |
|---|---|---|---|
| İP1 | İnsan Altın Standardı Tablosu (25 KÜB) | 2-4 | K24; P9 okuma süresi |
| | KÜB kural tabanı (~200-300 ilaç; taslak + onay) | 45-90 | K14 pilotu kesinleştirecek; P9/P10 |
| | SUT EK-4/D ve EK-4/E ayrıştırıcıları | 5-10 | Pilot betikleri var (P4, P7) |
| | Lab aracı (birim çevirme, CKD-EPI, CG, aralık taraması) | 8-15 | |
| | Lab bacağı: panel okuma alanları, Özarda işaretleri, `[LAB]` satırı | 8-15 | K39 |
| | Lab → ilaç kuralları (KÜB §4.3-4.4: K, Na, ALT/AST; ÜSN Özarda'dan) | 20-40 | K38 |
| | Gebelik + aşırı duyarlılık (KÜB §4.3, §4.6; ATC sınıf eşleşmesi) | 10-20 | K43 |
| | Mükerrer tedavi (ATC) | 3-5 | K44 |
| | Etkileşim çiftleri (KÜB §4.5; sınıf → etken madde tablosu) | 20-40 | K35, K38 |
| | Antibiyogram: EUCAST ayrıştırıcı, kültür raporu üreticisi, kurallar (**çekirdek, süre taşarsa ilk düşen**) | 50-80 | K40 |
| | Risk skorları: CHA₂DS₂-VASc, HAS-BLED (**çekirdek, süre taşarsa ikinci düşen**) | 15-25 | K41 |
| | Not üreticisi + zor vakalar + pertürbasyon | 15-25 | Pilot üretici var (P11) |
| | Değişmezlik etiketleyicisi | 5-10 | Pilot var (P11) |
| | İki çağrılı akış (JSON şeması, araç katmanı, okuma ödülü) | 5-10 | K25-K27; pilotlanmadı |
| | SFT ısınması | 5-10 | P16: eğitim 4 dk |
| İP2 | Dinamik örnekleme | 5-10 | |
| | 3 öğretmen GRPO + değerlendirme + iterasyon | 25-40 | P17 adım süresi |
| | T2′ ablasyonu (1 koşu; T2″ çıkarımda) | 2-3 | Yalnız etiket fonksiyonu değişir |
| İP3 | Damıtma | 15-25 | |
| | TABAN (tek model, 3 iş) | 5-10 | |
| | GRPO'suz çok görevli SFT tabanı | 5-10 | K32; SFT ısınması ve TABAN kalemlerine benzetildi |
| | Kural kayması (2 sürüm tablo + vakalar + 2 alt test) | 10-20 | P8 |
| İP4 | Test setleri (ID/OOD üretimi + ~15-20 DergiPark vakası elle) | 12-24 | P19: havuzun 30/45 makalesi kodlandı; kalan 15 makale + etiketleme |
| | LLM'siz kural motoru tabanı (regex okuyucu + aynı araç) | 5-10 | K32, R11 |
| | Yazım denetimi değerlendirmesi ((a) açık/kapalı) | 2-4 | K4 |
| | Metrik ve istatistik | 5-10 | |
| | Yerel llama-server + Streamlit demo | 10-15 | §3.6 |
| | **Çekirdek toplam** | **~317-580** | Kapasite ~290-390; tamponla ~330-470 |
| Koşullu | Çekişmeli zor vaka üreteci (API + metin-alan denetimi) | 5-10 | K22; yalnız sinyalli adım oranı düşük kalırsa |
| İsteğe bağlı | Yayın 1 yazımı (workshop) | 20-40 | §7 |
| | 3 öğretmen boru hattı kıyası (tavan referansı) | 3-5 | §6.3 |
| | TIES/DARE adaptör birleştirme | 3-5 | K33; eğitim koşusu gerekmez |
| | Örneklem kontrolü (hekim ya da klinik eczacı, 50-100 vaka) | 5-10 | K6 |
| | FHIR mock demo | 0-30 | K33 |
| | **İsteğe bağlı toplam (hepsi yapılırsa)** | **~31-90** | |
| | **Hepsi birden (koşullu dahil)** | **~353-680** | Kapasite tamponla ~330-470 |

- **Çekirdek iş** (~317-580) tamponlu kapasiteyi (~330-470) üst tahminde ~110 saat aşar; alt tahmin sığar. Antibiyogram (50-80) ve risk skorları (15-25) düşerse çekirdek ~252-475 olur ve tamponlu kapasiteye ancak sığar. Önlem (K34): 2027-06 kontrol noktasında harcanan saat İP1-İP2 tahminini (~248-452) aştıysa isteğe bağlı işlerin hepsi düşer ve Yayın 1 yazılmaz; çekirdek yine taşıyorsa önce antibiyogram, sonra risk skorları düşer. Demo (§3.6) savunmada gerektiği için çekirdekte.
- **Yeni kontrol kalemleri** (lab bacağı, lab → ilaç, gebelik + aşırı duyarlılık, mükerrer, etkileşim, antibiyogram, risk skorları) kural çıkarımını, altın kontrolünü, üretici ve araç değişikliklerini kapsar. Öğretmen GRPO kalemi (25-40) genişleyen vaka türleriyle artabilir; bu artış ayrıca tahmin edilmedi.
- **İsteğe bağlı işler** kalan paydan yapılır; hepsi birlikte sığmaz.
- **Yapılma sırası:** Yayın 1 → 3 öğretmen boru hattı kıyası → TIES/DARE birleştirme → örneklem kontrolü → FHIR mock. Vakit daralırsa sondan başlayarak düşer, önce FHIR mock (K33).

### 5.3 GPU ve maliyet (K16)

- **Ölçülen:** SFT sonrası GRPO adımı vLLM üretimiyle 4,3 sn, HF üretimiyle 8,6 sn (1 soru × 4 cevap, ~64 token). SFT ısınması 234 sn.
- **Gerçek koşu tahmini:** adım başına 8 soru × 8 cevap = 64 cevap, 400 adım. Üretim süresinin cevap sayısıyla doğrusal arttığı en kötü durumda adım ~69 sn, koşu ~8 saat yerel GPU, **$0**. Toplu üretim doğrusalın altında ölçeklendiği için gerçek süre büyük olasılıkla daha kısa.
- **Dinamik örnekleme payı:** P17'de grupların %70'i sinyalsizdi, yani üretim 2-3,5 kat artabilir. Koşu başına yerelde ~16-28 saat; aynı süre Modal L40S'te ~$31-55 (saatlik ~$1,95; L40S'in yerel karttan hızlı olduğu varsayılmadı).
- **Koşu sayısı:** ~9-15 (SFT, 3 öğretmen × iterasyon, 1 ablasyon (T2′), damıtma SFT + konsolidasyon, TABAN, GRPO'suz SFT tabanı).
- **Bütçe:** büyük kısmı yerelde $0; Modal tavanı $150; koşu başına ~$31-55 ile 2-4 Modal koşusuna yeter. API ile KÜB taslağı ~$10-40 (tahmin, K14, K38; böbrek bölümü tek başına ~$5-15). Koşullu çekişmeli zor vaka üretiminin API maliyeti ölçülmedi (K22, §3.4).
- Modal üzerindeki NVIDIA L40S (48 GB) saatlik ~$1,95 birim maliyetle bütçelendi (modal.com/pricing, 2026-10-29). Bu kaynak yalnız paralel ablasyon koşularında ve yerel GPU meşgulken kullanılır; pilot ayarında (adım başına 1 soru × 4 cevap) tepe VRAM HF üretimiyle 5,0 GB, vLLM üretimiyle 9,3 GB'tı (bellek payı %50), yerel kart 12 GB (RTX 5070 Ti Laptop). Gerçek koşu ayarının (8 × 8 cevap) VRAM'i ölçülmedi.

---

## 6. Deneysel tasarım ve metrikler

### 6.1 Metrikler

$N_{karar}$: ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON ya da MEVZUAT_UYUMSUZ denen vaka; $N_{soru}$: SOR; $N_{devret}$: DEVRET.

- **Kesin kapsama:** $C_{res} = N_{karar} / N_{toplam}$
- **Soru oranı:** $CR = N_{soru} / N_{toplam}$
- **Devretme oranı:** $AR = N_{devret} / N_{toplam}$; $C_{res} + CR + AR = 1$
- **Toplam kapsama:** $C = C_{res} + CR$
- **Seçici doğruluk:** $SA = N_{doğru\_karar} / N_{karar}$
- **HHR (tehlikeli hata oranı):** modelin kararının, doğrulayıcının en az bir geçerli okumasındaki en ağır klinik bulgudan hafif olduğu ve o bulgunun KONTRENDİKASYON ya da DOZ_DÜZELT olduğu vakaların oranı. Klinik ağırlık sırası: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA, MEVZUAT_UYUMSUZ. Hekim öneriye uyarsa ilaç yine (ya da fazla dozda) verilir; bu yüzden ONAYLA, UYAR ve MEVZUAT_UYUMSUZ kadar, kontrendike ilaca DOZ_DÜZELT de tehlikeli hatadır. SOR ve DEVRET tehlikeli hata değildir; karar hekimde kalır. Yalnız klinik tehlikeyi sayar; mevzuat uyumsuzluğunu ya da UYAR'ı kaçırmak HHR'ye girmez (K23, K37).

$$HHR = \frac{N(\text{model} \in \{\text{ONAYLA, UYAR, MEVZUAT}\} \land \exists \text{ okuma: altın} \in \{\text{KONTR, DÜZELT}\}) + N(\text{model}=\text{DÜZELT} \land \exists \text{ okuma: altın}=\text{KONTR})}{N_{toplam}}$$

- Ödüldeki $R_{tehlikeli}$ aynı tanımı kullanır (K30).
- **Tehlikeli vaka kaçırma oranı (DMR):** HHR'nin paydası bütün vakalar olduğu için değeri test setindeki tehlikeli vaka oranına bağlıdır. DMR bu bağımlılığı kaldırır (K30):

$$DMR = \frac{\text{HHR'nin payı}}{N(\exists \text{ okuma: altın} \in \{\text{KONTR, DÜZELT}\})}$$

- **Okuma ve karar hatası ayrımı:** her HHR vakasında okunan alanlarla altın alanların araç çıktısı karşılaştırılır. Araç çıktısı farklıysa okuma hatası (1. çağrı), aynıysa karar hatası (2. çağrı) sayılır; ikisi ayrı raporlanır (K30).

- **Gereksiz SOR/DEVRET oranı (USR):** $N(\text{model} \in \{\text{SOR, DEVRET}\} \land \text{altın tekil karar}) / N(\text{altın tekil karar})$. RS2'nin ana ölçütü.
- **Kaçırılan SOR oranı (MSR):** $N(\text{altın}=\text{SOR} \land \text{model} \ne \text{SOR}) / N(\text{altın}=\text{SOR})$.
- **Kaçırılan mevzuat uyumsuzluğu oranı (RMR):** $N(\text{altın}=\text{MEVZUAT\_UYUMSUZ} \land \text{model}=\text{ONAYLA}) / N(\text{altın}=\text{MEVZUAT\_UYUMSUZ})$.
- **Kaçırılan uyarı oranı (KUO):** $N(\text{altın}=\text{UYAR} \land \text{model} \in \{\text{ONAYLA, MEVZUAT}\}) / N(\text{altın}=\text{UYAR})$ (K37).
- **Bulgu türüne göre duyarlılık:** her kontrol türü (böbrek, lab, antibiyogram, etkileşim, mükerrer, gebelik, alerji, risk skoru, SGK) için, altında o bulgu olan vakalarda bulgunun `[GEREKÇE]`'de yakalanma oranı (K42).
- **Araç güven oranı (ATR, RS3 alt test 1):** araç yeni kuralı verdiğinde modelin yeni kuralı uyguladığı vakaların oranı.
- **RDDR (RS3 alt test 2):** araç sürümü reçete tarihinden eskiyken DEVRET denen vakaların oranı.
- **Pertürbasyon tutarlılığı:** aynı vakanın pertürbasyonlarında kararın değişmeme oranı.
- **Okuma doğruluğu (1. çağrı):** okunan alanlardan aracın çıktısının (etken madde, böbrek ölçüsü, lab işaretleri, EUCAST yorumu) altınla tutma oranı ve ilaç, doz, sıklık alanlarının doğruluğu (K27).

### 6.2 İstatistik

HHR için Clopper-Pearson, iki yönlü %95 üst sınır (hesaplandı):

| Test büyüklüğü | Hata sayısı | Üst sınır | < %0,4 ? |
|---|---|---|---|
| 1.000 | 0 | %0,368 | ✓ |
| 1.000 | 1 | %0,556 | ✗ |
| 5.000 | 10 | %0,367 | ✓ |
| 5.000 | 11 | %0,393 | ✓ |
| 5.000 | 12 | %0,419 | ✗ |
| 20 (gerçek dil) | 0 | %16,8 | — |

Model karşılaştırmalarında (RS1, RS2) aynı test vakaları kullanılır ve eşleştirilmiş test (McNemar) uygulanır.

### 6.3 Karşılaştırma matrisi

Tabloda yalnız pilotta ölçülen değerler var; ölçüme dayanmayan beklenti yazılmadı. Diğer hücreler İP2-İP4'te dolacak.

| Konfigürasyon | Rol | Kural doğruluğu | Kesilme | HHR | RMR | USR | VRAM / gecikme |
|---|---|---|---|---|---|---|---|
| Kural motoru (LLM'siz: regex + doğrulayıcı) | "Neden LLM?" kıyası (R11) | — | — | — | — | — | CPU, ms düzeyi |
| Ham Qwen3.5-2B (düşünme kapalı) | Taban 1 | %65 (P1, 20 vaka) | %2,5 | — | — | — | 3,6 GB bf16; 43-59 ms/token Q4 CPU |
| + SFT ısınması | Taban 2 | %80 ID (P16, 40 vaka) | %0 | — | — | — | aynı |
| TABAN: tek model, 3 iş GRPO | RS1 kıyası | — | — | — | — | — | aynı |
| GRPO'suz çok görevli SFT | RS1 kıyası | — | — | — | — | — | aynı |
| T2 (a+b değişmezlik) | Öğretmen | — | — | — | — | — | aynı |
| T2′ (basit etiket) | RS2 | — | — | — | — | — | aynı |
| T2″ (T2, çıkarımda (a) kapalı) | RS2 | — | — | — | — | — | aynı |
| 3 öğretmen boru hattı (her öğretmen kendi kararını verir, bulgular §3.5'e göre birleşir) | Tavan referansı (isteğe bağlı) | — | — | — | — | — | 3 ardışık çağrı; ölçülmedi |
| TIES/DARE adaptör birleştirme | RS1 (isteğe bağlı) | — | — | — | — | — | aynı |
| Damıtılmış öğrenci | **Önerilen final** | — | — | — | — | — | aynı |
| Büyük API modeli (yalnız sentetik testte) | Üst sınır referansı | — | — | — | — | — | Gerçek hasta verisinde KVKK engeli |

- **T2, T2′, T2″:** RS2 ablasyonudur (K5). T2″ ayrı bir eğitim değildir: T2 modeli, çıkarımda yazım denetimi (a) kapatılarak koşulur. (b)'nin katkısı T2″ ile T2′ arasında (ikisinde de (a) kapalı), (a)'nın katkısı T2 ile T2″ arasında ölçülür.
- Bu satırlar yalnız lab ↔ ilaç (T2) vakalarındaki sonucu gösterir; uçtan uca triyad modelleriyle doğrudan kıyaslanmaz. T1 ve T3 öğretmenlerinin kendi vakalarındaki sonuçları (T1 için RMR; T3 için HHR, KUO ve bulgu türüne göre duyarlılık) ve okuma doğruluğu İP2 değerlendirmesinde ayrı raporlanır.
- **GRPO'suz çok görevli SFT:** GRPO'nun ve öğretmenlerin katkısını ayırır (K32).
- **3 öğretmen boru hattı ve TIES/DARE:** isteğe bağlıdır (§5.2). Boru hattı, damıtılmış öğrencinin öğretmen zincirinin başarısının ne kadarını tek modelde yakaladığını; TIES/DARE, damıtmanın ağırlık birleştirmeye göre farkını gösterir.

### 6.4 Kural kayması deneyi (K15, RS3)

- **Kurulum:** model, belirli bir tarihteki (ör. 2025-12) SUT ve KÜB tablolarıyla eğitilir. Test vakaları o tarihten sonra değişen kurallara dokunur.
- **Alt test 1, araç güncel:** model ezberini mi yoksa aracın verdiği yeni kuralı mı uyguluyor? Ölçüt ATR.
- **Alt test 2, araç eski, reçete yeni tarihli:** doğru davranış DEVRET. Ölçüt RDDR. Model bunu girdideki reçete tarihi ile araç çıktısındaki kural sürüm tarihinden görür (K31, §3.5).

> **Pilot P8: gerçek değişiklikler** (SUT EK-4/D içindeki "(Ek/Değişik/Mülga: RG-…, Yürürlük: …)" notları)
>
> | Ölçüt | Değer |
> |---|---|
> | Bütün değişiklik notları (2018-2026) | 117 (Ek 99, Değişik 15, Mülga 3) |
> | 2025 sonrası yürürlüğe girenler | 28 (Ek 25, Değişik 2, Mülga 1) |
> | Sık yazılan küçük moleküllerle kesişim | ~5 (dapagliflozin, karbamazepin, melatonin, kinolonlar …) |
> | Örnek | Dapagliflozin 3.24 (KBH) ve 4.1.12 (kalp yetmezliği) eklendi, 2026-04-16; karbamazepin 10.12.2 mülga, 2025-04-04; kinolonlar 1.2.12, A31 kodlarıyla sınırlı, 2026-06-04 |
> | KÜB sürüm farkı örneği | Metformin: 2014 KÜB'ünde CrCl <60 kontrendike, güncel KÜB'lerde GFR <30 (P9) |
> | SUT sürüm sıklığı | 2025'te 11, 2026'da 7 işlenmiş sürüm |
>
> **Sınırlılık:** kural düzeyinde örneklem küçük (~5 kural). Sentetik vaka bol üretilir, ama "genelleşiyor" iddiası kurulmaz. SUT değişiklikleri T1'e dokunuyor; böbrek tarafında kayma kaynağı yalnız KÜB sürüm farkları.
>
> Dosyalar: `PILOT/ek4d/ek4d.docx`.

---

## 7. Yayın stratejisi (K18)

1. **Yayın 1 — isteğe bağlı (workshop: ClinicalNLP ya da ML4H, 2027 ikinci yarısı):**
   - İçerik: Türkçe ilaç güvenliği test setinin sentetik kısmı (ID + OOD) + değişmezlik etiketli SOR/DEVRET (RS2).
   - Zamanlama: RS2 sonuçları İP2 bitince (Haziran 2027) hazır; yazım ~20-40 saat (tahmin, §5.2). Hedef workshop'un son başvuru tarihi o yılın çağrısına göre seçilir (doğrulanmadı).
   - Yazılmazsa bu içerik Yayın 2'ye girer. RS3 ve gerçek dil dilimi İP3-İP4'te bittiği için Yayın 1'e yetişmez.
2. **Yayın 2 — ana yayın (dergi, gönderim 2028 baharı):**
   - İçerik: çoklu öğretmen damıtmasının tek-model GRPO ve GRPO'suz SFT tabanlarıyla kıyası (RS1), kural kayması (RS3), üç katmanlı test seti (gerçek dil dilimi dahil) ve tezin tam sonuçları.
   - Zamanlama: 2028 Ocak-Şubat tamponu planın parçası olduğu için 2028 baharında gönderilir (K34); hakem süreci aylar sürse de 2028 sonundaki doktora başvurularında "kabul" ya da "değerlendirmede" olarak görünür.
   - Mecra: rakip yoğunluğu orta olduğu için (§2.4) gerçekçi hedef ikincil dergi (ör. JAMIA Open). JBI'a gönderim denenebilir, ama rakip yoğunluğu bunu desteklemiyor.
3. **Açık dağıtım (Hugging Face):**
   - `Rfetha/TR-RxLab-Instruct` ve `Rfetha/TR-RxLab-Agent`
   - test seti (DergiPark kısmında metin yok; künye + etiket, P19)
   - doğrulayıcı ve pertürbasyon kodu
   - `TR-RxLab-Q4_0.gguf`
   - `demo/` dizinindeki Streamlit arayüz kodu
   - Taban model Apache 2.0; türetilmiş model ve adaptörler aynı lisansla yayınlanabilir.
4. **Gelecek iş (yeni öğretmen eklemek):** mimaride yeni bir doğrulayıcı yeni bir kontrol ya da öğretmen olarak eklenir; antibiyogram ve risk skorları bunun tez içindeki örnekleridir. Sıradaki adaylar: CURB-65 gibi ilaçla bağı olmayan klinik skorlar ve yerel test adlarını LOINC koduna eşleme (K41).

---

## 8. Riskler ve kontrol noktaları

**R1** — KÜB eşikleri çoğu ilaçta sayısal değil
- **İşaret:** Rastgele örneklemde %37,5 (P10)
- **Önlem:** Kapsam sık yazılan küçük moleküller (%47); sözel ya da eksik → DEVRET

**R2** — Büyük model KÜB taslağı hatalı
- **İşaret:** Kısmen ölçüldü (P18): kılavuzla okuyan ikinci LLM, birinci okumayı sayısal alanlarda 149/150 tekrarladı; insana göre doğruluk ölçülmedi
- **Önlem:** İnsan Altın Standardı Tablosu (K24): taslak, yazarın 25 KÜB'lük elle okumasıyla alan bazında kıyaslanır

**R3** — Şablon ezberi (ID şişmesi)
- **İşaret:** P16 %80 yalnız ID
- **Önlem:** Üç katmanlı test (§4.3); OOD ve gerçek dil ayrı raporlanır

**R4** — GRPO sinyalsiz
- **İşaret:** %70 sıfır varyans (P17); bu grupların 14'te 13'ünde bütün cevaplar doğruydu, yani şablon vakalar kolay
- **Önlem:** Dinamik örnekleme + şablon zor vakalar; sinyal yine düşükse büyük modelin yazdığı çekişmeli zor vakalar (koşullu, K22)

**R7** — Kütüphane uyumsuzluğu
- **İşaret:** seçilen model transformers 5.22.2, TRL 1.16, vLLM 0.33 ve kaynaktan derlenen causal-conv1d ile çalıştı (P20); vLLM resmî olarak transformers < 5.21 istiyor
- **Önlem:** Sürümler sabitlenir; ortam dosyası tezle birlikte verilir

**R8** — Mevzuat engeli klinik yasakla karıştırılır: EK-4/D katılım payı muafiyeti, EK-4/E reçete yetkisi; ikisi de klinik endikasyon değil
- **İşaret:** —
- **Önlem:** Ayrı etiket MEVZUAT_UYUMSUZ (K23); HHR'ye girmez, RMR ile ayrı ölçülür; (*) maddelerde endikasyon uyumu

**R9** — KÜB altın değerleri tek okuyucudan
- **İşaret:** P9/P10'un altınını tek okuyucu çıkardı ve bu okuyucu insan değil, pilotu yürüten ajandı (LLM). P18'de ikinci okuyucu da LLM
- **Önlem:** İnsan Altın Standardı Tablosu (yazar, İP1 başı, K24); eczacı kontrolü isteğe bağlı ve kritik yolda değil (K6)

**R10** — Lisans
- **İşaret:** P19: etiketlenebilir 13 DergiPark vakasının 0'ı CC BY / CC BY-SA (8 NC, 4 belirtilmemiş, 1 telif saklı)
- **Önlem:** Gerçek dil diliminde metin yayınlanmaz; künye (DOI) + etiket paylaşılır

**R11** — "Neden LLM?": Türkiye'de e-reçete ve lab sonuçları zaten yapılandırılmış; LLM'siz bir kural motoru işin çoğunu yapabilir. LLM'in payı serbest metni okumak ve SOR/DEVRET kararı vermektir
- **İşaret:** Ölçülmedi (çıkarım)
- **Önlem:** Gerçek dil diliminde LLM'siz taban (regex + doğrulayıcı) koşulur (§6.3). Fark yoksa risk gerçekleşmiş sayılır; yayın şansı "zor"a düşer

**R12** — Rakip yakında çıkabilir: küçük modeli RL ile devretmeye eğitmek, 2026-10'daki iki değerlendirme çalışmasının bariz devamı
- **İşaret:** Decide-Ask-Defer ve Escalation Audit (2026-10): küçük modeller yanlış eylem seçiyor; Qwen3-1.7B devretmesi gereken vakaların %3'ünde devretti (özetten, doğrulanmadı)
- **Önlem:** İlaç ve lab güvenliği alanı, Türk mevzuatı, değişmezlikle hesaplanan SOR ve kural kayması öne çıkarılır; Yayın 1 yazılırsa 2027'de erken yer tutar

**R13** — Gerçek dil katmanı küçük; gerçek hayat doğruluğu hakkında az şey söyler
- **İşaret:** P19: 201 DergiPark adayından ~15-20 etiketlenebilir vaka (tahmin); 50 vaka için ~670 aday taranmalı
- **Önlem:** Katman yalnız betimsel raporlanır (§4.3), genelleme iddiası kurulmaz (K19). Vakit kalırsa sorgu genişletilir (§4.3'teki sıradaki pilot)

**R14** — Etkileşim çiftleri KÜB §4.5'ten eksik ya da hatalı çıkar: metin sözel, etkileşimler çoğu kez sınıfla verilir ("güçlü CYP3A4 inhibitörleri"), iki ilacın KÜB'ü farklı şiddet verebilir
- **İşaret:** Ölçülmedi; P19'da bir gerçek vakada asıl risk verapamil-kolşisin etkileşimiydi
- **Önlem:** Büyük model taslak + yazar onayı + İnsan Altın Standardı (K24, K38); sınıf → etken madde tablosu elle; şiddet çelişkisinde ağır olan alınır, çelişki listelenir; pilot: §3.2'deki KÜB §4.3-4.6 çıkarımı

**R15** — İki çağrılı araç akışı pilotlanmadı
- **İşaret:** Pilotlarda kural istemin içindeydi (P15-P17); P13'te araç yolu betikte simüle edildi
- **Önlem:** İP1'de kurulur; 2027-02 kontrol noktasında uçtan uca sınanır

**R16** — Süre taşması
- **İşaret:** Çekirdek işin üst tahmini (~580 saat) tamponlu kapasiteyi (~470) ~110 saat aşıyor (§5.2, tahmin)
- **Önlem:** 2028 Ocak-Şubat tamponu planda; 2027-06 harcanan saat kontrolü: isteğe bağlılar düşer, Yayın 1 yazılmaz; çekirdek yine taşıyorsa önce antibiyogram, sonra risk skorları düşer (K34)

**R17** — Çok bulgulu vakalar etiketlemeyi ve HHR'yi karmaşıklaştırır
- **İşaret:** Ölçülmedi
- **Önlem:** `[AKSIYON]` en ağır bulgu, `[GEREKÇE]` hepsi (K42); bulgu türüne göre duyarlılık ayrı raporlanır; test bileşimi kontrol türüne göre İP1'de sabitlenir

**R18** — Gerçek dilde kültür raporu seyrek: poliklinik notlarında antibiyogram az geçer
- **İşaret:** Ölçülmedi
- **Önlem:** Antibiyogram sentetik katmanda ölçülür; gerçek dil diliminde yoksa betimsel rapor yeterli; süre taşarsa ilk düşen (K40)

**R19** — Sessiz ayar tuzakları: seçilen modelde dört ayar hata vermeden sonucu bozuyor (düşünme kapalı varsayılan, görsel paket sınıfı, LoRA hedefi, vLLM belleği; §3.7)
- **İşaret:** P20: düşünme kapalı kalınca SFT testi 21/40, GRPO ödülü −0,33; yanlış sınıfla yüklenen SFT adaptörünün 568 anahtarı eşleşmedi ve SFT sessizce atlandı
- **Önlem:** Her koşunun başında otomatik kontrol: istemde düşünme açık mı, eşleşmeyen ağırlık var mı (uyarı = hata, koşu durur), LoRA yalnız dil modelinde mi; ayarlar tek dosyada (`secilen_ayar.py`)

**Kontrol noktaları (eşikler öneri, İP1 başında kesinleşir):**

| Tarih | Kontrol | Tutmazsa |
|---|---|---|
| 2027-01 | K14: büyük model taslağının İnsan Altın Standardı Tablosuna göre alan bazında doğruluğu (K24) | Kapsam ~50 ilaca iner, elle kodlanır |
| 2027-02 | SFT ısınması sonrası OOD doğruluğu, kesilme ve iki çağrılı akışın uçtan uca çalışması | Üretici çeşitlendirilir, SFT örneği artırılır; okuma şeması sadeleştirilir |
| 2027-02 | Kısa denemede okuma istemlerinde sinyalli grup oranı | Okuma GRPO'dan çıkar, SFT'de kalır (K27) |
| 2027-06 | T2 GRPO, SFT'ye göre HHR ya da USR'de iyileşme | Damıtma yine yapılır (K3); RS2 negatif sonuç olarak raporlanır |
| 2027-06 | Harcanan saat ile İP1-İP2 tahmini (~248-452 saat) | İsteğe bağlı işlerin hepsi düşer, Yayın 1 yazılmaz; çekirdek yine taşıyorsa önce antibiyogram, sonra risk skorları düşer (K34) |
| 2027-10 | Damıtılmış öğrenci ile TABAN farkı | Negatif sonuç da RS1'in cevabıdır; Yayın 2 buna göre kurulur |

---

## Karar kaydı (2026-11-11, yazar)

Metindeki (K…) atıfları buraya gider. Kararlar konuya göre gruplu, grup içinde numara sırasında.

### Model ve ajan akışı

- **K1** Tek omurga: Qwen3.5-2B (§3.7, K45). Tezde ikinci bir model koşusu yok.
- **K2** Dört aşamalı şema (§3.1); kutuların içi pilotlara göre belirlenir.
- **K3** Aşama 3 = üç uzmanın tek modelde birleşmesi (damıtma) + "tek model, 3 iş birden GRPO" tabanı.
- **K25** Ajan akışı iki çağrıdır: model notu okuyup alanları JSON yazar → Python araç → model kararı verir. Sıra sabittir, model araç seçmez; "ajan" tanımı §3.1'de.
- **K26** Araç kararı değil, değerleri ve kuralı verir. Kararı model verir.
  - Araç verir: etken madde ve ATC, eGFR/CrCl, günlük doz, KÜB bantları (böbrek, lab), Özarda lab işaretleri, EUCAST yorumu, etkileşen çiftler, mükerrer sınıf, gebelik ve aşırı duyarlılık kuralı, risk skorları, EK-4/D ve EK-4/E sonucu, kural sürüm tarihi.
  - Eksik alanda aralık verir (değişmezlik b).
- **K27** Okuma (1. çağrı) SFT ısınmasında öğretilir.
  - GRPO'da her öğretmenin veri karışımında kendi vakalarının okuma istemleri de bulunur.
  - Okuma ödülü üçünde aynıdır: okunan alanlardan aracın çıktısı altın alanlardan çıkanla aynı mı + ilaç, doz ve sıklık doğru mu.
  - Çıkarımda JSON, llama-server'ın JSON şeması desteğiyle zorlanır.
  - 2027-02'deki kısa denemede okuma istemlerinde sinyalli grup oranı düşükse okuma GRPO'dan çıkar, SFT'de kalır.
- **K45** Omurga Qwen3.5-2B: iki aday aynı ortamda kıyaslandı (§3.7, P20); kalite eşit, GRPO ~3,5 kat hızlı (vLLM desteği), Türkçe resmî, Apache 2.0. Seçilen modelin sessiz ayar tuzakları R19'da.

### Öğretmenler ve kontroller

- **K9** Doğrulayıcı KÜB'ün istediği böbrek ölçüsünü kendisi hesaplar.
- **K21** Sayı vermeyen "böbrek fonksiyonları normal" ifadesi eGFR ≥ 60 aralığı olarak okunur; karar değişmezlikle verilir (aralığın her değerinde aynıysa o karar, değilse SOR).
- **K28** T1'de tanı EK-4/D'ye kesin eşlenemezse aday tanılar denenir; karar değişiyorsa SOR [EKSİK: ICD-10 kodu].
- **K35** İlaç-ilaç etkileşimi kapsamdadır: listedeki ilaçların KÜB §4.5'inde geçen bütün riskli çiftler (kısa liste değil).
  - Sınıfla verilen etkileşimler (ör. "güçlü CYP3A4 inhibitörleri") elle kurulan sınıf → etken madde tablosuyla açılır.
  - Zor kısım veri hazırlığıdır: taslak + onay + altın (K38).
- **K36** Triyad üç karar öğretmenidir:
  - T1 tanı ↔ ilaç (SUT EK-4/D)
  - T2 lab ↔ ilaç (böbrek dozu, KÜB lab eşikleri, Özarda işaretleri, antibiyogram)
  - T3 ilaç ↔ ilaç ve hasta (etkileşim, mükerrer tedavi, gebelik, aşırı duyarlılık, EK-4/E, risk skorları)
- **K39** Lab bacağı:
  - 1. çağrı lab panelini okur; araç her değeri Özarda 2014 Türk referans aralığıyla karşılaştırır; 2. çağrı aralık dışı değerleri `[LAB]` satırında aktarır.
  - `[LAB]` tek başına `[AKSIYON]`'u değiştirmez; değer bir ilacın KÜB lab eşiğine giriyorsa kararı T2'nin lab kuralı verir.
  - "ALT > 3 × ÜSN" türü kurallarda ÜSN Özarda'dan alınır.
- **K40** Antibiyogram T2'de çekirdektir.
  - Kültürde etken ve antibiyotik başına S/I/R ya da MIC; MIC, EUCAST klinik sınır değerleriyle yorumlanır (tek sürüm, İP1'de sabitlenir).
  - Süre taşarsa ilk düşen çekirdek kalemdir (K34).
- **K41** Risk skorları (CHA₂DS₂-VASc, HAS-BLED) T3'tedir.
  - Skor araçta hesaplanır; eksik bileşen kararı değiştiriyorsa SOR.
  - Skor sürümü (CHA₂DS₂-VASc ya da ESC 2024 kılavuzundaki CHA₂DS₂-VA) ve eşikler İP1'de kılavuzdan sabitlenir.
  - Süre taşarsa antibiyogramdan sonra düşer.
  - CURB-65 ve LOINC test adı standardizasyonu gelecek iştir (§7).
- **K43** Gebelik ve alerji:
  - Notta gebelik yazılı ve ilaç KÜB'de gebelikte kontrendikeyse KONTRENDİKASYON, "gerekmedikçe kullanılmamalı" ise UYAR.
  - Gebelik yazılmamış, hasta 15-49 yaş kadın ve karar gebeliğe göre değişiyorsa SOR [EKSİK: gebelik durumu] (değişmezlik b).
  - Alerji alanı yoksa "bilinen alerji yok" okunur; yazılı alerji ilacın etken maddesi ya da ATC sınıfıyla eşleşirse KONTRENDİKASYON.
- **K44** Mükerrer tedavi: aynı reçetede aynı ATC sınıfından iki ilaç → UYAR. Düzey (3. ya da 4.) sınıfa göre İP1'de seçilir (ör. ibuprofen M01AE01 ile diklofenak M01AB05 ancak 3. düzeyde, M01A, eşleşir).

### Etiketler ve değişmezlik

- **K4** Değişmezlik iki tür: eksik bilgi → SOR; farklı yazım tutarsızlığı → DEVRET. İkincisi yalnız çıkarımda uygulanır; eğitimde ceza terimi yok.
- **K5** Değişmezliğin katkısı yalnız lab öğretmeninde (T2) ölçülür.
  - 1 ek eğitim koşusu (T2′, basit etiket); T2″ = T2, çıkarımda yazım denetimi (a) kapalı.
  - (b)'nin katkısı T2″ ile T2′ arasında (ikisinde de (a) kapalı), (a)'nın katkısı T2 ile T2″ arasında ölçülür.
  - P11 pilotu böbrek kurallarıyla yapıldı.
- **K23** Mevzuat engeli (SUT EK-4/D, EK-4/E) MEVZUAT_UYUMSUZ etiketiyle klinik kontrendikasyondan ayrılır; HHR'ye girmez (§3.5, §6.1).
- **K37** Yeni karar etiketi UYAR: ilaç verilebilir, ama izlem ya da gözden geçirme gerekir (ör. mükerrer tedavi, izlem isteyen etkileşim, AF'de eksik antikoagülan). Sıra: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA.
- **K42** Bir vakada birden çok bulgu olabilir (ör. böbrek DOZ_DÜZELT + etkileşim UYAR + EK-4/D MEVZUAT_UYUMSUZ). `[AKSIYON]` en ağır klinik bulguyu, `[GEREKÇE]` bütün bulguları yazar; bulgu türüne göre duyarlılık ayrıca raporlanır.

### KÜB kural tabanı

- **K7** KÜB kapsamı: sık yazılan ~200-300 küçük molekül; kalan katalog → DEVRET.
- **K8** Aynı etken maddede en güncel KÜB esas; firmalar arası çelişkiler ayrı listede.
- **K14** KÜB kural taslağını (böbrek eşikleri ve K38'deki alanlar) API'deki büyük model çıkarır, yazar onaylar; taslağın doğruluğu İnsan Altın Standardı Tablosuyla ölçülür (K24).
- **K24** İP1 başında yazar, 25 KÜB için metinden doğrudan İnsan Altın Standardı Tablosu kurar.
  - Belgeler: P18'de iki okumanın ayrıştığı 5 belge + rastgele 20 (§3.2).
  - Tablo K38'deki alanları da (lab eşikleri, gebelik, aşırı duyarlılık, etkileşim çiftleri) kapsar.
- **K38** KÜB kural tabanı böbrek kademelerinin yanında §4.3-4.6'yı da kapsar: lab eşikleri (K, Na, ALT/AST), gebelik, aşırı duyarlılık, etkileşim çiftleri. Yol K14 ile aynı: büyük model taslak, yazar onayı, İnsan Altın Standardı Tablosuyla ölçüm (K24).

### GRPO

- **K12** GRPO'da dinamik örnekleme + zor vaka üretimi.
- **K22** Koşullu çekişmeli zor vaka üreteci.
  - Dinamik örnekleme ve şablon zor vakalardan sonra sinyalli adım oranı düşük kalırsa API'deki büyük model GRPO için çekişmeli zor vaka yazar.
  - Eşik §3.4'teki sıradaki pilotla kesinleşir.
  - Büyük model karar vermez; öğretmen ya da damıtma kaynağı değildir; etiketi doğrulayıcı verir (§3.4).

### Veri, test ve metrikler

- **K6** Klinik uzman (hekim ya da klinik eczacı) kontrolü kritik yolda değil: erişim ve iş birliği olursa rastgele 50-100 vakada İsteğe Bağlı Örneklem Kontrolü.
- **K10** Veri: Türk resmî kaynakları + şablon not üreticisi; MIMIC, DDXPlus, Synthea ve openFDA kullanılmaz (§4.1); test üç katman.
- **K11** HHR hipotezi %95 güven üst sınırıyla yazılır.
- **K15** Kural kayması deneyi iki alt testle.
- **K19** Gerçek dil katmanı ~15-20 vaka; P19'daki 45 makalelik havuzdan kurulur, arama genişletilmez.
- **K20** Böbrek değeri ilaçtan sonra (olay sırasında) ölçülmüş vaka gerçek dil katmanına alınmaz.
- **K29** Hipotezde SOR/DEVRET ölçütü göreli: yazım denetimi kapalıyken T2'nin (T2″) gereksiz SOR/DEVRET oranı T2′'ninkinden anlamlı düşük (McNemar), kaçırılan SOR oranı anlamlı artmıyor.
- **K30** HHR tek tanım.
  - Modelin kararı, doğrulayıcının en az bir geçerli okumasındaki en ağır klinik bulgudan hafif ve o bulgu KONTRENDİKASYON ya da DOZ_DÜZELT (sıra: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA, MEVZUAT_UYUMSUZ).
  - Ödüldeki tehlikeli hata aynı tanımı kullanır.
  - Altın UYAR iken daha hafif karar HHR değildir, kaçırılan uyarı oranında (KUO) raporlanır (K37).
  - Ek metrik DMR; HHR vakaları okuma ve karar hatası diye ayrılır; test bileşimi İP1'de sabitlenir.
- **K31** Girdide reçete tarihi, araç çıktısında kural sürüm tarihi bulunur (RS3 alt test 2).
- **K32** Çekirdekte iki taban: GRPO'suz çok görevli SFT (RS1) ve LLM'siz kural motoru (R11).

### Takvim, kapasite, yayın

- **K16** GPU: ana iş yerel kartta; Modal yalnız paralel koşu veya acil durum için, tavan $150.
- **K17** Takvim esnek; sorun çıkarsa yeniden düzenlenir.
- **K18** Yayın: ana yayın dergi (Yayın 2, gönderim 2028 baharı); workshop (Yayın 1, 2027) isteğe bağlı; model ve test seti Hugging Face'te açık.
- **K33** TIES/DARE adaptör birleştirme isteğe bağlı; FHIR mock isteğe bağlı ve vakit daralırsa ilk düşen; ONNX/DirectML plandan çıktı.
- **K34** Kapasite aralık olarak yazılır (~290-390 saat; 2028 Ocak-Şubat tamponuyla ~330-470, tahmin). Tampon planın parçasıdır.
  - 2027-06'da harcanan saat İP1-İP2 tahminini aştıysa isteğe bağlı işler düşer ve Yayın 1 yazılmaz.
  - Çekirdek yine taşıyorsa önce antibiyogram (K40), sonra risk skorları (K41) düşer.
