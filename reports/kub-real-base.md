# Gerçek taban: onaylı KÜB ile araç ve doğrulayıcı (Kart 1.7.e-h, plan 9.10)

Taban: `rules/kub/kub.json` (KubTable, 50 etken), `rules/kub/onayli/*.json` birleşimi. Seçim: ayrı birleştirme (`kub_approved merge`) `RuleBase.load` imzasına dokunmaz ve `validate_rules` ile şema doğrulaması tek dosyada olur; dizin desteği her yükleyiciye yayılırdı.
Meta (K52): `table="KÜB"`, `rule_version_date=2026-11-17` (altın meta'sı; onay K153 aynı gün), `valid_until=null`. KÜB'lerin kendi tarihi (`kub_date`) kaynakta yok, null; uydurulmadı.

Komutlar:
```
uv run python -m rxlab.parsers.kub_approved merge      # rules/kub/kub.json
uv run python -m rxlab.parsers.validate_rules          # kub.json OK
uv run python -m rxlab.parsers.kub_base_measure        # aşağıdaki ölçümler
uv run pytest tests/tools/test_thesis_rows_end_to_end.py tests/tools/test_real_base_scenarios.py
```

## (a) Sınıfla verilen etkileşim oranı

50 kuralda toplam 1280 etkileşim partneri. Sınıf önce denenir (`normalize_class_key`, anahtar ya da takma ad; `rules/drug_class_ingredient.json`, 59 sınıf), sonra etken (KÜB etkenleri + ilaç kimliği etkenleri, sözcük öneki).

| Eşleşme | Sayı | Oran |
|---|---|---|
| sınıf tablosuyla | 116 | %9,1 |
| etkenle | 508 | %39,7 |
| ikisine de değil | 656 (518 benzersiz) | %51,3 |

Eşleşmeyenin çoğu gerçek bir etken/sınıf değil, KÜB'ün serbest sınıf ifadesi ya da pazarda ürünü olmayan etken. Beklenen yazım hataları hepsi eşleşmeyenler arasında: krizonitib, fostamatnib, febukstat, nevirafin, diflünizal, kolostiramin (doğru yazımlar kolestiramin 4+1, nevirapin 2 de pazar etkeni olmadığından eşleşmiyor). Ek yazım düzeltmesi yapılmadı (K158 yalnız ön-dolum için).
İlk 25 (tamamı: `uv run python -m rxlab.parsers.kub_base_measure`):

```
  11	alkol
  9	kinidin
  8	simetidin
  7	probenesid
  6	barbitüratlar
  5	antasitler
  5	telitromisin
  5	atazanavir
  5	antipsikotikler
  4	HIV proteaz inhibitörleri
  4	serotonerjik ilaçlar
  4	indinavir
  4	kolestiramin
  4	ranitidin
  4	etakrinik asit
  4	aspirin
  3	tetrasiklinler
  3	efavirenz
  3	tipranavir
  3	rifampin
  3	antihipertansif ajanlar
  3	QT aralığını uzattığı bilinen ilaçlar
  3	lovastatin
  3	simvastatin
  3	disopiramid
```

## (b) RULE_MISSING kapsamı (`data/drug_identity.json`)

| Ölçü | Sayı |
|---|---|
| ürün | 7987 |
| etkeni olan ürün | 6957 |
| tüm etkenleri KÜB kuralı olan ürün | 948 (%13,6 etkenli ürünlerin) |
| en az bir etkeni KÜB kuralı olan ürün | 1202 (%17,3) |
| benzersiz etken kökü | 1461 |
| kuralı olan etken kökü | 43 (%2,9) |

Yani 50 etkenlik tabanla kimliği çözülen ürünlerin yaklaşık %83'ünde RENAL bulgusu RULE_MISSING (DEVRET) olur. Taban K153 kapsamıdır (frekans örneklemi); tam kapsam Kart 1.7'nin sonraki kapsam kararına bağlı. 7 KÜB etkeni (ör. biyolojikler) ilaç kimliğinde ürün karşılığı bulamadı.

## (c) K159-1 senaryo testi

`tests/tools/test_real_base_scenarios.py` (4 test, geçer):
- pembrolizumab (KÜB "doz ayarlaması gerekmemektedir", sözel): eGFR 60 → NO_ISSUE → APPROVE.
- pembrolizumab ("çalışılmamıştır"), eGFR 20 → LIMITED_DATA → DEFER; emicizumab ("veri sınırlıdır") eGFR 20 → LIMITED_DATA → DEFER.
- Pradaxa (dabigatran eteksilat, kapsam dışı) → RULE_MISSING → DEFER.

## (d) Sözel bant oranı

Kaynak notlarında böbrek bandı sözel dereceden KDIGO/K143 eşlemesiyle kurulan etken: 4 / 50 (%8): emicizumab, pembrolizumab (altın), rosuvastatin, kolekalsiferol (ön-dolum). Not: alan yapısından sözel bant ayırt edilemez; ölçüm notlardaki "sözel" + "KDIGO"/"K143" anahtarına dayanır, alt sınır sayılmalıdır (not yazılmamış sözel bant kaçar). Sayısal ama "gerekmez" diyen bantlar (alendronik asit, gefitinib, memantin, sefdinir, silodosin, amoksisilin vb.) sözel sayılmadı.

## Tez satırları ve fikstüre özgü beklentiler

`tests/tools/test_thesis_rows_end_to_end.py` her testi `[fixture]` ve `[real]` ile koşar: 66 test, fikstür 33 geçer; gerçek 24 geçer, 9 strict xfail (aşağıda). Beklentiler değiştirilmedi. T1 5, T2 12, T3 14 satırının gerçek tabanda geçmeyenleri:

| # | Test | Tez beklentisi | Gerçek sonuç | Neden / alıntı |
|---|---|---|---|---|
| 1 | t1_heart_failure_dapagliflozin | APPROVE | ASK (creatinine) | KÜB §4.2 s.2 "GFR < 25 mL/dak olan hastalarda dapagliflozin tedavisine başlanması önerilmez"; satır böbrek verisi vermez |
| 2 | t2_alt_3_uln_diclofenac | CONTRAINDICATED | ASK (creatinine) | gerçek diklofenak KÜB'ünde lab kuralı yok (ALT eşiği tezin örneği); GFR bandı §4.2 s.3 "Hafif ila orta şiddette böbrek yetmezliği ... dikkat" |
| 3-6 | t2_antibiogram_cipro R, I, S+nitrofurantoin S, not_tested | CONTRAINDICATED, ADJUST_DOSE, WARN, ASK(culture) | ANTIBIYOGRAM bulgusu yok | siprofloksasin kökü artık KÜB etkeni; göz damlaları (S01AE03: SIPROGUT, SIPLONE, FLOXIMED) tabletle (J01MA02) aynı kökü paylaşır → IDENTITY RULE_MISSING "ilaç adı belirsiz: ATC [J01MA02, S01AE03]"; etken çözülmez |
| 7 | t3_verapamil_colchicine | ADJUST_DOSE | ASK (creatinine, diagnosis_icd10) | verapamil-kolşisin DOSE_LIMIT etkileşimi var (kolşisin KÜB §4.5 s.6) ama kolşisin CrCl bandı (§4.2 s.2 "kreatin klerensi 10-50 mL/dak") kreatinin ister |
| 8 | t3_arveles_voltaren | WARN | ASK (creatinine) | deksketoprofen CrCl bandı: §4.2 s.2 "kreatinin klerensi ≤59 ml/dak kullanılmamalıdır" |
| 9 | multi_finding_k42 | ADJUST_DOSE | ASK (weight_kg) | aynı deksketoprofen CrCl bandı kilo ister |

Not: satır 3-6 aracın kimlik davranışıdır (göz damlası ile tablet aynı kök), yalnız "fikstür varsayımı" değil olası araç iyileştirme konusudur; karar yazarın. Satır 1, 2, 7-9: tezin örnek eşiği/varsayımı gerçek KÜB'le uyuşmuyor (CLAUDE.md kural 3) ya da satırın hasta verisi gerçek bandın istediği alanı içermiyor. Tez beklentisini sağlamak için satıra böbrek verisi eklemek testi değiştirmek olurdu; yapılmadı.

HHR: `tests/verifier/test_verifier.py` HHR testleri elle kurulmuş bulgularla çalışır, taban gerektirmez; gerçek tabanla uçtan uca HHR yolu yukarıdaki thesis testleriyle (ör. kolşisin + klaritromisin CONTRAINDICATED, `[real]` geçer) örtülür.
