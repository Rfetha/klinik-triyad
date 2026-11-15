# Tez v3 — rakip çalışma yoğunluğu (crowding) taraması

Tarih: 2026-10-29 · ~31 web araması + 12 sayfa okuma (arXiv/ACL Anthology özet sayfaları).

**Doğrulama sütunu:** `abs` = özet sayfasını kendim okudum · `snip` = yalnız arama sonucu özeti, **doğrulanmadı**.
Dört bileşen: **K** küçük model (≤8B) · **A** deterministik araç/hesaplayıcı/kural tablosu · **R** RL (RLVR/GRPO/PPO) · **S** sor/devret/çekin.

## 1. En yakın çalışmalar

| # | Çalışma | Yıl | Mecra | Boyut | Araç | RL | Sor/Devret | Görev | Dil | Doğr. | URL |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | TxAgent | 2025 | arXiv ön baskı (hakem durumu doğrulanmadı) | Llama-3.1-8B (SFT) | E (211 araç, ToolUniverse) | H | H | İlaç akıl yürütme: etkileşim, kontrendikasyon, kişisel tedavi; **doz/böbrek yok** | EN | abs (boyut: Kempner sayfası + CURE-Bench makalesi) | https://arxiv.org/abs/2503.10970 |
| 2 | RL for Tool-Calling Agents in FHIR | 2026 | ICML 2026 (hakemli) | Qwen3-8B | E (retrieval + Python) | E (ödül: LLM-judge ikili doğru/yanlış — tam RLVR değil) | H | EHR soru-cevap (FHIR-AgentBench), %50→%77 | EN | snip | https://arxiv.org/abs/2605.14126 |
| 3 | World Feedback for Clinical Agents (MAB-v3) | 2026 | arXiv; ICML 2026 sitesinde listeli (ana/workshop doğrulanmadı) | Qwen3-8B | E (deterministik HAPI FHIR sunucusu) | E (GRPO) | H (yalnız "hiçbir şey yapmayan ajan" %41.7 açığı) | MedAgentBench klinik iş akışı; saf RL %18.2 < kural tabanlı SFT %34.1 | EN | snip | https://arxiv.org/abs/2607.01470 |
| 4 | MedAgentGym | 2025–26 | ICLR 2026 (hakemli) | Med-Copilot-7B | E (kod yürütme sandbox'ı) | E (SFT + offline/online RL) | H | Biyomedikal kod-tabanlı akıl yürütme, 72K görev | EN | snip | https://arxiv.org/abs/2506.04405 |
| 5 | ResidencyRL | 2026 | arXiv | belirtilmemiş | E (≤8 araç çağrısı/yörünge) | E (algoritma belirtilmemiş; çok bileşenli ödül, güvenlik dahil) | H (açık devret eylemi yok; kırmızı bayrak ölçülüyor) | Simüle klinik görüşme: anamnez, tanı, yönetim | EN | abs | https://arxiv.org/abs/2608.07418 |
| 6 | Healthcare AI GYM | 2026 | arXiv | belirtilmemiş | E (135 araç) | E (GRPO + TT-OPD distilasyon) | H | 10 klinik alan, 3.6K görev | EN | abs | https://arxiv.org/abs/2605.02943 |
| 7 | Decide, Ask, or Defer | 2026 (Ekim) | NeurIPS 2026 GenAI4Health workshop | Qwen/Gemini/GPT (boyut belirtilmemiş) | H | H (yalnız değerlendirme) | **E (DECIDE/ASK/DEFER üçlüsü)** | Tanı (DDXPlus'tan 200 kanıt durumu) | EN | abs | https://arxiv.org/abs/2610.04542 |
| 8 | Auditing Escalation Reliability in Healthcare LLM Agents | 2026 (Ekim) | arXiv | 1.7B–9.7B (Qwen3-1.7B/4B, Llama-3.2-3B…) | H | H (benchmark) | **E (ANSWER/ASK/ABSTAIN/ESCALATE)** | Sentetik sağlık iş akışı, 400 bölüm | EN | abs | https://arxiv.org/abs/2610.21270 |
| 9 | ProMed | 2025–26 | ACL 2026 ana konferans | doğrulanmadı | H | E (Shapley bilgi kazancı ödülü) | E (sor) | Kısmi bilgiyle etkileşimli tanı | EN | abs | https://arxiv.org/abs/2508.13514 |
| 10 | MediQ | 2024 | NeurIPS 2024 (doğrulanmadı) | çeşitli | H | H (prompting) | E (sor + çekin) | Etkileşimli klinik akıl yürütme | EN | snip | https://arxiv.org/abs/2406.00922 |
| 11 | Knowing When to Abstain (MedAbstain) | 2026 | EACL 2026 ana | çeşitli | H | H | E (çekin) | Tıbbi MCQA, eksik bağlam | EN | snip | https://aclanthology.org/2026.eacl-long.291 |
| 12 | Abstain-R1 | 2026 | arXiv | 3B | H | E (RLVR) | E (çekin + eksik bilgiyi adlandıran netleştirme) | Genel alan (tıbbi değil) | EN | snip | https://arxiv.org/abs/2604.17073 |
| 13 | Ask, Condition or Abstain (ACA-RL) | 2026 | arXiv | doğrulanmadı | H | E | E (sor / koşullandır / çekin) | Eksik öncüllü akıl yürütme (genel) | EN | snip | https://arxiv.org/abs/2608.16554 |
| 14 | AlphaMed | 2025 | NeurIPS 2025 | 8B, 70B | H | E (GRPO, kural ödülü, SFT yok) | H | Tıbbi MCQA | EN | snip | https://arxiv.org/abs/2505.17952 |
| 15 | HuatuoGPT-o1 | 2024–25 | ACL Findings 2025 | doğrulanmadı | H | E (doğrulayıcı ödüllü RL) | H | Tıbbi karmaşık akıl yürütme | EN/ZH | snip | https://arxiv.org/abs/2412.18925 |
| 16 | MedCalc-R1 | 2026 | arXiv | 3B varyantı (audit makalesine göre) | doğrulanmadı | E (SFT + GRPO; biçim/formül/cevap ödülü) | H | Tıbbi hesaplama (MedCalc-Bench) | EN | snip | https://arxiv.org/abs/2608.08623 |
| 17 | MedCalc-Pro | 2026 | Findings EMNLP 2026 | belirtilmemiş | E (77 hesaplayıcı, iç içe çağrı) | H (eğitim belirtilmemiş) | H | Çok/iç içe hesaplayıcılı klinik hesap | EN | abs | https://aclanthology.org/2026.findings-emnlp.1512/ |
| 18 | RxSafeBench | 2025 | IEEE BIBM 2025 (hakemli, "to appear") | çeşitli | H | H (benchmark) | H | İlaç güvenliği: kontrendikasyon, etkileşim, endikasyon-ilaç | doğrulanmadı | snip | https://arxiv.org/abs/2511.04328 |
| 19 | Rx-LLM | 2025 | medRxiv → PMC'de yayımlı (dergi adı doğrulanmadı) | GPT-4o-mini, LLaMA3-70B… | H | H | H | 6 ilaç görevi; **böbrek dozu ayarı gerekir mi** (evet/hayır, eGFR girdisi yok) | EN | snip | https://pmc.ncbi.nlm.nih.gov/articles/PMC12704647/ |
| 20 | Rx Strategist | 2024 | arXiv | doğrulanmadı | E (bilgi grafiği + arama) | H | H | Reçete doğrulama: endikasyon, doz, etkileşim | EN | snip | https://arxiv.org/abs/2409.03440 |

**Tabloya girmeyen ama ilgili:** PharmGraph-Auditor — KB-grounded reçete denetimi, eğitim yok, abs ([2603.10891](https://arxiv.org/abs/2603.10891)) · RxBench — 18 LLM vs klinik eczacı, bir orta model ince ayarlı, yöntem belirtilmemiş, abs ([2512.02024](https://arxiv.org/abs/2512.02024)) · MANANA — epilepsi reçetesinde belirsizliğe göre uzmana devretme, ağırlık eğitimi yok, NeurIPS 2026, abs ([2606.31036](https://arxiv.org/abs/2606.31036)) · ChatGPT/DeepSeek böbrek dozu ayarı, 1461 order, UpToDate referanslı, snip ([ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2667276625001398)) · KARL — bilgi sınırına duyarlı çekinme RL'i, genel alan, snip ([2604.22779](https://arxiv.org/abs/2604.22779)) · Med-RLVR — 3B, MCQA RLVR, snip ([2502.19655](https://arxiv.org/abs/2502.19655)) · MedCalc-Env — hesaplama RL ortamı, snip ([2510.27267](https://arxiv.org/abs/2510.27267)) · CURE-Bench (NeurIPS 2025 yarışması; TxAgent tabanlı, GRPO'lu katılımcı bulunamadı) ([2512.11682](https://arxiv.org/abs/2512.11682)).

## 2. Hüküm

**Dört bileşenin dördünü birlikte yapan çalışma yok. İlaç güvenliği / böbrek dozu görevinde üçünü yapan da yok.** Ama 3/4 başka klinik görevlerde yayımlanmış:

- **K + A + R (S yok), EHR/FHIR'de:** FHIR-RL (Qwen3-8B, ICML 2026), MAB-v3 (Qwen3-8B, GRPO), MedAgentGym (7B, ICLR 2026).
- **K + R + S (A yok), genel alanda/tanıda:** Abstain-R1 (3B, RLVR, çekin + netleştirme), ProMed (RL ile soru sorma, ACL 2026).
- **S'nin üç eylem olarak ayrılması** (karar / sor / devret) Ekim 2026'da iki çalışmada çıktı (#7, #8), ikisi de yalnız değerlendirme ve araçsız.
- İlaç tarafında (TxAgent, RxSafeBench, Rx-LLM, Rx Strategist) RL yok, çekinme yok. Böbrek dozunu eGFR + araçla hesaplatıp puanlayan benchmark bulunamadı.

**Kalabalık: orta** (önceki "düşük-orta" çıkarımından bir basamak yukarı). **Boşluk basamağı: 2** (değişmiyor).
Gerekçe: Rubriğin "orta" tanımı ("parçalar var, birleşimi yok") tam oturuyor. Küçük model + araç + RL üçlüsü klinik ajanlarda artık hakemli ana mecralarda (ICML/ICLR 2026). Karar/sor/devret ayrımı Ekim 2026'da ayrıca görünür oldu. Birleşim (ilaç güvenliği + deterministik kural tablosu + RLVR + SOR/DEVRET) yayımlanmamış. Tezin kendine özgü parçaları (değişmezlik tabanlı SOR etiketi, kural kayması ölçümü, SUT EK-4/D, çok öğretmenli damıtma) için ilaç alanında karşılık bulunamadı. ACA-RL'nin "koşullandır" eylemi, değişmezlik fikrine kavramsal olarak en yakın iş, ama ayrıntısı doğrulanmadı.

**Rubrik belirsizliği:** "yüksek = RLVR ya da eğitilmiş model zaten yayımlanmış" kelimesi kelimesine okunursa, TxAgent ilaç görevinde araç kullanan eğitilmiş bir modeldir ve puanı "orta-yüksek"e iter. Bu okumaya katılmıyorum: TxAgent'ta RL de, sor/devret de, doz/böbrek de yok. Hangi okumanın geçerli olduğuna sen karar vermelisin.

**TxAgent "en yakın rakip" mi?** Kısmen doğru, kısmen çürük.
- Doğru olan: 8B, SFT, araç kullanıyor, devretme yok. Görev açısından en yakın iş hâlâ o.
- Eksik olan: Yöntem açısından en yakın işler FHIR-RL ve MAB-v3. Sor/devret açısından en yakın işler Decide-Ask-Defer ve Escalation Audit.
- Öneri: "En yakın rakip" tek bir iş değil, üç işle anlatılmalı.

**Risk:** #7 ve #8 Ekim 2026'da çıktı ve küçük modellerin yanlış eylem seçtiğini gösteriyor (Qwen3-1.7B devretmesi gereken yerlerde yalnız %3 devretmiş). Bir sonraki adım (bunları RL ile eğitmek) bariz. 12 ay içinde biri bu adımı yayımlarsa kalabalık "orta-yüksek"e çıkar. Bu yüzden ilaç/böbrek alanı ve Türkçe mevzuat farkı öne çıkarılmalı.

## 3. JBI ve ACL Findings bu tür işi basıyor mu?

**JBI:** Küçük model + araç + RL üçlüsünü birlikte yapan bir JBI makalesi bulunamadı. Küçük model + RL'yi basıyor:
- *Exploring the role of RL in vision-language models for cardiovascular disease decision support*. JBI 2026, GRPO ile Qwen2.5-VL 3B/7B. Bulgulardan biri: 3B'de optimizasyon kararsız (snip; ISSN 1532-0464 = JBI). https://www.sciencedirect.com/science/article/abs/pii/S1532046426000559
- *Medication information extraction using local LLMs*. JBI 2025, ince ayarlı yerel açık modeller; RL ve araç yok (snip). https://pubmed.ncbi.nlm.nih.gov/40849053/
- Hasta bilgisi çıkarımı; ince ayar ve çok görevli instruction tuning. JBI 2026, cilt 178, 105034 (snip). https://pubmed.ncbi.nlm.nih.gov/41905520/

**ACL Findings:** Basıyor.
- *HuatuoGPT-o1*. Findings ACL 2025, doğrulanabilir tıbbi problemlerle RL. https://arxiv.org/abs/2412.18925
- *Agentic Reward Modeling for Medical Reasoning (Med-TIV)*. Findings EMNLP 2026, araçla desteklenen doğrulama + yinelemeli RL (abs). https://aclanthology.org/2026.findings-emnlp.766/
- *MedCalc-Pro*. Findings EMNLP 2026, hesaplayıcı ajanı ve benchmark (abs). https://aclanthology.org/2026.findings-emnlp.1512/
- Ek: *Exploring Agentic Tool-Calling Decisions via Uncertainty-Aligned RL*. Findings EMNLP 2026, genel alan; araç çağırma kararı ile belirsizlik (snip). https://aclanthology.org/2026.findings-emnlp.513/

Sonuç: ACL Findings bu tür iş için daha doğal mecra. JBI de uygun, çünkü küçük model + RL ile klinik karar desteğini 2026'da basmış.

## 4. Türkçe taraf

**Türkçe ilaç güvenliği ya da reçete kontrolü yapan akademik bir LLM çalışması bulunamadı.** SUT, TİTCK veya KÜB tabanlı bir değerlendirme de yok. Bulunanlar:
- Türk Eczacılık Uzmanlık Sınavı (EUS) üzerinde LLM'ler: Gemini 2.5 Flash ~%92.9; modeller yanlışken de 5/5 emin (snip). https://pubmed.ncbi.nlm.nih.gov/42251118/
- TUS üzerinde LLM değerlendirmesi, BMC Med Educ 2025 (snip). https://pmc.ncbi.nlm.nih.gov/articles/PMC12023555/
- TurkMedNLI, PeerJ CS 2025: çeviriyle üretilmiş Türkçe tıbbi NLI verisi (snip). https://peerj.com/articles/cs-2662/
- TurkishMedLLM: Qwen3-8B, SFT + RAG, klinisyen denetimli tanı desteği; Diagnostics 2026 (snip). https://github.com/Jamil226/TurkishMedLLM · https://doi.org/10.3390/diagnostics16193142
- Hasta-hekim soru-cevap verisiyle eğitilmiş Türkçe tıbbi LLM: LLaMA-3 8B, LoRA; ACM (snip). https://dl.acm.org/doi/10.1145/3772000
- Cetvel, EACL 2026: Türkçe LLM benchmark'ı, tıbbi görev yok. https://github.com/KUIS-AI/cetvel
- Türkçe acil servis notlarında tanı doğruluğu: kayıtlı çalışma, NCT07632859 (snip). https://clinicaltrials.gov/study/NCT07632859
- Akademik olmayan: "Nabız", Claude tabanlı Türkçe asistan; ilaç etkileşimi kontrolü yapıyor. https://github.com/Merthakan20/tibbi-yapay-zeka-asistani

Türkçe tarafta kalabalık **düşük**. Türkçe klinik not + mevzuat tablosu (SUT EK-4/D) birleşimi için hiçbir çalışma bulunamadı.

## Sınırlar
- arXiv 2604–2610 numaralı işler eğitim bilgimden sonra çıkmış. `snip` işaretli satırlarda boyut, algoritma ve mecra bilgisi doğrulanmadı.
- Kural kayması (araç mı ezber mi; bağlam ve parametrik bilgi çatışması) için ayrı arama yapılmadı.
- Çince reçete-inceleme literatürü (Çin eczacı soru bankaları) yalnız yüzeysel tarandı.
