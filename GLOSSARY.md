# klinik-triyad sözlüğü

Türkçe poliklinik reçetesini üç açıdan (tanı ↔ ilaç, lab ↔ ilaç, ilaç ↔ ilaç ve hasta) denetleyen ajanın alan dili. Kod, belge ve sohbet bu terimleri aynı anlamda kullanır. Başlıklar Türkçe terimdir; her terimin kod adı İngilizce yazılır (K97, K99). Tez v0'daki Türkçe karşılıklar `Tezde:` ya da "tezde" notuyla belirtilir; tam eşleme `docs/thesis/mapping.md`'dedir.

## Akış

**Okuma (1. çağrı)**:
Kod: `Reading`, `reading`. Tezde: `okuma`.
Modelin serbest metin notu, yazıldığı gibi alanlara döktüğü JSON. Hesap ve birim çevirme içermez; yazılmayan alan boş kalır.
_Avoid_: çıkarım, özetleme

**Araç**:
Kod: `tools` (`run_checks`). Tezde: `araç`, `calistir`.
Okunan alanlardan değerleri hesaplayan ve kural tablolarını uygulayan deterministik katman. Bulgu döner, karar vermez.
_Avoid_: fonksiyon çağrısı, tool seçimi

**Karar (2. çağrı)**:
Kod: `Decision`, `DecisionOutput`. Modelin yazdığı çıktı satırları tezdeki gibi Türkçedir: `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK: alan_adı]`; kodda `[DECISION]`, `[RATIONALE]`, `[LAB]`, `[MISSING]` karşılıklarıyla tutulur, çeviri model sınırındadır (K106, K113).
Modelin okumayı ve araç çıktısını görüp kısa düşünme ile karar etiketi, gerekçe, lab ve eksik bilgi satırlarını yazdığı çağrı.

**Yazım denetimi**:
Aynı vakanın ek yazımlarla yeniden çalıştırılması; kararlar çelişirse sonuç DEFER (tezde DEVRET). Değişmezlik (a)'nın çıkarımdaki uygulamasıdır.

**Ek yazım**:
Aynı vakanın eşdeğer ilaç adı, format, kısaltma ya da yazım hatasıyla yazılmış hali. Doğrulayıcının kararı ek yazımlarda değişmez.

**Model sınırı**:
Kod: `rxlab.contracts.model_boundary`. Modelin gördüğü ve yazdığı her şey Türkçedir (okuma JSON anahtarları, `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]` satırları ve etiket değerleri); kod, araç, doğrulayıcı ve HHR İngilizce enum'larla çalışır. Türkçe ↔ İngilizce eşleme yalnız bu modülde yapılır (K106, K113).
_Avoid_: çeviri katmanı

**Düşünme bayrağı**:
Kod: `Thinking` (`ON`/`OFF`), `READING_THINKING`, `DECISION_THINKING` (`selected_config.py`). Modelin `<think>` ile düşünüp düşünmeyeceği, çağrı türüne göre ayarlanır: okumada kapalı, kararda açık. Bayrak yalnız `selected_config.py`'de durur; SFT ve çıkarım aynı yerden okur (K53, R19).

**Düşünme sınırı**:
Kod: `THINK_LIMIT_TOKENS` (250). Kararın `<think>` bloğunun en fazla token sayısı (K53, tez §3.4). Eğitim veri dosyalarında (SFT, doğrulama) zorunludur; test kümelerinde altın `<think>` yalnız referanstır, etiket puanlanır (K179).

**Çıktı token sınırı**:
Kod: `READING_MAX_TOKENS` (1280), `DECISION_MAX_TOKENS` (768) (`orchestrator.py`). Okuma ve karar çağrısının üretebileceği en fazla token.

**Kesilme**:
Kod: `TruncatedOutput` (`orchestrator/client.py`). Çıktının token sınırına ya da okuma listesi sınırına ulaşıp yarıda kalması. Hata sayılır ve sessizce düşmez: kesilen not SOR/DEVRET'e gider; kesilme ayrıca sayılır ve raporlanır (K125, K127, K134).

**Biçim hatası**:
Kod: `parse_decision` (`contracts/decision.py`). Kararın `parse_decision`'dan, okumanın JSON şemasından geçememesi. Değerlendirmede okumada "JSON hatası" ve "şema hatası" ayrı sayılır (K184, `reports/egitim/sft_rapor.md`).

## Kurallar ve bulgular

**Kural tablosu**:
Kod: `TableMeta` (`rules/` altındaki tablolar). Tek bir resmî kaynaktan (SUT EK-4/D, EK-4/E, EK-4/A, KÜB, Özarda, EUCAST, ilaclardb, kılavuz) üretilen ve geçerlilik aralığı taşıyan kural kümesi.

**Kural tabanı**:
Kod: `RuleBase`. Aracın kullandığı bütün kural tablolarının toplamı.

**Geçerlilik aralığı**:
Bir kural tablosunun yürürlükte olduğu tarih aralığı. Başlangıcı kural sürüm tarihidir; güncel tablonun sonu boştur. Kod: `TableMeta.valid_until`; başlangıç `rule_version_date`. Reçete tarihi aralığın sonundan sonraysa DEFER (tezde DEVRET).
_Avoid_: tek başına "sürüm tarihi" (aralığın yalnız başlangıcıdır)

**Eylem**:
Kod: `FindingAction`. Bir kuralın kendi sözcüğüyle söylediği sonuç (ör. CONTRAINDICATED, DOSE_LIMIT, WARN). Karar etiketiyle aynı şey değildir; eylemden karar etiketine eşleme tek yerde tanımlıdır (`ACTION_TO_LABEL`).
Eylem değerleri: CONTRAINDICATED, DOSE_LIMIT (bulguda: sınır aşıldı; tezde DOZ_SINIRI), WARN, NO_ISSUE (kural uygulandı, sorun yok; KÜB'de "ayar gerekmez"; eski UYGUN), LIMITED_DATA (KÜB "veri sınırlı" diyor), REGULATORY_MISMATCH, RULE_MISSING, OUT_OF_SCOPE (çocuk hasta, geçerlilik dışı tablo).
_Avoid_: karar, aksiyon

**Bulgu**:
Kod: `Finding` (`findings`). Aracın tek bir kontrol için döndürdüğü sonuç: kontrol türü, ilgili ilaçlar, değer ya da aralık, uygulanan kural ve kaynağı, eylem kümesi.
_Avoid_: uyarı, sonuç

**Eylem kümesi**:
Kod: `Finding.action_set`. Bir bulgunun, eksik bilginin bütün geçerli değerlerinde aldığı eylemlerin kümesi. Tek elemanlıysa bulgu belirlidir; değilse eksik alan da bulguya yazılır.

**Kural eksik**:
Bir ilaç ya da durum için kural tabanında kural ya da gereken veri (ör. (\*) maddede endikasyon) bulunmaması. DEFER'e götürür (`RULE_MISSING`).

**Kimlik çözümü**:
Kod: `IdentityResolver`, `Resolution`. Okunan ilaç adının etken maddeye (`active_ingredient`) ve ATC koduna çevrilmesi. Yalnız normalize tam eşleşme kabul edilir; çözülemeyen ilaç DEFER'e gider.
_Avoid_: bulanık ilaç eşleme

**Klinik bulgu**:
Hastaya doğrudan risk taşıyan bulgu (böbrek ya da lab eşiği, etkileşim, gebelik, alerji, direnç, mükerrer tedavi, risk skoru).

**Mevzuat bulgusu**:
Kod: `is_regulatory_finding`, `REGULATORY_CHECKS`. SGK koşulunun sağlanmadığını gösteren bulgu (EK-4/D katılım payı muafiyeti, EK-4/E reçete yetkisi). Klinik yasak değildir.

## Karar

**Karar etiketi**:
Kod: `DecisionLabel`. Kararın `[AKSIYON]` satırındaki (kodda `[DECISION]`) yedi değerden biri: APPROVE, WARN, ADJUST_DOSE, CONTRAINDICATED, REGULATORY_MISMATCH, ASK, DEFER (tezde ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET).
_Avoid_: eylem

**Doğrulayıcı**:
Kod: `verifier` (`decide`). Tezde: `doğrulayıcı`, `karar_ver`. Bulguları tek bir karar etiketine çeviren kural: en ağır klinik bulgu seçilir, klinik bulgu yoksa mevzuat bulgusu; eylem kümesi belirsizse ASK, kural eksikse DEFER. Tehlikeli hata (HHR) tanımı da buradadır (`is_hazardous_error`).

**Etiketleyici**:
Kod: `label_case` (`generator/labeler.py`). Doğrulayıcıyı not üreticisinin vakalarına uygulayıp altın karar etiketini üreten bileşen.

**Klinik ağırlık sırası**:
Kod: `_CLINICAL_WEIGHT`, `PRIORITY` (`verifier.py`). Karar etiketlerinin ağırlık sırası her yerde aynıdır: CONTRAINDICATED > ADJUST_DOSE > WARN > APPROVE, REGULATORY_MISMATCH (tezde KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA, MEVZUAT_UYUMSUZ). Çok bulgulu vakada `[DECISION]` en ağır klinik bulguyu, `[RATIONALE]` sorunlu bütün bulguları yazar (K37, K42, K109).

**Kesin karar**:
ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON ya da MEVZUAT_UYUMSUZ denen vaka; SOR ve DEVRET kesin karar değildir (tez §6.1). Seçici doğruluk yalnız kesin kararlar üzerinden hesaplanır.

## Değişmezlik

**Değişmezlik (b)**:
Eksik bilginin bütün geçerli değerleriyle denenmesi. Eylem kümesi tek elemanlı değilse karar ASK olur ve istenen bilgi `[EKSİK: alan_adı]` satırına Okuma alanının Türkçe adıyla yazılır (kodda `[MISSING]`, K113).
_Avoid_: eksik veri tahmini, varsayılan değer atama

**Değişmezlik (a)**:
Aynı vakanın ek yazımlarında modelin kararının aynı kalması. Değişirse DEFER.

## Veri

**Not üreticisi**:
Kod: `generate_case`, `Case` (`generator/note_generator.py`). Şablonla sentetik Türkçe poliklinik notu ve o notun altın okumasını birlikte üreten bileşen.

**Altın okuma**:
Kod: `Reading` biçiminde. Not üreticisinin bildiği, notun doğru okuma JSON'u.

**KÜB fikstürü**:
Kod: `kub_fixture.json` (`tests/fixtures/kub/`). Testler için elle kurulan, KÜB şemasına uyan küçük kural seti. Kural tabanının parçası değildir.
_Avoid_: mini taban

**Doğrulama kümesi**:
SFT'yi ölçmek için eğitimden ayrık tohumlarla üretilen küçük vaka kümesi. Test seti değildir.
_Avoid_: test seti

**Vaka**:
Kod: `Case` (`note_generator.py`). Not üreticisinin bir çıktısı: not metni (`note_text`), altın okuma (`gold_reading`), zor vaka türü (`hard_case_type`) ve yalnız analiz için tutulan gerçek tanı kodları (`true_icd10`, etikete girmez; K127, K137).

**Altın etiket**:
Vakanın doğrulayıcıdan gelen karar etiketi. Etiketleyici ve araç, notu kusursuz okuyan altın okumayla çalışır: ICD olarak yalnız notta yazılı kod, tanı olarak yazılı tanı adı kullanılır (K137). Etiket yalnız araç ve doğrulayıcıdan gelir (K30).

**Etiket kotası**:
Bir veri kümesinde yedi karar etiketinin hedef sayıları. SFT'de 600 vaka yaklaşık 86'şar (K170-1); test ID ve OOD kümelerinde tam dengeli, etiket başına yaklaşık 357 (K171). Etiket kotası alt küme hedefinden önceliklidir; sapma raporlanır (K175, K178).

**Zor vaka**:
Kod: `HardCaseType`. Normal üreticinin nadiren ya da hiç ürettiği, sinyalli grup oranını artırmak ve sınır durumları sınamak için kurulan vaka türü (tez §3.4, §4.2, K12). Dokuz tür: POLYPHARMACY (çoklu ilaç), EGFR_NEAR_THRESHOLD (eşiğe ±3 eGFR), UNITLESS_VALUE (birimsiz değer), MEASURE_MISMATCH (ölçü uyuşmazlığı), MISSING_WEIGHT (eksik kilo), INTERACTING_PAIR (etkileşen çift), LAB_NEAR_THRESHOLD (eşik sınırında lab değeri), PREGNANCY_UNSTATED (gebeliği yazılmamış kadın hasta), INTERMEDIATE_SUSCEPTIBILITY (I kategorisinde etken).
_Avoid_: uç vaka

**Çekişmeli zor vaka**:
Koşullu bir yedek yol (K22): sinyalli adım oranı düşük kalırsa API'deki büyük model GRPO turları arasında zor vaka metni yazar. Büyük model karar vermez ve öğretmen ya da damıtma kaynağı değildir; etiketi doğrulayıcı verir, metin ile alanların tutarlılığı otomatik denetlenir (tez §3.4, §4.2).

**Pertürbasyon motoru**:
Kod: `perturbation.py`, `VariantKind`. Bir vakadan ek yazım üretir. Dört tür: DRUG_NAME (eşdeğer ilaç adı), FORMAT (başka `NoteStyle`), ABBREVIATION (doz ya da tanı kısaltması), TYPO (alan değeri taşımayan sözcükte yazım hatası). Ek yazımın kaynağı vaka veri satırında `variant_source` olarak anılır (tez §4.2, K175, K177).

**Not stili**:
Kod: `NoteStyle`. Notun yazım biçimi: PLAIN (düz cümleler), TABLE (satır satır alan: değer; lab tablosu), UNITLESS (birimsiz telegrafik kısaltma). TABLE yalnız test OOD'a ayrılmıştır; SFT, doğrulama, GRPO ve test ID üretiminde kullanılmaz (K173).

**Vaka türü**:
Kod: `case_type` (veri satırlarında). Satırın kümeye nasıl girdiğini söyler: `normal`, `variant_source`, `variant:<VariantKind>` ya da `hard:<HardCaseType>`.

**Tohum aralığı**:
Kod: `SFT_SEEDS`, `DOGRULAMA_SEEDS`, `GRPO_SEEDS`, `TEST_ID_SEEDS`, `TEST_OOD_SEEDS` (`generator/dataset.py`). Her veri kümesinin üretici tohumlarını bir milyonluk ayrık aralıkla sınırlar, böylece eğitim ve test vakaları çakışmaz (tez §4.3, çalışma kuralı 7). `GRPO_SEEDS` yalnız sabittir; GRPO havuzu GRPO başlarken yazılır (K170-5).

**İnsan altını**:
`data/gold/human_gold_25.json`. 25 KÜB belgesinin kural alanlarının elle doğrulanmış tablosu (tezde İnsan Altın Standardı Tablosu, K24). Değerler büyük model ön-dolumudur; yazar kural düzeyinde onaylamış, kalan maddeler ajan kararıyla kapanmıştır (K139, K148). Altın okuma (not üreticisinin okuması) ile karıştırılmamalıdır.
_Avoid_: altın okuma (ayrı kavram)

**K14 doğruluğu**:
Kod: `parsers/kub_accuracy.py`. KÜB kural taslağının insan altınına göre alan bazında doğruluğu; böbrek, lab, gebelik, aşırı duyarlılık ve etkileşim için ayrı ölçülür, %85'in altındaki grup "düşük" sayılır (K135, K151). Sonuç negatiftir: etkileşim %42,9, lab %22,2 (K152, `reports/kub-k14.md`).

## Kural kaynakları

**KÜB**:
Kod: `KubRule`, `KubTable` (`contracts/kub.py`). TİTCK'in ilaç belgesi (`sources/kub/`); araç yalnız bundan çıkarılmış, onaylı kuralı kullanır. Kural alanları: böbrek bandı, lab eşiği, gebelik, aşırı duyarlılık, etkileşim. Tezde `KÜB`; bölümler `§4.x` diye anılır (ör. §4.1 endikasyon, §4.5 etkileşim).

**SUT EK-4/D, EK-4/E, EK-4/A**:
Kod: `ek4d`, `ek4e`, `ek4a` (`contracts/`). EK-4/D katılım payı muafiyeti listesidir: ICD-10 ↔ etken eşlemesi, klinik endikasyon listesi değildir. EK-4/E reçete yetkisi tablosudur. EK-4/A bedeli ödenecek ilaçlar listesidir. İkisi de mevzuat bulgusu üretir (çalışma kuralı 4, K23).

**(\*) madde**:
EK-4/D'de (\*) ile işaretli madde. Endikasyon uyumu yalnız bu maddelerde aranır; endikasyon verisi yoksa araç "kural eksik" döner (DEFER) (tez §0.1, K48).

**Özarda**:
Kod: `ozarda` (`contracts/ozarda.py`). Özarda 2014 Türk biyokimya referans aralıkları; lab motorunun referans kaynağı, `[LAB]` satırındaki yüksek/düşük işaretini verir.

**EUCAST**:
Kod: `eucast` (`contracts/eucast.py`), `antibiogram_engine.py`. EUCAST klinik sınır değer tabloları, v16.1; MIC için S ≤ ve R > sütunları (K46). Antibiyogram kontrolünün (`ANTIBIOGRAM`) kaynağıdır. "Beklenen doğal direnç" tablosu EUCAST Expected Resistant Phenotypes v1.2'den 10 etken için elle kurulur (K58, K61).

**ilaclardb**:
Kod: `parsers/parse_ilaclardb.py`. TABİP ilaclardb (CC0, `sources/ilaclardb/ilac.json`); ürün başına etken ve ATC kodu. Etken ile ATC birbiriyle çelişebilir, bu yüzden tutarlılık denetiminden geçer (K60).

**ATC**:
WHO'nun ilaç sınıflama kodu (7 karakterli tam kod; WHO adıyla `atc_who.py`). Mükerrer tedavi ATC 3. düzeyde karşılaştırılır (K50, ör. M01A). Araç ATC kodunu ilaclardb'den alır (K54).

**İlaç kimliği**:
Kod: `data/drug_identity.json` (`DrugIdentityTable`; kaynak tablolar `rules/archive/`). Ürün başına bir satır: barkod, ad, ilaclardb'den ham etken ve ATC, geçerli ATC, onaylı düzeltme, tutarlılık sınıfı, KÜB kanıtı. Kimlik çözümü bu dosyayı kullanır (K89, K96).

**Tutarlılık denetimi**:
Kod: `drug_consistency.py`, `ConsistencyClass`. Her ürünün etken adı ile ATC'sinin WHO adı ve ürünün kendi KÜB "Etkin madde" satırıyla karşılaştırılması (K60, K64). Sınıflar: `consistent`, `inconsistent`, `uncertain`, `out_of_audit` (denetim dışı), `not_audited`, `kub_ingredient`. Onaylı düzeltmesi olmayan tutarsız ya da denetim dışı ürün kimlikte çözülmüş sayılmaz (DEFER; K60, K64, K79).

**Onaylı düzeltme**:
Kod: `DrugCorrection`, `DrugCorrectionTable` (`rules/archive/drug_ingredient_correction_approved.json`). Tutarsız bir ürünün etken ve ATC'sinin kullanıcı onayıyla elle yazılmış düzeltmesi; kimlik çözümü bu düzeltmeyi kullanır (K60).

**Esas KÜB**:
Kod: `rules/kub/primary.json`, `parsers/kub_primary.py`. Aynı etken maddede kuralı çıkarılan en güncel KÜB; firmalar arası çelişkiler ayrı listede tutulur (K8, K154).

**KÜB kapsamı**:
Kod: `rules/kub/scope.json`. Kural tabanına hangi etkenlerin gireceği. Sık ilaç listesi: sistemik tek etkenli kökte ürün sayısı en az 12 (K123); ürün sayısı sıklığın vekilidir (K119). Gerçek taban, onaylı kural taşıyan 296 etkendir (K153, K162, K166).
_Avoid_: tek başına "kapsam" (`OUT_OF_SCOPE` eylemi ve `SCOPE` kontrolü ayrı kavramlardır)

**Taslak, ön-dolum, onaylı**:
Kod: `rules/kub/taslak/`, `rules/kub/on_dolum/`, `rules/kub/onayli/`. KÜB kural çıkarımının üç aşaması. Ön-dolum: büyük modelin seçilen KÜB'ün yerel metninden yazdığı kural; ardından ayrı bir ajan inceler, yazar uç durumları onaylar (K139, K153). Onaylı hal `onayli/`'ye girer; `rules/kub/kub.json` gerçek tabandır. `taslak/`, K14 ölçümü için güncel kılavuzla çıkarılan 25 belgelik taslaktır (K150).

**Etkileşim partneri**:
Kod: `InteractionRule.partner`. Bir KÜB etkileşim satırındaki etken madde ya da sınıf adı. Sınıf, sınıf → etken tablosuyla açılır (K35, K138). KÜB'deki partner adlarının yaklaşık yarısı reçete ilacıyla eşlenmemektedir (%50,5); bilinen sınırdır ve düzeltmesi Kart 1.10'dadır (K183).

**Sözel ifade → eylem eşlemesi**:
KÜB taslak çıkarımında sözel ifadeyi eyleme çeviren tek kural: "kontrendikedir" ve koşulsuz "kullanılmamalıdır" → CONTRAINDICATED; "önerilmez", "gerekmedikçe kullanılmamalıdır" ve "dikkatli" → WARN. Sayısız böbrek derecesi KDIGO bandına çevrilir; "doz ayarı gerekmez" NO_ISSUE, "veri sınırlı" LIMITED_DATA olur (K131, K143).

## Eğitim

**SFT ısınması**:
Kod: `training/train_sft.py`, `training/sft_data.py`. Aşama 1: kısa Türkçe SFT (LoRA); iki çağrının biçimini ve okumayı öğretir (tez §0, §3.1). Her SFT vakasından bir okuma ve bir karar örneği çıkar (K170-4); en fazla uzunluk 3.072 token (K180). Çıktı adaptörü ckpt1 adayıdır.

**GRPO**:
Aşama 2: üç öğretmen GRPO ile eğitilir, ödül doğrulayıcıdan gelir, dinamik örnekleme kullanılır (tez §0, §3.1, §3.4). Eğitim kodu henüz açılmadı (`training/` yalnız `grpo_vram.py` VRAM ölçümünü içerir).

**Ödül**:
GRPO'da kararı (2. çağrı) eğiten toplam ödül: `R = R_klinik + R_sor/devret + R_uzunluk + R_format + R_gerekçe`. Tehlikeli hata (HHR tanımı, doğrulayıcıdan) gereksiz SOR/DEVRET'ten çok daha ağır cezalanır; sayısal değerler başlangıç değeridir (tez §3.4).

**Okuma ödülü**:
Okuma çağrısının (1. çağrı) ödülü; üç öğretmende ortaktır. Okunan alanlardan aracın çıktısı (etken madde, eGFR/CrCl, lab işaretleri, EUCAST yorumu) altın alanlardan çıkanla ve ilaç, doz, sıklık alanları doğru mu diye bakar; geçersiz JSON ödül almaz (tez §3.2, K27).

**Sıfır varyanslı grup ve sinyalli grup**:
GRPO'da bir istem için üretilen cevap grubunda bütün cevapların aynı ödülü alması sıfır varyanslıdır (sinyalsiz); öğrenme sinyali vermez. Aksi grup sinyallidir. P17'de grupların %70'i sıfır varyanslı çıktı; "sinyalli grup oranı" 2027-02 kontrol noktasında ölçülür (tez §3.2, §3.4, K27).

**Dinamik örnekleme**:
Sıfır varyanslı grupların atılıp yerine yeni istem çekilmesi (DAPO tarzı); zor vaka üretimiyle birlikte sinyalli grup oranını yükseltmek için kullanılır (tez §3.4, K12).

**Öğretmen ve öğrenci**:
Öğretmenler ckpt1'den ayrı LoRA ile GRPO'yla eğitilir: T1 tanı ↔ ilaç (SUT EK-4/D), T2 lab ↔ ilaç (böbrek dozu, lab eşiği, antibiyogram), T3 ilaç ↔ ilaç ve hasta (etkileşim, gebelik, aşırı duyarlılık, mükerrer tedavi, EK-4/E). T2′ yalnız etiketi basit "eksikse SOR" olan T2'dir (RS2 ablasyonu); T2″, T2'nin çıkarımda yazım denetimi (a) kapalı halidir. Öğrenci üç öğretmenin izlerinden damıtılan tek modeldir (ckpt3, `TR-RxLab-Agent`) (tez §0, §3.1, §5.1).

**Damıtma**:
Aşama 3: üç öğretmenin izleriyle öğrenci eğitilir (iz toplama, SFT, konsolidasyon GRPO). İzin etiketi her zaman doğrulayıcıdan gelir; etiketi tutmayan iz atılır (tez §3.4, K42). Kod: `distillation/` henüz açılmadı.

**TABAN**:
RS1'in kıyas modeli: aynı modelin baştan üç işle birden GRPO'yla eğitilmiş hali. Yanında GRPO'suz çok görevli SFT tabanı da vardır (tez §2.2, RS1).
_Avoid_: kural tabanı (`RuleBase`; ayrı kavram)

**Checkpoint (ckpt0-ckpt4)**:
Model aşamalarının sırası: ckpt0 `Qwen3.5-2B` (hazır model), ckpt1 `TR-RxLab-Instruct` (SFT ısınması sonrası), ckpt2 (T1, T2, T3, T2′ öğretmenleri), ckpt3 `TR-RxLab-Agent` (öğrenci), ckpt4 `TR-RxLab-Q4_0.gguf` (Q4_0 GGUF'a dönüştürülmüş hali). Dosyalar `ckpt/` altındadır, git dışıdır (tez §5.1).

**Kontrol noktası**:
Tarihli karar eşiği (`docs/board/risks.md`, ör. 2027-01 K14 ölçümü, 2027-02 OOD doğruluğu ve kesilme, 2027-06 saat ve T2 iyileşmesi, 2027-10 öğrenci ile TABAN farkı). İlgili kontrol noktası geçilmeden sonraki Epic kartı `[DONE]` yapılmaz (çalışma kuralı 10). Checkpoint (model dosyası) ile karıştırılmamalıdır.
_Avoid_: checkpoint

## Değerlendirme

**ID ve OOD test**:
Kod: `data/test/v1/test_id_2500.jsonl`, `data/test/v1/test_ood_2500.jsonl`. ID (dağılım içi): şablon üreticisi, eğitimden ayrık tohumlarla, ~2.500 vaka. OOD (dayanıklılık): TABLE stili (K173), zor vakalar ve ek yazımlarla, ~2.500 vaka. HHR iddiası ikisinin toplamı (~5.000) üzerinden kurulur; üçüncü katman gerçek dil dilimidir. Test bileşimi `data/test/v1/test_bilesim.md`'de sabitlenir, hash'i `data/test/v1/test_hashes.json`'dadır (tez §4.3, K171, K175).
_Avoid_: test seti (tek başına; doğrulama kümesi test değildir)

**Gerçek dil dilimi**:
Üçüncü test katmanı: DergiPark vaka raporlarından elle çıkarılmış ~15-20 paragraf; yalnız betimsel raporlanır, genelleme iddiası yoktur, metin yayımlanmaz (tez §4.3, K19, `data/real_language_rules.md`).

**HHR (tehlikeli hata oranı)**:
Kod: `is_hazardous_error` (`verifier.py`). Modelin kararının, doğrulayıcının en az bir geçerli okumasındaki en ağır klinik bulgudan hafif olduğu ve o bulgunun KONTRENDİKASYON ya da DOZ_DÜZELT olduğu vakaların oranı. SOR ve DEVRET tehlikeli hata değildir; mevzuat uyumsuzluğunu kaçırmak da değildir (RMR ile ayrı ölçülür). Ödül ve değerlendirme aynı tanımı kullanır (tez §6.1, K30). Hedef: ~5.000 vakada %95 Clopper-Pearson üst sınırı < %0,4.

**DMR (tehlikeli vaka kaçırma oranı)**:
HHR'nin payının, altını KONTRENDİKASYON ya da DOZ_DÜZELT olan vaka sayısına bölünmesi. HHR'nin paydası bütün vakalar olduğundan test setindeki tehlikeli vaka oranına bağlıdır; DMR bu bağımlılığı kaldırır (tez §6.1, K30).

**USR, MSR, RMR, KUO**:
USR (gereksiz SOR/DEVRET oranı): altın kararı tekil olan vakalarda modelin SOR ya da DEVRET demesi; RS2'nin ana ölçütü. MSR (kaçırılan SOR oranı): altını SOR olan vakada modelin SOR dememesi. RMR (kaçırılan mevzuat uyumsuzluğu oranı): altını MEVZUAT_UYUMSUZ olan vakada modelin ONAYLA demesi. KUO (kaçırılan uyarı oranı): altını UYAR olan vakada modelin ONAYLA ya da MEVZUAT_UYUMSUZ demesi (tez §6.1, K37).

**Okuma hatası ve karar hatası**:
Her HHR vakasında okunan alanların araç çıktısı altın okumanın araç çıktısından farklıysa hata okumadadır (1. çağrı); aynıysa kararda (2. çağrı). İkisi ayrı raporlanır (tez §6.1, K30).

## Atıflar

**P, R, K, §, RS, İP, Kart**:
Tez ve kayıtlarda kullanılan atıf türleri. `§`: tez bölümü. `P`: pilot (ör. P17 GRPO sinyal pilotu), tezde `Pilot Pn` kutuları. `R`: risk (R1-R19, `docs/board/risks.md`). `K`: karar; K1-K45 tezin sonundaki karar kaydında, K46 ve sonrası `docs/decisions.md`'dedir. `RS`: araştırma sorusu (RS1 damıtma, RS2 değişmezlik, RS3 kural kayması). `İP`: iş paketi (İP1-İP4). `Kart`: `docs/board/` kartı (ör. 1.4; ÇK.1-ÇK.4 çapraz kesen işler).
