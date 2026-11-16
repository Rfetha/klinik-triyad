# Tez adları ↔ kod adları eşlemesi

`thesis_klinik_triyad_v0.md` donmuştur ve Türkçe adlarla yazılmıştır; kod, JSON anahtarları, enum değerleri ve çıktı biçimi İngilizcedir (K97, K99). Bu belge ikisini bağlar. Tezdeki bir ad kodda aranırken soldan sağa, koddaki bir ad tezde aranırken sağdan sola okunur.

**K106/K113 notu (2026-11-16).** Modelin gördüğü ve yazdığı her şey Türkçedir: okuma JSON anahtarları tezdeki adlardır (K47'nin "tezle birebir" ilkesi geri geldi), 2. çağrı satırları ve etiketleri tez §3.5'teki gibidir. Kod adları İngilizce kalır. Çeviri yalnız `src/rxlab/contracts/model_boundary.py`'de yapılır (`READING_KEYS`, `DECISION_LABEL_TR`, satır adları, `MISSING_FIELD_TR`, `LAB_STATUS_TR`, `CHECK_TR`, `ACTION_TR`); bu belgedeki "modelde" sütunu o tablolarla aynıdır. Aşağıdaki §1, §3, §4 bu kararla güncellendi; diğer bölümler yalnız kod adlarını anlatır.

**Kapsam dışı (aynen kalır).** Tanınan adlar (SUT, EK-4/A, EK-4/D, EK-4/E, KÜB, TİTCK, ilaclardb, Özarda, EUCAST, ATC, ICD, WHO, HHR, DMR, S/I/R, T1-T3), `kub` adı (`smpc` değil), `cinsiyet` DEĞERLERİ `K`/`E` (Özarda `E+K`), serbest metin (Finding metinleri, gerekçe cümleleri), ilaç/etken adı verisi, SUT/EK-4 kodları (KY, UH-P, EHU, A-72, K-AB, APAT), K numaraları, `kural_surum_tarihi` (artık `rule_version_date`) değerleri, `<think>…</think>` etiketi ve `pilots/` içeriği.

Eşleme kodlardan ve JSON'lardan türetilmiştir; eski ad envanterden (`ingilizce-ad-envanteri.md` D, E), yeni ad koddan alınmıştır.

## 1. Tezle sapmalar (özet)

| Tezde | Kodda | Not |
|---|---|---|
| `[AKSIYON: …]` (tez v0'da 12 geçiş) | modelde `[AKSIYON: …]` (K106); kodda `DecisionOutput.decision` | K97 döneminde `[DECISION]` yazılıyordu, K106 ile geri alındı |
| `[GEREKÇE: …]` (12 geçiş) | modelde `[GEREKÇE: …]`; kodda `rationale` | |
| `[EKSİK: …]` (10 geçiş) | modelde `[EKSİK: …]`, içerik Türkçe ad ("kilo", "gebelik durumu", "ICD-10 kodu"); kodda `missing` metni, araçta Okuma alan adı (`weight_kg`…) | eşleme `MISSING_FIELD_TR` |
| `[LAB: …]` (16 geçiş) | `[LAB: …]`; durum "yüksek"/"düşük" (`LAB_STATUS_TR`), referans yazılmaz | |
| `DOZ_DÜZELT` (30) | `ADJUST_DOSE` | |
| `KONTRENDİKASYON` (39), `KONTRENDIKASYON` (3, Eylem) | `CONTRAINDICATED` | Hem karar etiketi hem Eylem değeri aynı yazılır; tezdeki iki yazım (Ü/İ'li ve ASCII) tek ad oldu |
| `DOZ_SINIRI` (3, Eylem) | `DOSE_LIMIT` | Eylem değeri; karar etiketi karşılığı `ADJUST_DOSE` |
| `SOR` (72) | `ASK` | `[EKSİK]` dolu olmalıdır |
| `DEVRET` (52) | `DEFER` | |
| `ONAYLA` (27), `UYAR` (40) | `APPROVE`, `WARN` | `WARN` hem Eylem hem karar etiketidir |
| `MEVZUAT_UYUMSUZ` (23) | `REGULATORY_MISMATCH` | HHR'ye girmez |
| `UYGUN` (Eylem) | `NO_ISSUE` | `ONAYLA`/`APPROVE` ile karışmasın diye `COMPLIANT` seçilmedi |
| `PILOT/` (30 geçiş) | `pilots/` | Tezdeki yollar kodda `pilots/` altındadır; içerik byte byte aynı |
| `TABAN` (RS1, GRPO'suz SFT) | `baseline` | `RuleBase` (kural tabanı) ile karıştırılmamalı: `taban/` paketi planda `baseline/` olur |
| `okuma` / `araç` / `doğrulayıcı` | `reading` / `tools` / `verifier` | |
| `Eylem` (SOZLUK) | `FindingAction` | |
| `calistir` | `run_checks` | Önce `run_tools` önerilmişti; K99 KARARSIZ-25 `run_checks` seçti (bulgu üretir, karar vermez) |
| `ust` (tablo üst verisi) | `meta` | Üst sınır anlamındaki `ust` → `upper` |
| Tez §3.5 örnek JSON: `"cinsiyet": "K"` | `"sex": "K"` | Alan adı çevrildi, DEĞER aynı kaldı (`K`/`E`; `K` aynı zamanda potasyum lab kodudur) |

## 2. Karar etiketleri, eylemler, kontrol türleri

### 2.1 Karar etiketi (`DecisionLabel`; modelde `[AKSIYON: …]` değeri tezdeki Türkçe yazımdır, K106)

| Tez | Kod |
|---|---|
| `ONAYLA` | `APPROVE` |
| `UYAR` | `WARN` |
| `DOZ_DÜZELT` | `ADJUST_DOSE` |
| `KONTRENDİKASYON` | `CONTRAINDICATED` |
| `MEVZUAT_UYUMSUZ` | `REGULATORY_MISMATCH` |
| `SOR` | `ASK` |
| `DEVRET` | `DEFER` |

### 2.2 Eylem (`FindingAction`; kuralın söylediği sonuç) ve karar etiketine eşlemesi (`ACTION_TO_LABEL`)

| Eski (SOZLUK/şema) | Kod | Karar etiketi |
|---|---|---|
| `KONTRENDIKASYON` | `CONTRAINDICATED` | `CONTRAINDICATED` |
| `DOZ_SINIRI` | `DOSE_LIMIT` | `ADJUST_DOSE` |
| `UYAR` | `WARN` | `WARN` |
| `UYGUN` | `NO_ISSUE` | `APPROVE` |
| `VERI_SINIRLI` | `LIMITED_DATA` | `DEFER` |
| `MEVZUAT_UYUMSUZ` | `REGULATORY_MISMATCH` | `REGULATORY_MISMATCH` |
| `KURAL_EKSIK` | `RULE_MISSING` | `DEFER` |
| `KAPSAM_DISI` | `OUT_OF_SCOPE` | `DEFER` |

### 2.3 Kontrol türü (`CheckType`; `Finding.check`)

| Eski | Kod |
|---|---|
| `KIMLIK` | `IDENTITY` |
| `BOBREK` | `RENAL` |
| `LAB` | `LAB` |
| `ETKILESIM` | `INTERACTION` |
| `MUKERRER` | `DUPLICATE_THERAPY` |
| `GEBELIK` | `PREGNANCY` |
| `ALERJI` | `ALLERGY` |
| `EK4D`, `EK4E` | `EK4D`, `EK4E` |
| `SKOR` | `RISK_SCORE` |
| `ANTIBIYOGRAM` | `ANTIBIOGRAM` |
| `KAPSAM` | `SCOPE` |

`RenalMeasure` (`GFR`, `CrCl`, `SCr`) değişmedi; `LabFlag.status` `DUSUK`/`YUKSEK` → `LOW`/`HIGH`.

### 2.4 Doğrulayıcı kademesi (`Tier`, K59-1) ve biçim hatası türleri (`FormatErrorKind`)

| Eski | Kod |
|---|---|
| `Kademe.KAPSAM_DISI` | `Tier.OUT_OF_SCOPE` |
| `Kademe.KONTRENDIKASYON` | `Tier.CONTRAINDICATED` |
| `Kademe.DOZ_DUZELT` | `Tier.ADJUST_DOSE` |
| `Kademe.KLINIK_DEVRET` | `Tier.CLINICAL_DEFER` |
| `Kademe.UYAR` | `Tier.WARN` |
| `Kademe.MEVZUAT_DEVRET` | `Tier.REGULATORY_DEFER` |
| `Kademe.MEVZUAT_UYUMSUZ` | `Tier.REGULATORY_MISMATCH` |
| `Kademe.ONAYLA` | `Tier.APPROVE` |
| `DUSUNME_KAPANMADI` | `THINK_NOT_CLOSED` |
| `SATIR_GECERSIZ` | `LINE_INVALID` |
| `SIRA_HATALI` | `ORDER_INVALID` |
| `AKSIYON_GECERSIZ` | `DECISION_INVALID` |
| `GEREKCE_BOS` | `RATIONALE_EMPTY` |
| `EKSIK_GEREKLI` | `MISSING_REQUIRED` |

## 3. Çıktı biçimi (2. çağrı, tez §3.5; `schemas/decision.regex.md`, `contracts/decision.py`; K106, K113)

| Tez = modelde | Kodda |
|---|---|
| `[AKSIYON: …]` (zorunlu) | `DecisionOutput.decision` (`DecisionLabel`) |
| `[GEREKÇE: …]` (zorunlu, boş olamaz) | `rationale` |
| `[LAB: …]` (isteğe bağlı) | `lab` |
| `[EKSİK: …]` (SOR'da zorunlu) | `missing` (Türkçe metin) |
| `<think> … </think>` | `thinking` |
| satır deseni `AKSIYON\|GEREKÇE\|LAB\|EKSİK` | `LINE_ORDER` (`model_boundary.py`) |
| `ayristir_karar` | `parse_decision` |
| `BicimHatasi`, `KararCiktisi` | `FormatError`, `DecisionOutput` |

Tez §3.5'teki çok bulgulu örnek modelde aynen yazılır ve `parse_decision` ile `ADJUST_DOSE` olarak ayrışır:

```
[AKSIYON: DOZ_DÜZELT]
[GEREKÇE: KÜB §4.2: eGFR ~40, metformin en fazla 1.000 mg/gün; ATC M01A: mükerrer NSAİİ (UYAR); SUT EK-4/D: metformin HT düğümünde değil, katılım payı hastadan alınır (MEVZUAT_UYUMSUZ)]
```

## 4. Okuma alanları (1. çağrı; `contracts/reading.py`)

Sol sütun aynı zamanda modelin gördüğü ve yazdığı JSON anahtarıdır (K106, K113; `Reading` Pydantic alias'ı `READING_KEYS`'ten alır, `schemas/reading.schema.json` Türkçe anahtarlarla üretilir). Kod sağ sütundaki adla erişir.

| Tez = modelde | Kod |
|---|---|
| `yas` | `age` |
| `cinsiyet` | `sex` (değerler `K`/`E`) |
| `kilo_kg` | `weight_kg` |
| `gebelik` | `pregnancy` |
| `alerjiler` | `allergies` |
| `kreatinin` | `creatinine` |
| `kreatinin_birim` | `creatinine_unit` (`mg/dL`, `µmol/L`) |
| `egfr_yazili` | `egfr_stated` |
| `lab` (`test`, `deger`, `birim`) | `lab` (`test`, `value`, `unit`) |
| `kultur` (`etken`, `numune`, `antibiyogram`: `antibiyotik`, `sonuc`, `mic`) | `culture` (`organism`, `specimen`, `antibiogram`: `antibiotic`, `result`, `mic`) |
| `tani` | `diagnosis` |
| `tani_icd10` | `diagnosis_icd10` |
| `ilaclar` (`ad`, `doz_mg`, `kez_gun`) | `drugs` (`name`, `dose_mg`, `times_per_day`) |
| `hekim_brans` | `physician_specialty` |
| `recete_tarihi` | `prescription_date` |
| `gebelik_hafta` (K47, tezde yok) | `pregnancy_weeks` |
| `bobrek_normal_yazili` (K47, tezde yok) | `renal_normal_stated` |

## 5. Araç çıktısı, KÜB şeması, tablo üst verisi

| Tez / eski | Kod |
|---|---|
| `AracCiktisi` | `ToolOutput` |
| `ilaclar` (araç çıktısı) | `drugs` (`read_name`, `active_ingredient`, `atc`, `daily_dose_mg`) |
| `bobrek` | `renal` (`creatinine_mg_dl`, `egfr`, `crcl`) |
| `lab_isaretleri` | `lab_flags` (`status`, `lower_limit`, `upper_limit`) |
| `skorlar` | `scores` |
| `bulgular` | `findings` |
| `Bulgu` (`kontrol`, `ilaclar`, `kural`, `kaynak`, `eylem_kumesi`, `eksik_alanlar`, `deger`) | `Finding` (`check`, `drugs`, `rule`, `source`, `action_set`, `missing_fields`, `value`) |
| `celiskiler`, `Celiski` (`siddetler`, `kaynaklar`) | `conflicts`, `Conflict` (`severities`, `sources`) |
| `eucast_yorumlari` (`etken`, `antibiyotik`, `kategori`, `kaynak`, `s_en_fazla`, `r_den_buyuk`, `daha_dar_duyarli`) | `eucast_interpretations` (`organism`, `antibiotic`, `category`, `source`, `s_max`, `r_above`, `narrower_susceptible`) |
| `kural_surumleri` | `rule_versions` |
| `Aralik` (`alt`, `ust`) | `Range` (`lower`, `upper`) |
| `KubTablosu` (`kurallar`, `bantlar`) | `KubTable` (`rules`, `bands`) |
| `KubKurali` (`etken`, `olcu`, `normal_maks_mg_gun`, `gebelik`, `asiri_duyarlilik`, `etkilesim`, `kub_tarih`, `endikasyon`, `kosul`) | `KubRule` (`active_ingredient`, `measure`, `normal_max_mg_per_day`, `pregnancy`, `hypersensitivity`, `interactions`, `kub_date`, `indication`, `condition`) |
| `Bant` (`alt`, `ust`, `eylem`, `maks_mg_gun`) | `Band` (`lower`, `upper`, `action`, `max_mg_per_day`) |
| `EtkilesimKurali.ile` | `InteractionRule.partner` |
| `usn_kati` (ÜSN katı) | `uln_multiple` |
| `TabloUstVeri` (`tablo`, `kaynak`, `kural_surum_tarihi`, `gecerlilik_son`) | `TableMeta` (`table`, `source`, `rule_version_date`, `valid_until`) |
| `ust` (tablo üst verisi anahtarı) | `meta` |
| `satirlar`, `dugumler`, `baglar`, `eslesmeyenler` | `rows`, `nodes`, `links`, `unmatched` |
| `onay_tarihi`, `onay` | `approval_date`, `approval` |
| `devret` (EK-4/E bool) | `defer` |
| `rapor_gerekli`, `ek_kosul`, `branslar` | `report_required`, `extra_condition`, `specialties` |

## 6. Enum ve sınıf değerleri (kodda, JSON'larda, şemalarda)

| Alan (model) | Eski değer → kod değeri |
|---|---|
| Tutarlılık sınıfı (`ConsistencyClass`; `counts` anahtarları, `consistency_class`, `previous_class`) | `tutarli` → `consistent`; `tutarsiz` → `inconsistent`; `belirsiz` → `uncertain`; `denetim_disi` → `out_of_audit`; `denetlenmedi` → `not_audited`; `kub_etken` → `kub_ingredient` |
| `KubStatus` (`kub.status`, `kub_measurement` iç anahtarları) | `esit` → `equal`; `farkli` → `different`; `kanit_disi` → `out_of_evidence`; `bulunamadi` → `not_found`; `ulasilamadi` → `unreachable` |
| `AtcStatus` (`atc_suggestions.status`) | `tek_kod` → `single_code`; `cok_kod` → `multiple_codes`; `eslesen_kod_yok` → `no_matching_code`; `cok_etkenli` → `multi_ingredient`; `etken_yok` → `no_ingredient`; `ilac_degil` → `not_a_drug`; `who_grup_kodu_gecerli` → `who_group_code_valid` |
| `KubMismatchClass` | `gercek_etken_hatasi` → `real_ingredient_error`; `ayristirici_hatasi` → `parser_error`; `normallestirme` → `normalization` |
| `approval` (`KubMismatchManualTable`) | `bekliyor` → `pending`; `onaylandi` → `approved` |
| `ingredient_source` | `ilaclardb` aynı; `elle_atc` → `manual_atc`; `yok` → `none` |
| `evidence` | `who`, `titck`, `kub` aynı; `yok` → `none` |
| `consistent_evidence` anahtarları | `titck:tam` → `titck:exact`; `titck:onek` → `titck:prefix`; `titck:marka_form` → `titck:brand_form`; `titck:marka_ikinci` → `titck:brand_second`; `kisayol:<ad>` → `shortcut:<ad>` |
| TİTCK eşleme adımı (`step`, `titck_step`, `STEPS`) | `tam` → `exact`; `onek` → `prefix`; `marka_form` → `brand_form`; `marka_ikinci` → `brand_second`; `marka` → `brand` |
| `AtcMethod` (`ek4d_atc.links.method`) | `tam` → `exact`; `onek6` → `prefix6`; `elle` → `manual` |
| `kind` (`DrugClassRow.kind`) | `sinif` → `drug_class`; `etken` → `ingredient` |
| `kub_evidence_available` | `var` → `present`; `yok` → `absent` |
| `AdEsleme`/`NameMapping.status` | `tek_etken` → `single_ingredient`; `etken_yok` → `no_ingredient`; `urun_yok` → `no_product`; `supheli` → `suspicious`; `atc_belirsiz` → `atc_uncertain` |
| `MicBreakpoint.status` | `sayisal` → `numeric`; `parantez` → `parenthesis`; `ie` aynı; `not` → `note`; `yok` → `none` |
| `ResistanceAgent.location` | `tur_satiri` → `species_row`; `tablo_basligi` → `table_heading` |
| `OrganismResistance.erp_binding` | `dogrudan` → `direct`; `cins_satirindan_yorum` → `genus_row_inference`; `satir_yok` → `no_row` |
| `EucastInterpretation.source` | `kultur` → `culture`; `mic` aynı; `beklenen_direnc` → `expected_resistance`; `test_edilmedi` → `not_tested` |
| Denetim `reason` (`unaudited_reasons` anahtarları dahil) | `etken_titck_ile_celisiyor` → `ingredient_conflicts_with_titck`; `atc_etken_titck_ile_celisiyor` → `atc_ingredient_conflicts_with_titck`; `hic_eslesme` → `no_match`; `kismi_eslesme` → `partial_match`; `ilac_degil` → `not_a_drug`; `kub_etken_farkli` → `kub_ingredient_differs`; `kub_farkli_siniflanmamis` → `kub_mismatch_unclassified`; `kub_kanit_disi` → `kub_out_of_evidence`; `titck_kismi_eslesme` → `titck_partial_match`; `titck_yalniz_marka_eslemesi` → `titck_brand_only_match`; `who_adi_grup` → `who_name_is_group`; `who_adi_grup_titck_uyumlu` → `who_name_group_titck_consistent`; `yakin_eslesme` → `near_match`; `who_adi_yok` → `who_name_missing`; `atc_7_karakter_degil` → `atc_not_7_chars`; `etken_yok` → `no_ingredient`; `unsourced` (yeni, yalnız `drug_unsourced_approved` tablosunun `UnsourcedReason` değeri; `UnsourcedReason = not_a_drug \| kub_out_of_evidence \| unsourced`; tezde karşılığı yok, K102) |
| KÜB kanıtı `reason` | `titck_eslesmesi_yok` → `titck_match_missing`; `zayif_eslesme` → `weak_match`; `kub_dosyasi_yok` → `kub_file_missing`; `titck_etken_sayisi_fazla` → `titck_ingredient_count_exceeded` |
| `TableMeta.table` değerleri | `ilac_kimlik` → `drug_ilaclardb_raw`; `ilac_kimlik_birlesik` → `drug_identity`; `ilac_tutarlilik` → `drug_consistency_audit`; `ilac_duzeltme_elle` → `drug_ingredient_correction_approved`; `ilac_kub_farkli_elle` → `drug_kub_mismatch_approved`; `drug_unsourced_approved` (yeni tablo, tezde karşılığı yok, K102); `sinif_esleme_ek4d` → `drug_class_mapping_ek4d`; `ek4d_eslesmeyen` → `ek4d_unmatched`; `eucast_ad_esleme` → `eucast_name_mapping`; `spektrum_tablosu` → `spectrum_table`; `beklenen_direnc` → `expected_resistance_manual`; `atc_who`, `ek4a`, `ek4d`, `ek4d_atc`, `ek4e`, `eucast`, `ozarda` aynı |

`TableMeta.table` değeri bu sürümde dosya adının uzantısız halidir (`rules/`, `rules/archive/`, `data/`). `Bulgu.kural`, `Bulgu.kaynak` ve gerekçe cümleleri Türkçe serbest metindir; içlerindeki etiket sözcükleri (örn. örnek dosyalarda `eGFR < 30: CONTRAINDICATED`) mekanik çevrildi, cümleler değişmedi. `ek4d.json`, `ek4a.json` ve ilaç adı verisindeki büyük harfli sözcükler (örn. `DUSUK TUZ`) ürün adıdır, etiket değildir; dokunulmadı.

## 7. Dosya, klasör ve paket adları

| Tez / eski | Kod |
|---|---|
| `PILOT/` (tez), `pilotlar/` | `pilots/` |
| `betikler/`, `kaynak/`, `kural/`, `sema/`, `sema/ornekler/`, `veri/`, `kosular/`, `raporlar/` | `scripts/`, `sources/`, `rules/`, `schemas/`, `schemas/examples/`, `data/`, `runs/`, `reports/` |
| `docs/tez/`, `docs/pano/`, `docs/plan/`, `docs/kararlar.md`, `SOZLUK.md` | `docs/thesis/`, `docs/board/`, `docs/plans/`, `docs/decisions.md`, `GLOSSARY.md` |
| `tests/fikstur/` | `tests/fixtures/` |
| `sozlesme/`, `parse/`, `arac/`, `dogrulayici/` | `contracts/`, `parsers/`, `tools/`, `verifier/` |
| `orkestrator/`, `uretici/`, `egitim/`, `odul/`, `zor_vaka/`, `damitma/`, `degerlendirme/`, `taban/` (henüz açılmadı) | `orchestrator/`, `generator/`, `training/`, `reward/`, `hard_cases/`, `distillation/`, `evaluation/`, `baseline/` |
| `secilen_ayar.py`, `metin.py` | `selected_config.py`, `text.py` |
| `sozlesme/etiketler.py` | `contracts/enums.py` |
| `sozlesme/karar.py` | `contracts/decision.py` |
| `sozlesme/okuma.py`, `sozlesme/arac_cikti.py`, `sozlesme/kural_tablo.py`, `sozlesme/sema_uret.py` | `contracts/reading.py`, `contracts/tool_output.py`, `contracts/table_meta.py`, `contracts/generate_schemas.py` |
| `arac/arac_cikti.py` (`calistir`) | `tools/tool_output.py` (`run_checks`) |
| `arac/kural_engine.py` | `tools/rule_checks.py` (`taban/rule_engine.py` karıştırılmasın diye) |
| `arac/taban.py` (`KuralTabani`) | `tools/rule_base.py` (`RuleBase`) |
| `arac/degismezlik.py`, `kapsam.py`, `kimlik.py`, `cozum.py`, `tarama.py` | `tools/invariance.py`, `scope.py`, `identity.py`, `resolution.py`, `sweep.py` |
| `dogrulayici/dogrulayici.py` (`karar_ver`) | `verifier/verifier.py` (`decide`) |
| `okuma.schema.json`, `arac_cikti.schema.json`, `kural_tablo.schema.json`, `karar.regex.md` | `reading.schema.json`, `tool_output.schema.json`, `table_meta.schema.json`, `decision.regex.md` |
| `skor_kilavuz.md` | `score_guideline.md` |
| `atc_etken_elle.json`, `beklenen_direnc_elle.json`, `ek4e_elle.json` | `atc_ingredient_manual.json`, `expected_resistance_manual.json`, `ek4e_manual.json` |
| `ek4d_eslesmeyen.json`, `eucast_ad_esleme.json`, `sinif_esleme_ek4d.json`, `spektrum_tablosu.json` | `ek4d_unmatched.json`, `eucast_name_mapping.json`, `drug_class_mapping_ek4d.json`, `spectrum_table.json` |
| `ilac_etken_duzeltme_onayli.json`, `ilac_ilaclardb_ham.json`, `ilac_kub_farkli_onayli.json`, `ilac_tutarlilik_denetim.json`, `ilac_kimlik_birlesik.json` | `drug_ingredient_correction_approved.json`, `drug_ilaclardb_raw.json`, `drug_kub_mismatch_approved.json`, `drug_consistency_audit.json`, `data/drug_identity.json` |
| (yeni, tezde karşılığı yok, K102) | `drug_unsourced_approved.json`, `schemas/drug_unsourced_approved.schema.json` |
| `kub_fikstur.json`, `sinif_etken_fikstur.json` | `kub_fixture.json`, `drug_class_ingredient_fixture.json` |
| `uretici/not_uretici.py`, `zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py` (plan) | `generator/note_generator.py`, `generator/hard_case.py`, `generator/perturbation.py`, `generator/labeler.py` (K104) |
| `data/gercek_dil_kural.md` | `data/real_language_rules.md` (K101) |

Değişmeyenler: `src/rxlab/` paket adı, `ek4a`/`ek4d`/`ek4d_atc`/`ek4e`/`eucast`/`ozarda`/`atc_who` dosya adları, `kub.*` adları, `ckpt/`, `p13.json` (pilot kopyası ve Türkçe lab test adları dahil).

## 8. Sınıflar ve işlevler (tezde atıf verilenler)

| Tez / eski | Kod |
|---|---|
| `Okuma`, `LabSonucu`, `KulturSonucu`, `AntibiyogramSonucu`, `IlacOkumasi` | `Reading`, `LabResult`, `CultureResult`, `AntibiogramResult`, `DrugReading` |
| `Eylem`, `KararEtiketi`, `KontrolTuru`, `Olcu` | `FindingAction`, `DecisionLabel`, `CheckType`, `RenalMeasure` |
| `Karar`, `Kademe`, `ONCELIK`, `EYLEM_ETIKET` | `Decision`, `Tier`, `PRIORITY`, `ACTION_TO_LABEL` |
| `karar_ver`, `tehlikeli_hata_mi` (HHR) | `decide`, `is_hazardous_error` |
| `mevzuat_bulgusu_mu`, `MEVZUAT_KONTROLLERI` | `is_regulatory_finding`, `REGULATORY_CHECKS` |
| `KuralTabani`, `KimlikCozucu`, `Cozum` | `RuleBase`, `IdentityResolver`, `Resolution` |
| `calistir` | `run_checks` |
| `vaka_uret`, `Vaka` (`not_metni`, `okuma_altin`, `zor_tur`), `UreticiAyari`, `ek_yazimlar`, `etiketle`, `EtiketliVaka` (`karar`, `arac_cikti`, `dusunme_hedefi`) | `generate_case`, `Case` (`note_text`, `gold_reading`, `hard_case_type`), `GeneratorConfig`, `variant_notes` (+ `rule_base`), `label_case`, `LabeledCase` (`decision`, `tool_output`, `think_target`) (K104) |
| HAS-BLED eksik alan `kan_basinci_sbp`, `alkol` | `systolic_bp`, `alcohol` (K97 kalıntısı, `f12007e`; `inr_ttr`, `creatinine_unit` aynı) |
| `Sinif` (denetim sınıfı), `KubDurumu`, `AtcDurumu`, `KubFarkliSinif`, `AtcYontemi`, `HataTuru` | `ConsistencyClass`, `KubStatus`, `AtcStatus`, `KubMismatchClass`, `AtcMethod`, `FormatErrorKind` |

## 9. KÜB hattı: JSON anahtarları, değerler, yerel adlar (K97 katman C-3)

Kapsam: `parsers/kub_targets.py`, `kub_download.py`, `kub_text.py`, `kub_evidence.py`, `kub_sampling.py`, `scripts/kub_watch.sh`, `scripts/kub_parallel_watch.py`, `sources/kub/` altındaki git dışı ara dosyalar (yeniden indirilmedi; anahtar ve değerler yerinde yeniden yazıldı, biçim ve kayıt sayıları aynı) ve `reports/2.8-kub-sampling.{json,md}`. Anlam değişmedi.

| Dosya / bağlam | Eski → yeni anahtar |
|---|---|
| hedef (`hedef*.json`, `parca*/hedef_*.json`) üst düzey | `kok` → `root`; `kombinasyon` → `combination`; `sayim` → `counts` |
| hedef kaydı | `urun` → `product`; `etken` → `active_ingredient`; `firma` → `firm`; `kub_tarihi` → `kub_date`; `yol` → `route`; `urun_sayisi` → `product_count`; `kok` → `root`; `kombinasyon` → `combination`; `yerine` → `replaces`; `eslesme` → `match`; `not` → `note`; `doc_id`, `url` aynı |
| `counts` (hedef.json) | `urun` → `products`; `kok_toplam` → `root_total`; `kok_sistemik` → `root_systemic`; `kombinasyon_sistemik` → `combination_systemic`; `urun_yol` → `products_by_route` |
| `counts` (hedef_guncel.json) | `guncel` → `current`; `yeni_kub` → `new_kub`; `yalniz_adla` → `name_only`; `bulunamadi` → `not_found` |
| manifest (`manifest*.json`) | `indirilen` → `downloaded`; `basarisiz` → `failed`; `atlanan` → `skipped` (yalnız `download()` dönüş sayıları) |
| manifest `downloaded` kaydı | `dosya` → `file`; `bayt` → `size_bytes`; `sure_sn` → `duration_s`; `eski_2015_oncesi` → `is_pre_2015`; `kok`/`kombinasyon`/`urun`/`firma`/`kub_tarihi` hedef kaydıyla aynı eşleme; `sha256`, `doc_id`, `url` aynı |
| manifest `failed` kaydı | `neden` → `reason`; `not` → `note` |
| `txt/_ozet.json` → `txt/_summary.json` | `toplam` → `total`; `metinli` → `with_text`; `taranmis` → `scanned`; `hatali` → `broken`; kayıtta `dosya` → `file`, `neden` → `reason` |
| `kub_sampling` JSON | `tohum` → `seed`; `tutarli_evren` → `consistent_universe`; `kube_ulasilan` → `kub_reached`; `kube_ulasilan_durum` → `kub_reached_status`; `orneklem_sonuc` → `sample_result`; `gercek_yanlis` → `real_errors`; `karar_verilen` → `decided`; `wilson_karar_verilen` → `wilson_decided`; `orneklem` → `sample`; `kub_farkli` → `kub_different` |
| `kub_sampling` satırı ve tablo sütunu | `barkod` → `barcode`; `ad` → `name`; `kanit` → `evidence`; `ilaclardb_etkenler` → `ilaclardb_ingredients`; `kub_kume` → `kub_set`; `sonuc` → `result`; `elle_sinif` → `manual_class`; `aday` → `candidate`; `atc` aynı |

| Alan | Eski değer → yeni değer |
|---|---|
| `route` (`yol`; `products_by_route` anahtarları) | `sistemik` → `systemic`; `belirsiz` → `uncertain`; `goz` → `eye`; `deri/topikal` → `skin/topical`; `kulak/burun/agiz` → `ear/nose/mouth`; `inhaler/sprey` → `inhaler/spray`; `vajinal/rektal` → `vaginal/rectal`; `diger yerel` → `other local` |
| `match` (`eslesme`) | `urun+firma` → `product+firm`; `yalniz_urun_adi` → `product_name_only` |
| manifest `reason` (`neden`) | `PDF değil` → `not a PDF`; `URL izinli değil` → `URL not allowed`; `HTTP 500 (4 deneme)` → `HTTP 500 (4 attempts)` (`deneme` → `attempts`; `HTTP 4xx/5xx` aynı) |
| `txt/_summary.json` `broken[].reason` | `kesik ya da onarılmış PDF` → `truncated or repaired PDF`; `sembolik bağ izlenmez` → `symlink not followed` |
| kub_text okuma durumu (`_read_text`) | `metinli` → `with_text`; `taranmis` → `scanned`; `hatali` → `broken` |
| `manual_class` (`MANUAL_CLASS`) | `gerçek yanlış` → `real_ingredient_error`; `ayrıştırıcı` → `parser_error`; `normalleştirme` → `normalization` (bölüm 6 `KubMismatchClass` ile aynı değerler); `ölçüm dışı` → `out_of_measurement`; boş aynı |
| `result` ve `kub_reached_status`/`sample_result` anahtarları | bölüm 6 `KubStatus`: `esit` → `equal`; `farkli` → `different`; `kanit_disi` → `out_of_evidence`; `bulunamadi` → `not_found` (`reports/2.8-kub-sampling.json` bu adlarla üretimden önce eski adlarla kalmıştı; sayılar aynı, yalnız ad) |

Yerel adlar: `KubSource._dosya` → `_file`; `parse_ozarda._araliklar5/_araliklar6` → `_ranges5/_ranges6`; `except ... as hata` → `as error` (`rule_base.py`, `validate_rules.py`); `drug_consistency` CLI çıktı etiketi `kub_kaniti:` → `kub_evidence:`; `kub_watch.sh` ve `kub_parallel_watch.py` içi `hedef/toplam/indirilen/kalan/hiz/yuzde/cubuk/simdi/gecmis/aralik` → `targets_path/total/downloaded/remaining/rate/percent/bar/now/history/interval`, `say` → `count`, `PARCA` → `PART_DIR`, CLI argümanları `yenileme_sn`/`parca_dizini` → `refresh_s`/`part_dir`.

Bilinçli değişmeyenler: (a) `txt/*.txt` içindeki `<<<SAYFA n>>>` sayfa işareti: ayrıştırıcı bu işareti küçük harfle bazı "farklı" satırlarının `kub_set` gürültüsüne sızdırıyor; adı değiştirmek bu değerleri değiştirir (davranış eşdeğerliği bozulur). (b) `sources/kub/` dosya ve klasör adları (`hedef*.json`, `parca*`, `katalog`, `olcum`, `yeniden`, `titck_liste`, `*_elle`, `*_guncel`, `*_tum`, `manifest_birlesik`, `KAYNAK.txt`); kodda yalnız `manifest`, `manifest_guncel`, `manifest_elle` ve `titck_liste/liste.json` sabit yazılıdır. (c) `sources/kub/titck_liste/{liste,fark}.json` ve `katalog/` (harici ham veri ve elle üretilmiş ölçüm dosyaları; repoda üreticisi yok). (d) Serbest metinler: `note` değerleri, `candidate` cümleleri ("tek tek sayılan ..."), rapor metni, pymupdf hata iletisi (`Failed to open file 'kaynak/kub/pdf/...'`).
