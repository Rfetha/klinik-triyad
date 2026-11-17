# Faz 9 durağı: Kart 1.1, 1.2, 1.7 DoD kanıtı (yeniden koşuldu)

Tarih: 2026-11-17. HEAD: `285472f` (çalışma ağacı temiz; kod ve pano değiştirilmedi). Bu rapor kanıtı yeniden koşarak toplar; karar vermez, öneri verir (sonda).

Koşulan komutlar (hepsi bu oturumda):

| Komut | Çıktı |
|---|---|
| `uv run pytest tests/parsers -q` | 784 geçti (17,6 sn) |
| `uv run pytest tests/tools tests/verifier tests/contracts -q -rx` | 869 geçti, 2 deselect, 9 xfailed (61 sn) |
| `uv run pytest tests/verifier -q` | 69 geçti |
| `uv run pytest tests/tools/test_lab_engine.py tests/tools/test_tool_output.py tests/tools/test_invariance.py -q` | 78 geçti |
| `uv run pytest tests/tools/test_real_base_scenarios.py -q` | 4 geçti |
| `uv run python -m rxlab.parsers.validate_rules` | **18 OK, 0 HATA, 3 ATLA** (ATLA: `drug_kub_mismatch_approved`, `atc_ingredient_manual`, `ek4e_manual`; elle girdi, şemasız) |
| `uv run python -m rxlab.parsers.kub_base_measure` | sınıf 116 / etken 508 / hiçbiri 656 (toplam 1.280) |
| `uv run ruff check` | All checks passed |
| Tam süit | koşulmadı (bilinen: 1873 geçti, 9 xfail; bu oturumdaki parsers 784 + tools/verifier/contracts 869 + diğer dizinler bu sayıyı tutarlı kılar) |

Karşılaştırılan kaynaklar: `docs/board/epic1-data-tools-sft.md`, `reports/epic1-evidence.md`, `reports/kub-real-base.md`, `reports/kub-k14.md`, `reports/kub-onay-k153/README.md`, `docs/decisions.md` (K86, K100-K102, K111, K120, K135, K143, K152, K153, K159, K160), tez `docs/thesis/thesis_klinik_triyad_v0.md`. Kartlarda atıf yapılan 24 commit hash'inin hepsi depoda var.

---

## Kart 1.1: Veri ayrıştırıcılar

### 1.1 DoD

| # | DoD maddesi | Kontrol / komut | Çıktı özeti | SONUÇ | Not |
|---|---|---|---|---|---|
| D1 | Tüm çıktılar Kart 1.5 şemalarıyla %100 uyumlu | `validate_rules` | 18 OK, 0 HATA; 3 ATLA | KISMEN | Şemalı olan her dosya geçer. 3 elle girdinin şeması yok (`ek4e_manual`, `atc_ingredient_manual`, `drug_kub_mismatch_approved`) ve ATLA diye sayılıyor; "%100" yalnız şemalı dosyalar için doğru. Ayrıca `rules/kub/{scope,primary,textless,conflicts,...}.json` ve `data/drug_identity.json` bu doğrulayıcının kapsamında değil (ek kontrol aşağıda) |
| D2 | Pilot sayımları (1.1.a-c) üretim betiğiyle yeniden üretilir (sapma gerekçeli) | `tests/parsers` (parse_sut, ek4a, ek4e testleri) + `epic1-evidence.md` §1.1.a-c sayımları | 784 geçti; EK-4/D ham satır 2.860 = pilot; düğüm 859/yaprak 708 (pilot 821/678); EK-4/E 302 tablo satırı birebir; EK-4/A 8.183 barkod | KARŞILANDI | Sapmalar (37 düğüm, `9.2.1`, "plandaki 223 tekrarlanamadı", EK-4/E 273 vs 274) kanıt dosyasında gerekçeli. Bu oturumda ham kaynakla baştan yeniden üretim koşulmadı; testler ve kanıt dosyası esas alındı |
| D3 | 78 sınıf maddesi elle eşlenmiş | `rules/drug_class_mapping_ek4d.json` (440 satır, `approval_date` dolu); `epic1-evidence.md` §1.1.f | Kart metni 1.1.f'de "126 sınıf maddesi", 434 satır diyor; dosyada şimdi 440 satır (K66 ile +5 satır, +1) | KISMEN | DoD'deki "78" sayısı kartın kendi 1.1.f alt maddesiyle (126) ve dosyayla (440 satır) uyuşmuyor: DoD'de eski sayı kalmış. Eşlenemeyen 134 yaprağın hepsi onaylı boş satırla DEVRET (test var). Madde ruhu karşılanıyor (eşleme yapıldı, kullanıcı onaylı 2026-11-13), sayı bayat. Kullanıcıya sor: DoD'yi 126/440'a düzelt |
| D4 | Her JSON'da `rule_version_date` dolu (K31) | Tüm `rules/*.json`, `rules/kub/*.json`, `data/drug_identity.json` taranıp `meta.rule_version_date` okundu | Dolu: ek4a/ek4d/ek4d_atc/ek4d_unmatched/ek4e/eucast/eucast_name_mapping/expected_resistance_manual/ozarda/spectrum_table/drug_class_mapping_ek4d/drug_class_ingredient/atc_who/kub.json/drug_identity. **Boş (yok)**: `ek4e_manual.json`, `atc_ingredient_manual.json` (şemasız elle girdi); `rules/kub/` yardımcıları `scope`, `primary`, `textless`, `conflicts`, `frequency_sample*`, `root_overrides`, `route_overrides`, `scope_k153` (ara ürün, `meta.date` var) | KISMEN | Kural tabanı dosyalarının hepsinde dolu. 2 elle girdi (şemasız) ve KÜB hattı ara dosyalarında yok. Ara dosyalar kural tabanı değil; 2 elle girdi kural verisi (EK-4/E elle yapılandırma, ATC elle) ve doğrudan okunuyor |
| D5 | EUCAST tek sürüm, skor kılavuzu tek sürüm | `rules/eucast.json` meta; `rules/score_guideline.md` | v16.1, `rule_version_date` 2026-06-24; skor kılavuzu tek (CHA₂DS₂-VA ESC 2024, HAS-BLED ESC 2020) | KARŞILANDI | `valid_until` boş (K95) |

### 1.1 alt maddeler

| Madde | Kontrol | Çıktı | SONUÇ | Not |
|---|---|---|---|---|
| 1.1.a EK-4/D | `rules/ek4d.json` var; `tests/parsers/test_parse_sut.py` | var; testler geçer | KARŞILANDI | Sayılar kanıt dosyasıyla aynı |
| 1.1.b EK-4/E | `rules/ek4e.json`, `ek4e_manual.json`; `test_parse_sut_ek4e.py` | var; geçer | KARŞILANDI | `ek4e_manual` şemasız |
| 1.1.c EK-4/A | `rules/ek4a.json`; `test_parse_sut_ek4a.py` | var; geçer | KARŞILANDI | |
| 1.1.d ilaclardb | `rules/archive/drug_ilaclardb_raw.json`; `test_parse_ilaclardb.py` | 7.987 ürün; geçer | KARŞILANDI | |
| 1.1.e EK-4/D → ATC | `rules/ek4d_atc.json`, `ek4d_unmatched.json` | var, `validate_rules` OK | KARŞILANDI | 134 yaprak eşleşmeden kalıyor (DEVRET), kart bunu açıkça yazıyor |
| 1.1.f sınıf maddesi | `rules/drug_class_mapping_ek4d.json` | 440 satır, onaylı | KARŞILANDI | Kart metni 434, dosya 440 (K66 +5, +1 sapma notlanmamış) |
| 1.1.g Özarda | `rules/ozarda.json`; `test_parse_ozarda.py` | var; geçer | KARŞILANDI | Sürüm 2014-08-15 |
| 1.1.h EUCAST sürümü ve sık 10 etken kural sayısı | `rules/eucast.json` meta; sayım tablosu `epic1-evidence.md` §1.1.h | v16.1; tablo 10 etken; `validate_rules` eucast OK | KARŞILANDI | Tezde hedef sayı yok; sayımı ayrıca baştan çıkarmadım (kanıt dosyası tablosu esas) |
| 1.1.i EUCAST | `eucast.json`, `eucast_name_mapping.json`, `expected_resistance_manual.json`; `test_parse_eucast.py` | var; geçer | KARŞILANDI | |
| 1.1.j spektrum | `rules/spectrum_table.json` | OK | KARŞILANDI | Yalnız E. coli (K58) |
| 1.1.k skor kılavuzu | `rules/score_guideline.md` | var | KARŞILANDI | |
| 1.1.l `validate_rules.py` | komut | 18 OK / 0 HATA / 3 ATLA, çıkış 0; `test_validate_rules.py` geçer | KARŞILANDI | Kartta eski sayı (8 OK, 16 OK) dosyaya göre artmış; şimdi 18 |
| 1.1.m `data/drug_identity.json` | dosya var; 7.987 ürün | 7.987 ürün; `test_drug_identity.py` geçer | KARŞILANDI | Kartta kanıt "1.392 geçti" eski; şimdi güncel sayılar yukarıda |
| 1.1.n K86/K100-K102 | `data/drug_identity.json` ve `rules/archive/*.json` sayıldı | aşağıda | KARŞILANDI (K102 çerçevesinde) | Etken boş ürünlerin hepsi çözülmedi; kalan DEVRET, bilinçli (K86 "kaynak yoksa uydurma"). Ayrıntı altta |

### 1.1.n sayıları (yeniden sayıldı)

| Büyüklük | Kart/karar iddiası | Ölçülen | Eşleşme |
|---|---|---|---|
| Onaylı etken düzeltmesi (`drug_ingredient_correction_approved.json`) | 1.351 → 1.521 | 1.521 | evet |
| `drug_unsourced_approved.json` işaretli ürün | 624 (K102) + 405 ek = 1.029 | 1.029 (`unsourced` 770, `not_a_drug` 226, `kub_out_of_evidence` 33) | evet |
| `no_ingredient` (etken boş, tutarlılık nedeni) | 1.448 → 1.043 | 1.043 | evet |
| Ürün sayısı | 7.987 | 7.987 | evet |
| Kalan, etkeni olmayan ham ürün (`ingredient_source=none`) | 2.072 başlangıç, 2.071 ele alındı | 2.072 (ham etken kaynağı yok), onaylı düzeltme/işaretle ele alınan; ham etkensiz+onaysız hâlâ 1.030 (hepsi işaretli ya da DEVRET) | tutarlı |
| Tutarlılık dağılımı | | consistent 4.873, not_audited 1.905, out_of_audit 604, inconsistent 391, uncertain 143, kub_ingredient 71 | bilgi |
| `review-k86` kritik 0, `task-9.9-review.md` APPROVED | kart | review dosyaları bu depoda yok (`.superpowers/sdd/` repo dışı), yeniden doğrulanamadı | doğrulanamadı |

Kalanlar (kart "kalan tek ürün POLIVIT DEVRET" diyor): K102 POLIVIT'i yazmadı; ayrıca K102 568 WHO ATC adı adayı DEVRET kaldı, KLOGEL-A 75/75 uncertain, PREDNOL krem/pomad ve RESOURCE GLUTAMINE `inconsistent no_match`, NEOVEN `out_of_audit`. Bunlar 1.1.n'nin "kalan tek ürünü" tanımının dışında kalan DEVRET ürünlerdir; karar K84/K88/K102 ile zaten alınmış.

### 1.1: tez beklentisiyle çelişen / karşılanmayan

1. DoD "78 sınıf maddesi" sayısı bayat (kart 126, dosya 440 satır).
2. DoD "%100 şema uyumu": 3 şemasız elle girdi ATLA; D4 `rule_version_date` iki elle girdide yok.
3. Etken kimliği tam değil: 1.905 `not_audited` ürün (1.043'ü etkensiz) araçta DEVRET'e düşer; kapsam sınırı, 1.7 kapsam kararına bağlı.

---

## Kart 1.2: Python araç katmanı

### 1.2 DoD

| # | DoD maddesi | Kontrol / komut | Çıktı özeti | SONUÇ | Not |
|---|---|---|---|---|---|
| D1 | Tez §3.1-3.2'deki 31 örnek satırın tamamında araç çıktısı "Araç verir" sütunuyla uyumlu (CKD-EPI 2021) | `tests/tools/test_thesis_rows_end_to_end.py`: 66 test = 33 `[fixture]` + 33 `[real]` | `[fixture]` 33/33 geçer (T1 5, T2 12, T3 15 test, multi 1). `[real]`: 24 geçer + **9 strict xfail** | KISMEN | Fikstürde 31/31 (T3 tez tablosu 14 satır, test 15: "55 y K" satırı iki testle: onayla + gebelik bulgusu yok). **Gerçek KÜB tabanında yalnız 24/33**; 9'u K160 ile fikstüre özgü sayıldı. Sonuç: DoD fikstürle karşılanıyor, gerçek tabanla karşılanmıyor. Aşağıda 9 xfail dökümü |
| D2 | P13'ün 12 vakalık okuma+araç testinde doğru eGFR 12/12 | `test_lab_engine.py::test_p13_case_gives_same_egfr_as_pilot` ×12 ve `test_tool_output.py::test_run_checks_p13_case_egfr_lower_within_0_2_of_pilot_value` ×12 | 78 geçti (3 dosya) | KARŞILANDI | Hem `lab_engine` hem `run_checks` yolunda 12/12 |
| D3 | Araç yolu hiçbir vakada kesilme/zaman aşımı üretmez (deterministik) | `src/rxlab/tools/*.py` içinde ağ/zaman/süreç/rastgelelik import'u taranır | `requests|httpx|subprocess|time|random|socket|urllib|asyncio` import'u 0; araç yolunda model çağrısı yok | KARŞILANDI (yapısal) | Açıkça "kesilme yok" diyen ayrı bir test yok; özelliğin kanıtı yapısaldır (modelsiz saf Python). İstenirse zaman aşımı testi eklenebilir; zorunlu görmedim |
| D4 | Eksik alanda aralık dönen her vakada çıktı aralık sınırlarını ve "karar kümesi tek mi" bilgisini içerir (K26) | `test_invariance.py` (böbrek aralıkları), `test_rule_checks_{renal,lab,t1,t3}.py` ("uncertain set" + `missing_fields`), `test_tool_output.py` | böbrek/lab/gebelik/skor/kültür aralık ve küme testleri geçer; şema `Range`, `missing_fields` alanlarına sahip | KARŞILANDI | `epic1-evidence.md` §1.2.e kanıtını yeniden koşuya teyit |

### 1.2 alt maddeler

| Madde | Kontrol | SONUÇ | Not |
|---|---|---|---|
| 1.2.a birim çevirici | `test_lab_engine.py` geçer | KARŞILANDI | |
| 1.2.b CKD-EPI 2021 | P13 12/12 | KARŞILANDI | |
| 1.2.c Cockcroft-Gault | `test_lab_engine.py`, `test_invariance.py` | KARŞILANDI | |
| 1.2.d değişmezlik, böbrek | `test_invariance.py` (20 test) | KARŞILANDI | |
| 1.2.e değişmezlik, böbrek dışı | gebelik K43, skor K41, kültür K40 testleri | KARŞILANDI | Kodu `invariance.py`'de değil kural/skor/antibiyogram modüllerinde (kanıt dosyası notu) |
| 1.2.f KÜB bant uygulayıcı | `test_rule_checks_renal.py`; `[real]` senaryolar 4 geçer | KARŞILANDI | |
| 1.2.g lab → ilaç | `test_rule_checks_lab.py` | KARŞILANDI | Gerçek tabanda diklofenak ALT kuralı yok (xfail #2) |
| 1.2.h T3 kontrolleri | `test_rule_checks_t3.py` | KARŞILANDI | |
| 1.2.i antibiyogram (K40) | `test_antibiogram_engine.py` geçer | KARŞILANDI (fikstür) | Gerçek tabanda 4 antibiyogram tez satırı xfail (siprofloksasin kimlik çakışması) |
| 1.2.j skor motoru | `test_score_engine.py` | KARŞILANDI | |
| 1.2.k `run_checks`, §3.5 13 öğe | `test_tool_output.py` + antibiyogram testi | KARŞILANDI | EK-4/E öğesi yalnız sentetik satırla dolu (gerçek EK-4/E'de saf branş satırı yok); `OGELER` sözlüğü 12 giriş, EUCAST ayrı testle |
| 1.2.l tez satırları testli | yukarıdaki D1 | KARŞILANDI (fikstür) | Gerçek tabanda 9 strict xfail |

### 9 strict xfail (tez beklentisi ile gerçek taban çelişkisi)

Tez beklentisini sağlamak için test girdisi değiştirilmedi (kural 3, K160).

| # | Test | Tez | Gerçek | Neden |
|---|---|---|---|---|
| 1 | t1_heart_failure_dapagliflozin | APPROVE | ASK (creatinine) | Gerçek KÜB §4.2: GFR <25 başlanması önerilmez; tez satırı böbrek verisi vermiyor |
| 2 | t2_alt_3_uln_diclofenac | CONTRAINDICATED | ASK | Gerçek diklofenak KÜB'ünde lab kuralı yok (ALT>3×ÜSN tezin örnek eşiği) |
| 3-6 | t2_antibiogram_cipro R / I / S+nitrofurantoin / not_tested | CONTRAINDICATED / ADJUST_DOSE / WARN / ASK(culture) | ANTIBIYOGRAM bulgusu yok | Siprofloksasin kökü artık KÜB etkeni; göz damlaları (S01AE03) ile tablet (J01MA02) aynı kökü paylaşır: IDENTITY RULE_MISSING "ilaç adı belirsiz". **Bu bir araç davranışı** (kimlik çözümlemesi), yalnız fikstür varsayımı değil; K160(2) ayrı inceleme bekliyor |
| 7 | t3_verapamil_colchicine | ADJUST_DOSE | ASK | Kolşisin CrCl bandı kreatinin ister |
| 8 | t3_arveles_voltaren | WARN | ASK | Deksketoprofen CrCl bandı |
| 9 | multi_finding_k42 | ADJUST_DOSE | ASK (weight_kg) | Aynı deksketoprofen bandı kilo ister |

Gerçek tabanda geçen önemli satırlar: kolşisin + klaritromisin CONTRAINDICATED `[real]` geçer; 24/33.

### HHR testleri

| Kontrol | Çıktı | SONUÇ | Not |
|---|---|---|---|
| `tests/verifier/test_verifier.py` (HHR: `is_hazardous_error_*` 7 test + doğrusal-kartezyen eşdeğerlik testi) | 69 geçti (verifier dizini) | KARŞILANDI | Testler elle kurulmuş bulgularla çalışır, taban gerektirmez; gerçek tabanla uçtan uca HHR yolu yalnız kolşisin+klaritromisin `[real]` ile örtülüyor. Tek HHR tanımı kuralı (kural 5) için doğrulayıcıdan tek yerden içe aktarılır (ödül kodu henüz yok, Epic 2) |

### 1.2: karşılanmayan / çelişkili

1. DoD D1 gerçek tabanda 24/33 (9 strict xfail); 31 satırın tamamı yalnız fikstürle.
2. Siprofloksasin 4 satır: araç kimlik davranışı (topikal+sistemik aynı kök); K160(2) incelemesi açık, Faz 9 durağını bloklamaz kararı var.
3. Bağımlılık: kural 1 gereği Kart 1.1 ve 1.7 `[DONE]` olmadan 1.2 `[DONE]` olmaz.

---

## Kart 1.7: KÜB kural tabanı

### 1.7 DoD

| # | DoD maddesi | Kontrol / komut | Çıktı özeti | SONUÇ | Not |
|---|---|---|---|---|---|
| D1a | ~200-300 etken için şemadan %100 geçer | `validate_rules` (`kub.json` OK); `rules/kub/onayli/` 50 dosya (52 dosya = 50 + README + `_sources.json`); `kub.json` 50 kural | Şema OK; **kapsam 50 etken, 200-300 değil** | KISMEN | Kapsam K152/K153 ile bilerek ~50'ye indi. DoD metni "~200-300" yazıyor: DoD karar sonrası güncellenmemiş. Tez §8 yedeği (kapsam ~50, elle kodlama) uygulandı |
| D1b | Her kural kaynak (KÜB bölüm/sayfa) ile izlenebilir | `kub.json`: 50 kuralın 50'sinde `source` ve `field_sources` dolu (bölüm, sayfa, alıntı) | 50/50 | KARŞILANDI | |
| D1c | Tez §3.2 şema alanlarının hepsi mevcut (K38) | `kub.json` anahtarları: `measure, bands, normal_max_mg_per_day, indication, condition, lab, pregnancy, hypersensitivity, interactions, source, conflicts, field_sources, kub_date` | Alanlar var | KARŞILANDI | **`kub_date` 50/50 null** (kaynakta yok; uydurulmadı, `kub-real-base.md`). Alan mevcut, değer boş |
| D2 | K14 doğruluğu İnsan Altın Standardı Tablosuyla alan bazında ölçülmüş ve 2027-01'de raporlanmış; karar kayıtlı | `reports/kub-k14.md`; K135 (eşik %85), K152 | renal 80/94 %85,1; lab 2/9 %22,2 (DÜŞÜK); gebelik 25/25 %100; aşırı duyarlılık 26/30 %86,7; etkileşim 200/466 %42,9 (DÜŞÜK) | KARŞILANDI (sonuç NEGATİF) | Ölçüm yapıldı, karar kayıtlı (K152: ~50 ilaç). Negatif: iki grup eşik altı. Ölçülen model Claude ajanlarıdır, Qwen değil (R9/K139 yanlılık notu raporda); lab n=9 oynak. Sonuç tezde negatif raporlanır (kural 11) |
| D3 | Belgede olmayan değer uydurma sayısı 0 raporlanır; kapsam dışı ve sözel eşikli ilaçlar DEVRET | `kub_extract validate` (README: 33/33 şema, alıntısı eksik/yanlış 0, metinde bulunmayan alıntı 0); K14 taslak 25/25, bulunmayan alıntı 0; 4 senaryo testi | 0 uydurma | KISMEN | 33 ön-dolum + 25 taslak için ölçülü. 17 etken altın dosyasından (insan onaylı) ve bu 17 için ayrı "uydurma 0" sayımı raporlanmamış. Sözel eşik artık DEVRET değil: K143/K159-1 sözel dereceyi KDIGO bandına çevirir (K7 okumasını ezer), "çalışılmamış/veri sınırlı" DEVRET, "doz ayarı gerekmez" ONAYLA. DoD metni bu değişikliği yansıtmıyor |
| D4 | Firma çelişkileri ayrı listede (K8) | `rules/kub/conflicts.json` (`roots`, `combinations`), `primary.json`; `test_kub_primary.py` | var, test geçer | KARŞILANDI | |

### 1.7 alt maddeler

| Madde | Kontrol | Çıktı | SONUÇ | Not |
|---|---|---|---|---|
| 1.7.a kapsam listesi + sıklık örneklemi | `rules/kub/scope.json`: `roots` 1.681, `frequent_count` 254 (`in_frequent_list` 254, rank 1..254); `frequency_sample.json` 40 köke; `test_kub_scope.py`, `test_kub_sampling.py` | 254 kök, 40 örneklem | KARŞILANDI | Kart "254 kök" derken sıklık listesi; dosyada toplam 1.681 kök, 264 sıklık adayı (10 geçersiz kök çıkarıldı). Sabit liste: 254 kök, `product_count >= 12`, ATC null 158; seçim yöntemi tezde yok, kullanıcı kararı K123/K124 (vekil: katalogdaki ürün sayısı, reçete sıklığı değil). Sayısal eşik 21/39 (%54) P10'daki 15/40 (%37,5) ile tutarlı raporlanmış (`reports/kub-frequency-sample.md`; bu raporu yeniden saymadım) |
| 1.7.b indirme + metin hattı | Aşağıdaki ayrıntı | verify koşulu karşılanıyor, kalan yönetsel kalemler var | KISMEN | Ayrıntı altta |
| 1.7.c esas KÜB + çelişki | `primary.json` 1.635 kök, `textless.json` 46 kök + 23 kombinasyon (=69 DEVRET), `conflicts.json`; `test_kub_primary.py` geçer | KARŞILANDI | `choose_primary`; K133(5) |
| 1.7.d taslak istem + 25 altın belgede taslak | `rules/kub/taslak/` 52 dosya; `src/rxlab/parsers/prompts/kub_extract.md` var; K14 raporu: validate 25/25 | KARŞILANDI | Maliyet: kartta "1.008 sn, 690 bin token" (`reports/kub-extract-cost.json` eski tur); K150 turu 868.810 token, 1.173 sn (kart bayat) |
| 1.7.e sınıf → etken tablosu | `rules/drug_class_ingredient.json` 59 sınıf, `validate_rules` OK; `kub_base_measure` yeniden koşuldu | sınıfla 116 (%9,1), etkenle 508 (%39,7), hiçbiri 656 (%51,3) | KARŞILANDI | Kart sayılarıyla aynı. Dikkat: %51,3 partner hiçbirine eşlenmiyor (serbest sınıf ifadesi, pazarda ürünü olmayan etken, yazım hataları: kolestiramin, nevirapin...). Yani etkileşim eşleşmesi yarıdan azı; bu 1.2 `[real]` tez satırlarının RULE_MISSING/ASK'e kaymasının bir nedeni olabilir. Sınıf sayısı 59 (karttaki 126/78 ile ilgisiz: bu tablo etkileşim sınıfları) |
| 1.7.f K14 ölçümü | `reports/kub-k14.md` | yukarıda D2 | KARŞILANDI (negatif) | `06fea48` |
| 1.7.g yazar onay turu | `rules/kub/onayli/` 50 etken; `reports/kub-onay-k153/README.md` | Onaylı 50 (17 altın + 33 ön-dolum); ön-dolum değişmeden onay 4, düzeltilen 29, reddedilen 0, kalan UÇ 0 | KARŞILANDI | verify: "onayli/ her dosya şemadan geçer" (`kub.json` OK), sayılar raporlu, onaysız ilaç tabana girmez (kapsam dışı RULE_MISSING → DEVRET, test var). Kısıt: onay ajan-ağırlıklı (opus karar ajanı 168 madde, 95 ONAY/14 DÜZELT/59 UÇ; 59 UÇ'u yazar kurallara indirdi: K156-K159), madde madde insan onayı değil; bunu "yazar onayı" diye yazmak kullanıcı kararı |
| 1.7.h sözel eşikli ilaç | `test_real_base_scenarios.py` 4 test geçer | pembrolizumab "gerekmez" NO_ISSUE → APPROVE; "çalışılmamıştır" LIMITED_DATA → DEFER; emicizumab LIMITED_DATA → DEFER; Pradaxa kapsam dışı RULE_MISSING → DEFER | KARŞILANDI | verify: "sözel (%35) ve 'gerekmez' (%20) araç çıktısında ayrı bayrakla gelir": **ayrı eylem** (NO_ISSUE ≠ LIMITED_DATA) ile karşılanıyor, yeni bayrak yok (K159-1). Sözel bant oranı 4/50 (%8), alt sınır (notlardaki "sözel/KDIGO/K143" anahtarına dayalı). Tezdeki P10 %35 sözel / %20 "gerekmez" ile doğrudan karşılaştırma yok: 50 etkenlik tabanda %8, P10 rastgele 40 etken |
| 1.7.i API maliyeti ve süre | `reports/kub-onay-k153/README.md` | Token ve süre var (inceleme 909.404 token, 1.330 sn; karar A/B/C; birleştirici 86.110); **dolar ölçülmedi** (abonelik); **ön-dolum turu (33 belge, opus) kaydı kurtarılamadı** | KISMEN | verify: "toplam API harcaması rapor edilir; tez ~$10-40 ile kıyaslanır" karşılanmıyor: toplam harcama dolar olarak yok, kıyas yapılmadı, en büyük tur (ön-dolum) kayıtsız. Kart "[x]" diyor; kullanıcı kararı gerek: verify'i "token+süre" olarak gevşet ya da KISMEN bırak |

### 1.7.b neden `[~]`, kalan iş, kapanış koşulu

Verify koşulu: "listedeki her etken madde için en güncel KÜB metni var; metin katmanı olmayan belgeler listelenmiş (sayı raporlanır)". Yeniden ölçüm:

| Ölçü | Sayı |
|---|---|
| 1.7.a sıklık listesi (254 kök) | 254/254 `primary.json`'da, 254/254 doc_id dolu, 254/254 metin dosyası `sources/kub/txt/` altında var |
| Sıklık listesinde metinsiz (`textless.json`) | 0 (46 kök + 23 kombinasyon DEVRET sıklık listesi dışındaki hedeflerden; K120 "OCR yapılmaz", toplam 69 DEVRET sayıyla listeli) |
| İndirme | TİTCK 15.858; eksik 12.956'dan 12.950 indi; 6 kalıcı eksik (HTTP 500 ×1, 403 ×1, 0 baytlık ×4); metinli 14.674 (disk: 14.675 txt dosyası), taranmış 1.067, hatalı 27 |
| 50 onaylı etken | hepsi yerel KÜB metninden (33 ön-dolum, 17 altın) |

Sonuç: **verify koşulu fiilen karşılanıyor.** `[~]` sebebi kart metnindeki bayat "Kısmi" notu: (1) "1.7.a listesi yok" (artık var), (2) "1.067 taranmış belge için OCR/dışlama kararı" (K120 verdi: OCR yok, metinli başka firma KÜB'ü, yoksa DEVRET), (3) "kesik PDF'ler" (6 kalıcı eksik + 27 hatalı, kapsama girmeyenler), (4) Kart 1.1'den devralınan 7 kalem (NEOVEN, KLOGEL-A 75/75, PREDNOL ×2, RESOURCE GLUTAMINE, AYRA PLUS KÜB'ü, çöp jeton 22 kombinasyon ürünü, 3 bitkisel takviye, 50 grup adlı ürün). Bu 7 kalem çözülmedi (K84/K88/K102 ile DEVRET/denetim dışı bırakıldı; ürünler `consistency_class` `uncertain`/`inconsistent`/`out_of_audit`), 1.7.b verify koşulunun parçası değil. Kapanış koşulu önerisi: ya devralınan kalemler "DEVRET kabul edildi" diye karta yazılıp `[x]`, ya da bir kullanıcı kararıyla (K) kapsam dışı ilan edilir. Bu oturumda kartı değiştirmedim.

### 1.7: tez beklentisiyle çelişen / karşılanmayan

1. Kapsam: DoD ~200-300 etken, gerçek 50 (K152, tez §8 yedeği); etken kapsamı 43/1.461 = %2,9, aşağıda.
2. K14 negatif (etkileşim %42,9, lab %22,2; eşik %85). Tez 2027-01 kararı: ~50 ilaç, elle kodlama (K152).
3. `kub_date` 50/50 boş.
4. 1.7.i dolar ve ön-dolum turu maliyeti yok.
5. Sözel eşik DEVRET → KDIGO bandı (K143/K159, K7'yi ezen karar); DoD'de eski metin.
6. Onay ajan-ağırlıklı (R9/K139): K14 ve onay aynı model ailesi, doğruluk yukarı yanlı olabilir (raporda yazılı).

---

## Kapsam ~50 etken (K152) ve %2,9 etken kapsamının DoD'ye etkisi

| Ölçü (`kub-real-base.md`, yeniden koşuldu: etken kapsamı sayıları `kub_base_measure` çıktısı ile teyit) | Değer |
|---|---|
| Tabandaki etken | 50 (43'ü ilaç kimliğinde etken kökü olarak eşleşir; 7 KÜB etkeni, ör. biyolojikler, ürün karşılığı bulamadı) |
| Benzersiz etken kökü (ilaç kimliği) | 1.461; kuralı olan 43 = %2,9 |
| Etkeni olan 6.957 üründen tüm etkenleri kuralı olan | 948 (%13,6); en az bir etkeni kuralı olan 1.202 (%17,3) |
| Etkileşim partnerlerinden eşleşen | sınıf %9,1 + etken %39,7 = %48,8; %51,3 eşleşmiyor |

Etkisi:
- 1.7 DoD (D1a) "~200-300 etken" karşılanmaz; K152 gereğince "karar kayıtlı" koşuluyla birlikte okunduğunda kabul edilebilir: DoD D2'nin kendisi "karar (tam kapsam / ~50 ilaç) kayıtlı" diyor, yani ~50 sonucu DoD tarafından öngörülen bir yol. Ancak D1a'nın "~200-300" cümlesi güncellenmeli.
- Ürün düzeyinde bakıldığında taban, kimliği çözülen ürünlerin yaklaşık %83'ünde RENAL bulgusunu RULE_MISSING (DEVRET) yapar. Bu tezin hedeflediği "sık ~200-300 etken" kapsamından çok uzak; uçtan uca demonun/eğitim verisinin çoğu DEVRET üretir (Faz 10 veri üretimi ve 1.8 dağılımı için risk). Kapsam seçimi `product_count` vekilidir (reçete sıklığı değil), bu yüzden 43/1.461 oranı gerçek reçete kapsamından farklı olabilir; ölçülmedi.
- 1.2 DoD etkisi: kapsam küçüldüğü için tez satırlarının gerçek tabandaki 9 xfail'inin bir bölümü (7-9) ilgili etkenin KÜB'ü artık var olduğu için doğan ASK'tir, kapsamdan bağımsız.

---

## Kart başına öneri

### Kart 1.1: **[DONE] yapılabilir, koşullu notla** (K111: Faz 9 durağında kapanır)

Karşılanan: DoD D2, D5; 1.1.a-n alt maddelerinin tamamı karşılandı (14/14); 784 parser testi, `validate_rules` 18 OK / 0 HATA.
KISMEN: D1 (3 şemasız elle girdi), D3 (DoD'de "78", gerçek 126/440), D4 (2 elle girdide `rule_version_date` yok).
Koşullu not: "DoD'deki 78 sınıf maddesi sayısı bayat (126); 2 elle girdi şemasız ve sürüm tarihsiz, kabul edildi (K67/K70 elle girdi); `not_audited` 1.905 ve 1.043 etkensiz ürün DEVRET."
Sormak gereken: (a) elle girdiler için şema + tarih eklensin mi, yoksa şemasız elle girdi olarak kabul mü? (b) DoD'deki "78" 126'ya düzeltilsin mi?

### Kart 1.2: **[DONE] için koşullu; kullanıcı kararı gerek** (bağımlılık 1.1 ve 1.7 kapanınca)

Alt maddeler 12/12 karşılandı (fikstür kanıtıyla; 1.2.i ve 1.2.l gerçek tabanda xfail'li). DoD: D2, D3, D4 karşılandı; **D1 KISMEN** (fikstür 31/31, gerçek 24/33, 9 strict xfail).
Koşullu not: "31 tez satırı fikstürde 31/31; gerçek onaylı tabanda 9 satır tezin beklentisini vermez (K160, strict xfail; 6'sı tezin örnek eşiği/hasta verisi eksikliği, 4'ü siprofloksasin topikal/sistemik kimlik çakışması): negatif bulgu, yumuşatılmadı."
Sormak gereken: (a) K160(2) siprofloksasin kimlik çözümlemesi (4 satır) incelenip araç düzeltilsin mi (sistemik/topikal ayrımı) yoksa fikstüre özgü olarak mı kalsın? (b) DoD D1'in "31/31" ifadesi fikstürle mi gerçek tabanla mı değerlendirilecek? (c) Tez-satırı beklentilerini tezde nasıl raporlayacağız (negatif sonuç mu)?

### Kart 1.7: **[DONE] için koşullu; KISMEN maddeler var**

DoD: D1b, D1c, D2, D4 karşılandı; **KISMEN**: D1a (kapsam 50), D3 (17 altın etken için uydurma-0 ayrı sayılmadı, sözel eşik DEVRET → KDIGO). Alt maddeler: karşılandı 7 (a, c, d, e, f, g, h), **KISMEN 2**: 1.7.b (`[~]`, verify karşılanıyor, devralınan 7 kalem açık), 1.7.i (dolar ve ön-dolum turu kaydı yok).
Koşullu not: "K14 negatif (2027-01 kontrol noktası geçildi: kural 10 kapanış engeli yok); kapsam ~50 etken, etken kapsamı 43/1.461 = %2,9; kub_date 50/50 boş; 1.7.i dolar ölçülmedi, ön-dolum turu kayıtsız; onay ajan-ağırlıklı."
Sormak gereken: (a) 1.7.b `[~]` kapatılsın mı: devralınan 7 kalem (NEOVEN, KLOGEL-A 75/75, PREDNOL, RESOURCE GLUTAMINE, AYRA PLUS, çöp jeton, 50 grup adlı) "DEVRET, kabul" diye mi yazılsın? (b) 1.7.i verify'i "token + süre" olarak gevşetilsin mi (dolar ölçülmedi, ön-dolum turu kayıp)? (c) DoD D1a "~200-300" cümlesi K152/K153'e göre ~50'ye güncellensin mi? (d) 33 ön-dolum için madde madde insan onayı yok, ajan-ağırlıklı onay "yazar onayı" diye kabul mü? (e) K7 sözel eşik → DEVRET okuması K143/K159 ile değişti; DoD metni güncellensin mi? (f) Kapsam genişletme (50 → daha fazla) Faz 10'dan önce mi ele alınacak: %83 RENAL RULE_MISSING DEVRET etkisi veri bileşimini etkiler.

---

## Özet sayım

| Kart | DoD maddesi | KARŞILANDI | KISMEN | KARŞILANMADI | Alt madde | KARŞILANDI | KISMEN | KARŞILANMADI |
|---|---|---|---|---|---|---|---|---|
| 1.1 | 5 | 2 | 3 | 0 | 14 | 14 | 0 | 0 |
| 1.2 | 4 | 3 | 1 | 0 | 12 | 12 | 0 | 0 |
| 1.7 | 6 | 4 | 2 | 0 | 9 | 7 | 2 (1.7.b, 1.7.i) | 0 |

Not: 1.7 DoD satırları D1a-c, D2, D3, D4: KARŞILANDI 4 (D1b, D1c, D2, D4), KISMEN 2 (D1a, D3). 1.2 alt maddelerinde 1.2.i ve 1.2.l fikstür kanıtıyla KARŞILANDI sayıldı (gerçek tabanda xfail'li, yukarıda açık).

Hiçbir maddede düz KARŞILANMADI yok; ama tez beklentisiyle çelişen açık noktalar: kapsam 50 (tez 200-300), K14 negatif, 9 gerçek-taban xfail, 43/1.461 etken kapsamı, 1.7.i dolar.

Doğrulanamadı / yeniden koşulmadı: `task-9.9-review.md` ve `review-k86` (`.superpowers/sdd/`, repo dışı); EK-4/D, EK-4/E, EK-4/A ham kaynaktan sıfırdan yeniden üretimi (ham kaynak `sources/` gitignore'da; testler ve kanıt dosyası esas alındı); EUCAST 10 etken satır sayıları; `reports/kub-frequency-sample.md` 21/39 sayıları.
