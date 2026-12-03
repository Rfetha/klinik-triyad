# MOPD, co-evolving policy distillation ve çok dalı birleştirme araştırması (Plan B)

Tarih: 2026-11-24. Kaynaklar: arXiv özet/HTML sayfaları ve resmî sayfalar. Sayfa metinleri `WebFetch` ile okundu (bir özetleyici model üzerinden); bölüm numaraları oradan alındı, PDF sayfa numarası alınamadı ("sayfa: doğrulanamadı"). İlk iki makalenin PDF'i ikili akış olarak geldi, metni HTML sürümünden okundu. Alıntı rakamlar kaynak tablosundan aktarıldı; PDF ile satır satır karşılaştırılmadı. Hiçbir şey çalıştırılmadı, kod değişmedi.

Okunan belgeler: `CLAUDE.md`, `docs/plans/plan-b-hbys-modulleri.md`, `docs/thesis/thesis_klinik_triyad_v0.md` (§2.2 RS1, §3.4 sonu "Damıtma (Aşama 3) ve tek model" paragrafı, K3, K32, K33).

## 1. MOPD

**Kaynak:** Ma ve ark. (13 yazar; Wenhan Ma, Fuli Luo ve Zhifang Sui ortak yazışan; Xiaomi LLM Core ve Peking Üniversitesi), "MOPD: Multi-Teacher On-Policy Distillation for Capability Integration in LLM Post-Training", arXiv:2606.30406v1, 29 Haz 2026. https://arxiv.org/abs/2606.30406 (HTML: https://arxiv.org/html/2606.30406). Sayfa: doğrulanamadı; PDF yaklaşık 15 sayfa, 8 tablo.

**Kökeni (kısa):** Tek öğretmenli on-policy distillation daha önce vardı: GKD, Agarwal ve ark., "On-Policy Distillation of Language Models: Learning from Self-Generated Mistakes", ICLR 2024, https://arxiv.org/abs/2306.13649 (özet: öğrenci kendi ürettiği dizilerde öğretmen geri bildirimiyle eğitilir, eğitim-çıkarım dağılım uyumsuzluğu giderilir). Thinking Machines blogu da aynı fikri per-token reverse KL ile tarif eder: https://thinkingmachines.ai/blog/on-policy-distillation/. MOPD bunu çok öğretmene genişleten rapordur.

**Algoritma (MOPD §3.1):**
1. Aşama 1: geniş korpusta genel SFT; bu checkpoint hem uzman RL'in hem öğrencinin başlangıcıdır.
2. Aşama 2: her alan d için, Aşama 1 checkpoint'inden o alanın RL tarifiyle bağımsız ve paralel bir uzman π_φd eğitilir.
3. Aşama 3 (MOPD): öğrenci Aşama 1'den başlar, donmuş uzmanlar öğretmendir. Her adımda: istem örneklenir, öğrenci yörüngeyi üretir, yörünge kendi alanının öğretmenine gönderilir (prefill), öğrenci o öğretmene karşı token başına reverse KL'yi küçültür.

**Kayıp (§3.2):**
- Eq. 1: token düzeyinde reverse KL, `L = E[(1/|y|) Σ_t Σ_v π_θ(v) log(π_θ(v)/π_φd(v))]`, π_φd o isteme yönlendirilen öğretmen.
- Politika-gradyanı biçimi (§3.2.1, Eq. 2-4, MiniLLM'e dayanır): token avantajı `A_t = sg[log π_φd(y_t) − log π_θ(y_t)]`, ±A_max'a iki yönlü kırpılır; varsayılan A_max = 5.
- Top-k biçimi (§3.2.2, Eq. 5): öğretmenin top-k token kümesi üzerinde toplam, kesme yanlılığı için `−π_θ + π_φd` terimi eklenir; varsayılan k = 64.

**Öğretmen sinyalinin birleştirilmesi:** Sinyaller karıştırılmaz. Her yörünge yalnız kendi alanının öğretmenine yönlendirilir (hard routing); birleşme politika uzayında olur, ağırlık ortalamasıyla değil (§3.1-3.2). Karıştırma/yönlendirme sorunları sonraki çalışmalarda ele alındı (bkz. §1.2).

**Öğretmenler RL ile eğitilir** (alan başına GRPO + Dynamic Sampling, Ek A). Öğrenci Qwen3-30B-A3B-Base (SFT'li ortak başlangıç); ek olarak MiMo-V2-Flash (309B, §4.3).

### 1.1 Rakamlar (Tablo 2, Qwen3-30B-A3B; normalize skor: SFT öğrenci = 0, öğretmen = 1)

| Yöntem | Normalize skor |
|---|---|
| Mix-RL (üç alan birlikte RL) | 0,8818 |
| Cascade RL | 0,7752 |
| Off-Policy Finetune (öğretmen yörüngeleri üzerinde SFT) | 0,8241 |
| Param-Merge, ortalama | 0,3280 |
| Param-Merge, task arithmetic | 0,8574 |
| MOPD | 0,9373 |

- MOPD, Tablo 3'te MiMo-V2-Flash'ta iki gerileme gösterir: IFBench −2,2 ve SWE-Bench Verified −0,8 (§4.3).
- Çok turlu gelişim (Tablo 4): Iter 2'de öğretmen 1,030, MOPD 0,986.
- Ablasyon (§4.4): politika-gradyanı 0,937, top-k 0,909. Çok büyük bir matematik öğretmeni (Qwen3-235B-A22B) başlangıç KL'yi yaklaşık 0,04'ten 0,19'a çıkarır; PG biçiminde entropi 0,30'dan 0,21'e düşer ve matematik doğruluğu bozulur, top-k'de eğitim yaklaşık 18. adımda ıraksar.
- Ek A: MOPD batch 2048, N = 1, Dynamic Sampling yok; alan başına RL batch 144 (SWE 80), N = 8, öğrenme oranı 3×10⁻⁶.

**Hesap/bellek/GPU:** Makalede rapor edilmemiş ("kaynakta yok"). Yalnız şu söyleniyor: öğretmen prefill'i öğrenci örneklemesiyle örtüşen asenkron bir hizmettir ve "nearly no measurable wall-clock overhead" bildirilir (§3). MOPD maliyeti tam alan başına RL bütçesini de içerir (Aşama 2 gerekir).

**Sınırlar:** Ayrı limitasyon bölümü yok. Gözlenen: tek 30B modelde ve tek koşu başına tablo; öğretmen-öğrenci uyumsuzluğunda (büyük öğretmen) kararsızlık; MiMo'da iki gerileme.

### 1.2 MOPD'u izleyen çalışmalar (bütün kaynaklar yalnız özet/HTML sayfası düzeyinde okundu)

| Çalışma | Ne ekler | Okunan kanıt |
|---|---|---|
| IM-MOPD, Kim ve ark., arXiv:2609.34745, 28 Eyl 2026, https://arxiv.org/abs/2609.34745 | Öğrenciyi öğretmenlerin task-arithmetic birleşimiyle başlatır (`θ_ref + Σα_i·τ_i`, Sec. 1-2, 4.1), zayıf kalan alanlar için damıtma sırasında artımlı task vektörü ekler. | Birleşim başlangıcı SFT ısınmasının altından başlayıp damıtma sonunda daha yüksek bitebilir. Modeller Qwen3-4B-Base ve 1.7B-Base; öğretmenler Medical, Law, Tool Use için **SFT**, Finance ve IF için **RLVR (GRPO)** (Sec. 4.1, Ek A.1). A100 80GB; GPU sayısı ve bellek yok. TIES/DARE kullanılmamış. Limitasyon bölümü yok. |
| Δ-MOPD, Xu ve ark., arXiv:2610.10460, 7 Eki 2026 (v2 20 Eki), https://arxiv.org/abs/2610.10460 | Öğretmenin son politikası yerine (öğretmen − taban) logit kaymasını aktarır. | Üç öğretmende uç nokta birleşiminden 4,11 (Math) ve 1,95 (beş kıyas) puan iyi; iki öğretmende denk (özet). Öğrenci DeepSeek-R1-Distill-Qwen-1.5B; 4×H100 80GB (Ek A, Tablo 4). Limit (§9): yalnız Math istemlerinde kamusal muhakeme uzmanları; her öğretmenin öncülü ve uyumlu tokenizer gerekir. Öğretmenler RL ile eğitilmiş görünüyor, SFT anılmıyor. |
| PMOPD, Liu ve ark., arXiv:2609.34605, 28 Eyl 2026, https://arxiv.org/abs/2609.34605 | "Capability seesaw" (bir alanı iyileştirmek diğerini bozar) teşhisi; alt uzay koruma, görev sırası, döngü. | Qwen2.5-7B ve Llama-3.1-8B; üç görev (Code, Reason, Math); PMOPD üç görev ortalamasını MOPD'a göre 2,54 ve 2,09 puan artırır. Öğretmenler **RL** (Sec. 5.1). Param Merge ortalaması Tablo 3'te MOPD ve PMOPD'nin altında (Qwen 58,56, Llama 35,29). GPU/bellek rapor edilmemiş. Sınır: yalnız üç görev, küçük test kümeleri (450 ve 300 madde), hiperparametreler aynı kıyaslarda seçilmiş (Sec. 7). |
| MOPD-Router, Xu ve ark., arXiv:2609.30837, 25 Eyl 2026, https://arxiv.org/abs/2609.30837 | Token başına bütün öğretmenler arasında yönlendirme, alan etiketi gerekmez. | Etiketsiz veride karışım ortalamasına göre +5,88 puan (+%12,3), etiketli veride standart MOPD'a göre +3,95 puan (özet). |
| Cross-Teacher Guarding (Road MOPD), Tian ve ark., arXiv:2610.13521, 9 Eki 2026, https://arxiv.org/abs/2610.13521 | Yönlendirme yalnız denetimin nereden geldiğini ayırır, güncellemelerin paylaşılan parametrelerdeki etkisini ayırmaz; çıkarlaşan öğretmenlerde gradyan çatışması. | Yüksek çatışmada 5 puandan fazla kazanç (özet). |

## 2. Co-evolving policy distillation

**Var: evet.** Gu, Yang, Si, Qin, Yao, Fu, Lin, Wang, Duan, Wang (Institute of Information Engineering CAS; UCAS; JD.COM), "Co-Evolving Policy Distillation" (CoPD), arXiv:2604.27083v1, 29 Nis 2026, cs.LG. https://arxiv.org/abs/2604.27083 (HTML: https://arxiv.org/html/2604.27083). NeurIPS 2026 posteri olarak listeleniyor (arama sonucu, https://neurips.cc/virtual/2026/poster/152206; sayfa açılmadı, kabul durumu doğrulanamadı). Kod bağlantısı sayfada yok; yalnız EasyVideoR1 (verl ve EasyR1 üzerine) çerçevesi anılıyor.

**Yöntem (§3, Algoritma 1):**
- K dal θ_0'dan başlar. Her döngüde: Faz I, dala özgü RLVR (GRPO), paralel, S_RL adım; Faz II, karşılıklı OPD, S_OPD adım. Faz II'de her adım dalın kendi GRPO yayılımlarını (rollout) ve diğer dalın alan verisi üzerindeki çapraz-dal yayılımlarını birleştirir.
- Çapraz sinyal (Eq. 8): `δ_t^(k←j) = log π_θj(y_t|·) − log π_θk(y_t|·)`, token avantajı `β_k · δ`. β_k değeri ve döngü sayısı N belirtilmemiş.
- OPD kaybı (Eq. 3): token düzeyinde KL, öğrenci yayılımlarında (sayfadaki yazılış sırasıyla D_KL(π_T ‖ π_θ)).
- K > 2 için hub-and-spoke: bir dal merkez, diğerleri uç; üç dalda metin dalı merkez (§3.3).
- En iyi oran S_RL : S_OPD = 1,5 : 1; uzun keşif dalları arasındaki uyumu zayıflatabilir (§4).
- Son model: dalların "simple parameter merging" ile birleştirilmesi (§3.3). Birleştirme yöntemi **belirtilmemiş**; ortalama, TIES ya da task arithmetic olduğu yazılı değil. Arama özeti ortalama diyordu, sayfada böyle bir ifade yok.
- Pilot (§2.3): sabit öğretmenle OPD kazancı, öğretmen-öğrenci top-k örtüşmesiyle monoton artar (k = 10, WeMath, r = 0,89, R² = 0,79); standart RLVR ilerledikçe taban modelle örtüşme monoton düşer, simetrik KL yaklaşık bir büyüklük mertebesi artar. Yani dallar ne kadar ayrışırsa sonradan damıtma o kadar zorlaşır; CoPD'nin gerekçesi bu.

**Deney:** Qwen3-VL-4B-Instruct; metin (Polaris-53K), görüntü (MMFineReason-123K), video (~40K) dalları; öğrenme oranı 1×10⁻⁶; yayılım batch 256, istem başına 8 yayılım; maksimum girdi/çıktı 16.384 token (§4.1).

| Kurulum | Karma RLVR | MOPD (statik) | CoPD |
|---|---|---|---|
| İki dal, genel ort. (Tablo 1) | 55,60 | OPD V→T 56,09; T→V 56,29 | **57,71** |
| Üç dal, genel ort. (Tablo 2) | 56,79 | 56,99 | **58,12** |

Üç dalda karma RLVR video ortalamasında CoPD'den yüksek (59,62 ve 59,21). Ablasyon (Tablo 3): çapraz OPD'lerden biri olmadan 57,04 / 57,02; tek dal 57,24 / 56,94. Aynı toplam adım bütçesi.

**Hesap/bellek/GPU:** kaynakta yok. **LoRA mı tam ince ayar mı:** belirtilmemiş. **SFT:** anılmıyor; uzmanlar RLVR. **Limit:** ayrı bölüm yok; tek 4B model, kazançlar küçük (yaklaşık 1-2 puan), tek koşu başına tablo, birleştirme yöntemi belirsiz.

**Benzer ada sahip ama farklı işler (karıştırma):** On-Policy Co-Distillation (OPCoD), Byeon ve ark., arXiv:2606.14368, 12 Haz 2026, https://arxiv.org/abs/2606.14368: iki model birbirine akran geri bildirimiyle öğretir; yalnız Science Q&A, yalnız özet okundu. CoMAP (arXiv:2606.02372) ve "Co-Evolution of Policy and Internal Reward" (arXiv:2604.03098) başka konulardır (dünya modeli ve ödül), açılmadı.

## 3. Ayrı eğitilmiş dalları tek modelde birleştirme biçimleri

| Biçim | Ne yapar | Kanıtlanmış sınır (kaynak) |
|---|---|---|
| On-policy damıtma (MOPD ve varyantları) | Öğrenci kendi yörüngesinde öğretmenlerden token başına geri bildirim alır. | Öğretmen öğrencinin desteği içinde olmalı; değilse çok daha büyük batch gerekir (Thinking Machines blogu, "Limitations"). Çok farklı öğretmen (235B → 30B) kararsızlık üretebilir (MOPD §4.4). Alanlar arası girişim sürer (PMOPD "capability seesaw"; Road MOPD "gradyan çatışması"). Her öğretmen yeniden hesaplanır; gerçek hesap/bellek rakamı yok (MOPD). |
| Ağırlık birleştirme (task arithmetic, TIES, DARE) | Aynı taban modelden fark vektörlerini (τ) birleştirir, eğitim yok. | Ortalama MOPD'da 0,3280'e kadar düşer; task arithmetic 0,8574 (MOPD Tablo 2). PMOPD'da Param Merge ortalaması MOPD ve PMOPD'nin altında. TIES, parametre girişimini (artıklık ve işaret çatışması) azaltmayı hedefler ve çok model birleştirmede ortalamadan iyi olduğunu söyler (https://arxiv.org/abs/2306.01708, Yadav ve ark., NeurIPS 2023). DARE, SFT farklarının çoğunu (%90, %99) atıp kalanı 1/(1−p) ile ölçekler; etkinin büyük modellerde daha belirgin olduğunu söyler, tek model boyutu olarak 7B anar (https://arxiv.org/abs/2311.03099, Yu ve ark., ICML 2024); 2B için kanıt özette yok. Task arithmetic: https://arxiv.org/abs/2212.04089 (Ilharco ve ark., ICLR 2023). |
| Çok görevli SFT | Bütün görevlerin verisiyle tek modeli SFT. | Bu araştırmada okunan kaynaklarda doğrudan MOPD-vs-çok görevli SFT karşılaştırması yok. En yakın veri: "Off-Policy Finetune" (öğretmen yörüngelerinde SFT) MOPD Tablo 2'de 0,8241, MOPD 0,9373; karma RL (Mix-RL) 0,8818. Ham veride çok görevli SFT için kaynakta yok. |
| CoPD (ortak evrim + birleştirme) | Dallar RLVR sırasında karşılıklı damıtır, sonunda birleştirilir. | Yalnız RLVR dallarında ve tek 4B modelde kanıt (§2). |

**IM-MOPD'un gözlemi (özet):** iyi birleşimler bazen dışbükey ortalama simpleksinin dışında; başlangıç birleşimi SFT ısınmasından düşük başlasa da MOPD sonunda yüksek bitebilir. Bu, "birleştir sonra damıt" sırasını destekler (Kim ve ark., 2609.34745).

## 4. Uygulanabilirlik: ~2B, LoRA, tek GPU

- **Kaynakta rapor edilen hesap/bellek:**
  - MOPD (2606.30406): rapor edilmemiş.
  - CoPD (2604.27083): rapor edilmemiş.
  - PMOPD (2609.34605): ölçülmüş rakam yok; yalnız rank-16 baz "düşük bellek" deniyor (Sec. 3.2).
  - Δ-MOPD (2610.10460, Ek A Tablo 4): 4×H100 80GB (1,5B öğrenci, 1,5B/7B öğretmenler); koşuya göre 8×H200 ya da 8×H100.
  - IM-MOPD (2609.34745, Ek A): A100 80GB (4B ve 1,7B), sayı ve bellek yok.
  - Thinking Machines (blog): Qwen3-8B-Base için RL 17.920 GPU saati (Qwen3 raporundan), OPD 1.800 GPU saati ("one-tenth"); kendi koşularında SFT-2M'ye göre 9-30× hesap azalması. Blog kendisi "Comparing compute costs across methods is nontrivial" der.
  - Hiçbiri RTX 5070 Ti 16 GB ya da L40S 48 GB için rakam vermiyor.
- **LoRA:** Thinking Machines "LoRA Without Regret" (https://thinkingmachines.ai/blog/lora/): LoRA, tüm katmanlara uygulanıp kapasite sınırında olmadığında tam ince ayarla eşleşir; optimal LR yaklaşık 10× (tam ince ayarınkine göre); RL'de LoRA rank 1'de bile eşleşir. OPD blogunda rank 32 LoRA, yüksek hacimli veride SFT sonrası tam ince ayarın %13 gerisinde, OPD sonrası %6 gerisinde; son ifade bu blogun kendi deneyine aittir.
- **Öğretmen sayısı:** Kaynakların hiçbiri 2B model ve LoRA ile MOPD denemesi bildirmiyor. En küçük öğrenci/öğretmen: IM-MOPD'da 1,7B (Qwen3-1.7B, SFT ve RLVR öğretmenler); Δ-MOPD'da 1,5B. Tam ince ayar mı LoRA mı olduğu okunan sayfalarda belirtilmemiş.
- **Yorum:** Üç LoRA adaptörü aynı taban ağırlığı paylaşabilir; damıtma sırasında öğretmen prefill'i için taban + adaptör yüklemek yeterli olur (bellek kabaca 2B bf16 ağırlık + adaptörler + KV/aktivasyon). Bu hesap kaynakta değil, varsayımdır ve ölçülmeden rakam yazılmaz (CLAUDE.md kural 3). RTX 5070 Ti 16 GB ve L40S 48 GB için ölçüm gerekir.

## 5. Tezdeki "MOPD" kullanımı ve Plan B

**Örtüşme (tez, 2026-11-24 itibarıyla):** Tez v0'da "MOPD" terimi geçmez (grep: yalnız "çoklu öğretmen damıtması"). Tezin damıtması (§3.4 sonundaki "Damıtma (Aşama 3) ve tek model" paragrafı, §6'daki İP3 "iz toplama + SFT + konsolidasyon GRPO"): öğretmen izleri (okuma ve karar) doğrulayıcı etiketiyle süzülüp öğrenciye SFT ile verilir, ardından konsolidasyon GRPO. Bu, **off-policy iz damıtmasıdır**; MOPD ise öğrencinin kendi yörüngesinde token başına reverse KL'dir. Yani MOPD, tezin yöntemiyle aynı şey değil; Plan B'nin "RS1'in yerine geçen ana yöntem" ifadesi MOPD'u bu anlamda yeni bir yöntem olarak ekler. Tezin etiket önceliği (K42: en ağır bulgu `[AKSIYON]`'da, hepsi `[GEREKÇE]`'de) MOPD'un "tek öğretmene yönlendirme" kuralına doğrudan oturmaz: çok bulgulu vakada hangi öğretmenin token dağılımı kullanılacak, kaynakta çözülmemiş (MOPD §3.1 yalnız alan başına yönlendirme; MOPD-Router ve Road MOPD aynı sınırı çözmeye çalışır).

**Plan B için çıkarımlar (Yorum):**
1. **SFT'li uzmanlar:** MOPD'un ana sonuçları RL'li öğretmenlerle (MOPD, PMOPD, Δ-MOPD). SFT'li öğretmen içeren tek okunan örnek IM-MOPD (üç alan SFT, iki alan RLVR). SFT'li bir uzman öğrenciyle aynı SFT çıkış dağılımına yakın kalır; bu, öğretmenin öğrencinin desteği içinde olması koşuluna (Thinking Machines) uygundur, ama "SFT uzmanlarını MOPD ile birleştirmek, aynı verilerle çok görevli SFT'den iyidir" iddiası okunan kaynaklarda **doğrulanmadı**. Yöntemlerin kazancı büyük ölçüde RL'in keşif bilgisini (öğretmen ≫ SFT öğrenci) aktarmasına dayanır; SFT'li öğretmen yalnız etiket bilgisini taşır ve bunu çok görevli SFT zaten verir.
2. **GRPO'suz Plan B'de değer:** MOPD'un aynı veri üzerinde yapacağı ek şey, öğrencinin kendi yörüngelerinde (hataları dahil) dağılım düzeltmesidir; bu yine de off-policy SFT'ye göre faydalıdır (Tablo 2: 0,8241 → 0,9373, ama RL'li öğretmenlerle ve 30B'de). 2B/SFT için karşılığı ölçülmeli.
3. **CoPD** RLVR dalları ve eşzamanlı dallar gerektirir; GRPO yoksa yöntemin birinci fazı (Faz I) SFT'ye dönüşür ve kaynak bunu test etmemiştir. Küçük kazançlar (1-2 puan) ve tek 4B model nedeniyle Plan B için en zayıf adaydır.
4. **Ağırlık birleştirme (TIES/DARE/task arithmetic)** SFT'li LoRA uzmanlarında en ucuz yoldur (eğitim yok, K33 zaten isteğe bağlı). Sınırlar: ortalama başarısız olabilir (0,3280); task arithmetic 30B'de 0,8574; DARE'in büyük modelde daha etkili olduğu iddiası 2B için kanıtsız; girişim sinyali PMOPD ve Road MOPD'da damıtmada da sürer.
5. **Doğrulayıcı etiket avantajı:** Tezde etiket doğrulayıcıdan gelir (K26); öğretmen tek bilgi kaynağı değildir. Bu nedenle çok görevli SFT, "öğretmenin etiketi" ile "doğrulayıcının etiketi" farkını zaten kapatır; MOPD'un ek katkısı bu bağlamda en çok dağılım uyumu (öğrenci yörüngelerinde) olur. Bu bir hipotezdir, ölçülmeden tezde iddia edilmemeli.
6. **Önerilen asgari kıyas (Yorum):** (a) çok görevli SFT, (b) LoRA uzmanlarının task arithmetic/TIES birleşimi, (c) (b)'den başlatılan MOPD (IM-MOPD'a benzer). (c) ancak (a) ve (b) kendi ölçülerinde yetersizse anlamlıdır; üç öğretmen prefill'i ve yörünge üretimi tek GPU'da ölçülmeli. Sonuç negatif olursa kural 11 gereği negatif sonuç olarak raporlanır.

## 6. Doğrulanamayanlar ve açık noktalar

- Hiçbir kaynakta 2B, LoRA, tek GPU MOPD/CoPD denemesi ve bellek rakamı yok.
- MOPD ve CoPD için PDF sayfa numaraları ve satır satır rakam doğrulaması yapılmadı (HTML üzerinden özetleyici model).
- CoPD NeurIPS 2026 kabulü: yalnız arama sonucu, sayfa açılmadı.
- IM-MOPD, PMOPD, MOPD-Router, Road MOPD, OPCoD için bazı ayrıntılar yalnız özet sayfasına dayanır; Δ-MOPD'un öğretmen eğitim tarifi Tablo 1 etiketlerinden çıkarılmıştır ("RL görünüyor").
- Çok görevli SFT ile MOPD'un doğrudan kıyası okunan kaynaklarda yok.
- Plan B'nin "SFT'li uzmanlar" durumunda çok bulgulu vakada öğretmen seçimi: kaynakta çözülmüş değil.
