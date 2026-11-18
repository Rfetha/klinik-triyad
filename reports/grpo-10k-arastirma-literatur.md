# GRPO vaka havuzu boyutu: literatür taraması

Tarih: 2026-11-18. Kapsam: tez §4.4'teki "GRPO: 10.000-50.000 vaka" satırı ve Kart 1.8 üreticisi (`generate_case(seed, config, rule_base)`).
Yöntem: yalnız birincil kaynak (arXiv HTML/PDF, resmî blog, resmî belge). Her rakamın yanında kaynağı var. Sayfayı açıp metinden teyit ettiğim rakamlar "(metin)" ile işaretli. Yalnız özetten ya da arama sonucundan gelenler "(özet)" ile işaretli. Benim türettiğim hesaplar "(türetilmiş)" diye yazılı.

## 1. Kısa sonuç

1. Yayımlanmış RLVR çalışmalarında eşsiz prompt sayısı birkaç yüz ile birkaç on bin arasında. Kazancın büyük kısmı çoğu zaman küçük bir alt kümeyle de alınıyor (1 örnek, ~1,4 bin, ~600). Bu bulguların hepsi matematik alanından ve çoğu Qwen2.5 modellerinden.
2. Eşsiz örnek sayısından çok toplam güncelleme adımı, zorluk karışımı ve sıfır varyanslı grupların atılması belirleyici görünüyor. Veri azsa tekrar (epoch) büyük ölçüde zararsız: 7B modelde τ ≤ 25 tekrarda başarım neredeyse değişmiyor, τ = 100'de aşırı öğrenme başlıyor.
3. 10.000 ile 50.000 vaka arasındaki farkı doğrudan ölçen bir RLVR çalışması bulamadım (doğrulanamadı). "10.000-50.000" aralığını savunmak için en iyi dayanaklar şunlar: (i) alandaki tipik havuz boyutları (DAPO 17K, DeepScaleR ~40K, Tan vd. 50K, MedQA 10.178); (ii) Procgen'in "genelleme açığını kapatmak için 10.000 seviyeye kadar" bulgusu; (iii) dinamik örneklemenin havuzu fiilen küçültmesi.
4. Tohumla yeniden üretilebilen veride "dosyaya yazmak" ile "çalışma anında üretmek" arasında ilke düzeyinde fark yok. Pratikte fark şu: tohum, vakayı ancak kod, kural tabanı, Python ve kütüphane sürümleri sabitken tanımlar. Bu repoda kural tabanı hâlâ büyüyor (`rules/kub/kub.json`, K166 partileri). Dosya ya da manifest, bu bağımlılıkları dondurmanın yoludur.

## 2. (a) Veri boyutu ve tekrar üzerine bulgular

### 2.1 Az veriyle RLVR

| Çalışma | Model | Eşsiz eğitim promptu | Bulgu |
|---|---|---|---|
| Wang vd., *Reinforcement Learning for Reasoning in LLMs with One Training Example*, 2025, [arXiv:2504.20571](https://arxiv.org/abs/2504.20571) (NeurIPS 2025) | Qwen2.5-Math-1.5B (ana model); ayrıca 7B, Llama-3.2-3B-Instruct, R1-Distill-Qwen-1.5B | 1 (128'e kopyalanır, prompt başına 8 yanıt) | MATH500 %36,0 → %73,6; 1,2 bin örneklik DeepScaleR alt kümesiyle aynı (metin). Eğitim doğruluğu 100 adımdan önce doyuyor, test başarımı artmaya devam ediyor. Tek örneğe aşırı öğrenme ~1,4 bin adımdan sonra başlıyor (metin). Distile modelde (R1-Distill-1.5B) az örnek ile tam küme arasındaki fark büyüyor: 46,3'e karşı 48,6 (metin). |
| Li, Zou, Liu, *LIMR: Less is More for RL Scaling*, 2025, [arXiv:2502.11886](https://arxiv.org/abs/2502.11886) | Qwen2.5-Math-7B (özet) | 1.389 seçilmiş / 8.523 tam MATH | Seçilmiş alt küme tam kümeye denk (özet). |
| Jin vd., *Revisiting Entropy in RL for Large Reasoning Models*, 2025-26, [arXiv:2511.05993](https://arxiv.org/abs/2511.05993) | Qwen2.5-Math-7B | 616 (K-means) / ~17K (DAPO-Math-17K) | "~600 örnekle eğitilen model ~17k ile eğitilene denk" (metin, §6.3). Çeşitlilik azaldıkça entropi düşüyor. |
| Bauer vd., *Learning from Less: Measuring the Effectiveness of RLVR in Low Data and Compute Regimes*, 2026, [arXiv:2604.18381](https://arxiv.org/abs/2604.18381) (MLSys 2026) | Qwen3-4B, LoRA | 100 / 200 / 500, sentetik üretilmiş görevler | Karışık zorluktaki 100 örnek, yalnız kolay 500 örneğe denk ("5× örnek verimi", tek alan). Sabit hesapta veri boyutuyla artış monoton değil (ters U olabilir). Tek tohumla koşulmuş; yazarlar sonuçları hipotez olarak sunuyor (metin). |
| Xie vd., *Logic-RL*, 2025, [arXiv:2502.14768](https://arxiv.org/abs/2502.14768) | Qwen2.5-7B-Instruct-1M | < 5.000 prosedürel üretilmiş bulmaca | 3.600 adım, batch 8, rollout 8 (metin). Bu ~28.800 prompt gösterimi, yani ≈ 6 epoch eder (türetilmiş). AIME/AMC'ye aktarım var. |
| Zhang vd., *Med-RLVR*, 2025, [arXiv:2502.19655](https://arxiv.org/abs/2502.19655) | Qwen2.5-3B (taban) | 10.178 (MedQA-USMLE eğitim kümesi) | 10 epoch (metin). Dağılım içinde SFT'ye denk, dağılım dışında ~8 puan iyi (özet). Tıp alanında en yakın emsal. |

Uyarı: Shao vd., *Spurious Rewards*, 2025, [arXiv:2506.10947](https://arxiv.org/abs/2506.10947). Qwen2.5-Math-7B rastgele ödülle bile MATH-500'de +21,4 puan, yanlış etiketle +24,1 puan kazanıyor; doğru ödülle +29,1. Etki Llama3.1-8B ve OLMo2-7B'de görülmüyor (özet). Az veri bulgularının çoğu Qwen2.5-Math üzerinde; bu bulgular "az veri yeter" iddiasını Qwen ailesine özgü bir öncül etkiyle karıştırabilir. Qwen3.5-2B için doğrudan genellenemez (doğrulanamadı).

Yue vd., *Does RL Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?*, 2025, [arXiv:2504.13837](https://arxiv.org/abs/2504.13837) (NeurIPS 2025). RLVR çoğunlukla taban modelin kapsamı içinde örnekleme verimini artırıyor; büyük k'da pass@k'yi taban model kazanıyor (özet). Bu, havuz boyutundan çok SFT ısınmasının kapsamının sınırlayıcı olduğuna işaret ediyor.

### 2.2 Tekrar (epoch) ve toplam adım

- Tan vd., *Scaling Behaviors of LLM Reinforcement Learning Post-Training: An Empirical Study in Mathematical Reasoning*, 2025, [arXiv:2509.25300](https://arxiv.org/abs/2509.25300). Qwen2.5 0,5B-14B, 50k matematik problemi (guru-RL-92k'nın matematik alt kümesi). Toplam güncelleme adımı sabit tutulmuş, eşsiz veri τ kez tekrarlanmış. 7B modelde "τ ≤ 25 için başarım neredeyse değişmiyor", "τ = 100'de açık aşırı öğrenme" var (metin). Özet: veri kısıtlıyken son başarımı eşsiz örnek sayısından çok toplam optimizasyon adımı belirliyor. 0,5B-1,5B için ayrı bir τ eşiği metinde yok (doğrulanamadı).
- Cheng vd., *IsoCompute Playbook: Optimally Scaling Sampling Compute for LLM RL*, 2026, [arXiv:2603.12151](https://arxiv.org/abs/2603.12151). Qwen2.5-7B-Instruct, Qwen3-4B, Llama-3.1-8B. Batch başına problem sayısı çoğunlukla bir kararlılık ayarı; geniş bir aralıkta seçilebiliyor. Prompt başına rollout sayısı (n) daha belirleyici. Bulgu metinde şöyle: "Prompt kümesi çok küçükse eğitim erken aşırı öğrenebilir; o zaman büyük n hesap-optimal olmaktan çıkar." 500 problemde n = 256'da doyum oluyor, n = 512 aşırı öğreniyor; 6 bin problemde n = 512'ye kadar ölçek sürüyor. Çok epoch mümkünse "daha az problem, daha çok rollout" öneriliyor (metin).
- Cobbe vd., *Leveraging Procedural Generation to Benchmark RL* (Procgen), 2019, [arXiv:1912.01588](https://arxiv.org/abs/1912.01588). Bu LLM değil, PPO ile oyun ortamı; ama tohumla tanımlanmış eğitim kümesi kurgusu birebir aynı. Eğitim kümeleri 100 ile 100.000 seviye arasında kurulmuş. "Ajanlar küçük eğitim kümelerine neredeyse her durumda güçlü biçimde aşırı öğreniyor." "Genelleme açığını kapatmak için 10.000 seviyeye kadar gerekiyor" (metin, ar5iv).

### 2.3 Dinamik örnekleme ve sıfır varyanslı gruplar

- Yu vd., *DAPO*, 2025, [arXiv:2503.14476](https://arxiv.org/abs/2503.14476). DAPO-Math-17K'da 17K prompt, prompt başına 16 yanıt, rollout prompt batch'i 512. Doğruluğu 0 ya da 1 olan promptlar atılıyor; batch dolana kadar fazladan örnekleniyor (metin). Doğrudan sonuç (türetilmiş): atılan promptların payı p ise havuzun etkin boyutu yaklaşık (1 − p) × N olur. Üretici kolay vakaları çok üretiyorsa etkin havuz küçülür.
- Bae vd., *Online Difficulty Filtering for Reasoning Oriented RL*, 2025, [arXiv:2504.03380](https://arxiv.org/abs/2504.03380) (EACL 2026). Çok kolay ve çok zor promptlar sıfır varyans verir, öğrenme sinyali taşımaz. Ara zorlukta tutan "dengeli" filtre yakınsamayı hızlandırıyor: GRPO'nun yarısından az adımda %12'ye varan kazanç (v2 özeti; v1'de rakamlar farklı).
- Khatri vd., *The Art of Scaling RL Compute for LLMs* (ScaleRL), 2025, [arXiv:2510.13786](https://arxiv.org/abs/2510.13786) (ICLR 2026). Uyarlamalı örneklemeyi kaldırmak hesap verimini en çok düşüren ablasyon (özet).

### 2.4 Çeşitlilik ve zorluk karışımı

- Bauer vd. 2026 (yukarıda): karışık zorluk, miktardan değerli.
- Chen vd., *Enigmata*, 2025, [arXiv:2505.19914](https://arxiv.org/abs/2505.19914). Görev başına 400 örnek, zorluklar eşit dağıtılmış; RL karışımında 11.557 Enigmata örneği var (metin; görev sayısıyla tam tutmuyor, makale açıklamıyor). "Aşırı Enigmata-Train verisi felaket unutmaya ve hafif dağılım dışı düşüşe yol açıyor"; 1:1:1 zorluk oranı en sağlam sonuç (metin, §5.4).
- Liu vd., *SynLogic*, 2025, [arXiv:2505.19641](https://arxiv.org/abs/2505.19641) (NeurIPS 2025). 35 görev, zorluk ve miktar üretim hiperparametresiyle ayarlanıyor, her görevin kural tabanlı doğrulayıcısı var (özet).
- Liu vd., *Beyond Distillation* (AlphaMed), 2025, [arXiv:2505.17952](https://arxiv.org/abs/2505.17952). Tıpta belirleyici olan veri bilgilendiriciliği; düşük zorluklu veri de akıl yürütmeyi tetikliyor, zor örnekler artırıyor (özet).

### 2.5 Tipik havuz boyutları (emsal)

| Çalışma | Model | Eşsiz prompt |
|---|---|---|
| DeepScaleR, 2025, [Notion blog](https://pretty-radio-b75.notion.site/DeepScaleR-Surpassing-O1-Preview-with-a-1-5B-Model-by-Scaling-RL-19681902c1468005bed8ca303013a4e2), [model kartı](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview) | R1-Distill-Qwen-1.5B | ~40.000 (özet) |
| DAPO, 2025 | Qwen2.5-32B | 17K (metin) |
| Tan vd., 2025 | Qwen2.5 0,5B-14B | 50k (metin) |
| Med-RLVR, 2025 | Qwen2.5-3B | 10.178 (metin) |
| Logic-RL, 2025 | Qwen2.5-7B | < 5.000 (metin) |
| Enigmata, 2025 | Qwen2.5-32B | 22.389 karışım (metin) |
| Tulu 3 RLVR, [arXiv:2411.15124](https://arxiv.org/abs/2411.15124) | Llama 3.1 | IFEval alt kümesi 14.973 ([HF kartı](https://huggingface.co/datasets/allenai/RLVR-IFeval)); toplam doğrulanamadı |

Doğrulanamayan rakamlar: DeepSeekMath GRPO veri boyutu ([arXiv:2402.03300](https://arxiv.org/abs/2402.03300); "144K" bulunamadı) ve ProRL veri boyutu ([arXiv:2505.24864](https://arxiv.org/abs/2505.24864); "136K" bulunamadı). Tezde kullanılmamalı.

## 3. (b) 10.000 ile birkaç yüz bin vaka arası

- Bu aralığı aynı modelde, aynı hesapla karşılaştıran bir RLVR çalışması bulamadım (doğrulanamadı).
- Dolaylı kanıtlar 10K'nın üstünde getirinin azaldığını gösteriyor. Tan vd.'ye göre veri kısıtlıyken eşsiz örnekten çok adım sayısı önemli. Jin vd.'de 616 örnek 17K'ya denk. Wang vd.'de 1 örnek 1,2K'ya denk. Ama bunlar matematik alanında ve taban model kapsamı içinde ölçülmüş.
- Büyük havuzun yararı için iki dayanak var:
  1. Procgen: prosedürel ortamda genelleme açığı 10.000 seviyeye kadar kapanıyor. Bizim üretici de prosedürel. Ezber riski "aynı vakayı görmek" değil, "aynı şablonu görmek"; bu bulgu doğrudan aktarılamaz (doğrulanamadı).
  2. Dinamik örnekleme (DAPO) ve zorluk filtresi havuzu fiilen küçültüyor.
- Hesap tavanı bu aralıkta veriden önce bağlıyor (türetilmiş, varsayımsal ayarla): prompt başına 8 rollout ile 10.000 vaka bir epoch'ta 80.000 karar çağrısı eder; 50.000 vaka 400.000 çağrı eder. 2B modelde tek GPU ile 50K'nın tamamı büyük olasılıkla bir epoch bile görülmez. Bu durumda 50K'nın 10K'ya üstünlüğü yalnız "tekrarsız akış" olur.

## 4. (c) Dosya mı, tohum aralığı mı

### 4.1 Literatür ne diyor

- Procgen eğitim ve test kümelerini seviye tohumuyla tanımlıyor ("her ortam için ayrık eğitim ve test kümeleri üretilebilir", metin). Tohum aralığıyla tanımlı veri kümesi, RL'de yerleşik ve kabul gören bir pratik.
- Reasoning Gym, 2025, [arXiv:2505.24760](https://arxiv.org/abs/2505.24760) (NeurIPS 2025 D&B). Üreticiler "sınırsız eğitim örneği" üretiyor ve "hiçbir iki örnek aynı olmadığından ezber kaygısını ortadan kaldırıyor" (metin). Verinin eğitim sırasında mı üretildiği, yoksa önceden mi yazıldığı makalede açık değil (doğrulanamadı). Enigmata ve Logic-RL'de de belirtilmemiş.
- TRL v1.9.0 [sürüm notu](https://github.com/huggingface/trl/releases/tag/v1.9.0): GRPO ve RLOO'da iterable/akış veri kümesi destekleniyor. Akışta uzunluk olmadığından `max_steps` zorunlu. `environment_factory` verilirse prompt'u ortam `reset()` içinde sağlıyor, `train_dataset` gerekmiyor (metin). Yani TRL 1.16'da çalışma anında üretim teknik olarak mümkün. Bu, sürüm notuna dayanıyor; 1.16'da davranışın aynı kaldığını denemedim.
- Gebru vd., *Datasheets for Datasets*, 2018-2021, [arXiv:1803.09010](https://arxiv.org/abs/1803.09010). Veri kümesine eşlik eden belgenin yeniden üretilebilirliğe yardım ettiğini savunuyor (özet).
- NumPy [NEP 19](https://numpy.org/neps/nep-0019-rng-policy.html) ve [uyumluluk politikası](https://numpy.org/doc/stable/reference/random/compatibility.html): aynı tohum yalnız aynı sürüm, derleme ve ortamda aynı akışı verir. Bit düzeyinde yeniden üretim için standart pratik sürümü sabitlemek (özet). Bu repo NumPy değil `random.Random(seed)` kullanıyor (`src/rxlab/generator/note_generator.py:384`, `perturbation.py:148`, `hard_case.py:376`). Python `random` belgesindeki "Notes on Reproducibility" bölümünü açamadım (doğrulanamadı). Aynı ilke, yani sürümü sabitleme, geçerli kabul edilmeli.

### 4.2 Yöntemsel fark (repo bağlamında değerlendirme, kaynaksız)

- Tohumdan vakaya giden fonksiyon şu girdilere bağlı: `f(seed, GeneratorConfig, rule_base, üretici kodu sürümü, Python sürümü)`. `rule_base` hâlâ değişiyor (kub.json 249 kural, K166 d partisi taslakta). Bugün yazılan tohum 1234, yarın başka bir vaka üretir. "Yalnız tohum aralığı" bu girdiler sabitlenmedikçe bir veri kümesi tanımı olmaz.
- Sızıntı açısından: test ile eğitimin ayrıklığı tohum aralığıyla güvenceye alınır (CLAUDE.md kural 7, §4.3). Ama farklı tohumlar şablon üreticide aynı ya da neredeyse aynı notu verebilir. Ayrıklık, metin ya da altın okuma özeti düzeyinde bir mükerrer denetimiyle ölçülmeli. Bu denetim dosya olmadan da yapılabilir, ama sonucunun kanıtı dosyayla saklanır.
- Dinamik örneklemeyle birlikte hangi vakaların gerçekten eğitime girdiği eğitim günlüğüne bağlı olur. Bunu kayıt altına almak, sabit havuzdan bağımsız ayrı bir iştir.
- Tez savunması açısından: hakem "eğitim verisini göster" dediğinde, dosya ve özeti (hash) sürüm farkından etkilenmez. Tohum aralığının tekrar üretilebilmesi ise ortam dosyasına (R7, P20) bağlıdır.

## 5. (d) "10.000-50.000" için atıf önerisi

Bu kaynaklar savunmayı destekler; hiçbiri aralığı doğrudan kanıtlamaz:

1. Tan vd. 2025, arXiv:2509.25300: veri kısıtlıyken tekrar zararsız (τ ≤ 25). 10K havuz birkaç epoch'la yeterli.
2. Yu vd. 2025 (DAPO), arXiv:2503.14476: 17K prompt ve dinamik örnekleme. Atılan gruplar yüzünden havuzda pay bırakmak gerekir.
3. Cobbe vd. 2019 (Procgen), arXiv:1912.01588: prosedürel ortamda genelleme için ~10.000 seviye ve tohumla tanımlı ayrık eğitim/test.
4. Zhang vd. 2025 (Med-RLVR), arXiv:2502.19655: tıpta 3B modelde 10.178 soru ve 10 epoch.
5. Cheng vd. 2026 (IsoCompute), arXiv:2603.12151: küçük havuz erken aşırı öğrenir (500'e karşı 6K).
6. Karşı kanıt olarak dürüstçe atıf: Wang vd. 2025 (arXiv:2504.20571), Jin vd. (arXiv:2511.05993), Bauer vd. 2026 (arXiv:2604.18381). Az veri de işe yarayabilir, ama bulgular Qwen-Math'e ve matematiğe özgü olabilir (Shao vd., arXiv:2506.10947).

Önerilen tez cümlesi (taslak): "Havuz boyutu, RLVR'de eşsiz örnek sayısının tekrar ve zorluk dağılımı kadar belirleyici olmadığını gösteren bulgular (Tan vd. 2025; Wang vd. 2025) ile prosedürel ortamlarda genelleme açığının yaklaşık 10^4 örnekte kapandığı gözlemi (Cobbe vd. 2019) arasında, dinamik örneklemenin (Yu vd. 2025) atacağı payı da karşılayacak biçimde 10.000-50.000 seçildi; üst sınır hesapla belirlenir."

## 6. Tavsiye

- 10.000 vakalık dosyayı şimdi yazmayın. Kural tabanı (kub.json) donmadan yazılan dosya bayatlar; yeniden üretmek gerekir.
- Şimdi yalnız tohum aralığı ayırma kararı verilebilir, ayrık ve kalıcı biçimde: eğitim, test ve SFT aralıkları. Test bileşimi zaten İP1'de sabitleniyor.
- GRPO başlarken (Kart 1.4 / 2.7, kural tabanı dondurulduktan sonra) havuzu bir kez dosyaya yazın. Dosyanın yanına bir manifest koyun: tohum aralığı, git commit, kub.json hash'i, GeneratorConfig, Python sürümü, dosya hash'i, mükerrer denetimi sonucu. Eğitim bu dosyadan okusun. Çalışma anında üretim yalnız 50K üstü ya da tekrarsız akış gerekirse düşünülsün.
- Havuz boyutunu sabit bir sayı olarak değil, ölçerek seçin. SFT sonrası 1.000 tohumda sıfır varyanslı grup oranına bakın. Oran yüksekse havuzu büyütmek yerine zor vaka payını artırmak literatüre daha uygun (DAPO, Bae vd., Bauer vd.).

## Doğrulanamayanlar

- 10K ile 50K+ arasını doğrudan karşılaştıran bir RLVR çalışması.
- 0,5B-2B modeller için tekrar (τ) eşiği.
- Python `random` tekrar üretim garantisinin belge metni.
- Reasoning Gym, Enigmata ve Logic-RL'de verinin önceden mi yazıldığı, yoksa çalışma anında mı üretildiği.
- DeepSeekMath ve ProRL veri boyutları.
- Tulu 3 RLVR toplam boyutu.
- Qwen3.5-2B'ye özgü RLVR veri boyutu bulgusu (aranmadı ya da bulunamadı).
