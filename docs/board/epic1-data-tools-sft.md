## 🟣 EPIC 1: İP1 - Veri, Araçlar ve SFT (Kasım 2026 - Şubat 2027)
*Temel altyapının, veri üretiminin ve ikili çağrı akışının kurulması (tez §5.1: İP1 = doğrulayıcı + üretici + SFT; çıktı ckpt1 `TR-RxLab-Instruct`).*

**Okuma kılavuzu.**
- Yol notasyonu: tezdeki `PILOT/` kısaltması = `pilots/`. Bütün yollar repo köküne görelidir. Ağaç ve `src/rxlab` alt paket haritası proje kökündeki `CLAUDE.md`'de; panonun ilk sürümündeki yolların karşılıkları `README.md` → Yol eşleme tablosunda.
- Ad notu (K97, K101): kod, dosya, JSON anahtarı ve enum adları İngilizcedir; tez adı ↔ kod adı eşlemesi `docs/thesis/mapping.md`'dedir. `data/altin/`, `rules/kub/{taslak,onayli}/`, `reports/kontrol/` ve kartlarda geçen `reports/<konu>/` alt klasörleri henüz yok; ilgili kart açılırken İngilizce yazılır (envanter önerisi, bağlayıcı değil: draft/approved, gold, checkpoint). Planlanan modül adlarından K97 adı belli olmayanlar (`zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`) kart açılırken adlandırılır.
- Kart 1.1-1.4 mevcut panodaki kimlikleri korur (EPIC 2 bağımlılıkları bozulmasın diye). Kart 1.5-1.9 tezde dayanağı olup panoda eksik olan işlerdir.
- **Önerilen yürütme sırası:** 1.5 (şemalar) → 1.6 (altın tablo; 1.1 ile paralel) → 1.1 → 1.7 → 1.8 + 1.2 → 1.3 → 1.4 → 1.9.
- **Kontrol noktaları (tez §8):** 2027-01 = K14 taslak doğruluğu (Kart 1.7); 2027-02 = SFT sonrası OOD, kesilme, uçtan uca akış, okuma sinyalli grup oranı (Kart 1.9).
- **İP1 saat kalemi toplamı (tez §5.2, tahmin):** altın tablo 2-4 + KÜB kural tabanı 45-90 + SUT ayrıştırıcıları 5-10 + lab aracı 8-15 + lab bacağı 8-15 + lab→ilaç kuralları 20-40 + gebelik/aşırı duyarlılık 10-20 + mükerrer 3-5 + etkileşim 20-40 + antibiyogram 50-80 + risk skorları 15-25 + not üreticisi 15-25 + değişmezlik etiketleyicisi 5-10 + iki çağrılı akış 5-10 + SFT 5-10 = **~216-399 saat**. Taşma önlemi (K34): antibiyogram (K40) süre taşarsa ilk düşen, risk skorları (K41) ikinci düşen çekirdek kalemdir.

---

### [~] 📝 KART 1.1: Veri Ayrıştırıcılar (Parsers) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-16):** 1.1.a-n bitti (1.1.n Faz 9.9 ile kapandı, kalan tek ürün POLIVIT DEVRET); kart Faz 9 durağında, 1.7 kapanınca `[DONE]` olur (K111; kullanıcı 2026-11-16 durakta yineledi, K136). İlaç kimliği tek dosyada: `data/drug_identity.json` (7.987 ürün, K89/K96). Kart 1.7'ye devredilen KÜB işleri 1.7.b notunda. Sayılar, kapsam ölçümü ve doğrulama: `reports/epic1-evidence.md` §Pano metinleri (2026-11-16).
  - Geçmiş: `reports/epic1-evidence.md` §Kart 1.1 geçmiş
- **Tez referansı:** §3.2 (T1, T3, T2), §4.1 (Kaynaklar, K10), §5.2 (SUT ayrıştırıcıları 5-10 saat), P4-P7; K28, K39, K40.
- **Hedef:** SUT EK-4/D, EK-4/E, EK-4/A, TABİP ilaclardb, Özarda 2014 ve EUCAST kaynaklarını sürüm tarihli, şemaya uyan JSON kural tabanlarına dönüştürmek.
- **Bağlam / Neden:** T1 doğrulayıcısı EK-4/D ağacına, T3'ün EK-4/E kontrolü EK-4/E tablosuna, T2'nin lab ve antibiyogram bacakları Özarda ve EUCAST tablolarına dayanır. EK-4/A'da etken madde sütunu yok; marka→etken madde ve ATC çözümü için ilaclardb şart (P5, P6). Kural sürüm tarihi (K31) RS3 alt test 2 için her tabloda tutulmalıdır.
- **Girdiler:**
  - SUT güncel işlenmiş metin (pilotta 02.10.2026 sürümü; `.doc → LibreOffice → docx → regex`), `pilots/ek4d/ek4d.docx`
  - TABİP ilaclardb (CC0; `ilac.json`, yeniden indirilir — tezde kopyalanmadı notu)
  - Özarda 2014 (CCLM) 25 testlik Türk referans aralıkları
  - EUCAST klinik sınır değer tabloları (tek sürüm)
  - ESC kılavuzu (skor bileşenleri; Kart 1.2'de kullanılır)
- **Çıktılar** (önerilen yollar):
  - `rules/ek4d.json` (ağaç + ICD tablosu + ilaç yaprakları + `rule_version_date`)
  - `rules/ek4e.json`, `rules/ek4a.json`
  - `rules/archive/drug_ilaclardb_raw.json` (marka → etken madde → ATC)
  - `rules/ozarda.json`, `rules/eucast.json`
  - `rules/drug_class_mapping_ek4d.json` (78 sınıf maddesinin elle eşlemesi)
  - `rules/spectrum_table.json` (de-eskalasyon için elle kurulan küçük tablo)
  - Betikler: `src/rxlab/parsers/parse_sut.py`, `parse_ilaclardb.py`, `parse_ozarda.py`, `parse_eucast.py`
- **Görevler:**
  - [x] **1.1.a** EK-4/D → `rules/ek4d.json` · kanıt: `epic1-evidence.md` §1.1.a
  - [x] **1.1.b** EK-4/E → `rules/ek4e.json`, `ek4e_manual.json` · kanıt: `epic1-evidence.md` §1.1.b
  - [x] **1.1.c** EK-4/A → `rules/ek4a.json` · kanıt: `epic1-evidence.md` §1.1.c
  - [x] **1.1.d** ilaclardb → `rules/archive/drug_ilaclardb_raw.json` · kanıt: `epic1-evidence.md` §1.1.d
  - [x] **1.1.e** EK-4/D yaprak → ATC: `rules/ek4d_atc.json`, `ek4d_unmatched.json` · kanıt: `epic1-evidence.md` §1.1.e
  - [x] **1.1.f** 126 sınıf maddesi → `rules/drug_class_mapping_ek4d.json` · kanıt: `epic1-evidence.md` §1.1.f
  - [x] **1.1.g** Özarda → `rules/ozarda.json` · kanıt: `epic1-evidence.md` §1.1.g
  - [x] **1.1.h** EUCAST sürümü (v16.1) ve sık 10 etken için kural sayısı · kanıt: `epic1-evidence.md` §1.1.h
  - [x] **1.1.i** EUCAST → `rules/eucast.json`, `eucast_name_mapping.json`, `expected_resistance_manual.json` · kanıt: `epic1-evidence.md` §1.1.i
  - [x] **1.1.j** `rules/spectrum_table.json` · kanıt: `epic1-evidence.md` §1.1.j
  - [x] **1.1.k** `rules/score_guideline.md` · kanıt: `epic1-evidence.md` §1.1.k
  - [x] **1.1.l** `validate_rules.py` · kanıt: `epic1-evidence.md` §1.1.l
  - [x] **1.1.m** Birleşik ilaç kimlik veri seti `data/drug_identity.json` (K89, K96) · kanıt: `epic1-evidence.md` §1.1.m
  - [x] **1.1.n** 'Denetlenmedi' etken zenginleştirme (K86, K100, K102): yazılan 815 (K93 743, K94 72; `4c83a13`, `30269ba`) + 60 (K100: 47 KÜB metni, 13 katalog, AMETIK kullanıcı onaylı; `32833ee`, `9ba6c5f`); 624 ürün `rules/archive/drug_unsourced_approved.json`'a işaretlendi (233 out_of_audit + 391 unsourced; `37c1989`, `9ba6c5f`, `baf70c1`, `135d18b`); bağımsız doğrulama review-k86 (kritik 0, önemli 1, küçük 4; hepsi düzeltildi). Etkeni boş ürünler 2.072 idi: şimdi 1.448 no_ingredient + 233 işaretli + 391 unsourced. Yazılmayan: LEKARNITIN, CORBINAL, MODIODAL (OCR bozuk), AGNUCASTON, VENOTREX, OSTEOFLEX (bitkisel), POLIVIT (belirsiz); 568 WHO ATC adı adayı DEVRET kaldı. Açık → verify: etkeni boş 2.072 ürünün etkeni yerel KÜB metninden (`sources/kub/txt/`) çıkarılır (TİTCK bot engeli atlatılmaz); ürün başına kanıt alıntılı taslak, AskUserQuestion ile parça parça onay; KÜB'ü olmayan ürünler "kaynaksız, DEVRET" işaretlenir (etken uydurulmaz); ATC'si 7 karakter olmayan 92 ürün tek tek bakılır; sonuç sayıları ve kapsam ölçümü `drug_consistency_audit.json`'da.
    - Kanıt (2026-11-16, Faz 9.9; K124 (2), K128, K132): etkeni boş 2.072 ürünün 2.071'i ele alındı: onaylı etken düzeltmesi 1.351 → 1.521 (K128 146 yüksek güvenli + K132 20 orta güvenli + 3 etken çelişkisi; 146/146 etken adı birebir KÜB alıntısında), 405 ek işaret (26 kub_out_of_evidence + 379 unsourced; toplam işaretli 1.029); ATC: IMEX D10AF05, IPRALEV R03AL02, kalan 5 karakterli ATC DEVRET. Kalan tek ürün POLIVIT ("B vitamini" belirsiz, K102 DEVRET, yazılmadı). Commit'ler `f85c9ac`, `fe39c1f`, `bdfa9e4`; bağımsız inceleme APPROVED (`task-9.9-review.md`, yeniden inceleme). Denetim: no_ingredient 1.448 → 1.043 (ham hüküm; onaylı katman ayrı), `tests/parsers` 715 geçti, `validate_rules` 16 OK / 0 HATA.
- **Bağımlılıklar:** KART 1.5 (şemalar). İnternet erişimi (ilaclardb, EUCAST). SUT için LibreOffice (pilot hattı).
- **Kabul Kriteri (DoD):**
  - Tüm çıktılar Kart 1.5 şemalarıyla %100 uyumlu (örn. `{"etken": "metformin", "bantlar": [...]}` KÜB için; bkz. Kart 1.7).
  - Pilot sayımları (1.1.a-c) üretim betiğiyle yeniden üretilir (sapma varsa gerekçesi yazılı: yeni SUT sürümü).
  - 78 sınıf maddesi elle eşlenmiş; her JSON'da `rule_version_date` dolu (K31).
  - EUCAST tek sürüm, skor kılavuzu tek sürüm olarak sabit.
- **Riskler / Notlar:**
  - SUT sürümü değişirse sayılar kayar; RS3 (kural kayması) için eski sürüm tablosu da saklanmalı (tez §6.4; eski tablo olarak 2025-12 sürümü örneği §3.2 T1'de geçer).
  - EK-4/A'da etken madde sütunu yok; ilaclardb eşleşmesi %79,6 (P5/P6) — eşleşmeyen barkodlar DEVRET yoluna düşer (K7 mantığı).
  - ilaclardb dosyası repoya kopyalanmaz (tez notu); indirme betiği tekrarlanabilir olmalı.
  - Pilotta Windows için `curl --ssl-no-revoke` gerekti (P9, CRL hatası).
- **Tahmini efor:** SUT ayrıştırıcıları 5-10 saat (§5.2). Özarda ayrıştırma lab bacağı kaleminde (8-15 saat); EUCAST ayrıştırıcısı antibiyogram kaleminde (50-80 saat; kural ve üretici dahil). İlaclardb ayrıştırıcısı için ayrı kalem tezde belirtilmemiş.

---

### [~] 📝 KART 1.2: Python Araç Katmanı (Tool Layer) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-16):** 1.2.a-l hepsi `[x]`. Kart `[DONE]` olmaz: bağımlılık 1.1 ve 1.7 açık (kural 1, K111). 9.6/K138 aracın sınıf eşleşmesini değiştiriyor (2026-11-16); tez satırları ve HHR testleri 9.10'da gerçek tabanla yeniden koşulacak. Ayrıntı (8.4 antibiyogram, K95, K97 adları, ertelenen bulgular): `reports/epic1-evidence.md` §Pano metinleri (2026-11-16).
  - Geçmiş: `reports/epic1-evidence.md` §Kart 1.2 geçmiş
- **Tez referansı:** §3.1 (çıkarım akışı, K25, K26), §3.2 (T1-T3 "Araç ne yapar"), §3.3 (değişmezlik b), §3.5 (araç çıktısı), §5.2 (saat kalemleri).
- **Hedef:** Modelin yerine hesapları ve kural taramalarını yapan, kararı değil değerleri ve kuralı döndüren (K26) deterministik Python motorunu yazmak.
- **Bağlam / Neden:** P13'te model eGFR'yi kendisi hesapladığında doğru sonuç çıkmadı: hesap gereken 9 vakada 0/9. Araç yolunda (okuma + araç) doğru eGFR 12/12. Aracın çıktısı aynı zamanda GRPO ödülünün ve RS3'teki "aracın verdiği yeni kural" testinin zemini.
- **Girdiler:** Kart 1.1 kural tabanları; Kart 1.7 KÜB kural tabanı; Kart 1.5 şemaları (1. çağrı JSON'u).
- **Çıktılar** (önerilen yollar): `src/rxlab/tools/` altında `lab_engine.py`, `invariance.py`, `rule_checks.py` (EK-4/D, EK-4/E, KÜB bandı, lab, gebelik, alerji, mükerrer, etkileşim), `antibiogram_engine.py`, `score_engine.py`, `tool_output.py` (tek giriş noktası: `run_checks(reading_json) -> tool_output_json`) ve `tests/tools/`.
- **Görevler:**
  - [x] **1.2.a** `lab_engine.py` birim çevirici · kanıt: `epic1-evidence.md` §1.2.a
  - [x] **1.2.b** `lab_engine.py` CKD-EPI 2021 · kanıt: `epic1-evidence.md` §1.2.b
  - [x] **1.2.c** `lab_engine.py` Cockcroft-Gault · kanıt: `epic1-evidence.md` §1.2.c
  - [x] **1.2.d** Değişmezlik (b), böbrek alanları · kanıt: `epic1-evidence.md` §1.2.d
  - [x] **1.2.e** Değişmezlik (b), böbrek dışı alanlar (gebelik K43, risk skoru K41, kültür K40) · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
  - [x] **1.2.f** `rule_checks.py` KÜB bant uygulayıcı · kanıt: `epic1-evidence.md` §1.2.f
  - [x] **1.2.g** `rule_checks.py` lab → ilaç · kanıt: `epic1-evidence.md` §1.2.g
  - [x] **1.2.h** `rule_checks.py` T3 kontrolleri · kanıt: `epic1-evidence.md` §1.2.h
  - [x] **1.2.i** `antibiogram_engine.py` (K40) · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
  - [x] **1.2.j** `score_engine.py` · kanıt: `epic1-evidence.md` §1.2.j
  - [x] **1.2.k** `tool_output.py` (`run_checks`), §3.5'in 13 öğesi · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
  - [x] **1.2.l** Tez T1-T3 örnek satırları 31/31 testli · kanıt: `epic1-evidence.md` §Kart 1.2.e-l DoD kanıtı
- **Bağımlılıklar:** KART 1.1 (JSON kural tabanları), KART 1.5 (şemalar), KART 1.7 (KÜB kural tabanı; bant/lab/etkileşim alanları için; geliştirme sırasında P9/P10 altın dosyalarıyla başlanabilir).
- **Kabul Kriteri (DoD):**
  - Tez §3.1-3.2'deki 31 örnek vaka satırının tamamında araç çıktısı tablodaki "Araç verir" sütunuyla uyumlu (eGFR değerleri CKD-EPI 2021 ile).
  - P13'ün 12 vakalık okuma+araç testinde doğru eGFR 12/12 (tez P13 araç yolu sonucu).
  - Araç yolu hiçbir vakada kesilme/zaman aşımı üretmez (deterministik; P13'te modelin kendi hesabı, hesap gereken vakalarda doğru eGFR 0/9).
  - Eksik alanda aralık dönen her vakada araç çıktısı aralık sınırlarını ve "karar kümesi tek mi" bilgisini içerir (K26).
- **Riskler / Notlar:**
  - R14: etkileşim çiftleri KÜB §4.5'ten eksik/hatalı çıkabilir; sınıfla verilen etkileşimler elle sınıf → etken madde tablosuyla açılır (K35).
  - Kapsam dışı: listede olmayan ilaç, Child-Pugh'a dayalı karaciğer dozu, emzirme, gıda ve bitkisel ürün etkileşimi (K35, K41) — araç bunları "kural yok" döndürür, kartta sabit notla yazılır (§3.6).
  - Araç **kararı vermez** (K26); karar etiketi üretimi yalnız etiketleyicide (Kart 1.8) ve eğitim ödülünde (İP2).
  - Pano orijinalinde "kilo veya yaş eksikse 40-120 kg taraması" yazıyordu: tezde kilo 40-120 kg, yaş 5-120 aralığı (uç değerler yeter) — kodda ayrı ayrı uygulanır.
- **Tahmini efor** (§5.2): lab aracı 8-15; lab bacağı alanları + Özarda işaretleri 8-15; lab → ilaç kuralları 20-40; gebelik + aşırı duyarlılık 10-20; mükerrer 3-5; etkileşim 20-40; antibiyogram 50-80 (EUCAST ayrıştırıcı + kültür üreticisi dahil); risk skorları 15-25. Bu kalemler KÜB kural çıkarımını da kapsar (Kart 1.7 ile örtüşür; çift sayılmamalı).

---

### [~] 📝 KART 1.3: İkili Çağrı Motoru (Orchestrator) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` (2026-11-16: 1.3.a-f bitti, Faz 5 durağı C; 1.3.g-h Kart 1.4.g'yi (ckpt1) bekler. Ham ckpt0 düşünme ON'da max_tokens içinde bitmiyor, gerçek model karar testleri xfail. Faz 5 başlangıcı: adlar ve adımlar K113-K114 onaylı; ilk adım 5.0 K106-K109: model sınırı Türkçe — çıktı satırları tez §3.5 adlarıyla `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]`, etiketler ONAYLA … DEVRET, okuma JSON anahtarları Türkçe; kod İngilizce, eşleme tek katmanda. Aşağıdaki 1.3.d ve 1.3.f metinlerindeki İngilizce satır adları K97 dönemindendir, K106 ile Türkçe olur.) — Dayanak: üretim akışı yok; P13'te araç yolu betikte simüle edildi (`pilots/pilot/lab_pilot.py`); tez R15: "İki çağrılı araç akışı pilotlanmadı".
- **Tez referansı:** §3.1 (çıkarım akışı, ajan tanımı K25), §3.2 (JSON güvencesi, K27), §3.3 (yazım denetimi), §3.5 (çıktı sözleşmesi), §3.6, R15; §5.2 (5-10 saat).
- **Hedef:** Model (1. çağrı: not → JSON) → Python araç → model (2. çağrı: karar) → yazım denetimi akışını yöneten, `llama-server` ile konuşan orkestratörü kurmak.
- **Bağlam / Neden:** Ajan tezde tam bu sistemdir: sıra sabit, model araç seçmez (K25). Tez, uçtan uca sınamanın 2027-02 kontrol noktasında yapılmasını ister (R15 önlemi). Aynı orkestratör GRPO ödülü, test koşusu ve demo tarafından yeniden kullanılır.
- **Girdiler:** Kart 1.2 `tool_output.run_checks`, Kart 1.5 şemaları (1. çağrı JSON Schema, 2. çağrı biçimi), ckpt0 veya ckpt1 GGUF/HF modeli, llama.cpp `llama-server` (P3: Q4_0 GGUF 1,14 GiB, CPU üretim 17-23 tok/s, istem 276-313 tok/s).
- **Çıktılar** (önerilen yollar): `src/rxlab/orchestrator/orchestrator.py`, `parse_decision.py`, `spell_check.py`, `prompts/okuma.txt`, `prompts/karar.txt`, `tests/orchestrator/`.
- **Görevler:**
  - [x] **1.3.a** `orchestrator.py`: 1. çağrı — not → §3.5 JSON'u. `llama-server` `/v1/chat/completions` uç noktasında JSON şeması (`response_format`/`json_schema`) zorlaması kullan. Yazılmayan alan `null`. → verify: şema-zorlamalı 100 sentetik notta JSON sözdizimi hatası 0 (tez: "sözdizimi hatası oluşmaz"; 100 = planın örneklemi, tezde belirtilmemiş). **Kanıt (2026-11-17, K134, K137):** HEAD `ccb11bf`, GPU `build-cuda`, `tests/orchestrator/test_reading_call.py -m slow -k 100_generated`. Sonuç: `hata: 0/100`, `kesilme: 2/100 [10, 44]`, uyum: yaş 98/98, cinsiyet 96/98, kilo 98/98, kreatinin 70/98, ilaç adı 40/98, doz 44/98. Koşu 427 s, 1 passed. Kesilme 0 ölçütü ckpt1'de (1.4.g / 1.3.g) aranacak.
    - Kanıt (2026-11-16): Ham ckpt0 100 sentetik notta JSON/şema hatası 0 (`0a81722`). Ayrıntı `reports/epic1-evidence.md` §1.3.
    - K127/K134 (2026-11-16): ICD enum daraltması `6454059`, `bb65d3f` (ICD kesilmesi 5 → 0; 1.000 tohumda etiketler aynı); kalan 2/100 kesilme (tohum 10, 44) serbest metin `tani` listesindendir ve K134 gereği ayrı sayılıp raporlanır; ckpt0 kabulü sözdizimi/şema hatası 0. Test `b67cab7`. **Bekliyor:** slow GPU koşusu sonucu ve bağımsız inceleme (APPROVED) kayıtlı değil; kanıt ve `[x]` ikisi gelince yazılır.
    - K137 düzeltme turu (2026-11-16): 5.8 incelemesinde iki bulgu çıktı. (1) Etiket gerçek ICD kodundan türetiliyordu; artık notta yazılandan türetiliyor (`e33e5db`). 1.000 tohumda 46 etiket değişti. (2) ICD normalleştirmesi tek fonksiyonda, `rxlab.text.normalize_icd10` (`e8fe6a5`). E119 ve e11.9 bulunur; geçersiz biçim (E11.649, N18.3x) üst koda kesilmeden aynen kalır. `b67cab7` sonrası slow GPU ölçümü: 100 notta hata 0, kesilme 2 (tohum 10 ve 44). K137 sonrası slow GPU koşusu ve yeniden inceleme sürüyor; `[x]` bu ikisine bağlı.
  - [x] **1.3.b** Okuma istemi ve görev ayrımı: tek model iki çağrıyı istemdeki görev talimatıyla (okuma / karar) ayırır (§3.4 "Damıtma ve tek model"). → verify: aynı checkpoint, iki farklı istem şablonuyla çalışır; istemler `prompts/` altında sürümlü.
    - Kanıt (2026-11-16): `prompts/reading.txt` + `decision.txt`, tek yükleyici HTTP'siz (`reading_input.py`, `decision_input.py`; `7b2fd9d`, `3ea0d4c`). Ayrıntı `reports/epic1-evidence.md` §1.3.
  - [x] **1.3.c** Araç köprüsü: 1. çağrı JSON'unu `tool_output.run_checks`'a ver, çıktıyı 2. çağrı istemine alanlar + araç çıktısı olarak enjekte et. → verify: P13 12 vakası için uçtan uca (okuma → araç) doğru eGFR; araç çıktısı enjekte edilmiş istem 300-400 token aralığında (tez §3.6 tahmini; aşıyorsa raporla).
    - Kanıt (2026-11-16): P13 12/12 eGFR doğru; araç çıktılı istem ort 1.112 / p95 1.397 / en fazla 1.862 token — tez tahmini 300-400 AŞILDI, raporlandı (K118 değer + bant; `a5f094c`). Ayrıntı `reports/epic1-evidence.md` §1.3.
  - [x] **1.3.d** `parse_decision.py`: 2. çağrı çıktısını çöz: `<think> ≤250 token </think>`, `[DECISION: …]` (7 değerli katı enum: APPROVE, WARN, ADJUST_DOSE, CONTRAINDICATED, REGULATORY_MISMATCH, ASK, DEFER; K97, `docs/thesis/mapping.md`), `[RATIONALE: …]`, `[LAB: …]`, `[MISSING: …]`. Geçersiz biçim → ayrık hata türü (ödül verilmez; İP2 `reward_format` bunu kullanır). → verify: tez §3.5'teki çok bulgulu örnek ve tek bulgulu örnek doğru ayrışır; enum dışı değer ve eksik `[DECISION]` reddedilir; ASK ise `[MISSING]` zorunlu.
    - Kanıt (2026-11-16): §3.5 örnekleri ayrışır; biçim hatası türüyle; `THINK_TOO_LONG` (> 250), `TruncatedOutput` (`fecad68`, `4a42536`). Ayrıntı `reports/epic1-evidence.md` §1.3.
  - [x] **1.3.e** Yazım denetimi (a): vakayı ek yazımlarla (sayı İP2'de seçilir; demo örneğinde 2) yeniden çalıştır; kararlar çelişirse DEVRET. Ek yazım sayısı parametre. (a) açık/kapalı anahtarı (RS2 T2″ için kapalı koşulması gerekir.) → verify: elle kurulmuş çelişkili 2 yazımlı vakada çıktı DEVRET; tek karar çıktısı veren vakada yazım denetimi kararı değiştirmez; (a) kapalıyken ek çağrı yapılmaz.
    - Kanıt (2026-11-16): Çelişkili yazım → DEVRET; KAPALI'da 2 çağrı, AÇIK n=2'de 6 (K117; `1fe7bdc`, `10e0632`). Ayrıntı `reports/epic1-evidence.md` §1.3.
  - [x] **1.3.f** ASK → hekim cevabı → yeniden değerlendirme döngüsü (ajan tanımı K25: "gelen cevapla vakayı yeniden değerlendirir"): cevap eksik alanı doldurup akışı baştan çalıştırır. → verify: "Rp/ Glifor 1000 2x1 (tanı yok)" vakası ASK [MISSING: diagnosis_icd10] üretir; cevap "Tip 2 DM" eklenince APPROVE.
    - Kanıt (2026-11-16): Doğrulayıcı ASK [diagnosis_icd10] → "Tip 2 DM" ile APPROVE; geçersiz ICD K66/K41'e göre (`315dd58`, `5c0ce56`). Ayrıntı `reports/epic1-evidence.md` §1.3.
  - [ ] **1.3.g** Süre ölçümü: vaka başına uçtan uca süre (CPU Q4_0 GGUF). → verify: ölçülen süre `reports/orkestrator/sure_olcum.md` içinde; tez tahmini ~22-29 sn/vaka (ek yazım 2 → 6 çağrı) ile karşılaştırılır (tahmin doğrulandı/yanlışlandı).
  - [ ] **1.3.h** Uçtan uca duman testi: 20 sentetik vakada (Kart 1.8 üretici) not → karar zinciri hatasız tamamlanır. → verify: 20/20 vaka çıktı üretir; hata olanlar (kesilme, geçersiz biçim) listelenir.
- **Bağımlılıklar:** KART 1.2 (araçlar), KART 1.5 (şemalar), KART 1.8 (test vakaları için üretici), llama.cpp kurulumu. 1.3.a-1.3.f ham ckpt0 ile geliştirilir; 1.3.g ve 1.3.h için KART 1.4.g (ckpt1 GGUF) gerekir. KART 1.4, bu karttan yalnız 1.3.b'ye (istem şablonları) bağlıdır.
- **Kabul Kriteri (DoD):**
  - Not → JSON → araç → karar zinciri tek komutla çalışır; 1. çağrı çıktısı şemadan %100 geçer.
  - 2. çağrı parser'ı §3.5 sözleşmesinin 4 satırını ve 7'li enum'u doğrular; yazım denetimi (a) açılıp kapatılabilir.
  - Vaka başına süre ölçülmüş ve raporlanmış (tahmin ~22-29 sn ile kıyas).
  - 2027-02 kontrol noktasında "iki çağrılı akışın uçtan uca çalışması" (tez §8) gösterilebilir.
- **Riskler / Notlar:**
  - R15: akış pilotlanmadı; çöküş modları (JSON şeması + küçük model, uzun düşünme) ilk kez burada görülecek.
  - Yazım denetimi vaka başına çağrıyı (1 + ek yazım sayısı) kat artırır; CPU'da 5.000 vakalık test ~30-40 saat (tahmin), bu yüzden test koşusu GPU'da toplu çıkarımla yapılır (§3.6) — orkestratör toplu mod için oturum nesnesi almalı.
  - Pano orijinalinde parser yalnız `<think>`/`[DECISION]` sayılıyordu; tez sözleşmesi dört etiket + `<think>` ister (§3.5).
  - Araç çağırma sırası sabit: model araç seçmez (K25); "function calling" altyapısı kurmayın.
- **Tahmini efor:** İki çağrılı akış (JSON şeması, araç katmanı, okuma ödülü) 5-10 saat (§5.2; "pilotlanmadı"). Yerel llama-server + demo (10-15 saat) İP4'tedir, bu karta dahil değil.

---

### [ ] 📝 KART 1.4: SFT Isınması (Model Eğitimi) — ⏳ SIRADA
- **Durum:** `[TODO]` (2026-11-14: üretim işi başlamadı; aşağıdaki pilot dayanağı not olarak kalır) — Dayanak: pilot SFT çalıştı: `pilots/pilot/sft_isinma.py`, `pilots/model_kiyas/sft_secilen.json`, `sft_secilen.log` (P16: 600 örnek, 1 epok, lr 2e-4, 234 sn, %0 kesilme, 32/40 doğru); `pilots/degismezlik/sft.jsonl` (5.000 satır, P11). Pilot **eski tek-çağrı biçimiyle** (`<think>…</think>` + `KARAR: <etiket>`, yalnız böbrek kuralları) yapıldı; §3.5 sözleşmesi (1. çağrı JSON okuma + 2. çağrı 4 etiketli çıktı, 7 etiket) için üretim SFT'si yok.
- **Tez referansı:** §3.1 Aşama 1, §3.4 (P15-P17, ortam notu), §3.3 (P12), §4.4 (SFT 600-3.000), §5.1 (ckpt1), §5.2 (5-10 saat), §3.7 (zorunlu ayarlar), R19, K27.
- **Hedef:** Qwen3.5-2B'ye (ckpt0) LoRA ile (a) 1. çağrıda alanları JSON olarak okumayı, (b) 2. çağrıda kısa Türkçe `<think>` + etiketli karar çıktısını vermeyi öğretmek (ckpt1 `TR-RxLab-Instruct`).
- **Bağlam / Neden:** P15 (SFT'siz GRPO) seçilen modelle koşulmadı; SFT sonrası %0 kesilme, ~64 token ve GRPO'da sinyal çıktı (6/20 adım, P17). Hedef düşünme uzunluğu Qwen3.5-2B tokenizer'ıyla ortalama 49,9 / p95 57 / en fazla 63 token (P12); ham modelin düşünme açıkken kendi düşünme uzunluğu ölçülmedi. Okuma SFT'de öğretilir (K27).
- **Girdiler:** Kart 1.8 veri seti (SFT: üretici + değişmezlik etiketi, 600-3.000 örnek, §4.4); Kart 1.3 istem şablonları; pilot referansı `sft_isinma.py`.
- **Çıktılar** (önerilen yollar): `src/rxlab/training/train_sft.py`, `reports/environment.md` (sabit paket sürümleri), `ckpt/ckpt1/` (LoRA adaptörü + birleştirilmiş model), `reports/egitim/sft_rapor.json` (kesilme, token, doğruluk, hata dökümü).
- **Görevler:**
  - [ ] **1.4.a** Ortamı sabitle: transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0 (P20 ortamı; WSL venv); sürümleri `reports/environment.md`/lock dosyasına yaz. → verify: `python -c "import trl, peft, transformers"` sabit sürümlerle çalışır; pilot `sft_isinma.py` bu ortamda yeniden koşar.
  - [ ] **1.4.b** `train_sft.py`: TRL `SFTTrainer` + LoRA (r=16, lora_alpha=32, hedef dil modelinin doğrusal katmanları — `all-linear` görsel kuleye de takılır, R19 —, lr=2e-4, bf16, gradient checkpointing; pilot ayarları). Prompt-completion biçimi: 1. çağrı örneği (not → JSON) ve 2. çağrı örneği (alanlar + araç çıktısı → `<think>` + `[DECISION]`/`[RATIONALE]`/`[LAB]`/`[MISSING]`). → verify: eğitim hatasız tamamlanır; eğitim süresi raporlanır (pilot 234 sn / 600 örnek).
  - [ ] **1.4.c** SFT veri karışımı: etiket başına dengeli örnek (pilot: etiket başına 150); 7 etiket + okuma örnekleri; SFT ve GRPO vakaları **ayrık** tutulur (pilot: ilk 2.500 satır SFT'ye, kalanı GRPO ve teste). → verify: SFT ile GRPO/test tohumları kesişmez (otomatik çakışma kontrolü, 0 ortak not).
  - [ ] **1.4.d** İlk deneme: 1 epok, ~600 örnek (tez §3.1: 600-3.000 örnek aralığı). → verify: kesilme %0 ve ortalama cevap uzunluğu ~60 token düzeyinde (pilot P16: 64 token); P16 ile kıyaslı rapor.
  - [ ] **1.4.e** Değerlendirme: ayrık tutulmuş testte etiket başına doğruluk; hata dökümü. → verify: `sft_rapor.json` etiket başına doğruluk + okuma alanı doğruluğu (marka → etken madde ve günlük doz alanları dahil; pilotta 8/8) + hata dökümü.
  - [ ] **1.4.f** Sorun görülürse örnek sayısını artır (tez §8 2027-02 yedek yolu: "üretici çeşitlendirilir, SFT örneği artırılır; okuma şeması sadeleştirilir"); gerekirse 600 → 3.000. → verify: her artışta 1.4.e raporu yeniden üretilir; en iyi koşu ckpt1 olarak işaretlenir.
  - [ ] **1.4.g** ckpt1'i `llama.cpp` ile Q4_0 GGUF'a dönüştürmeye uygunluğunu sına (yalnız dönüştürme denemesi; ckpt4 İP4'te). → verify: GGUF üretilir ve `llama-server` ile tek vakalık istek yanıt verir (Kart 1.3.h'yi beklemez; 1.3.h bu GGUF'a bağlıdır).
- **Bağımlılıklar:** KART 1.8 (SFT verisi), KART 1.5 (çıktı biçimi), KART 1.3.b (istem şablonları), KART 1.2 (araç çıktısı örnek bağlamı için).
- **Kabul Kriteri (DoD):**
  - Kesilme **%0** (pano DoD'si; tez P16 ve P17: %0); çıkış `<think>` ≤ 250 token (ödül sınırı §3.4) ve ortalama cevap uzunluğu ~60 token düzeyinde (P16: 64).
  - 2. çağrı çıktısı Kart 1.3 parser'ından %100 geçer (biçim); 1. çağrı JSON'u şemadan geçer.
  - Ayrık test doğruluğu raporlanır; kıyas tabanı P16 ID sonucu 32/40 (tezde bu yeni biçim için sayısal geçme eşiği belirtilmemiş; kontrol noktası "OOD doğruluğu, kesilme, iki çağrılı akış" — Kart 1.9).
  - ckpt1 adaptörü ve eğitim ortamı sürümleri kayıtlı (tekrarlanabilirlik).
- **Riskler / Notlar:**
  - **K134 (2026-11-16):** "Kesilme 0" ölçütü (100 okuma notunda hiç kesilme olmaması) ham ckpt0'da kabul değil, raporlanır (2/100); SFT sonrası ckpt1'in kabul ölçütüdür (1.4.g / 1.3.g). Sözdizimi ve şema hatası 0 ckpt0'da da sıkı kalır.
  - **Durak C bulgusu (2026-11-16, kullanıcı kararı):** ham ckpt0 GPU'da (`build-cuda`) 100 okumanın 1'inde `tani_icd10` listesine bitmeyen "N10.00.00…" dizisi yazıp 1.280 token sınırında kesildi; CPU'da aynı not geçiyor. Kart 1.4 içinde: okuma şemasında liste ve metin uzunluğuna üst sınır (`maxItems`, `maxLength`; llama-server dilbilgisi yalnız `[0-9]` ve yakalayan grubu destekler) konur ve okuma testi CPU ile GPU'da ölçülür. 1.3.a kabulü CPU koşusuna dayanır (`reports/epic1-evidence.md` §1.3.a).
  - **R19:** seçilen modelde dört ayar hata vermeden sonucu bozar (§3.7): `enable_thinking=True` hem tokenizer'da hem processor'da verilmeli (unutulunca SFT testi 21/40); adaptör `Qwen3_5ForConditionalGeneration` anahtarlarıyla kaydedilir, metin sınıfıyla yüklenince 568 anahtar eşleşmez ve SFT sessizce atlanır; LoRA dil modeline daraltılır. Önlem: her koşunun başında otomatik kontrol, eşleşmeyen ağırlık uyarısı = hata (koşu durur).
  - Pilotta (P16) 8 hatanın hepsi eGFR okuma ya da hesabı ve bant karışmasıydı; hesap artık araçta (K26).
  - P16 test vakaları da şablon üreticisinden: sonuç ID sonucudur (§4.3); OOD sonucu Kart 1.9'da.
  - Pano orijinali "model JSON formatında cevap versin" diyordu; tezde yalnız **1. çağrı JSON**, 2. çağrı etiketli metindir (§3.5).
- **Tahmini efor:** 5-10 saat (§5.2; P16: eğitim 4 dk).

---

### [x] 📝 KART 1.5: Şema Sözleşmeleri (JSON Schema) — ✅ BİTTİ
- **Durum:** `[DONE]` (2026-11-12; adlar K97 ile İngilizce, 2026-11-16) — Modeller `src/rxlab/contracts/`, şemalar `schemas/*.schema.json` (22 dosya; modellerden `generate_schemas.py` ile üretilir, eşitlik testi var), örnekler `schemas/examples/`, karar biçimi `schemas/decision.regex.md`, doğrulama `validate.py`. Kanıt: `uv run pytest` 1.392 geçti (2026-11-16; 2026-11-12'de 42 passed); `uv run pytest -m slow tests/contracts/test_reading_llama.py` → 1 passed (2026-11-12, ckpt0 Q4_0, llama.cpp v0.9.0); `uv run ruff check` temiz. Tezden sapmalar: K47 (okuma ek alanları), K52 (geçerlilik aralığı).
- **Tez referansı / Hedef:** §3.2, §3.5, K26, K27, K31, K38: bütün bileşenlerin ortak kullandığı JSON Schema dosyalarını tek yerde tanımlamak (bağımlılık yok, ilk iş; ayrı saat kalemi yok, iki çağrılı akış kalemi 5-10 saat içinde).
  - [x] **1.5.a** `kub.schema.json` · kanıt: `epic1-evidence.md` §1.5.a
  - [x] **1.5.b** `reading.schema.json` · kanıt: `epic1-evidence.md` §1.5.b
  - [x] **1.5.c** `tool_output.schema.json` · kanıt: `epic1-evidence.md` §1.5.c
  - [x] **1.5.d** karar biçimi `schemas/decision.regex.md` · kanıt: `epic1-evidence.md` §1.5.d
  - [x] **1.5.e** doğrulama komutu `rxlab.contracts.validate` · kanıt: `epic1-evidence.md` §1.5.e
---

### [~] 📝 KART 1.6: İnsan Altın Standardı Tablosu (K24) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` (**Güncel 2026-11-16 gece:** 25 belge seçildi (1.6.a `[x]`); boş şablon `data/gold/human_gold_25.template.json` yazarı bekliyor, yazar altını sonra dolduracağını bildirdi. Körlük (K24): `rules/kub/taslak/` altındaki 25 taslak altın tamamlanana kadar açılmaz, 1.7.f ve K14 ölçümü buna bağlı. — Önceki not: K112-K115 ile 1.6.a seçimi ve şablon Faz 5 ile paralel hazırlanıyor; değerleri yazar doldurur, R9; klasör `data/gold/`, K101) — Dayanak (kısmi): pilotta elle okunmuş eşik altınları var: `pilots/kub/data/altin.json` (10 geliştirme KÜB'ü), `altin_holdout.json` (7), `pilots/kub_genis/data/altin_sayisal.json` (15 sayısal KÜB), ve P18 kör ikinci okuma (`pilots/ikinci_okuyucu/okuma.json`, `uyum.json`, `notlar.md`). Bunlar LLM ajanı okumasıdır (tez P18 sınırı: "birinci okuma de insan değil") ve K38 alanlarını (lab, gebelik, aşırı duyarlılık, §4.5 çiftleri) içermez; **yazarın 25 KÜB'ü elle doldurduğu tablo yok.**
- **Duraklatma (2026-11-17, kullanıcı kararı):** `data/gold/human_gold_25.template.json` yazarda doluyor; kaynak KÜB tam metniyle doğrulanacak (K24 ile uyumlu, yeni karar yok). Sonraki oturumda altın hazır olacak (kullanıcı); `epic1-final` 9.2 ile başlar. Taslaklar altın hazır olana kadar açılmaz.
- **Tez referansı:** §3.2 "KÜB kural tabanı" (İnsan Altın Standardı Tablosu, K24), §5.1, §5.2 (2-4 saat), K14, K24, K38, P18.
- **Hedef:** İP1 başında yazarın 25 KÜB'ü doğrudan metinden okuyup alanları elle doldurması; büyük model taslağının doğruluğunu ölçecek altın.
- **Bağlam / Neden:** P18 iki okumanın uyumunu (alan 149/150) gösterdi ama bu yalnız tekrarlanabilirliktir, doğruluk değil (R9). Doğruluk yazarın insan altınıyla ölçülür (K24). 2027-01 kontrol noktası bu tabloya dayanır (§8).
- **Girdiler:** 25 KÜB: P18'de iki okumanın ayrıştığı 5 belge (4 tür sınırı: emicizumab, risdiplam, etanersept, pembrolizumab; ve tamsulosin) + P9/P10'un metinli 52 KÜB'ünün kalanından rastgele 20 belge; metinler `pilots/kub/txt`, `pilots/kub_genis/txt`; P18 notları `pilots/ikinci_okuyucu/notlar.md` (belirsiz 9 kılavuz kuralı).
- **Çıktılar** (önerilen yollar): `data/altin/insan_altin_25.json` (Kart 1.5 `kub.schema.json` biçiminde), `data/altin/secim.json` (20 rastgele belgenin tohumu ve listesi), `data/altin/kilavuz.md` (iii/ii-U sınır kuralı dahil güncel kılavuz).
- **Görevler:**
  - [x] **1.6.a** 25 belge seçimi (5 P18 + tohumlu 20, 27 geliştirme) ve belge bazlı boş şablon `data/gold/` (K115, K116) · kanıt: `epic1-evidence.md` §1.6.a
  - [ ] **1.6.b** Kılavuza iii/ii-U sınır kuralını ekle: KÜB kendi bandını vermiyorsa sözel derece KDIGO kategorilerine eşlenir (hafif = G2, 60-89; orta = G3, 30-59; şiddetli = G4-G5, <30); "ayar gerekmez" denen bantta ONAYLA, "veri sınırlı" bantta DEVRET. → verify: `kilavuz.md` içinde kural var; 4 tür-sınırı belgesi (emicizumab, risdiplam, etanersept, pembrolizumab) kılavuzla tek sınıfa düşüyor.
  - [ ] **1.6.c** Böbrek alanlarını elle doldur (eşik türü, kontrendikasyon eşiği, azaltma eşiği, azaltılmış maksimum doz, normal maksimum doz, ölçü); yalnız belgeden, başka kaynaktan değil. → verify: 25/25 belgede tüm böbrek alanları dolu ya da gerekçeli `null`; basit KÜB başına 4-6 dk, çok endikasyonlu 15-20 dk (P9 gözlemi) civarında; toplam 2-4 saat (tahmin) aralığı karşılaştırılır.
  - [ ] **1.6.d** K38 alanlarını elle doldur: lab eşikleri (K, Na, ALT/AST), gebelik (§4.6), aşırı duyarlılık (§4.3), etkileşim çiftleri (§4.5; şiddetiyle; sınıfla verilenler ayrı işaretli). → verify: 25 belge × 4 alan grubu dolu ya da "yok" olarak açık işaretli; boş bırakılan hücre 0.
  - [ ] **1.6.e** Her satıra `kaynak` (KÜB bölüm ve sayfa) yaz. → verify: satırların %100'ünde `kaynak: "KÜB §4.x, s.N"` dolu (örnek biçim §3.2).
  - [ ] **1.6.f** `insan_altin_25.json`'u Kart 1.5 şemasıyla doğrula ve P18 ikinci okuma/regex çıktılarıyla ilk karşılaştırmayı yap (bilgi amaçlı). → verify: şema doğrulaması geçer; karşılaştırma tablosu `data/altin/ilk_karsilastirma.md` içinde.
- **Bağımlılıklar:** KART 1.5 (şema), KÜB metinleri (pilot `txt` klasörleri). Kart 1.7'nin ölçüm adımı bu karta bağlı.
- **Kabul Kriteri (DoD):**
  - 25 KÜB için eksiksiz altın tablo (böbrek alanları + K38 alanları), şemadan geçer.
  - Tablo, büyük model taslağının alan bazında doğruluğunu ölçmeye hazır (Kart 1.7.f).
  - Altın tablonun yazar tarafından elle doldurulduğu kayıt altında (tez R9 gereği: LLM okuması altın sayılmaz).
- **Riskler / Notlar:**
  - R9: P18'in iki okuyucusu da aynı model ailesinden; yalnız yazarın elle okuması insan altınıdır.
  - Kart 1.7 için yeniden kullanılabilir olan pilot altın dosyaları (`altin*.json`) LLM okumasıdır; sınıflandırma/regex geliştirme setinde kullanılabilir, nihai doğruluk iddiasında kullanılmaz.
  - İş yazar emeği (2-4 saat yalnız böbrek alanları tahmini; yeni alanların payı Kart 1.7'nin kendi kalemlerinde, §5.2).
- **Tahmini efor:** 2-4 saat (§5.2; yalnız böbrek alanları; K38 yeni alanlarının payı KÜB kural tabanı kalemlerinde).

---

### [~] 📝 KART 1.7: KÜB Kural Tabanı (Büyük Model Taslak + Onay, K14/K38) — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` — **Güncel (2026-11-16 gece, Faz 9 durağı, 9.7 öncesi):** 1.7.a, 1.7.c ve 1.7.d `[x]` (kanıt aşağıda). `rules/kub/` açıldı: `scope.json`, `frequency_sample.json`, `primary.json`, `textless.json` (DEVRET 69), `conflicts.json` ve `taslak/` (25 altın belge). Açık: 1.7.e, 1.7.f, 1.7.g, 1.7.h; 1.7.f insan altın tablosunun (Kart 1.6) doldurulmasını ve yazarın K14 "düşük" eşiğini bekler (tezde yok; ölçümden önce yazılır). Körlük (K24): taslaklar altın bitmeden açılmaz. — Önceki not (2026-11-16): KÜB indirme ve metin hattı bitti: TİTCK tam listesi 15.858 kayıt; eksik 12.956 KÜB'ün 12.950'si indi (`sources/kub/manifest_birlesik.json`); 6 kalıcı eksik: HTTP 500 ×1, HTTP 403 ×1 (URL'de dosya adı yok), "PDF değil" ×4 (sunucuda 0 baytlık dosya); `kub_download`'daki kodlanmamış "%" düzeltildi (`c958948`). Metin çıkarma: 14.674 metinli, 1.067 taranmış (OCR ya da dışlama kararı Kart 1.7'de), 27 hatalı. KÜB kanıtı K89 birleşik dosyasındadır (`data/drug_identity.json`; kanıtlı ürün 1.216 → 5.079). K97/K101: KÜB hattı (`kub_targets.py`, `kub_download.py`, `kub_text.py`, `kub_evidence.py`, `kub_sampling.py`) kodu, JSON anahtarları ve değerleri İngilizce (`docs/thesis/mapping.md` §9); bilinçli istisnalar: `sources/kub/` dosya ve klasör adları, KÜB metni sayfa işareti `<<<SAYFA n>>>`. **Hâlâ açık:** KÜB kural ayrıştırıcısı (`src/rxlab/parsers/`'de henüz yok), büyük model taslak çıkarımı, K38 alanları, yazar onayı, kural tabanı (`rules/kub/`) ve 1.7.a listesi. `reports/2.8-kub-sampling.*` K89 öncesi veriyle üretilmiş tarihsel kayıttır (K103); elle sınıfların yeniden üretimi Kart 2.8'in işidir.
- **Duraklatma (2026-11-17, kullanıcı kararı):** 1.7.e'nin sınıf tablosu yazıldı (`517d382`, 59 sınıf). 1.7.f (K14 ölçümü), 1.7.g-i ve Kart 1.6.b-f altın tabloya bağlı; yazar altını KÜB'le doğrulayarak dolduruyor, "hazır" diyene kadar bekler. Taslaklar kapalı (K24). Sonraki oturum: altın hazır, `epic1-final` goal'ü Epic 1'i bitirene kadar sürer (sıra: plandaki "Final koşu sırası"). Altından bağımsız: `parsers/kub_accuracy.py` ve `gold_compare.py` kodu yapay fikstürle yazılabilir (yarım kaldı, commit'siz).
  - Geçmiş: `reports/epic1-evidence.md` §Kart 1.7 geçmiş
- **Tez referansı:** §3.2 (KÜB kural tabanı, P9, P10, P18), §4.1, §5.2 (45-90 + ilgili kalemler), K7, K8, K14, K38, K35, R14; §8 2027-01 kontrol noktası.
- **Hedef:** Sık yazılan ~200-300 sistemik küçük molekül için KÜB'den böbrek bantları, lab eşikleri, gebelik, aşırı duyarlılık ve etkileşim çiftlerini içeren JSON kural tabanını kurmak (büyük model taslağı + yazar onayı).
- **Bağlam / Neden:** Regex yalnız 9/36 (%25) alanı P10'da yakaladı ve 5 ilaca aşırı uymuştu; bu yüzden K14 çıkarımı büyük modele bıraktı. P10: rastgele 40 etken maddede sayısal böbrek eşiği %37,5 (15/40), bunların 9'unda (%22,5) eşiğe bağlı eylem var; yalnız sözel %35. Bütün kataloğu elle/regex'le dökmenin emeği ~170-390 saat (tahmin) olduğundan K7 kapsamı sıklığa göre daraltıldı. Aynı etken maddede en güncel KÜB esas, firma çelişkileri ayrı listede (K8).
- **Girdiler:** HF `turkiye-ilac-katalogu` (15.723 ürün; 15.655 tekil KÜB linki; 1.699 sistemik kök); KÜB PDF'leri; P9/P10 metin ve altın dosyaları; Kart 1.6 insan altını; Kart 1.5 `kub.schema.json`; ilaç sıklık listesi (sık yazılan ~200-300 etken madde; seçim yöntemi tezde belirtilmemiş — "sıklık ağırlıklı KÜB örneklemi" pilotu bunu ölçecek).
- **Çıktılar** (önerilen yollar): `rules/kub/liste_200_300.json` (kapsam), `sources/kub/pdf/`, `sources/kub/txt/`, `rules/kub/taslak/*.json` (model taslağı), `rules/kub/onayli/*.json` (yazar onaylı), `rules/kub/cakisma.json` (K8 firma çelişkileri), `rules/kub/sinif_etken.json` (sınıf → etken madde tablosu, elle), `reports/kub/dogruluk.md` (K14 ölçümü).
- **Görevler:**
  - [x] **1.7.a** Kapsamı belirle: sık yazılan ~200-300 sistemik küçük molekülün listesi; kalan katalog DEVRET (K7). "Sıklık ağırlıklı KÜB örneklemi" pilotunu koş: sık yazılan ilaçlarda sayısal eşik oranı. → verify: liste sabit (`liste_200_300.json`); sık yazılan ilaçlarda sayısal eşik oranı P10'un %37,5'iyle kıyaslı raporlanır (tezde "P10'un yanlılığını ölçmek için").
    - Kanıt (2026-11-16, Faz 9.1; K123, K124, K126, K129, K130): liste `rules/kub/scope.json` (planın `liste_200_300.json`'u): sistemik tek etkenli, ürün sayısı ≥12 olan kökler 264, biyolojik ayıklama sonrası 254 (9 biyolojik ve 9 invalid_root işaretli; kapsam toplamı 2.754 = 1.681 kök + 1.073 kombinasyon). Örneklem donuk, 40 kök (`rules/kub/frequency_sample.json`, Random(42)). Sayısal eşik 21/39 (%54), P10'da 15/40 (%37,5); aynı yönde, güven aralıkları örtüşüyor (`reports/kub-frequency-sample.md`). Commit'ler `10a26ed`, `bc078b8`, `5043419`; inceleme APPROVED (`task-9.1c-review.md`).
  - [~] **1.7.b** İndirme + metin hattı: pilot `indir.py`/`metin.py`'yi listeye uygula (PDF başına ~1,77 sn, 0,68 MB; tüm sistemik katalog ~50 dk/~1,2 GB). Metin katmanı olmayan taramalar (P9: 2/17, ikisi de 2015 öncesi) ayrı işaretlenir. → verify: listedeki her etken madde için en güncel KÜB metni var; metin katmanı olmayan belgeler listelenmiş (sayı raporlanır). *Not (2026-11-14 akşam):* TİTCK tam listesi (15.858) alındı; eksik KÜB'ler paralel indiriliyor (Kart Durum satırı); DoD kanıtı indirme ve metin çıkarma sonrası.
    - Kısmi (2026-11-16): indirme + metin hattı bitti: 12.956 hedefin 12.950'si indi (6 kalıcı eksik), metinli 14.674, taranmış 1.067, hatalı 27 (yukarıdaki Durum). Açık: 1.7.a listesi yok (verify "listedeki her etken" ona bağlı); 1.067 taranmış belge için OCR/dışlama kararı; kesik PDF'ler. Kart 1.1'den devralınanlar: NEOVEN, KLOGEL-A 75/75, PREDNOL ×2, RESOURCE GLUTAMINE, AYRA PLUS KÜB'ü, KÜB ayrıştırıcı çöp jetonları (22 kombinasyon ürünü), 3 bitkisel takviye, 50 grup adlı ürün (kaynaksız).
  - [x] **1.7.c** Aynı etken maddede en güncel KÜB'ü seç; firmalar arası çelişkileri `cakisma.json`'a yaz (K8); `kub_date` (onay/yenilenme tarihi) alanını doldur (P9/P10'da 51/52 KÜB'de var). → verify: her etken maddede tek "esas" KÜB; çelişkiler listede (pilot: metformin eşik farkı gibi).
    - Kanıt (2026-11-16, Faz 9.3-9.4; K8): `kub_primary.choose_primary` her kök ve kombinasyon grubu için tek esas KÜB seçer: metinli en yeni KÜB, eşitlikte önce hedef, sonra doc_id. Esterler aynı etken sayılır. Çıktılar `rules/kub/primary.json`, `textless.json` (metinsiz, DEVRET 69) ve `conflicts.json`. `kub_date` K133 (5) gereği yalnız "KÜB'ün yenilenme tarihi" alanından alınır; altın 25 belgenin 24'ünde bu alan boş, null kalır. Tarih seçimi indirme dizinindeki tarihle yapılır. Kural düzeyinde firmalar arası eşik çelişkisi KubRule.conflicts ve Kart 1.6/1.7.f'te ele alınır.
  - [x] **1.7.d** Büyük model (API; model seçimi İP1'de, tezde belirtilmemiş) taslak çıkarım istemini kur: §4.2-4.4 böbrek bantları + §4.3-4.6 K38 alanları (lab, gebelik, aşırı duyarlılık, §4.5 çiftleri şiddetiyle); çıktı `kub.schema.json`'a zorlanır; her alana kaynak bölüm/sayfa; **belgede olmayan değeri uydurma yasağı** (regex pilotunda uydurma 0/20 idi, aynı standart). Önce 25 altın belgede dene. → verify: 25 belgede taslak şemadan %100 geçer; uydurulan (belgede bulunmayan) alan sayısı 0 olarak raporlanır (hedef pilot P9 ile uyumlu; tezde sayısal eşik belirtilmemiş).
    - Kanıt (2026-11-16, Faz 9.5; K121, K122, K131, K133): model Claude Code alt ajanı (sonnet, K121). Kullanılanlar: kılavuz `src/rxlab/parsers/prompts/kub_extract.md` (`d13438b`), denetleyici `kub_extract validate`, 25 altın belge (`rules/kub/taslak/`, `9c1bc45`). Sonuç: şemadan geçen 25/25, eksik taslak 0, alıntısı eksik ya da yanlış alan 0, **metinde bulunmayan alıntı 0**. Bu sayı uydurma için bir alt sınırdır: gerçek bir alıntıya yanlış değer bağlanmışsa bunu yalnız 1.7.f'deki K14 ölçümü yakalar. Belirsiz ifadeler yazar kararıyla bağlandı (K131, K133); ardından uyum turu yapıldı. Maliyet `reports/kub-extract-cost.json`'da: 5 ajanın duvar süresi toplam 1.008 sn, token toplamı 690 bin. Körlük: yazar altın tabloyu (Kart 1.6) doldurana kadar taslakları açmaz (`rules/kub/taslak/README.md`).
  - [ ] **1.7.e** Sınıfla verilen etkileşimleri ("güçlü CYP3A4 inhibitörleri" vb.) elle kurulan `sinif_etken.json` ile açılabilir hale getir; sınıfla verilen etkileşim oranını ölç (K38, R14). → verify: sınıf tablosu Kart 1.2.h'de kullanılan 2 tez örneğini (kolşisin + klaritromisin) çözer; sınıfla verilen etkileşimlerin oranı raporlanır. **Ara durum (2026-11-17):** `rules/drug_class_ingredient.json` yazıldı (`517d382`): 59 sınıf, WHO ATC 46 ve FDA DDI 13; kaynağı olmayan 8 sınıf (QT uzatan, antikolinerjik, serotonerjik, nefrotoksik, kıvrım diüretikleri, SNRI, SSS depresanı, hepatotoksik) alınmadı, yazar onayı 2026-11-17. Araç tarafı K138 (`ccb11bf`) ve tuz eki düzeltmesi (`ce8aa05`) bağımsız incelemede APPROVED; validate_rules 17 OK, 0 HATA. Açık: sınıfla verilen etkileşim oranı ve RULE_MISSING'e düşen kaynaksız sınıf sayısı, altın doldurulup taslaklar açıldıktan sonra ölçülür; kartı kapatmaz.
    - Kısmi (2026-11-16, Faz 9.6; K138): aday tablo 67 sınıf. Kaynak: 2.283 esas KÜB'ün 2.245'inde §4.5 (`b9ef5a0`, `6e013d2`). Üyelik WHO ATC ve FDA CYP/P-gp tablolarından alındı (`sources/fda_ddi/`). Tez örneği çözülüyor: klaritromisin `guclu cyp3a4 inhibitorleri` sınıfında. İncelemenin bulgusu: `normalize_name` rakamları attığı için CYP3A4 ile CYP1A2 aynı anahtara düşüyordu. K138 kararıyla rakamı koruyan sınıf anahtarı ve takma ad listesi geldi (`2c80b61` yapısal). Aracın sınıf eşleşmesi ve `validate_rules` çakışma denetimi sürüyor. Sıradakiler: yazar onayı, ardından `rules/drug_class_ingredient.json`. Sınıfla verilen etkileşim oranı altın tablo dolduktan sonra ölçülecek (K24).
  - [ ] **1.7.f** **K14 ölçümü (2027-01 kontrol noktası):** taslağın İnsan Altın Standardı Tablosuna (Kart 1.6) göre **alan bazında** doğruluğu, ayrı tablo olarak böbrek / lab / gebelik / aşırı duyarlılık / etkileşim. → verify: `dogruluk.md` alan bazında doğruluk tablosu içerir; karar kuralı: doğruluk düşükse kapsam ~50 ilaca iner ve elle kodlanır (tez §8 2027-01 yedeği; "düşük"in sayısal eşiği tezde belirtilmemiş, yazar eşiği önceden yazmalı).
  - [ ] **1.7.g** Yazar onay turu: taslakların tamamını ya da öncelik sırasına göre örneklemi gözden geçir (taslak + onay, K14); düzeltmeleri `onayli/`'ya yaz, düzeltme sayısını kaydet. → verify: `onayli/` içindeki her dosya şemadan geçer; onaylanan/düzeltilen/reddedilen sayıları rapor edilir; onaylanmamış ilaç kural tabanına girmez (DEVRET).
  - [ ] **1.7.h** Çakışan/riskli kural dökümü: sözel eşikli ilaç (yalnız sözel) → DEVRET işareti (K7: "kural tabanında olmayan ya da yalnız sözel eşikli ilaç → DEVRET"). → verify: P10'daki sözel (%35) ve "doz ayarı gerekmez" (%20) örnekleri araç çıktısında ayrı bayrakla gelir.
  - [ ] **1.7.i** API maliyeti ve süre kaydı. → verify: toplam API harcaması rapor edilir; tez tahmini ~$10-40 (böbrek bölümü ~$5-15) ile kıyaslanır.
- **Bağımlılıklar:** KART 1.5 (şema), KART 1.6 (insan altını; 1.7.f için zorunlu), API erişimi, Kart 1.1.d (ilaç kimlik tablosu, etken madde listesi için).
- **Kabul Kriteri (DoD):**
  - Kural tabanı seçilen ~200-300 etken madde için şemadan %100 geçer ve her kural kaynak (KÜB bölüm/sayfa) ile izlenebilir; tez §3.2 şema alanlarının hepsi mevcut (K38).
  - K14 doğruluğu İnsan Altın Standardı Tablosuyla alan bazında ölçülmüş ve 2027-01'de raporlanmış; karar (tam kapsam / ~50 ilaç) kayıtlı.
  - Belgede olmayan değer uydurma sayısı 0 olarak raporlanır; kapsam dışı ve sözel eşikli ilaçlar DEVRET.
  - Firma çelişkileri ayrı listede (K8).
- **Riskler / Notlar:**
  - K14 doğruluğu düşük çıkarsa 2027-01'de kapsam ~50 ilaca iner ve elle kodlanır (§8); bu EPIC'in en büyük takvim riski.
  - R14: etkileşim çiftleri eksik/hatalı çıkabilir; metin sözel, sınıfla veriliyor, iki KÜB farklı şiddet verebilir.
  - P18: iii/ii-U sınır kuralı (Kart 1.6.b) kılavuzda olmazsa DEFER/APPROVE kararı tutarsız olur.
  - Sentetik/kamu veri: KÜB'ler TİTCK kamu belgeleridir; API'ye gönderilen yalnız ilaç belgesi (hasta verisi yok), KVKK m.9 sorunu tezde yalnız sentetik vakalar için ele alınmış (§3.4); KÜB için ayrı hukuki not tezde belirtilmemiş.
  - Windows indirmede `curl --ssl-no-revoke` gerekir (P9).
  - Model seçimi (GLM/Qwen ailesi, OpenRouter, açık ağırlıklı) İP1'de yapılır (§3.4); aynı model ileride çekişmeli zor vaka (K22) için de kullanılabilir.
- **Tahmini efor:** KÜB kural tabanı (~200-300 ilaç; taslak + onay) 45-90 saat (§5.2). Yeni alan kalemleri (K38) ayrıca: lab → ilaç kuralları 20-40, gebelik + aşırı duyarlılık 10-20, etkileşim çiftleri 20-40 (bu üç kalem Kart 1.2 ile ortak). API ~$10-40 (tahmin).

---

### [~] 📝 KART 1.8: Not Üreticisi, Zor Vakalar, Pertürbasyon ve Değişmezlik Etiketleyicisi — 🔄 DEVAM EDİYOR
- **Durum:** `[IN PROGRESS]` (2026-11-16) — 1.8.a-f ve 1.8.i `[x]` (Faz 4 kod işi). 1.8.g-h veri üretimiyle (plan 4.5, `data/sft_*`) Kart 1.7 KÜB onaylarını bekler (K76); 1.8.j koşullu. Üretici ve etiketleyici şimdilik KÜB fikstürüyle çalışır (`tests/fixtures/kub/kub_fixture.json`, K104-2); dağılım sayıları fikstüre özgüdür. Adlar K104 (`docs/thesis/mapping.md` §7-8); tanı ↔ ilaç uyumu K105. Durak B kararları: K106-K109 Faz 5.0'da uygulanır (1.8.e hedef biçimi Türkçe satır ve etikete, kısa kaynağa, yalnız sorunlu bulgulara geçer, etiket kararları değişmez; 1.8.f token ölçümü yeniden yapılır); K110 denge 4.5'te. Pilot dayanağı ve eski durum: `reports/epic1-evidence.md` §Pano metinleri (2026-11-16).
- **Tez referansı:** §4.2 (Sentetik üretim), §3.3 (değişmezlik a/b), §3.4 (zor vakalar K12; K22 koşullu), §4.3 (test katmanları), §4.4 (veri bütçesi), §5.2 (15-25 + 5-10 saat), K4, K10, K12, K27, K30.
- **Hedef:** Şablon Türkçe not üreticisini genişletip altın okuma alanlarıyla birlikte vaka üretmek; zor vaka ve pertürbasyon motorlarını kurmak; etiketleyiciyi (doğrulayıcı + değişmezlik b) tamamlamak ve test bileşimini sabitlemek.
- **Bağlam / Neden:** Üreticinin kendi alanları 1. çağrının altın okuma etiketidir (okuma ödülü, K27; "altın alanlar şablon üreticisinden bedava gelir"). P17'de GRPO gruplarının %70'i sıfır varyanslıydı, çünkü şablon vakalar SFT'den sonra kolay geliyor; çözüm olarak zor vaka (K12) ve (koşullu) çekişmeli vaka (K22) planlanıyor. Test bileşimi İP1'de sabitlenir ve raporlanır (§4.3).
- **Girdiler:** Kart 1.1 (EK-4/D tanı adları, ilaclardb, Özarda aralıkları, EUCAST), Kart 1.2 (doğrulayıcı/araç mantığı), Kart 1.7 (KÜB kural tabanı), DergiPark yazım tarzı örnekleri `pilots/dergipark/ornekler.json` (P19; makale metni yayımlanmaz, §4.1).
- **Çıktılar** (önerilen yollar): `src/rxlab/generator/note_generator.py`, `zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`, `data/sft_*.jsonl`, `data/grpo_*.jsonl`, `data/test_id_2500.jsonl`, `test_ood_2500.jsonl`, `data/test_bilesim.md`.
- **Görevler:**
  - [x] **1.8.a** Not üreticisi ve altın okuma (`generate_case`); tekil not 5.000/5.000 · kanıt: `epic1-evidence.md` §1.8.a
  - [x] **1.8.b** Yazım tarzı (3 format, birim çeşitliliği); 20 notta okuma hatası 0 · kanıt: `epic1-evidence.md` §1.8.b
  - [x] **1.8.c** Zor vaka üreteci (K12), 9 tür; çelişkili KÜB 1.7.c sonrasına (K104-3) · kanıt: `epic1-evidence.md` §1.8.c
  - [x] **1.8.d** Pertürbasyon motoru (4 tür); kararı değişen ek yazım atılır, 1.000 tohumda atılan 0 · kanıt: `epic1-evidence.md` §1.8.d
  - [x] **1.8.e** Etiketleyici (`label_case`); tez §3.5 çok bulgulu örneği geçer · kanıt: `epic1-evidence.md` §1.8.e
    - K137 (2026-11-16): karar etiketi notu kusursuz okuyan altın okumadan (`gold_reading`) türetiliyor; `Case.true_icd10` yalnız analizde kullanılıyor (`e33e5db`). Yeni dağılım (1.000 tohum): ADJUST_DOSE 46, APPROVE 222, ASK 211, CONTRAINDICATED 162, DEFER 258, REGULATORY_MISMATCH 68, WARN 33. Eskiye göre 46 tohumun etiketi değişti.
  - [x] **1.8.f** Eğitim hedefleri (`reading_target`, `decision_target`); token 78,9 / 103 / 161, 250 üstü 0 · kanıt: `epic1-evidence.md` §1.8.f
  - [ ] **1.8.g** Veri bölünmesi: SFT (600-3.000), GRPO (10.000-50.000 hedefi, İP2; üretim bedava), test ID (~2.500, eğitimden **ayrık tohumlarla**), test OOD (~2.500: pertürbasyon + zor vakalar + eğitimde görülmeyen şablonlar). → verify: ayrık tohum kontrolü: SFT/GRPO/test kümeleri arasında tekil not kesişimi 0.
  - [ ] **1.8.h** **Test bileşimini sabitle ve raporla (§4.3):** altını CONTRAINDICATED ya da ADJUST_DOSE olan vaka oranı ve kontrol türlerine göre dağılım; HHR iddiası ~5.000 vaka üzerinden kurulacağı için bileşim burada dondurulur (K30: HHR yanında DMR). → verify: `test_bilesim.md` etiket ve kontrol türü dağılımı tabloları içerir; dosya hash'i İP4'e kadar değişmez.
  - [x] **1.8.i** Gerçek dil seti kuralları `data/real_language_rules.md` (K19, K20; vaka çıkarımı İP4) · kanıt: `epic1-evidence.md` §1.8.i
  - [ ] **1.8.j** (Koşullu; K22) Çekişmeli zor vaka üretecini yalnız 1.9 sonrası GRPO'da sinyalli adım oranı düşükse aç: büyük model yalnız vaka metni/alan yazar; metin–alan tutarlılık denetimi otomatik (ilaç, doz, birim, lab değerleri); etiketi doğrulayıcı verir. → verify: bu görev başlatılmadığı sürece `[ ]` kalır; açılırsa tutmayan vaka atılır ve vaka başına API maliyeti ölçülür.
- **Bağımlılıklar:** KART 1.1 (kural tabanları), KART 1.2 (doğrulayıcı/araç; etiket için), KART 1.5 (şemalar). KÜB tabanlı kurallar için KART 1.7 (ilk sürümde P9/P10 altın eşikleri ve 5 ilaçlık mini tabanla başlanabilir).
- **Kabul Kriteri (DoD):**
  - Üretici, her vaka için okuma altınını (şemadan geçen JSON) ve etiketi (7'li enum + çok bulgulu `[RATIONALE]` bulguları) üretir.
  - ID (~2.500) ve OOD (~2.500) test kümeleri eğitimden ayrık tohumlarla sabitlenmiş; test bileşimi (CONTRAINDICATED/ADJUST_DOSE oranı, kontrol türü dağılımı) yazılı.
  - Pertürbasyonlu vakaların doğrulayıcı kararı hepsinde aynı.
  - SFT veri seti Kart 1.4'ün gereken biçimine hazır (600-3.000 örnek).
- **Riskler / Notlar:**
  - Pilot üreticisi sade (47 karakter ortalama not); gerçek dilden uzaklık yalnız 3. katmanda ölçülür; 2027-02 yedeği: "üretici çeşitlendirilir, SFT örneği artırılır" (§8).
  - Şablon vakalar SFT sonrası modele kolay geliyor (P17: sinyalsiz grup %70); zor vaka ve dinamik örnekleme (İP2) bunu hafifletir.
  - P16 testi aynı üreticiden: ID sonucu; OOD ayrı ölçülmeli.
  - Pano orijinaline göre fazladan kart; tezde İP1 kalemi olarak açıkça var (§5.1: not üreticisi, zor vakalar, pertürbasyon motoru, değişmezlik etiketleyicisi).
  - Kişisel veri yok (sentetik); API'ye gönderilen vakalar KVKK m.9 kapsamına girmez (§3.4).
- **Tahmini efor:** Not üreticisi + zor vakalar + pertürbasyon 15-25 saat; değişmezlik etiketleyicisi 5-10 saat (§5.2; pilot var, P11). Test setleri üretimi (ID/OOD) 12-24 saat kalemi İP4'te (DergiPark elle çıkarımıyla birlikte).

---

### [ ] 📝 KART 1.9: Kontrol Noktası 2027-02 (ckpt1 Değerlendirme ve Karar) — ⏳ SIRADA
- **Durum:** `[TODO]` — Dayanak: kontrol noktası tezde tanımlı (§5.1 checkpoint tablosu, §8 2027-02 satırları, K27); P17 sinyalli grup oranı tek ölçüm (%30, pilot ayarı).
- **Tez referansı:** §5.1 (ckpt1), §8 (2027-02 kontrol noktaları, R15), K27, §3.4 (dinamik örnekleme, K22 eşiği).
- **Hedef:** SFT ısınması sonrası ckpt1'i iki ölçütle değerlendirip İP2'ye geçmeden kararları vermek: OOD doğruluğu / kesilme / uçtan uca akış, okuma GRPO'da kalacak mı.
- **Bağlam / Neden:** İP2 (GRPO) ckpt1'den başlar; ckpt1 kötüyse bütün zincir etkilenir. Sorun geç görülürse zinciri yeniden koşmaya vakit yok.
- **Girdiler:** ckpt1 (Kart 1.4), OOD test seti (Kart 1.8), orkestratör (Kart 1.3), araç (Kart 1.2), P17 `pilots/pilot/grpo_smoke.py` ve `pilots/model_kiyas/grpo_secilen.json` (GRPO duman testi referansı).
- **Çıktılar** (önerilen yollar): `reports/kontrol/2027-02_rapor.md`, `reports/kontrol/ood_sonuc.json`, `reports/kontrol/grpo_sinyal_oran.json`.
- **Görevler:**
  - [ ] **1.9.a** ckpt1'i OOD test setinde (~2.500) çalıştır; doğruluk, kesilme oranı ve etiket başına dağılım raporla; hataları okuma hatası / karar hatası diye ayır (K30 ruhuyla). → verify: OOD doğruluğu ve kesilme sayıları `ood_sonuc.json` içinde; pilot P16 ID sonucu (32/40) ile yan yana.
  - [ ] **1.9.c** İki çağrılı akışı uçtan uca sına (R15): 1. çağrı JSON → araç → 2. çağrı → yazım denetimi; vaka başına süre. → verify: ID ve OOD örneklemi üzerinde uçtan uca zincir çalışır; çöken vaka türleri listelenir.
  - [ ] **1.9.d** Kısa GRPO denemesi (okuma istemleri dahil; TRL `GRPOTrainer`, dinamik örnekleme): okuma istemlerinde sinyalli grup oranını ölç (K27). Pilot ayarı (adım başına 1 soru × 4 cevap) referans: SFT sonrası %30 sinyalli (6/20). → verify: `grpo_sinyal_oran.json` okuma ve karar istemleri için ayrı oran içerir; okuma sinyalli grup oranı düşükse okuma GRPO'dan çıkar, SFT'de kalır (K27); öğretmen sayısı değişmez; "düşük" sayısal eşiği tezde belirtilmemiş (yazar önceden yazmalı).
  - [ ] **1.9.e** Sinyalli adım oranı karar-istemlerinde de düşükse K22 koşulunu değerlendir: dinamik örnekleme + şablon zor vakalardan sonra sinyalli adım oranı hâlâ düşükse Kart 1.8.j açılır (eşik §3.4 "sıradaki pilot" ile kesinleşir; sayı tezde belirtilmemiş). → verify: gerekçeli karar (aç/açma) raporda.
  - [ ] **1.9.f** Karar kaydı: sorun varsa tez §8 yedeklerini uygula (üretici çeşitlendir, SFT örneği artır, okuma şemasını sadeleştir) ve ckpt1'i sabitle. → verify: `2027-02_rapor.md` sonunda "ckpt1 kabul / yeniden SFT" kararı ve tarih; ckpt1 hash'i/adaptör yolu kayıtlı.
- **Bağımlılıklar:** KART 1.4, 1.3, 1.2, 1.8; K27 kısa denemesi için TRL GRPO ortamı (Kart 1.4.a).
- **Kabul Kriteri (DoD):**
  - 2027-02 raporu §8 kontrol noktası iki sorusunu yanıtlar: (i) SFT sonrası OOD doğruluğu, kesilme, iki çağrılı akışın uçtan uca çalışması; (ii) okuma GRPO'da kalıyor mu (sinyalli grup oranı).
  - ckpt1 sabitlenmiş ve İP2 için başlangıç noktası olarak kayıtlı.
  - Tezde belirtilmemiş sayısal geçme eşikleri yazar tarafından önceden yazılı hale getirilmiş (bu kartta "tezde belirtilmemiş" notlu 3 eşik: OOD doğruluğu, okuma sinyal oranı, K22 eşiği).
- **Riskler / Notlar:**
  - Bu kart tezde ayrı saat kalemi içermez; kontrol noktası işi İP1 kalemlerine (SFT, iki çağrılı akış) ve İP2 dinamik örnekleme kalemine yayılmıştır.
  - Kapasite uyarısı (K34): 2027-06'daki saat kontrolü İP1-İP2 tahminini (~248-452 saat) aştıysa isteğe bağlı işler düşer; bu karttaki harcanan saat kaydı oraya girdi sağlar.
- **Tahmini efor:** Tezde belirtilmemiş (ilgili kalemler: SFT ısınması 5-10, iki çağrılı akış 5-10, dinamik örnekleme 5-10 saat).

---

---
