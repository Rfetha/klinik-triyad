# Epic 1 kanıt arşivi

Pano kartlarındaki bitmiş alt görevlerin ve "Geçmiş (özet)" bölümlerinin tam metni. 2026-11-14'te `docs/board/epic1-data-tools-sft.md`'den değiştirilmeden taşındı; kartta tek satır ve buraya atıf kalır.

> Tarihsel kayıt: bu dosyadaki eski ad ve yol atıfları yalnız yol/komut olarak güncellendi; kanıt çıktıları ve sayılar olduğu gibi durur. Eski adlar: `docs/thesis/mapping.md`.

## Kart 1.1

### Kart 1.1 geçmiş

- EK-4/D 8.2 ve kendi ICD'li ilaç yaprakları K66 ile düzeltildi (`3170cb7` `5110b99`; `ek4d_atc` bağ 524 → 531).
- K64 KÜB "Etkin madde" kanıtı bağlandı (`d6553e0` `7ae0da1` `b00a2ca` `b1bc20b` `2da10f4` `88c28e4`; inceleme düzeltmeleri `d15fcfb` `7167739` `05088e5` `4dd0344` `6b6bf10`). 100'lük örneklem (tohum 20261114): gerçek yanlış 5/100, Wilson %95 [%2,2; %11,2]; yalnız KÜB'üne ulaşılan 845 ürünlük alt evren için geçerli, ulaşılamayan 4.039 tutarlı ürüne genelleme yok (`reports/2.8-kub-orneklem.md`).
- K71 2.8 tarafı: kardeş KÜB işareti, `kub_etken` sınıfı (31 ürün), 172 "KÜB farklı" ürünün elle sınıflaması (`e762362` `83a615e` `10d95cd` `df0799a`).
- K73 onay oturumu: 239 düzeltme `rules/archive/drug_ingredient_correction_approved.json` (`5d4703b`; 189 TİTCK kanıtlı + 50 KÜB gerçek etken hatası), ester/ön-ilaç 10 ürün (a)'ya (`2cd6ed0`), `ilac_tutarlilik` yeniden üretildi (`8a5898e`).

### 1.1.a

`parse_sut.py` (EK-4/D): `rules/ek4d.json`, sürüm 2026-09-05 (`6bfca5d` `16af4cf`); ham satır 2.860 = pilot, ICD satırı 2.535, düğüm 859 / yaprak 708 / (*) yaprak 234 (pilot 821 / 678 / 227); sapma: pilot numaradan sonra boşluksuz 37 düğümü ve `9.2.1. 6-Merkaptopürin`'i düşürüyordu, plandaki 223 tekrarlanamadı.

### 1.1.b

`parse_sut.py` (EK-4/E): `rules/ek4e.json`, `rules/ek4e_manual.json` (`d1a4b24` `42da4fa` `22a1906` `0f9df0d` `ffad9f3`); 302 tablo satırı, KY 78 / UH-P 36 / EHU 29 / "UH-P, A 72" 15 pilotla birebir; 273 ilaç satırı (pilot 274 bir başlığı sayıyor), 233 geçerli; serbest metin 78 (tez ~40), 13'ü DEVRET, taslak kullanıcı onaylı 2026-11-13.

### 1.1.c

`parse_sut.py` (EK-4/A): `rules/ek4a.json` (`22a1906`); 8.183 barkod, ilaclardb eşleşmesi 6.515 (%79,6), sürüm 2026-10-02.

### 1.1.d

`parse_ilaclardb.py`: `rules/archive/drug_ilaclardb_raw.json` (`5e0cdac` `ff51042`), 7.987 ürün, ATC 7.987'sinde dolu, tekil ham etken 1.065 (ayrıştırılınca 1.172); ATC'den kurtarılan 0 (K55), yerine elle `rules/atc_ingredient_manual.json` (M01AE01 + M01AE51, 55 ürün); 8 test markasında 6/8, Glucophage ve Gabateva ilaclardb'de yok, negatif sonuç (K55); Largopen J01CA04 `2bd5295`, `kub_baslik` `a43e033`; K60/K64 etken–ATC tutarlılık denetimi (`6f9155c` `d1c4d06` `aed5c1e` `e75bcb7` `385aa16` `a6a007e` `43a1c5f`) Durum satırında; `tests/parsers/test_parse_ilaclardb.py`.

### 1.1.e

EK-4/D yapraklarını ATC'ye bağla: `rules/ek4d_atc.json`, `rules/ek4d_unmatched.json` (`be16309`); 658 yaprak, bağlı 524 (tam 190, tek adaylı önek 29, elle 305), eşleşmeyen 134; pilot tabanı 271/493; çoklu adaylı önek yanlış pozitif verdiği için reddedildi.

### 1.1.f

126 sınıf maddesi: `rules/drug_class_mapping_ek4d.json` 434 satır, kullanıcı onaylı 2026-11-13 (`a94e9da`); eşleşmeyen 134 yaprağın hepsinde onaylı boş satır ve gerekçe, KURAL_EKSIK → DEVRET (`test_eslesmeyenlerin_hepsinin_bos_taslak_satiri_var`); sınıf bayrağı güvenilmez (~110 sınıf kaçıyor), sapma: "eşlenmemiş 0" yerine bu.

### 1.1.g

`parse_ozarda.py`: `rules/ozarda.json` (`61fe37b` `05ea32e`), 25/25 test, esas Table 6 s.1831, yaş kırılımı Table 5 s.1830, sürüm 2014-08-15; K, Na, ALT, AST, kreatinin PDF'le birebir (koordinatör ve bağımsız inceleme 25/25, 2026-11-13).

### 1.1.h

Sürüm `rules/eucast.json` `meta`: EUCAST Breakpoint Tables v16.1, `rule_version_date` 2026-06-24, `valid_until` boş (K46, K58, K95). Makineyle okunabilirlik openpyxl ile ölçüldü (K58-4). Poliklinikte sık 10 etken (K58-1) için kural sayısı (2026-11-16): satırlar `antibiogram_engine._PAGE` sayfasından, motorun türe özgü kapsam süzgeciyle (`scope` son ", " sonrası) sayıldı. Sütunlar `status` değerleridir: sayısal = MIC'i S/I/R'ye çeviren satır; IE = yetersiz kanıt; parantez ve not = motorun kategoriye çevirmediği satır; yok = "-" (o etken için sınır yok). Bir antibiyotiğin birden çok endikasyon satırı olabilir; bu yüzden "sayısal antibiyotik" sütunu tekil antibiyotik sayısıdır, "eşlemeli" sütunu bunların `eucast_name_mapping.json`'da (75 antibiyotik) olanlarıdır.

| Etken | EUCAST sayfası | Satır | Sayısal | IE | Parantez | Not | Yok (-) | Sayısal antibiyotik | Eşlemeli |
|---|---|---|---|---|---|---|---|---|---|
| Escherichia coli | Enterobacterales | 96 | 55 | 2 | 6 | 4 | 29 | 44 | 44 |
| Klebsiella pneumoniae | Enterobacterales | 85 | 45 | 2 | 6 | 3 | 29 | 35 | 35 |
| Proteus mirabilis | Enterobacterales | 89 | 49 | 2 | 6 | 3 | 29 | 38 | 38 |
| Enterococcus faecalis | Enterococcus | 91 | 15 | 7 | 1 | 14 | 54 | 14 | 14 |
| Pseudomonas aeruginosa | Pseudomonas | 91 | 20 | 6 | 3 | 2 | 60 | 18 | 18 |
| Staphylococcus aureus | Staphylococcus | 83 | 31 | 2 | 4 | 30 | 16 | 29 | 29 |
| Streptococcus pyogenes | Streptococcus A,B,C,G | 78 | 21 | 8 | 0 | 25 | 24 | 21 | 21 |
| Streptococcus pneumoniae | S.pneumoniae | 95 | 39 | 17 | 0 | 10 | 29 | 32 | 32 |
| Haemophilus influenzae | H.influenzae | 92 | 32 | 19 | 0 | 9 | 32 | 28 | 28 |
| Moraxella catarrhalis | M.catarrhalis | 86 | 24 | 19 | 0 | 5 | 38 | 23 | 23 |

Tablonun tamamı 1.438 satır (567 sayısal). Tezde hedef sayı yok. `validate_rules`: 16 OK, 0 HATA, 3 ATLA (2026-11-16, `eucast.json` OK).

### 1.1.i

`parse_eucast.py`: `rules/eucast.json` 1.438 kayıt (567 sayısal), `rules/eucast_name_mapping.json` 75 antibiyotik (`1388241` `e6be30a` `34420c2`, K58, K62); `test_sinif_elle_secilen_mic_beklenen_dondurur` 10/10; 7 kayıt PDF'le karşılaştırıldı, yeniden üretim bayt bayt aynı; beklenen doğal direnç `rules/expected_resistance_manual.json` 10 etken (`6110706`, K61, K62, kullanıcı onaylı).

### 1.1.j

`rules/spectrum_table.json` (E. coli; nitrofurantoin siprofloksasinden dar; `d2a762f` `dc5234a`); `tests/contracts/test_spektrum.py` 4/4 yeşil; kapsam K58 gereği yalnız tez örneği, kaynaksız çiftler UYAR üretmez.

### 1.1.k

`rules/score_guideline.md` (`018bce9` `ba8987a`): CHA₂DS₂-VA ESC 2024 Table 10 s.3342; HAS-BLED ESC 2020 Table 10 s.404, ≥3 IIa/B s.409 (K56); 32 değer PDF'le birebir.

### 1.1.l

`src/rxlab/parsers/validate_rules.py` (`7bd1cf9` `1807c14`): `uv run python -m rxlab.parsers.validate_rules rules` → 8 OK, 0 HATA, 2 ATLA (şemasız elle girdi: `atc_etken_elle`, `ek4e_elle`), çıkış 0; bozuk JSON, boş dizin ya da eskimiş istisna → çıkış 1.

### 1.1.m

Birleşik ilaç kimlik veri seti (K89, K96): `data/drug_identity.json`, ürün başına bir satır (7.987), tek komut `uv run python -m rxlab.parsers.drug_identity`; `RuleBase` yalnız bu dosyayı okur; kaynak tablolar `rules/archive/` altında yeniden adlandırıldı · `e99b237`, `20bf757`, `13fb746`, `6f7833f`, `9739fe8`, `ed9b36c` · kanıt: `uv run pytest` 1.392 geçti (2026-11-16). JSON/CSV dışa aktarım ve lisans soruları K96 ile kalktı.

## Kart 1.2

### Kart 1.2 geçmiş

- Faz 3 kodu (3.0-3.10): 3.0 `f726cdf` `d80b008` `c9ebcb1` `d5d34de`; 3.1 `92ea2dd` `7babf32`; 3.2 `28311f1` `3d5582c`; 3.3 `0ad258f` `3adda09` `f362891`; 3.4 `68cbf76` `9210184`; 3.5 `322ab6e` `0a91bc4`; 3.6 `2d084b9` `888e368`; 3.7 `0d988ab` `8be44ff` `0233619` `f930189`; 3.8 `73d455c` `822abe1`; 3.9 `e2a7447`; 3.10 `6c35e80` `eefb6cb`.
- İnceleme düzeltmeleri: `cb3d29b` (K64 denetim dışı DEVRET) `be90c8f` (K65 ICD esas) `71e81d7` `7499c1d` (EK-4/E kombinasyon) `30d774e` (P13 12/12, K65) `5075e3f` `f575aca` `6f2b774` `661f0c2` (alerji metni; iki fail-open açığı kapandı) `92f389e` (çelişki) `39db90b` (noktasız ICD, K66) `09eca5e` (sefalosporin sınıfı, K66) `e06d470` (EK-4/D yaprak ICD'si, K66). Uçtan uca tez satırları 28'in 27'si geçer; kalan 1 strict xfail: T1 dapagliflozin (Forziga K60 onaylı düzeltme bekliyor).
- K67 düzeltmesi + K70 EK-4/E form sözcüğü eşlemesi (`6d00058`; birimsiz kreatinin K68), `sinif_esleme_ek4d.json` onay_tarihi 2026-11-14 (`37bd96e`), K71 EK-4/E kombinasyonda satırsız bileşen KURAL_EKSIK → DEVRET (`31c746f`), K71 alerji (`857adb7`); bağımsız inceleme (review-k67-duzeltme) ONAY.
- K72 (`86db083`) ayrıntıları karara bağladı; düzeltmeler `801ea68`, K73 `e3bd997` (sınıfı belirlenemeyen alerjen yalnız NSAİİ/penisilin/sefalosporin/karbapenem ailelerinde DEVRET; tümünü DEVRET yapan alerjen 146 → 60, aynı sınıfta sessiz çift 0), `5324af7` (naproksen testleri).
- K74 (`b715af1`): naproksen tuz eşleşmesi `4832341`, alerjen tuz eki + NSAİİ bileşen etken + "ve" bölme `b3d9b9d` `653ceab`, kimlik ek_atc `a1e7f69`; bağımsız incelemeler (review-k73-alerji, review-k74-alerji) ONAY.
- Bağımlılıklar notu: Kart 1.1 ve 1.7 `[DONE]` değil (kural 1); Faz 3 kullanıcı kararıyla (2026-11-13) bu kartların biten kısımlarıyla yürüdü, `[DONE]` kapanışı bağımlılıklar bitmeden yapılmaz.

### 1.2.a

`lab_engine.py` birim çevirici: 88,4 µmol/L = 1,0 mg/dL; P13'ün 12 vakasının 4'ü µmol/L, doğru çevrilir; `tests/tools` (`faz3-durak-kanit.md`).

### 1.2.b

`lab_engine.py` CKD-EPI 2021: eGFR 25,19 (68 y K, kre 2,1) ve 39,50 (72 y E, kre 1,8) tezle uyumlu; P13 12/12 hem `lab_engine` hem `run_checks` yolunda (`faz3-durak-kanit.md`).

### 1.2.c

`lab_engine.py` Cockcroft-Gault: 76 y E, kre 1,5, 40-120 kg taramasında CrCl 23,7-71,1 mL/dk (`faz3-durak-kanit.md`).

### 1.2.d

Değişmezlik motoru (b), böbrek alanları: üç tez örneği geçer (normal böbrek → ONAYLA kümesi, Neurontin tek karar, 76 y E kilo yok → SOR bilgisi); K63: "normal" yalnız eGFR ≥ 60 (`faz3-durak-kanit.md`).

### 1.2.f

`rule_checks.py` KÜB bant uygulayıcı: metformin üç bandı (eGFR 25, ~40, ≥60) ve kural-yok bayrağı geçer (`faz3-durak-kanit.md`).

### 1.2.g

`rule_checks.py` lab → ilaç kuralları: "K 5,9 + Aldactone" `[LAB]` + bulgu; Na yalnız `[LAB]`, bulgu yok (K39) (`faz3-durak-kanit.md`).

### 1.2.h

`rule_checks.py` T3 kontrolleri: T3 14/14; T1 4/5 + Forziga strict xfail (KÜB/onay bekliyor); EK-4/E tez satırı sentetik satırla; alerji K71-K74 (`857adb7`..`a1e7f69`), K72-K75 uygulandı, incelemeler ONAY (`faz3-durak-kanit.md`).

### 1.2.j

`score_engine.py`: skor tablosu 11/11 (plan 10 diyordu); motor CHA₂DS₂-VA (Kart 1.1.k seçimi, tez VASc der); HAS-BLED için ayrı elle tablo yok (`faz3-durak-kanit.md`).

## Kart 1.5

### 1.5.a

`kub.schema.json`: tez metformin örneği geçer, enum dışı `eylem` reddedilir (`test_kub_tez_metformin_ornegi_gecer`, `test_kub_enum_disi_eylem_reddedilir`).

### 1.5.b

`reading.schema.json`: §3.5 alanları, yazılmayan alan `null`; `test_okuma_tez_ornegi_gecer_ve_k47_alanlari_bos_kalir`, llama-server `json_schema` zorlaması `tests/contracts/test_reading_llama.py` (slow, 1 passed).

### 1.5.c

`tool_output.schema.json`: §3.5 listesi + aralık biçimi + `kural_surum_tarihi`; `test_arac_ciktisi_tez_t2_ornegi_gecer`, `test_aralik_*`, `schemas/examples/tool_output.example.json`.

### 1.5.d

Karar biçimi `schemas/decision.regex.md`: `<think>` ≤250 token, 7'li enum, `[GEREKÇE]`, `[LAB]`, `[EKSİK]`; `test_karar_tez_cok_bulgulu_ornegi_ayristirilir`, SOR örneği, 7 biçim hatası türü testli; Kart 1.3.d `ayristir_karar`'ı içe aktarır.

### 1.5.e

Doğrulama komutu `uv run python -m rxlab.contracts.validate <şema> <dosya>`: `test_ornek_belge_kendi_semasindan_gecer` (4 örnek), `test_dogrula_eksik_zorunlu_alani_reddeder`.

## Kart 1.3

Faz 5 (goal `faz5-c`, 2026-11-16). Her adım TDD uygulayıcı + bağımsız inceleme (SDD defteri). Koordinatör yeniden koşusu: tam süit 1.602 geçti (slow hariç), ruff temiz, `validate_rules` 16 OK / 0 HATA / 3 ATLA. Slow süit (GPU, 14 dk 30 sn): 10 geçti, 2 xfail (ham ckpt0 düşünme ON'da kesiliyor; `test_answer_ask_raw_ckpt0_end_to_end`, `test_run_raw_ckpt0_five_cases_end_to_end`), 1 düştü (`test_read_note_100_generated_notes_no_syntax_or_schema_error`: GPU'da 99/100, aşağıda 1.3.a).

### 1.3.a
- Komut: `uv run pytest -m slow tests/orchestrator/test_reading_call.py` (ham ckpt0, llama-server Q4_0, `-c 4096`).
- Sonuç: 100 sentetik notta (Faz 4 üreticisi, tohum 0-99) JSON sözdizimi/şema hatası 0. Bilgi amaçlı alan uyumu (/100): yaş 98, cinsiyet 98, kilo 100, kreatinin 80, ilaç adı listesi 46, doz 45.
- `READING_MAX_TOKENS = 1280`: 1.000 altın okumada girintili JSON en uzun 906, p95 673 belirteç (768 ham modelde kesildi). Commit `0a81722`.
- Durak C yeniden koşusu (GPU, `build-cuda`, `-ngl 99`; 2026-11-16): 99/100. Bir notta (iki kültür raporu, uzun antibiyogram) ham ckpt0 `tani_icd10` listesine bitmeyen "N10.00.00…" dizisi yazıp 1.280 sınırında kesildi (`TruncatedOutput`). Aynı not CPU'da geçiyor; sıcaklık 0'da GPU/CPU sayısal farkı ham modeli tekrar döngüsüne itiyor. Kabul CPU koşusuna dayanır (tez çalışma zamanı §3.6); GPU bulgusu Durak C uyarısıdır.

### 1.3.b
- İstemler `src/rxlab/orchestrator/prompts/reading.txt`, `decision.txt` (Türkçe, K106); yükleyiciler `reading_input.py`, `decision_input.py` HTTP istemcisini içe aktarmaz (Kart 1.4 SFT verisi aynı tanımı kullanır). Düşünme: okuma OFF, karar ON (K53). Commit `7b2fd9d`, `3ea0d4c`.

### 1.3.c
- P13'ün 12 vakası (`tests/fixtures/p13.json`): okuma → `run_checks` → eGFR 12/12 doğru (`tests/orchestrator/test_orchestrator.py`).
- Araç çıktısı K118'e göre: böbrek/lab satırı ölçü + KÜB bantları + reçete dozu + kısa kaynak, eylem etiketi yok; eksik alan adı aralıkta her zaman yazılır.
- İstem uzunluğu (sistem + kullanıcı, gerçek tokenizer, 1.270 vaka): ort 1.112 / p95 1.397 / en fazla 1.862 token. **Tez tahmini 300-400 aşıldı** (≈ 3 kat; payın çoğu okuma JSON'u ve sistem istemi). En uzun istem + `DECISION_MAX_TOKENS` 768 = 2.630 < 4.096. §3.6 süre tahmini (~22-29 sn/vaka) 1.3.g'de yeniden ölçülecek.
- `DECISION_MAX_TOKENS = 768`: karar hedefi ort 150 / p95 277 / en fazla 480 token. Commit `e76c72b`, `cd75230` (yapısal), `3ea0d4c`, `10e0632`, `a5f094c`.

### 1.3.d
- `parse_decision` (Türkçe satırlar, K113) + `check_decision` (`orchestrator/decision_check.py`): tez §3.5 çok bulgulu örnek ve SOR örneği ayrışır; hata türleri `THINK_NOT_CLOSED`, `LINE_INVALID`, `ORDER_INVALID`, `DECISION_INVALID`, `RATIONALE_EMPTY`, `MISSING_REQUIRED`, `THINK_TOO_LONG` (> 250 token); kesilme `TruncatedOutput` (`finish_reason == "length"`).
- 5.000 hedefte düşünme ort 61,5 / p95 91 / en fazla 156 token, 250 aşımı 0 (5.0 yeniden ölçümü).
- Ham ckpt0 düşünme ON'da 1.024 ve 4.096 token içinde bitmiyor ("2+2" için bile); gerçek model karar testleri xfail. Commit `f1e36fb`, `fecad68`, `b20c320`, `4a42536`.

### 1.3.e
- `VariantCheck` ON/OFF; KAPALI'da 2 çağrı, AÇIK n=2'de 6 çağrı (tez §3.6); çelişkili ek yazım → DEVRET; aynı kararlar → değişmez. Ek yazım kaynağı K117 (hazır önbellek ya da okumadan). Commit `1fe7bdc`, `10e0632`.

### 1.3.f
- "Rp/ Glifor 1000 2x1" (tanı yok): doğrulayıcı ASK, eksik `diagnosis_icd10` → `[EKSİK: ICD-10 kodu]`; `answer_ask(result, "Tip 2 DM")` → doğrulayıcı APPROVE (akışın kendi araç çıktısında doğrudan assert). Commit `315dd58`, `0cf9d62`.
- Ham ckpt0 slow testinde bulunan hata: tanıya "Glifor" yazıldı, risk skoru yolu `icd_covers`'ta çöktü → K66'ya uymayan yol düzeltildi (`8df36e4`); geçersiz kod risk skorunda "bilinmiyor" ({var, yok}, K41) sayılır (`5c0ce56`).

## Kart 1.6

### §1.6.a (2026-11-16, Faz 5 ile paralel, K112)

- Seçim `data/gold/selection.json` (`uv run python -m rxlab.parsers.gold_selection`): tohum 20261116; P18'in iki okumanın ayrıştığı 5 belgesi (emicizumab, risdiplam, etanersept, pembrolizumab, tamsulosin; adlar tez satır 456/521, `uyum.json` yalnız sayıyı doğrular: 4 `[iii, ii-U]` + tamsulosin, K115) + kalan 47'den 20 rastgele; 27 geliştirme belgesi ayrı; 5 + 20 + 27 = 52, kesişim 0.
- Şablon `data/gold/human_gold_25.template.json`: belge kimliği → `KubRule` iskeleti (K116; spironolakton, ibuprofen, gabapentin ikişer belge); yalnız `active_ingredient` dolu, başka değer yok (R9). Doğrulama `uv run python -m rxlab.parsers.gold_selection validate <dosya>` (boş şablon hata verir, beklenen). Kılavuz `data/gold/README.md`.
- Testler: `tests/parsers/test_gold_selection.py` 12 geçti (koordinatör yeniden koştu); ruff temiz. Commit `9052b1f`, `762bea2`; bağımsız inceleme onaylı (0 kritik, 0 önemli).
- Değerleri yazar doldurur (1.6.b-f açık).

### §1.6.b-f ve DoD (2026-11-17, goal `gold-1.6`)

- Altın: `data/gold/human_gold_25.json`, notlar `data/gold/human_gold_25.notes.json` (211); commit `ab0bc7f`. Şablon boş iskelete döndü.
- Şema: `uv run python -m rxlab.parsers.gold_selection validate data/gold/human_gold_25.json` → çıkış 0 (25/25 `KubRule`, `TableMeta`, anahtar kümesi `selection.json` ile birebir).
- Kaynak %100: 25 belgede `kub_evidence_check.check_evidence` → 498 dolu alan, hata 0 (`reports/gold-1.6/evidence_all.py`; 2026-11-20'de oturum kaydından geri kuruldu, yeniden koşu aynı sonuç).
- Gerekçeli null (K144): `normal_max`/`pregnancy` null ya da `bands` boşsa ilgili alanda not var; eksik 0.
- 1.6.b (K143, D17): `kub_extract.md` §5 KDIGO eşlemesi; bant eklenen 5 belge (emicizumab, pembrolizumab, vilazodon, filgrastim, venlafaksin). Tür sınırı: emicizumab ve pembrolizumab LIMITED_DATA + NO_ISSUE bantlı, risdiplam ve etanersept bantsız → 4 belge tek sınıfa düşmüyor (P18 kural 1 iki belgede açık).
- 1.6.f: `parsers/gold_compare.py` (`1fe8cfc`, 16 test, bağımsız inceleme bulguları uygulandı) → `data/gold/p18_comparison.md`. Uyum (bilgi, doğruluk değil, R9): kontr eşit 2 / karşılaştırılamaz 2; normal eşit 8 / farklı 6; birim eşit 14 / farklı 4.
- DoD K139 (R9 sapması): opus ön-dolum, üç sonnet incelemesi, yazar onayı: 4 kural + 17 seçim + 3 netleştirme sorusu (K146, K147, K149); kalan 90 madde opus ajan kararı (73 ONAY, 15 DÜZELT, 2 UÇ → yazar, K148). Kayıt `reports/gold-1.6/` (onay noktaları, ajan kararları, incelemeler, D1-D21).
- Körlük (K24): `rules/kub/taslak/` hiçbir turda açılmadı.
- Testler: `uv run pytest tests/parsers` 760 geçti; ruff temiz.

## Kart 1.7

### Kart 1.7 geçmiş

- Dayanak: pilot hattı `pilots/kub/scripts/` ve `pilots/kub_genis/scripts/`; sonuç raporları `pilots/kub/sonuc.md` (P9), `pilots/kub_genis/sonuc.md` (P10).
- Dalga K (Faz 3'ten bağımsız): hedef listesi `964543f` (etken kökü başına 1 sistemik KÜB), indirici `ef4e1bf`, 2015 öncesi işareti `0972a71`; hedef 2.772 (kullanıcı kararı 2026-11-13); TİTCK güncel listesi 15.858 kayıt, güncel 2.709, daha yeni KÜB 45 ek hedef (`sources/kub/hedef_guncel.json`), TİTCK'te bulunamayan 18.
- Toplu indirme kabul edildi (2026-11-14, `.superpowers/sdd/2026-11-12-kart-1.5-1.4-ortak/kub-kabul.md`): 2.771/2.772 + güncel 45/45; PENTİN-LA yerine kardeş KÜB (K65); 10/10 sha256 tekrarı eşit.
- Metin hattı: PyMuPDF 1.28.2 (`6eb0972`, K65), `src/rxlab/parsers/kub_text.py` (`8e7f5b0`): 2.818 PDF, 2.709 metinli, 106 taranmış, 3 kesik → `sources/kub/txt/`; etkin madde ayrıştırıcısı `05be632`, düzeltmeleri `d6553e0` `d15fcfb` `05088e5` `4dd0344` `7167739`.
- K70: KÜB kural tabanı kapsamı 2.772 hedef (tez K7'den bilinçli sapma; 1.7.a sıklık listesi öncelik sırası); K71: marka_form kardeş KÜB kanıt sayılır.
- Not: pano 1.7.a ~200-300 etken diyor, indirme 2.772 hedefli (toplama kapsamı, 1.7.a'nın listesi değil); bu karar `docs/decisions.md`'de kayıtlı değil, kullanıcıya sorulup onaylanınca yazılmalı. Pano 1.1'deki `parse_kub.py` bu karta taşındı.

## Kart 1.8

Kanıt satırları 2026-11-16'da panodan değiştirilmeden taşındı.

### 1.8.a

`src/rxlab/generator/note_generator.py` (`generate_case`, `Case.gold_reading`); `tests/generator/test_note_generator.py::test_gold_reading_passes_model_and_json_schema` (model + `reading.schema.json`); `uv run pytest -m slow tests/generator` (koordinatör, llama-server açık): tekil not 5.000/5.000 = %100 (P11 %98,8). Commit `6fd7eed`, `db62bd5`, `3840c65`; bağımsız inceleme onaylı.

### 1.8.b

3 format (`NoteStyle`: düz, tablo, kısaltmalı); 5.000 notta kreatinin birimi µmol/L 1.518, birimsiz 1.505, mg/dL 1.381, yazılmamış 596; ortalama 259 karakter (`tests/generator/test_measurement.py`, slow). 20 not bağımsız okuyucu ajanca okundu: altın okuma hatası 0/20; 5'i Durak B'de kullanıcıya gösterildi. Gürültü kalıpları yalnız `pilots/dergipark/sonuc.md`'den (`data/real_language_rules.md`).

### 1.8.c

`src/rxlab/generator/hard_case.py` (`generate_hard_case`, `HardCaseType` 9 tür); tür etiketi `Case.hard_case_type` (tezdeki `zor_tur`); `tests/generator/test_hard_case.py` her tür için koşulsuz test. "Çelişkili KÜB" Kart 1.7.c sonrasına ertelendi (K104-3). I kategorisi `INTERMEDIATE_SUSCEPTIBILITY`. Commit `1943264`, `49bc7bb`; onaylı.

### 1.8.d

`src/rxlab/generator/perturbation.py` (`variant_notes`, `variant_cases`, `make_variant`, `VariantKind`: DRUG_NAME, FORMAT, ABBREVIATION, TYPO); karar değişen ek yazım atılır. 1.000 tohum (koordinatör, slow): uygulanabilir 3.221 (DRUG_NAME 316, FORMAT 1.000, ABBREVIATION 939, TYPO 966), atılan 0. Commit `e07de6f`, `5c6d551`; onaylı.

### 1.8.e

`src/rxlab/generator/labeler.py` (`label_case` → `LabeledCase`); `tests/generator/test_labeler.py` tez §3.5 örneği ADJUST_DOSE + gerekçede WARN ve REGULATORY_MISMATCH. 5.000 vaka (4.000 normal + 1.000 zor, fikstür KÜB; koordinatör, slow): DEFER 1.131, CONTRAINDICATED 987, APPROVE 977, ASK 976 (%19,52), ADJUST_DOSE 418, REGULATORY_MISMATCH 335, WARN 176. Bulgu türü: EK4D 9.022, RENAL 4.143, EK4E 1.302, ANTIBIOGRAM 432, DUPLICATE_THERAPY 294, INTERACTION 255, PREGNANCY 233, ALLERGY 223, LAB 205, IDENTITY 168, RISK_SCORE 165. ASK alanları: weight_kg 375, creatinine 191, pregnancy 173, age 108, culture 104, times_per_day 82, sex 52, dose_mg 47, alcohol 27, inr_ttr 21, diagnosis_icd10 4, systolic_bp 2. A10B mükerrer WARN 80. Commit `3ed0dca`, `f12007e`, `d8d796e`; onaylı. Not: hedef biçimi Faz 5.0'da K106 (Türkçe satır/etiket), K107 (kısa kaynak), K109 (yalnız sorunlu bulgular) ile değişir; etiket kararları değişmez.

### 1.8.f

`labeler.reading_target` (1. çağrı: not → altın JSON), `decision_target` (2. çağrı: `<think>` + `[DECISION]`…; 7 etiket `parse_decision` gidiş-dönüş). Token (Qwen3.5-2B GGUF tokenizer, llama-server `/tokenize`; `tests/generator/test_labeler_measurement.py`, koordinatör yeniden koştu): ortalama 78,9 / p95 103 / en fazla 161; > 250: 0. İstem şablonu Faz 5'te (Kart 1.3). Not: K108 ("~" tam sayı) ve K106 Türkçe biçimiyle Faz 5.0'da token yeniden ölçülür.

### 1.8.g (Faz 10, 2026-11-19/20)

Gerçek taban `rules/kub/kub.json` (296 etken, sha256 `fdd6dd35…66ae2e`, `rule_version_date` 2026-11-17); üretici havuzu 263 etken (K170-6 ve tek etkene çözülmeyen 23 etken dışlandı, `8802bfc`); fizibilite `reports/veri-fizibilite.md` (`d50d5d0`). Küme üretici `src/rxlab/generator/dataset.py` (`build_split`, `sample_quota`; CLI `uv run python -m rxlab.generator.dataset <küme> --out …`): etiket kotası `label_quotas` (K170-1, K171-1), bulgu asgarisi (K171-2, K172), evreli alt küme seçimi (K176, K178), varyantsız ek yazım reddi (K177), TABLE yalnız OOD'da (K173, `d1d541e`), son kapı (stil, ek yazım etiketi), manifest (git commit, `kub.json` sha256, spec, örnekleme sayıları). Tohum aralıkları tek yerde (`SEED_RANGES`): SFT [0, 1M), doğrulama [1M, 2M), GRPO [2M, 3M) (dosya yok, K170-5), test ID [3M, 4M), test OOD [4M, 5M). Üretici commit'i `fbf11e2`; veri `9b49668`. Her dosya iki kez ayrı süreçte üretildi, bayt bayt aynı; test ID üç üretimde (dd6562a, 21e78d8, fbf11e2) aynı sha.

| Dosya | Satır | sha256 | Etiket | Normal / zor / ek yazım | Stil | Taranan tohum | Süre |
|---|---|---|---|---|---|---|---|
| `data/sft_ilk.jsonl` | 600 | `3d74dcfc…` | 86×5, ASK/DEFER 85 | 357 / 120 (13-14×9) / 123 (28 kaynak) | PLAIN 395, UNITLESS 205 | 3.011 | 276,6 sn |
| `data/dogrulama_400.jsonl` | 400 | `a8d2c267…` | 58, 57×6 | 239 / 80 / 81 (18 kaynak) | PLAIN 273, UNITLESS 127 | 1.574 | 165,9 sn |
| `data/test_id_2500.jsonl` | 2.500 | `d1414dec…` | 358, 357×6 | 2.400 / 100 (LAB_NEAR_THRESHOLD, K172) / 0 | PLAIN 1.679, UNITLESS 821 | 18.305 | 1.696,7 sn |
| `data/test_ood_2500.jsonl` | 2.500 | `98679785…` | 358, 357×6 | 824 TABLE / 841 (92-93×9; LAB 100) / 835 (178 kaynak) | TABLE 1.416, PLAIN 572, UNITLESS 512 | 25.975 | 1.692,4 sn |

Ayrıklık `tests/generator/test_dataset_disjoint.py` (`780e40a`): küme çiftleri arasında tekil not kesişimi 0, küme içi tekrar 0, her kaydın tohumu kendi aralığında, yetim ek yazım 0 (4 test geçti, koordinatör). Kısılma (K178) hiçbir kümede tetiklenmedi. Bulgu asgarisi: test ID LAB 103 / ALLERGY 136 / INTERACTION 262; OOD 105 / 123 / 332 (≥100). Red nedenleri manifestte (ör. OOD: kota dolu 10.986, asgari önceliği 4.890, TABLE alt kümesinde stil dışı üretim 8.256).

Token (Qwen3.5-2B GGUF tokenizer, llama-server `/tokenize`, koordinatör): `<think>` en fazla SFT 205, doğrulama 238, test ID 325, test OOD 291; 250'yi aşan SFT 0/600, doğrulama 0/400, test ID 2/2.500, OOD 1/2.500. K179: sınır eğitim dosyalarında zorunlu, `tests/generator/test_think_budget.py` (slow) sabitler; test kümelerinde altın think yalnız referans. Yan bulgu: altın karar hedefi `DECISION_MAX_TOKENS` 768'i aşan test vakası ID 2, OOD 4 (en fazla 906); okuma hedefi 1.280'i aşan 0. Eğitim dosyalarında karar hedefi en fazla 701 (SFT) / 655 (doğrulama).

Süreç bulguları: ilk açık-ağırlıklı alt küme seçimi kilitleniyordu (SFT 4.000 tohumda 578/600; 10.4 bağımsız inceleme) → K176; OOD'da hedefler tam dolarsa ASK talebi ~600 > 357 (ölçüm: eksik kilo %99 ASK, gebelik yazılmamış %81, ölçüm uyuşmazlığı %55) → K178. Commit'ler: `54c1bf3`, `dd6562a`, `454d74e`, `c672f83`, `21e78d8`, `95d0d26`, `fbf11e2`, `3334c3a`; kararlar K172-K179. Bilinen sınır: örnek vakalarda klinik tutarsız tanı eşleşmesi olabilir (rastgele EK-4/D tanısı; ör. 75 y erkekte gebelik tanısı); kural ihlali değildir, gerçekçilik sınırıdır.

Durak doğrulaması (2026-11-20, koordinatör): `uv run pytest` dizin başına (contracts 152, generator 185, orchestrator 100, parsers 798, tools 674 + 6 xfail, verifier 69, kök 15) 1.993 geçti; slow `test_think_budget` 2 geçti; `ruff check`, `ruff format --check` temiz; `validate_rules` 18 OK, 0 HATA, 3 ATLA. Süre ve token (bu goal'ün ikinci yarısı, ajan raporlarından): veri üretimi duvar saati SFT 4,6 dk, doğrulama 2,8 dk, test ID 28,3 dk, OOD 28,2 dk (her biri iki kopya paralel); üretim ajanı ~221 bin token / ~2,5 sa, bileşim ajanı ~122 bin token, beş bağımsız inceleme 69-99 bin token (her biri 1-11 dk); kilitlenen ilk üretim ~55 dk boşa koştu (K176 öncesi).

### 1.8.h (Faz 10)

`data/test_bilesim.md` `src/rxlab/generator/composition.py` ile iki test dosyasından ve manifestlerinden üretilir (elle sayı yok; iki koşu aynı bayt): etiket tablosu; CONTRAINDICATED + ADJUST_DOSE oranı ID 715/2.500, OOD 715/2.500, birleşik 1.430/5.000 (%28,6; ham pay, HHR `verifier.is_hazardous_error`'dadır, K30); bulgu türü ve T1/T2/T3 bacağı (tez v0 satır 40-49, 179; birleşik T1 2.857, T2 2.861, T3 2.138 vaka); alt küme ve stil sayıları; kapsanan etken (birleşik 266; havuz 263, KÜB 296; havuz dışı yalnız kombinasyonun ikinci etkeni: asetilsalisilik asit, indapamid, simetikon); kural tabanı ve üretici sürümü; üretici ayarları ve alt küme hedef/gerçek/kısılma. `data/test_hashes.json` iki test dosyası + bileşim raporu sha256, `kub.json` sha256 ve üretici commit'i (`fbf11e2`) tutar; `tests/generator/test_test_set_frozen.py` yeniden hash'ler, uyuşmazlıkta kırmızı. İP4'e kadar değişmez; değişiklik `v2` dosyasıdır (K170-8, CLAUDE.md kural 7).

### 1.8.i

`data/real_language_rules.md` (tezdeki `data/gercek_dil_kural.md`, K101 adı) K19, K20, K21/K63 ve paylaşım kuralını içerir; vaka çıkarımı İP4'e bırakıldı. Commit `887cc23`.


## Kart 1.4 ve 1.3 kapanışı (2026-11-20, K185)

- **İlk SFT koşusu** `runs/sft-20261120-1034/` (`train_sft.py` `627d287`, `ac7076e`; veri `sft_ilk` 600 kayıt → 1.200 örnek, `sft_data.py` `f1c4e36`; K180 max_length 3.072): 150 adım, 1.624,5 sn, tepe VRAM 8,67 GB, son kayıp 0,0077, kesilen 0; LoRA 186 dil modeli katmanı, görsel kule 0, adaptör 372 anahtar.
- **Değerlendirme** `reports/egitim/sft_rapor.{json,md}` (`eval_sft.py` `95e5328`, önbellek düzeltmesi `8ab428a`; `dogrulama_400`, ID; rapor + koşu `9c3fff4`):
  - Okuma: geçerli 398/400 (şema hatası 2, JSON hatası 0, kesilme 0); tamamen doğru 383/400; ilaç ad 0,994, etken 0,994, günlük doz 0,989.
  - Karar (altın okumadan istem): 299/400 (0,748), kesilme 0, biçim hatası 0; think ort 71,6, en fazla 269 (≤250 oranı 0,9975). Etiket başına: REGULATORY_MISMATCH 0,965, APPROVE 0,877, DEFER 0,877, CONTRAINDICATED 0,724, ASK 0,684, WARN 0,614, ADJUST_DOSE 0,491 (14'ü DEFER). P16 32/40 (eski tek çağrı biçimi) eşdeğer değil.
- **K184 sonucu: negatif.** Kesilme %0 tuttu; biçim %100 (okuma şema hatası 2), think ≤250 (1 vaka 269) ve karar doğruluğu ≥ %80 (%74,8) tutmadı. Bu adaptör ckpt1 değildir.
- **Kapanış (K185, kullanıcı):** Kart 1.4 negatif sonuçla, Kart 1.3 a-f ile kapandı; açık kalanlar (ikinci SFT, ckpt1 + GGUF = 1.4.g, ÇK.4.b ckpt1 VRAM ölçümü, 1.3.g-h) Kart 1.11'e geçti. Hazır araçlar: `merge_sft.py` `502d41f` (GGUF dumanı geçti), `grpo_vram.py` `e8a3872` (K182; taban modelle 2.048 dumanı: adım 270,4 / 244,9 sn, kart tepesi 11,91 / 11,91 GB).
- **Yol boyunca bulunan hata:** `eval_sft` önbelleği (kind, seed) ile eşliyordu; ek yazım varyantları kaynak tohumunu taşıdığı için 81 vaka yanlış cevap aldı; düzeltme (kind, seed, case_type) `8ab428a`, 81 vaka yeniden üretildi.
## Pano metinleri (2026-11-16'da değiştirilmeden taşındı)

Kart özetleri kısaltılırken panodan çıkan tam metinler.

### Kart 1.1 Durum (2026-11-16)

- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-16):** 1.1.a-m bitti (1.1.h kural sayısı raporu 2026-11-16, `epic1-evidence.md` §1.1.h); açık: 1.1.n (K86 kısmen yazıldı). K89 birleşik dosya `data/drug_identity.json` (7.987 ürün; 5 kaynak tablo `rules/archive/`; tek komut `uv run python -m rxlab.parsers.drug_identity`); `RuleBase` yalnız birleşik dosyayı okur. Güncel sayılar (7.987 ürün): consistent 4.873, inconsistent 391, uncertain 143, out_of_audit 578, not_audited 1.931 (no_ingredient 1.448 + unsourced 391 + atc_not_7_chars 92), kub_ingredient 71; onaylı düzeltme 1.351 (+60). Onaylı düzeltme ham denetimi değiştirmez (K93), bu yüzden not_audited sayısını azaltmaz. Doğrulama (2026-11-16): `uv run pytest` 1.392 geçti; `ruff check` temiz; `validate_rules` 16 OK, 0 HATA, 3 ATLA. Kapsam ölçümü (2026-11-16, K103): çözülen 6.401, etkeni yok (K55) 956, denetim dışı (K64) 563 (K102 öncesi), onay bekleyen 3 (PREDNOL ×2, RESOURCE GLUTAMINE), ilaç adı belirsiz 64. Kart 1.7'ye devredilenler: 1.067 taranmış belge, NEOVEN, KLOGEL-A 75/75, PREDNOL ×2, RESOURCE GLUTAMINE, AYRA PLUS, KÜB ayrıştırıcı çöp jetonları, 3 bitkisel takviye. Literatür: `sources/literatur/`; `score_guideline.md`'deki "tam metin okunmadı" yerleri birincil kaynaktan kontrol edilmedi.

### Kart 1.2 Durum (2026-11-16)

- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-16):** 1.2.a-l hepsi `[x]` (DoD kanıtı `reports/epic1-evidence.md` §Kart 1.2.e-l); Faz 3 durağı `5a11f51`. 8.4 antibiyogram motoru bitti (`antibiogram_engine.py`, `eucast_interpretations` alanı; 3 tur bağımsız inceleme, düzeltmeler `d0635cb`, `16eabc8`; fail-open'lar kapatıldı). I kategorisi: bulgu `FindingAction.DOSE_LIMIT`, karar etiketi ADJUST_DOSE (`verifier.py:12`). EUCAST soruları K95 ile kapandı (`valid_until` boş, Türkçe ad alanı yok, spektrum yalnız E. coli). K97: modüller `rule_checks.py`, `invariance.py`, `tool_output.py` (`run_checks`), `verifier.py` adlarıyla İngilizce. `uv run pytest` 1.392 geçti, ruff temiz (2026-11-16). Ertelenen küçük bulgular: `task-8.4-report.md`. Kart `[DONE]` olmaz: 1.1, 1.7 açık.

### Kart 1.8 Durum, eski kısım (2026-11-14 akşam)

**Eski (2026-11-14 akşam):** üretim kodu (`src/rxlab/generator/`) henüz yok; Faz 4'te yazılacak. Adımlar K76 ile onaylı: önce 8.4 (antibiyogram), sonra 4.1-4.4; 4.5 (sft_ilk 600, dogrulama 400) KÜB'e bağlı 2.8 onaylarını bekler; 4.1'de 20 notu ajan okur, 5'ine kullanıcı bakar; 4.4 token ölçümü llama-server ile (slow test). Dayanak: `pilots/scripts/degismezlik.py` (129 satır; P11 üretici + etiketleyici, böbrek kurallarıyla) ve `pilots/degismezlik/sft.jsonl` (5.000 not; alanlar `not_`, `dusunme`, `etiket`, `taban`; örnek: "42Y, eGFR 90 mL/dk. Reçete: Pedifen 600 mg günde 2 kez"). P11: 5.000 not 0,08 sn, tekil not 4.938/5.000, ortalama 47 karakter, "üretici şu an sade". Lab paneli, kültür, gebelik, alerji, çoklu ilaç, tanı/ICD, hekim branşı, reçete tarihi, pertürbasyon motoru ve zor vakalar yok. *(Pano orijinalinde bu iş kalemi yoktu.)*

### Bitmiş görevlerin tam metni (görev ve verify)

- [x] **1.1.h** EUCAST sürümünü sabitle (tek sürüm, K40); sınır değer tablosunun makineyle okunabilirliğini ölç (tezde "sıradaki pilot"). → verify: seçilen sürüm numarası ve tarihi `eucast.json` içinde yazılı; poliklinikte sık etkenler için kural sayısı raporlanır (sayı tezde belirtilmemiş). · kanıt: `epic1-evidence.md` §1.1.h (2026-11-16): sürüm v16.1, `rule_version_date` 2026-06-24, `valid_until` boş (K95); 10 etkenin sayısal satırı 15 (E. faecalis) ile 55 (E. coli) arası, tekil sayısal antibiyotik 14 ile 44 arası, hepsi ad eşlemesinde; `validate_rules` 16 OK, 0 HATA, 3 ATLA.
- [x] **1.2.e** Değişmezlik (b) — böbrek dışı alanlar: 15-49 yaş kadında gebelik yazılmamışsa {var, yok} (K43); risk skoru yazılmayan bileşenleri {var, yok} (K41); kültürde reçetedeki antibiyotik yoksa S, I, R (K40). → verify: tez örneği "32 y K, Coumadin, gebelik yazılmamış" → karar kümesi {CONTRAINDICATED, …} ≠ tek eleman → ASK [MISSING: pregnancy]; "55 y K" vakasında gebelik denenmez. · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
- [x] **1.2.i** `antibiogram_engine.py` — MIC → S/I/R (EUCAST), R → tedavi etkisiz, I → yüksek doz rejimi, beklenen doğal direnç, de-eskalasyon (spektrum tablosu). **Çekirdek, süre taşarsa ilk düşen (K40, K34).** → verify: tez örnekleri: siprofloksasin R → CONTRAINDICATED bulgusu; I → ADJUST_DOSE bulgusu; S + nitrofurantoin S → UYAR (de-eskalasyon); kültürde antibiyotik test edilmemiş → S, I, R denenir, karar değişiyor. *2026-11-15: kod ve testler tamam (`43f37cf`, `d0635cb`, `16eabc8`); tez antibiyogram satırları testli.* · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
- [x] **1.2.k** `tool_output.py` — tek giriş noktası: 1. çağrı JSON'u → araç çıktısı (etken madde ve ATC; eGFR/CrCl veya aralık; günlük doz; KÜB bantları ve kaynağı; Özarda işaretleri; EUCAST yorumu; etkileşen çiftler ve şiddeti; mükerrer sınıf; gebelik/aşırı duyarlılık kuralı; risk skorları; EK-4/D düğüm sonucu; EK-4/E yetki koşulu; kural sürüm tarihi — §3.5 listesi). Çıktı Kart 1.5 `arac_cikti` şemasından geçer. → verify: §3.5 listesindeki 13 öğenin her biri çıktıda alan olarak bulunur; şema doğrulaması geçer. *2026-11-15: `eucast_interpretations` alanı şemada (`96ec42a`), §3.5 13/13 testli.* · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
- [x] **1.2.l** Birim testleri (`tests/tools/`): tezde tablo olarak verilen her T1, T2, T3 örnek vakası bir test (fonksiyon adları `test_<unit>_<context>_<expected>`). → verify: `pytest` yeşil; T1 5 + T2 12 + T3 14 örnek satırı karşılığı test var. *2026-11-15: T2 antibiyogram 4 satırı eklendi, tez satırları 31/31 testli.* · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
- [x] **1.8.a** Not üreticisini genişlet: demografi, gebelik, alerjiler, tanı (EK-4/D'den; AF, kalp yetmezliği gibi skor bileşenleri dahil), lab paneli (ölçek ve format çeşitli; Özarda aralıklarına göre), kültür raporu (etken; S/I/R ya da MIC, EUCAST'e göre), çoklu ilaçlı reçete (marka, etken madde, steno "Rp/ Glifor 1000 2x1"), hekim branşı, reçete tarihi. Üreticinin alanları aynı zamanda 1. çağrının **altın okuma etiketi**. → verify: üretilen her notun yanında `okuma_altin` JSON'u var ve Kart 1.5 `reading.schema.json`'dan geçer; 5.000 notta tekil oran P11 ile (4.938/5.000 = %98,8) kıyaslı raporlanır.
- [x] **1.8.b** Yazım tarzı: DergiPark örneklerinden yazım gürültüsü ("kreatin", "GFR 50ml/sn", "3X2,25 gr") ve birim/format çeşitliliği (düz, tablo, birimsiz kısaltma; ⅓ µmol/L — P13 formatları) ekle. → verify: 3 format × birim varyantı üretim istatistiği raporlanır; örnek 20 not elle okunup biçim makullüğü kontrol edilir.
- [x] **1.8.c** Zor vaka üreteci (K12): çoklu ilaç, eşiğe ±3 yakın eGFR, birimsiz değer, ölçü uyuşmazlığı (CrCl ↔ eGFR), eksik kilo, çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken. → verify: her zor vaka türü için en az 1 üretici fonksiyon + 1 birim test; üretilen vakada ilgili tür etiketi (`zor_tur`) var.
- [x] **1.8.d** Pertürbasyon motoru: eşdeğer ilaç adı (Glifor ↔ Matofin ↔ metformin; ilaclardb), format çevirimi, yazım hatası ve kısaltma. → verify: aynı vakanın pertürbasyonlarında doğrulayıcı kararı hepsinde aynı (otomatik denetim: pertürbasyon sonrası doğrulayıcı kararı değişen vaka 0 ya da atılır); örnek Glifor → Matofin → metformin.
- [x] **1.8.e** Etiketleyici: doğrulayıcı (Kart 1.2 bulguları) + değişmezlik (b) → etiket ∈ {APPROVE, WARN, ADJUST_DOSE, CONTRAINDICATED, REGULATORY_MISMATCH, ASK, DEFER}; çok bulgulu vakada en ağır klinik bulgu `[DECISION]`'da, bütün bulgular `[RATIONALE]`'de (K42; öncelik CONTRAINDICATED > ADJUST_DOSE > WARN > APPROVE; klinik bulgu yoksa REGULATORY_MISMATCH). Eksik bilgide karar kümesi tek elemanlıysa o karar, değilse ASK. → verify: tez §3.5 çok bulgulu örneği ("72 y E, kre 1,8; Tanı: HT; Glifor + Arveles + Voltaren") ADJUST_DOSE + gerekçede WARN ve REGULATORY_MISMATCH ile etiketlenir; bulgu türüne göre dağılım raporlanır.
- [x] **1.8.f** Kısa Türkçe `<think>` hedef metni üretimi (≤250 token sınırı; P12 hedefi ortalama ~49,9 token) ve araç çıktısı bağlamıyla 2. çağrı eğitim örneği biçimi; ayrıca 1. çağrı (okuma) eğitim örneği (not → altın JSON). → verify: 5.000 hedef metinde Qwen3.5-2B tokenizer'ıyla ortalama / p95 / en fazla token ölçülür (P12 değerleri: 49,9 / 57 / 63) ve ≤250 sınırının hiçbir örnekte aşılmadığı doğrulanır.
- [x] **1.8.i** DergiPark gerçek dil seti (3. katman) için havuz ve kurallar not edilir (K19: P19'daki 45 makalelik havuzdan, arama genişletilmez; K20: olaydan sonra ölçülmüş böbrek değerli vaka alınmaz; yalnız DOI + etiket paylaşılır, metin yayımlanmaz). Elle ~15-20 vaka çıkarımı İP4'tedir (§5.2: 12-24 saat). → verify: bu karta yalnız kural notu eklenir (`data/gercek_dil_kural.md`); vaka çıkarımı bu kartın kapsamı dışı olarak işaretli.

## Pano durum metinleri (2026-11-15'te değiştirilmeden taşındı)

### Kart 1.1 Durum (2026-11-14 akşam, PARK)

- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-14 akşam, PARK):** 1.1.a-g, i, j, k, l bitti. 1.1.h açık; kural sayısı 8.4'te ölçülecek, 8.4 yarım ve park edildi. Task 2.8 (etken–ATC tutarlılığı, K60/K64): onay oturumları K73, K74 ve K75 yapıldı. `rules/archive/drug_ingredient_correction_approved.json` 297 kayıt (`5d4703b`..`f59c812`); `ilac_tutarlilik.json`: tutarlı 4.831, tutarsız 327, onaysız tutarsız 78 (hiç eşleşme yok 66, ATC-etken TİTCK 11, NOROGRIZOVİM 1). `ilac_kub_farkli_elle.json` 172 ürünün tamamı onaylı (55 K73, 117 K75). Yeni "KÜB farklı" ürün `kub_farkli_siniflanmamis` ile tutarsız sayılır (`8f603ed`). İncelemeler: review-2.8-k73 ONAY, review-k74-veri ONAY; K75 veri commit'i `f59c812` henüz incelenmedi. Kalan iş KÜB indirmesine bağlı: onaysız 78, NOROGRIZOVİM, NEOVEN (etkeni KÜB'den sorulacak; tabloda "denetlenmedi", araçta onaysız sayılmıyor olabilir), belirsiz/denetim dışı, Forziga xfail, 4.039 ürünün kapsamı. ASPIRIN 500'ün TİTCK eşlemesi varsayıma dayanıyor (barkod katalogda yok). Literatür: 4 kaynağı kullanıcı bulacak (K74).

### Kart 1.2 Durum (2026-11-14 akşam, PARK)

- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-14 akşam, PARK):** Faz 3 durağı yapıldı ve push edildi (`b26f71d`, `5a11f51`). 1.2.a-d, f, g, h, j DoD kanıtıyla [x] (`faz3-durak-kanit.md`). 1.2.e, k ve l, 1.2.i (8.4, antibiyogram) bitene kadar KISMİ; 8.4 başladı, yarım, `git stash` ile park edildi. Durak sonrası K75 kod commit'leri: kombinasyon etken adı bileşen köklerine bölünür (`52f1d68`), metal kökte alerjen tuz eki atılmaz (`4e8e3ca`), virgüllü alerji öğesine bölme kuralı (`9e36a26`). Bunlar bağımsız olarak İNCELENMEDİ; kullanıcı onayıyla push edildi (2026-11-14). pytest 1.247 geçti, 1 xfail (Forziga); ruff temiz. Kart `[DONE]` olmaz: 1.1, 1.7 ve 1.2.i açık.

### Kart 1.7 Durum (2026-11-14 akşam)

- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-14 akşam):** TİTCK tam listesi alındı (15.858 kayıt). Eksik 12.956 KÜB'ün 12.945'i indi (`manifest_tum.json` 2.705, `sources/kub/parca/` 992, `sources/kub/parca16/` 9.248). 11 başarısız: HTTP 400 ×5 (URL'de kodlanmamış "%"), PDF değil ×4, HTTP 403 ×1, HTTP 500 ×1. Sırada: manifestleri birleştirme, "%" düzeltmesi, başarısızları yeniden deneme, metin çıkarma, KÜB kanıtı ve `ilac_tutarlilik` yeniden üretimi. Büyük model taslak çıkarımı, K38 alanları, yazar onayı ve 1.7.a listesi yok.

### Kart 1.2.e, 1.2.i, 1.2.k, 1.2.l DoD kanıtı (2026-11-15, Durak A)

Tam çalıştırma (HEAD a95e22f): `uv run pytest -q` -> 1359 passed, 1 deselected; `uv run ruff check` -> All checks passed; `validate_kural` -> 15 OK, 0 HATA, 3 ATLA.
- `uv run ruff check` -> `All checks passed!`
- `uv run python -m rxlab.parse.validate_kural` -> `Özet: 15 OK, 0 HATA, 3 ATLA` (ATLA: ek4e_elle.json, ilac_kub_farkli_elle.json + 1 elle girdi, şemasız)

#### 1.2.e Değişmezlik (b)
Komutlar:
- `uv run pytest tests/tools/test_invariance.py -v` -> 20 passed (yalnız BÖBREK aralıkları; gebelik/skor/kültür burada değil)
- `uv run pytest tests/tools/test_rule_checks_t3.py -k gebelik -v` -> 4 passed
- `uv run pytest tests/tools/test_score_engine.py::test_skor_yas_yok_bilesen_aralik_ve_belirsiz_kume_yas_eksik ::test_skor_af_yoksa_hicbir_sey_uretmez` + `tests/tools/test_antibiogram_engine.py::test_antibiyogram_kulturde_yok_test_edilmedi_ve_belirsiz_kume` -> passed

| DoD maddesi | Test | Sonuç |
|---|---|---|
| Gebelik {var, yok}, "32 y K, gebelik yazılmamış" -> {KONTRENDİKASYON, UYGUN}, eksik=["gebelik"] (K43) | test_gebelik_t3_32_y_k_yazilmamis_belirsiz_kume_gebelik_eksik_k43 | PASSED |
| Gebe (29 y K, gebe) -> tek eleman KONTRENDİKASYON | test_gebelik_t3_29_y_k_gebe_varfarin_kontrendikasyon | PASSED |
| "55 y K" gebelik denenmez | test_gebelik_t3_55_y_k_aralik_disi_denenmez (+ test_gebelik_cinsiyet_yok_denenmez) | PASSED |
| Uçtan uca SOR [EKSİK: gebelik] | test_t3_gebelik_yazilmamis_sor_gebelik_eksik (1.2.l dosyası) | PASSED |
| Risk skoru yazılmayan bileşen {var, yok}: yaş yok -> skor aralığı (0,2), küme {UYGUN, UYAR}, eksik=["yas"] (K41) | test_skor_yas_yok_bilesen_aralik_ve_belirsiz_kume_yas_eksik | PASSED |
| Kültürde reçete antibiyotiği yok -> {S,I,R}: yorum (None,"test_edilmedi"), küme [KONTRENDİKASYON, DOZ_SINIRI, UYAR], eksik=["kultur"], karar SOR (K40) | test_antibiyogram_kulturde_yok_test_edilmedi_ve_belirsiz_kume | PASSED |

Not: "değişmezlik (b)" kodu `tools/invariance.py`'de değil; gebelik `rule_checks.gebelik_bulgulari`, skor `score_engine`, kültür `antibiogram_engine` içinde. Kart metnindeki "tests/tools/test_invariance*.py" varsayımı yalnız böbreği kapsar; (b) kanıtı yukarıdaki dosyalardadır. Eksik DoD yok.

#### 1.2.i antibiyogram_engine
`uv run pytest tests/tools/test_antibiogram_engine.py -v` -> **30 passed in 0.97s**
| Tez örneği | Test | Sonuç |
|---|---|---|
| siprofloksasin R -> KONTRENDİKASYON | test_antibiyogram_direncli_r_kontrendikasyon; uçtan uca test_t2_antibiyogram_cipro_r_kontrendikasyon (karar KONTRENDIKASYON) | PASSED |
| I -> DOZ_SINIRI bulgusu, karar DOZ_DÜZELT | test_antibiyogram_i_kategorisi_doz_siniri_bulgusu_karar_doz_duzelt; test_t2_antibiyogram_cipro_i_doz_duzelt | PASSED |
| S + daha dar S -> UYAR (de-eskalasyon) | test_antibiyogram_s_ve_daha_dar_da_s_uyar_de_eskalasyon; test_t2_antibiyogram_cipro_s_nitrofurantoin_s_uyar | PASSED |
| S + daha dar R -> bulgu yok | test_antibiyogram_s_ve_daha_dar_r_bulgu_yok | PASSED |
| Test edilmemiş -> {S,I,R}, karar SOR [kultur] | test_antibiyogram_kulturde_yok_test_edilmedi_ve_belirsiz_kume; test_t2_antibiyogram_cipro_test_edilmemis_sor_kultur_eksik | PASSED |
Ek: MIC -> S/I/R (EUCAST), beklenen doğal direnç, yinelenen satır en kötü kazanır, eşlemesiz J01 -> KURAL_EKSIK testleri de geçer. Eksik DoD yok. Kart notundaki açık konular (EUCAST gecerlilik_son 2026-12-31 / K52, Türkçe ad eşleme, spektrum yalnız E. coli) DoD dışı, kullanıcı kararı bekliyor.

#### 1.2.k tool_output.py, §3.5'in 13 öğesi
`uv run pytest tests/tools/test_tool_output.py -v` -> **29 passed in 1.95s** (şema doğrulaması: test_calistir_cikti_sema_gecer PASSED)
`AracCiktisi` alanları (src/rxlab/contracts/tool_output.py ve schemas/tool_output.schema.json properties): ilaclar, bobrek, lab_isaretleri, skorlar, bulgular, celiskiler, eucast_yorumlari, kural_surumleri (şemada `required` = eucast_yorumlari hariç 7; varsayılan boş liste).

Tez metni (satır 624) öğeleri -> çıktıdaki yer -> test:
| # | Tez §3.5 öğesi | Alan | Test (OGELER) |
|---|---|---|---|
| 1 | etken madde ve ATC | ilaclar[].etken, .atc | [etken_ve_atc] PASSED |
| 2 | eGFR/CrCl (eksikte aralık) | bobrek.egfr, .crcl (Aralik) | [egfr_crcl] PASSED |
| 3 | günlük doz | ilaclar[].gunluk_doz_mg | [gunluk_doz] PASSED |
| 4 | KÜB bantları ve kaynağı | bulgular[kontrol=BOBREK/LAB].kural, .kaynak | [kub_bantlari_ve_kaynagi] PASSED |
| 5 | Özarda lab işaretleri | lab_isaretleri | [ozarda_isaretleri] PASSED |
| 6 | EUCAST yorumu | eucast_yorumlari | OGELER sözlüğünde YOK; test_calistir_kulturlu_okuma_yorumlari_ve_kaynaklari_doldurur (test_antibiogram_engine.py) PASSED |
| 7 | etkileşen çiftler ve şiddeti | bulgular[ETKILESIM], celiskiler | [etkilesen_ciftler] PASSED |
| 8 | mükerrer sınıf | bulgular[MUKERRER] | [mukerrer_sinif] PASSED |
| 9 | gebelik ve aşırı duyarlılık | bulgular[GEBELIK/ALERJI] | [gebelik_asiri_duyarlilik] PASSED |
| 10 | risk skorları (aralık) | skorlar | [risk_skorlari] PASSED |
| 11 | EK-4/D düğüm sonucu | bulgular[EK4D] | [ek4d_dugum_sonucu] PASSED |
| 12 | EK-4/E yetki koşulu | bulgular[EK4E] | test_calistir_ek4e_ogesi_sentetik_satirla_dolar PASSED (SENTETİK satır) |
| 13 | kural sürüm tarihi | kural_surumleri | [kural_surum_tarihi] PASSED |
Dikkat (dürüst not): (a) test_tool_output.py'deki `OGELER` 12 giriş içerir; EUCAST (#6) 13/13 doğrulaması ayrı dosyadaki testle sağlanıyor, `test_calistir_13_ogeden_12si_dolu...` adı hâlâ "12" diyor, ad/kapsam kartın "13/13" ifadesiyle birebir örtüşmüyor. (b) EK-4/E (#12) yalnız sentetik satırla doludur, gerçek EK-4/E tablosunda glifor için saf branş satırı yok. Kart notu da bunu söylüyor; tezle çelişki değil ama DoD "çıktıda alan olarak bulunur" alan düzeyinde sağlanıyor, gerçek veriyle doldurma yok.

#### 1.2.l tez satırları
`uv run pytest tests/tools/test_thesis_rows_end_to_end.py -v` -> **33 passed** (hepsi PASSED, xfail/skip yok)
| Grup | Test adı | Sonuç |
|---|---|---|
| T1 (5/5) | test_t1_tip_2_dm_glifor_onayla; test_t1_ht_glifor_mevzuat_uyumsuz; test_t1_tani_yok_glifor_sor_icd10_eksik; test_t1_kalp_yetmezligi_dapagliflozin_onayla; test_t1_tablo_2025_12_devret | PASSED x5 |
| T2 (12/12) | 68_y_k_kre_2_1_glifor_kontrendikasyon; 72_y_e_kre_1_8_glifor_doz_duzelt; bobrek_normal_glifor_k63_icd10_ile_onayla_yoksa_sor; neurontin_kre_0_7_uygun_onayla; 76_y_e_kilo_yok_sor_kilo_eksik; potasyum_aldactone_kontrendikasyon; alt_3_usn_ustu_diklofenak_kontrendikasyon; na_dusuk_isaret_var_lab_bulgusu_yok; antibiyogram_cipro_r_kontrendikasyon; ..._cipro_i_doz_duzelt; ..._cipro_s_nitrofurantoin_s_uyar; ..._cipro_test_edilmemis_sor_kultur_eksik (hepsi `test_t2_` önekli) | PASSED x12 |
| T3 (15 test) | verapamil_kolsisin_doz_duzelt; kolsisin_klaritromisin_kontrendikasyon; celisen_siddet_kontrendikasyon_celiski_kaydi; arveles_voltaren_uyar; gebe_varfarin_kontrendikasyon; gebelik_yazilmamis_sor_gebelik_eksik; 55_y_k_onayla; 55_y_k_gebelik_bulgusu_yok; penisilin_largopen_kontrendikasyon; alerji_yok_alerji_bulgusu_yok; 78_y_k_af_beloc_uyar; af_antikoagulan_has_bled_uyar; af_bilesen_eksik_sor; ek4e_brans_mevzuat_uyumsuz; kural_yok_devret (`test_t3_` önekli) | PASSED x15 |
| ek | test_cok_bulgulu_k42_doz_duzelt_belirleyen_bobrek (§3.5 çok bulgulu vaka) | PASSED |
Toplam 5+12+15+1 = 33. T1 5 + T2 12 = 17 birebir; T3'te 15 test var, tezde 14 satır deniyor: fazlalık 55 y K'nın iki ayrı testi (onayla + gebelik bulgusu yok) ve/veya kural_yok_devret olabilir. Tez tablosunu satır satır yeniden saymadım (testin docstring'i "T3 14" diyor); eşleme satır-satır bağımsız doğrulanmadı. Dosya başlığındaki sapmalar: T1 vakaları tezde olmayan böbrek bilgisiyle kuruldu (kullanıcıya açık soru), Coumadin->Warfmadin, Verapamil->Isoptin, Kolşisin->Kolsin, T3 şiddetleri fikstürde örnek amaçlı (klinik doğruluk sınanmıyor). Eksik yok: 31/31 satır testli, hepsi geçer; Forziga xfail bu dosyada değil.

#### Sonuç
1.2.e, 1.2.i, 1.2.k, 1.2.l DoD komutlarla kanıtlandı, başarısız test yok. Uyarılar: EUCAST öğesi OGELER'de yok ve test adı "12" diyor (#6 ayrı testle kanıtlı); EK-4/E yalnız sentetik; T3 satır sayısı 14 vs 15 test; (b) değişmezlik testleri test_degismezlik*.py'de değil, kural/skor/antibiyogram test dosyalarında. Kart notundaki 1 kırık test (THIOCILLINE) bu hedefli çalıştırmalarda çalıştırılmadı, doğrulanmadı.
