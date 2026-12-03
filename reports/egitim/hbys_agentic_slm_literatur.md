# HBYS/EHR için ajan tabanlı küçük dil modelleri: literatür taraması (Plan B)

Tarih: 2026-11-24. Amaç: `docs/plans/plan-b-hbys-modulleri.md` için ilgili çalışmaları ve boşluğu görmek.

**Yöntem ve sınırlar.** Kaynaklar arXiv özet sayfaları, ACL Anthology sayfası, PMLR, dergi sayfaları ve resmî sayfalardır. Sayfalar `WebFetch` ile (bir özetleyici model üzerinden) okundu. "Özet düzeyi" yazan her satır yalnız özet sayfasından okundu; tam metin, tablo ve bölüm numarası doğrulanmadı. "Tablo" ya da "Ek" yazılanlar HTML sürümünden okundu (özetleyici model aracılığıyla; PDF ile satır satır karşılaştırılmadı). PDF sayfa numarası hiçbir yerde alınamadı. Arama motoru özetleri keşif için kullanıldı; rapordaki her iddia ayrıca birincil sayfadan teyit edildi, teyit edilemeyenler "doğrulanamadı" diye işaretlendi. Hiçbir şey çalıştırılmadı, kod değişmedi. Tarama kapsamlı (sistematik) değildir; her soru için birkaç arama yapıldı, kaçırılmış çalışma olabilir. "Yorum" etiketli satırlar benim çıkarımımdır.

Doğrulanamayanlar: TurkishMedLLM tam metni (preprints.org 403 verdi), Koçak ve ark. dışındaki Türkçe ICD çalışmaları, PMC12032504 (selective prediction, PMC erişimi engelli), Türkçe TUS çalışmasının PMC sürümü.

---

## 1. HBYS/EHR işlemlerini yapan LLM ajanları ve kıyas kümeleri

### 1.1 EHR/FHIR ajan kıyas kümeleri (bulundu)

| Kıyas | Kaynak | Ne ölçer | Okunan kanıt |
|---|---|---|---|
| MedAgentBench | Jiang, Black, Geng, Park, Zou, Ng, Chen; arXiv:2501.14654, 24 Oca 2025 (v2 12 Şub 2025); https://arxiv.org/abs/2501.14654 | FHIR uyumlu sanal EHR; 300 hekim yazımı görev, 10 kategori; 100 hasta, 700 binden fazla veri öğesi | Özet düzeyi. En iyi model Claude 3.5 Sonnet v2 %69,67. Yayın yeri sayfada yok. (Arama sonucundaki "100 görev, GPT-4o %72" ifadesi v1'e ait görünür, doğrulanamadı.) |
| FHIR-AgentBench | Lee, Bach, Yang, Pollard, Johnson, Choi, Jia, Lee; arXiv:2509.19319, 12 Eyl 2025; ML4H 2025; https://arxiv.org/abs/2509.19319 | 2.931 gerçek klinik soru (EHRSQL kökenli), MIMIC-IV-FHIR | Özet düzeyi. Doğrudan FHIR API çağrısı ile özel araç, tek/çok tur, doğal dil ile kod üretimi kıyaslanmış; getirme ve akıl yürütme ikisi de zor. Model adları özet sayfasında yok. |
| PhysicianBench | Liu ve ark. (Jonathan H. Chen son yazar); arXiv:2605.02240, 4 May 2026; https://arxiv.org/abs/2605.02240 | 21 uzmanlıkta 100 uzun görev, ortalama yaklaşık 27 araç çağrısı, 670 kontrol noktası | Özet düzeyi. 13 model; en iyi %46 pass@1, açık kaynaklar en çok %19. |
| PhysAssistBench | Du ve ark.; arXiv:2606.18613, 17 Haz 2026 (v4 31 Ağu 2026); https://arxiv.org/abs/2606.18613 | MIMIC-IV'ten hekim-hasta-EHR etkileşimi; 1.296 hekim doğrulamalı tur | Özet düzeyi. Modeller ve rakamlar özet sayfasında yok. |
| H-AdminSim | Lee, Son, Choi; arXiv:2602.05407, 5 Şub 2026; CHIL 2026, PMLR 333:572-613; https://arxiv.org/abs/2602.05407 | **İdari** iş akışı: hasta kabulü (intake), bölüm atama, randevu (oluştur, ertele, iptal), FHIR kaydı | HTML (v3) okundu. Değerlendirilen: GPT-5 Mini, GPT-5 Nano, Gemini 2.5 Flash, Llama 3.3 70B, Qwen 3 32B. Araçlı randevu çoğu modelde >0,93; araçsız randevuda keskin düşüş (fark 75,9 puana kadar); asıl darboğaz kabulde bölüm atama (en yüksek Gemini 2.5 Flash 0,889; en düşük Qwen 3 32B 0,615). Sınırlar: yalnız ilk ayaktan başvuru, sentetik veri, tek kaynak (NHS), 194 dahiliye hastalığı. HTML'in kalan yarısı okunmadı. |
| MedToolFault | Zhan ve ark.; arXiv:2611.09942, 15 Eki 2026; https://arxiv.org/abs/2611.09942 | Araç hatası enjeksiyonu (6 sınıf); doğruluk, durum değişikliği ve yasak kayıt değişikliği | Özet düzeyi. 9 model yapılandırması, 127.861 değerlendirme; korumasız ajanlar arızalı koşullarda %32,2-67,8 oranında başarısız. Model boyutları sayfada yok. |
| MedAgentGym | Xu ve ark. (16 yazar); arXiv:2506.04405, 4 Haz 2025 (v2 5 Eki 2025); ICLR 2026; https://arxiv.org/abs/2506.04405 | 72.413 görev, 129 kategori, kod merkezli; eğitim ortamı | Özet düzeyi. 29 LLM kıyaslanmış; Med-Copilot, çevrimdışı RL ile +%43,02, çevrimiçi RL ile +%45,28; GPT-4o ile rekabetçi. Boyutu özet sayfası söylemiyor (arama sonucu Qwen-2.5-Instruct 7B ve 14B diyor; birincil sayfadan doğrulanamadı). |
| EHRSQL (öncül) | Lee ve ark., 2023 | EHR için text-to-SQL | Yalnız FHIR-AgentBench'in kaynağı olarak anıldığı için; kendi sayfası okunmadı. |

Ajan sistemleri: EHRAgent (Shi ve 9 ortak yazar, arXiv:2401.07128, https://arxiv.org/abs/2401.07128): çok adımlı EHR sorusunu çalıştırılabilir koda çevirir, yürütme hatalarından öğrenir (arama özeti; sayfa açılmadı, v1 ve v3 rakamları farklı, doğrulanamadı). Almanac Copilot (arXiv:2405.07896): erken otonom EHR gezgini; yalnız arama sonucunda gördüm, okumadım.

### 1.2 İdari ve kodlama işleri

- **Randevu/kabul:** H-AdminSim (yukarıda). Kenar cihaz çok ajanlı yardımcı, Gawade ve ark., arXiv:2503.05397, 7 Mar 2025, https://arxiv.org/abs/2503.05397: randevu alma, ilaç hatırlatma; planlayıcı ve çağırıcı ajanlar Qwen 2.5 7B tabanlı, RougeL 85,5 (planlayıcı) ve 96,5 (çağırıcı). Özet düzeyi. RougeL klinik doğruluk ölçüsü değildir.
- **ICD kodlama (küçük/orta modeller, İngilizce ve Almanca):**
  - Rollman ve ark., "Practical Design and Benchmarking of Generative AI Applications for Surgical Billing and Coding", arXiv:2501.05479, 7 Oca 2025: ince ayarlı Phi-3 Mini ve Medium, GPT-4o'ya eşit ya da üstün. Phi-3 Medium: ICD-10 geri çağırma/kesinlik %72/%72, CPT %77/%79; uydurma kod %1 (ICD-10) ve %0,6 (CPT). Özet düzeyi.
  - arXiv:2510.13624 (Alman tümör dokümantasyonu, ICD-10-GM): 7B-70B arası sekiz açık model; taban %1,4-24, ince ayar sonrası %41-58 (arama özeti; yazarlar ve tarih doğrulanmadı, sayfa açılmadı).
  - Hou ve ark., npj Health Systems 2025 (arama özeti, doğrulanmadı): ICD-10 kod-açıklama çiftlerinde tam eşleşme <%1'den %97'ye; çoklu eşzamanlı durumda %3,85-10,90.
- **Fatura, provizyon, stok, ameliyathane:** Bu işler için küçük model ya da ajan çalışması **bulunamadı**. Genel bir derleme (arXiv:2410.01812) faturalama kodu üretimini genel düzeyde anıyor (yalnız arama özeti; okunmadı).

---

## 2. Küçük modeller (≤8B, özellikle 1-4B)

**Bulunanlar:**

- **Qwen3-4B / Qwen3-8B, FHIR araç çağırma** (Knorr, Müller, Bremer, Schweingruber, "Reinforcement Learning for Tool-Calling Agents in FHIR", arXiv:2605.14126, 13 May 2026, https://arxiv.org/abs/2605.14126; Tablo 1 HTML'den): FHIR-AgentBench doğrulama kümesinde (424 soru) sıfır atış taban Qwen3-4B %11,1 ± 1,3 (pass@5 %29,5), Qwen3-8B %19,7 ± 0,3 (pass@5 %47,2); Qwen3-8B + GRPO (clip-higher, DAPO-filter) %76,7 ± 0,9 (pass@5 %79,7). o4-mini tabanı %50 (özet). SFT yok; RL yalnız 8B'ye uygulanmış, 4B'ye uygulanmamış. Yazarlar %77'nin yüksek riskli klinik kullanım için yetersiz olduğunu belirtiyor. Not: değerlendirme LLM yargıcıyla yapıldı (tek hekimle uyum %96,2). Yani 4B'nin eğitimsiz tabanı bu görevde zayıf, 8B RL ile büyük sıçrama yapıyor; 1-2B için veri yok.
- **Qwen 2.5 7B**, randevu planlayıcı/çağırıcı (arXiv:2503.05397, yukarıda).
- **Med-Copilot** (MedAgentGym, yukarıda): küçük açık model, ince ayar ve RL ile GPT-4o ile rekabetçi (özet düzeyi, boyutlar doğrulanamadı).
- **SELSM** (Yang ve ark., arXiv:2603.06902, 6 Mar 2026, https://arxiv.org/abs/2603.06902): eğitimsiz, deneyim kuralı belleği; yerel dağıtılabilir 30-32B modeller (Qwen3-30B-A3B), MedAgentBench'te mutlak +%22,67, görev zinciri kopması yok. Bu "küçük" değil; 30B sınıfı. Özet düzeyi.
- **Yapılandırılmış çıktı sağlamlığı** (Neveditsin, Lingras, Mago, arXiv:2507.01810, 2 Tem 2025, https://arxiv.org/abs/2507.01810; tablo HTML'den): klinik notlardan öznitelik-değer çıkarımında JSON ayrıştırılabilirlik oranı (açık istem / hedefli istem): Llama-3.2-3B %73,8 / %94,4; Phi-3.5-mini (3,8B) %83,2 / %99,4; Qwen3-4B %95,3 / %97,2; Llama-3.1-8B %59,8 / %97,8; Phi-4 (14B) %100 / %100. JSON, XML ve YAML'dan tutarlı olarak daha iyi. Çıkarım görevi; araç çağırma değil, ayrıştırılabilirlik şema doğruluğu değildir.
- **Küçük tıbbi ajan denetimi** (Kulkarni, Kuber, Bihani, "The Same Answer Every Time: Auditing Small Medical LLM Agents", AACL-IJCNLP 2026, s. 3915-3933, https://aclanthology.org/2026.aacl-long.175/): dokuz küçük açık ağırlıklı model; MedGemma yoğun bakım isteminde 450 denemenin hepsinde "izlemeye devam" seçti (doğruluk %33,3); Meditron-7B kullanılamaz yanıt üretti ve istem içeriğini kopyaladı (4 ve 8 bit nicemlemede). BFCL ve JSONSchemaBench alt kümeleri kullanılmış. Özet düzeyi (PDF ikili geldi, okunamadı). Bu, küçük tıbbi modellerde tek eyleme çökme ve geçersiz yanıt riskinin kayıtlı kanıtıdır.
- **Küçük model konumlandırma makalesi:** Belcak ve ark. (NVIDIA ve Georgia Tech), "Small Language Models are the Future of Agentic AI", arXiv:2506.02153, 2 Haz 2025, https://arxiv.org/abs/2506.02153. Görüş makalesi, deney değil: ajan sistemlerinde SLM'ler "yeterince güçlü, doğası gereği daha uygun, zorunlu olarak daha ekonomik" (özet). Yalnız özet okundu. Küçük model için ampirik kanıt olarak sayılmamalı.
- **ICD kodlama:** Phi-3 Mini/Medium (yukarıda).

**Bulunmayanlar:**
- ≤2B modelle HBYS ya da EHR araç çağırma/işlem komutu çalışması: **bulunamadı**.
- 1-4B modelle MedAgentBench ya da FHIR-AgentBench'te SFT sonucu: **bulunamadı** (4B yalnız sıfır atış tabanı olarak raporlanmış).
- H-AdminSim, PhysicianBench ve MedAgentBench'in okunan sayfalarında 10B altı model yok (H-AdminSim için tam liste HTML'den okundu; diğerleri özet düzeyi).

**Yorum:** Elde edilen kanıt, ≤4B tabanın eğitimsiz halinin araç çağırmada zayıf olduğunu (Qwen3-4B %11,1), eğitimle büyük sıçrama yapılabildiğini (8B + RL %76,7), JSON'un küçük modellerde de büyük ölçüde üretilebildiğini ama istem biçimine duyarlı olduğunu söylüyor. 2B altında doğrudan ölçüm yok; Qwen3.5-2B için kendi ölçümünüz gerekir.

---

## 3. Doğrulayıcı, kural tabanlı güvenlik katmanı ve devretme

- **TrustEHRAgent** (Song, Jeong, Sung, arXiv:2508.19096, 26 Ağu 2025, https://arxiv.org/abs/2508.19096; Tablo 1 HTML'den): adım adım güven tahmini; HCAcc@k% ölçütü. MIMIC-III'te HCAcc@70% %44,23, eICU'da %25,34; güvenli taban çizgileri bu eşikte %0. Taban model GPT-4.1-mini (boyutu belirtilmemiş). Yazarlar yüksek güvenilirlikte (HCAcc@90%) doğruluğun hâlâ çok düşük olduğunu kabul ediyor (%3,27 ve %2,24).
- **Karar/Sor/Devret üçlüsü:** Yang ve Wu, "Decide, Ask, or Defer: Clinical LLMs under Incomplete Evidence", arXiv:2610.04542, 3 Eki 2026 (v3 9 Kas 2026), NeurIPS 2026 GenAI4Health çalıştayı; https://arxiv.org/abs/2610.04542. DDXPlus'tan 200 eşleşmiş durumda DECIDE/ASK/DEFER çerçevesi; modeller aynı kanıtta 200 durumun 137'sinde (%68,5) farklı eylem seçti; üç eylemli politika bazı hatalı kararları kurtardı ama bazı doğruları da kaldırdı, "tek tip iyileşme yok". Özet düzeyi. Doğrudan Plan B'nin SOR/DEVRET fikriyle örtüşen en yakın çalışma (tanı alanında, ajan işlemi değil).
- **Yönlendirmeli devretme:** Strong, Men, Noble, arXiv:2406.07212, 11 Haz 2024 (v3 26 Şub 2025), AAAI-AISI 2025, https://arxiv.org/abs/2406.07212: tıbbi raporları ayrıştırır, belirsiz tahminleri insana devreder; dengesiz veride kalibrasyon ölçütü (Imbalanced ECE) önerir. Özet düzeyi, rakam yok.
- **Araç katmanı koruma:** MedGuard (arXiv:2611.09942, yukarıda): araç yanıtlarındaki kanıtı denetler, belirsiz yazma işlemlerini atfeder; eşleşmiş güvenli başarıda +13,7 ila +46,6 puan (özet düzeyi).
- **Reçete denetimi, kural + LLM:**
  - PharmGraph-Auditor (Zhu ve ark., arXiv:2603.10891, 11 Mar 2026, https://arxiv.org/abs/2603.10891): ilişkisel kısıt denetimi + grafik akıl yürütme + KB'ye dayalı Chain of Verification. Özet düzeyi; sayfada deney rakamı ve model adı yok.
  - Rx Strategist (arXiv:2409.03440, Eyl 2024): endikasyon, doz, etkileşim aşamaları ayrı; bilgi grafı ve kural tabanı + LLM (yalnız arama özeti; sayfa okunmadı).
  - JMIR Med Inform 2026, e97520: ilaç kodu tanıma sonrası prospektüs alanlarını kesin eşleşmeyle isteme ekleyen yerel LLM, ayaktan reçete incelemesi (arama özeti; okunmadı).
- **Selective prediction sınırı:** PMC12032504 (EHR tabanlı öneri) seçici tahminin yalnız sınırlı iyileştirdiğini, çünkü güven kalibrasyonunun zayıf olduğunu bildiriyor, ancak makale sayfası açılamadı; **doğrulanamadı**.

**Yorum:** Doğrulayıcıyı modelden ayırıp kural motoruna bırakan (K26) yaklaşım literatürdeki PharmGraph-Auditor ve MedGuard ile aynı yönde. Farklı olan: bu çalışmalar doğrulayıcıyı çıkarım zamanı bekçisi olarak kullanıyor; sizde doğrulayıcı etiketleri aynı zamanda SFT hedefi ve damıtma sinyali (bkz. §5).

---

## 4. Türkiye bağlamı

**Bulunanlar (hepsi klinik NLP veya sohbet; HBYS işlemi yok):**

- **Türkçe tıbbi LLM:** Bayram, Diri, Yıldırım, "Healthcare-Focused Turkish Medical LLM: Training on Real Patient-Doctor Question-Answer Data for Enhanced Medical Insight", ACM TALLIP 24(11), 2025, DOI 10.1145/3772000 (Bilgi Üniversitesi açık erişim kaydı, özet). 167.000'den fazla gerçek hasta-hekim soru-cevap çifti, LoRA + Slerp birleştirme, LLaMA 3 tabanı (sürüm/boyut belirtilmemiş); değerlendirme benzerlik skorları, GPT-3.5 ve uzman incelemesi. Sohbet/soru-cevap; ajan, araç ya da mevzuat yok. İkincil özetteki "2,59 / 2,00 uzman puanı" birincil sayfada **doğrulanamadı**.
- **TurkishMedLLM:** preprints.org/manuscript/202607.1502, 19-21 Tem 2026, hakemsiz. Kaynağa dayalı, güvenlik odaklı Türkçe tıbbi LLM; RAG iyileştirmesi araştırma sorusu (yalnız arama özeti; sayfa 403 verdi, **doğrulanamadı**; sonuçlar bilinmiyor).
- **HealthGPT** (Ondokuz Mayıs Üniversitesi, TÜBİTAK 1505, https://www.omu.edu.tr/en/node/17966, 18-19 Şub 2025): hastayı semptomlara göre bölüme yönlendiren Türkçe sağlık LLM'i; proje 1 Nis 2025'te başlayıp 24 ay sürecek; 11'den fazla hastane niyet mektubu verdi. Ağustos 2025'te demo saha testi bekleniyordu; sonraki ilerleme **bulunamadı**. Bu haber metnidir, akademik makale değil.
- **Klinik ilişki çıkarımı, İngilizce-Türkçe:** Aidynkyzy, Dikenelli, Alatlı, Bora, arXiv:2601.09367, 14 Oca 2026, https://arxiv.org/abs/2601.09367. i2b2/VA 2010'dan çevrilmiş paralel küme; Gemini 1.5 Flash + RAR mikro-F1 0,906 (İngilizce) ve 0,888 (Türkçe); Türkçe tüm LLM'lerde daha düşük. Özet düzeyi. Türkçe klinik metinde ilk ilişki çıkarımı çalışması olduğunu iddia ediyor.
- **Türkçe klinik BERT:** Türkmen ve ark., arXiv:2305.03788, 5 May 2023: radyoloji raporları, TurkRadBERT; BERTurk ve TurkRadBERT-task v1 en iyi. Özet düzeyi.
- **TurkMedNLI:** PeerJ Computer Science, 2025, https://peerj.com/articles/cs-2662 (sayfa 403; yalnız arama özeti: NLLB çevirisi, Llama-3.1 ile iyileştirme; **doğrulanamadı**).
- **ICD-10, Türkçe:** Koçak ve ark., "Comparison of the Performance of LLMs in Predicting ICD-10 Codes Using Turkish Neurology Doctor Reports", Northern Journal of Health Sciences 1(3), 26 Eyl 2025, https://dergipark.org.tr/en/pub/njhs/article/1746847. 51 anonim nöroloji raporu; ChatGPT %68,6 (F1 0,812), Gemini %58,8, Qwen %54,9, Claude %49,0, Meta Llama %27,5, Groq %25,5. Küçük örneklem, ticari ve genel modeller, ince ayar yok. Özet düzeyi.
- **Türkçe tıp sınavı (TUS):** Aygül, Olucoğlu, Alpkoçak, arXiv:2408.12305, 22 Ağu 2024 (Türkçe): 2021 1. dönem TUS 240 soru; temel bilimlerde ChatGPT-4o 107, ChatGPT-4 93, Gemini 93; klinik bilimlerde 117, 105 ve 82 doğru; en yüksek insan adayı 113 (klinik) ve 106 (temel). Özet düzeyi. Bunlar bilgi sınavıdır, ajan kıyası değil.
- **Genel Türkçe kıyaslar:** TurkishMMLU (arXiv:2407.12402, EMNLP 2024 Findings; arama özeti: lise müfredatı, 10.032 soru), TR-MMLU (arXiv:2501.00593). Tıbbi alt küme olup olmadığı **doğrulanamadı**.

**Bulunamadı (açık olarak):**
- e-Nabız, MEDULA, SGK, SUT ile ilgili hiçbir LLM/ajan çalışması bulunamadı. e-Nabız-MEDULA entegrasyonu (2019) yalnız resmî kullanım kılavuzu ve haber düzeyinde anılıyor; LLM bileşeni yok (arama sonuçları; birincil belge okunmadı).
- Türkçe HBYS işlem ajanı, Türkçe EHR ajan kıyası, Türkçe KÜB/SUT/EK-4 kural denetimi çalışması: **bulunamadı**.
- Türkçe epikriz özetleme ya da ICD kodlama için küçük model çalışması: **bulunamadı** (yalnız Koçak ve ark.).
- Türkçe tıbbi ajan/araç çağırma kıyası: **bulunamadı**.

Arama yalnız İngilizce ve kısmen Türkçe sorgularla yapıldı; Türk dergilerinde (DergiPark, TÜBİTAK projeleri, tez veritabanı YÖK) kaçırılmış çalışma olabilir. YÖK tez merkezi taranmadı.

---

## 5. Boşluk analizi (Yorum)

Planın bileşenleri ve literatürdeki en yakın karşılıkları:

| Plan B bileşeni | Literatürde en yakın | Boşluk |
|---|---|---|
| Tek küçük model (Qwen3.5-2B) | Qwen3-4B/8B (2605.14126), Phi-3 (2501.05479), Qwen2.5-7B (2503.05397) | 2B ve altı için HBYS/EHR işlem ölçümü yok |
| Çıktı olarak yapılandırılmış JSON işlem komutu | 2507.01810 (ayrıştırılabilirlik), 2605.14126 (araç çağırma) | Küçük modelde yazma/işlem komutu (kayıt oluşturma, iptal) doğruluğu ve şema denetimi ölçülmemiş; MedToolFault yazma hatalarına bakıyor ama boyutlar belirsiz |
| Türkiye mevzuatı (KÜB, SUT, EK-4/D-E, TİTCK) | Yok | Bu alanda hiç çalışma bulunamadı: **en sağlam özgünlük adayı** |
| Doğrulayıcı etiketli SFT | PharmGraph-Auditor, MedGuard (çıkarım zamanı doğrulayıcı); RL ödülü olarak doğrulayıcı (2605.14126 LLM yargıç, MedAgentGym yürütme geri bildirimi) | Aynı doğrulayıcının hem eğitim etiketi hem değerlendirme (HHR) ölçütü olması ve etiketli SFT kullanımı bu taramada bulunamadı |
| Çok dallı damıtma tek modele | MOPD ailesi (bkz. `reports/egitim/mopd_damitma_arastirma.md`), çok öğretmenli klinik NER (arXiv:2501.00031, BERT boyutlu öğrenci) | HBYS/klinik ajanda çok dallı damıtma bulunamadı |
| SOR/DEVRET davranışı | 2610.04542, 2406.07212, TrustEHRAgent | Ajan işleminde ve 2B modelde ölçülmemiş; 2610.04542 kazancın tek tip olmadığını gösteriyor |
| Türkçe | 2601.09367, Bayram ve ark. | Türkçe ajan/araç kullanımı yok |

**Yenilik iddiası için riskler:**
1. "İlk" iddiası kırılgan: tarama kapsamlı değil; Türkçe/yerel yayınlar (DergiPark, YÖK) ve tam metinler okunmadı. "Bulunamadı" ifadesi kullanın, "yoktur" demeyin.
2. Mevzuat yeniliği kural tabanı katkısıdır, model katkısı değildir. Hakem "kural motoru yeterli, LLM ne ekliyor" diyebilir; baseline olarak LLM'siz kural motoru (Kart 4.5) bunu cevaplar.
3. Küçük model sınırı: 4B taban eğitimsiz %11,1; 2B için kanıt yok. Küçük tıbbi modellerde tek eyleme çökme ve geçersiz çıktı kaydı var (AACL 2026). SOR/DEVRET'in tek eyleme çökmediğini göstermek gerekir.
4. Kıyas yok: Türkçe HBYS kıyası olmadığı için kendi test kümenizi tanıtmak zorundasınız; sentetik veri (kural 12) dış geçerlilik eleştirisi alır. Mevcut kıyaslar (MedAgentBench, FHIR-AgentBench) İngilizce ve ABD verisi; H-AdminSim de sentetik ve tek kaynaklı.
5. Doğrulayıcı kendi kendini değerlendirme: etiketi de ölçütü de aynı doğrulayıcı üretiyorsa döngüsellik eleştirisi gelir; bağımsız eşleştirmeli (insan/eczacı) örnek gerekir.
6. 12. satır (randevu, kayıt, fatura) için H-AdminSim varken "idari ajan" özgün değil; özgün olan Türkçe + Türkiye iş kuralları + 2B + doğrulayıcı olur. Fatura/stok için küçük model literatürü hiç bulunamadı; bu hem boşluk hem ölçüt eksikliği.
7. Damıtma: MOPD ailesi 1,7B-30B+ aralığında ve çoğu RL'li öğretmenle; SFT'li uzmanlarla küçük öğrenci kıyası (IM-MOPD 1.7B/4B hariç) sınırlı; HBYS'te hiç yok. Rakipsiz görünmek yerine "ilk uygulama" diye sınırlayın.
8. Kapsam taşması riski: HBYS geneli (12 satır) ile 2B modelin kapasite sınırı çelişebilir; H-AdminSim'de büyük modeller bile bölüm atamada %53-89 aralığında.

---

## Kaynak dizini (okunan sayfalar)

arXiv: 2501.14654, 2509.19319, 2605.02240, 2606.18613, 2602.05407 (özet + HTML v3), 2611.09942, 2506.04405, 2605.14126 (özet + HTML), 2603.06902, 2508.19096 (özet + HTML), 2503.05397, 2501.05479, 2507.01810 (özet + HTML), 2506.02153, 2406.07212, 2603.10891, 2610.04542, 2601.09367, 2305.03788, 2408.12305. Diğer: https://aclanthology.org/2026.aacl-long.175/ , https://dergipark.org.tr/en/pub/njhs/article/1746847 , https://www.omu.edu.tr/en/node/17966 , Bilgi Üniversitesi açık erişim kaydı (https://openaccess.bilgi.edu.tr/items/e5286418-f820-4efa-baa2-24fddd9e85d0/full). Yalnız arama sonucunda görülen, açılmayan: 2401.07128, 2405.07896, 2409.03440, 2510.13624, 2410.01812, 2501.00031, 2407.12402, 2501.00593, TurkMedNLI (PeerJ cs-2662), TurkishMedLLM (preprints 202607.1502), JMIR Med Inform e97520, PMC12032504.
