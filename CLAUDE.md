# klinik-triyad · TR-RxLab-Agent

Yüksek lisans tezi (Dokuz Eylül Üniversitesi, Bilgisayar Bilimleri): `Qwen/Qwen3.5-2B`, Türkçe poliklinik notundaki reçeteyi üç açıdan (T1 tanı ↔ ilaç, T2 lab ↔ ilaç, T3 ilaç ↔ ilaç ve hasta) denetleyen yerel bir ajana dönüştürülür. Akış iki çağrılıdır ve sırası sabittir: model notu okuyup JSON yazar → Python aracı değerleri hesaplar ve kuralı getirir → model kararı verir. Eğitim: SFT ısınması → üç öğretmen GRPO → tek öğrenciye damıtma.

## Belge önceliği

1. `docs/thesis/thesis_klinik_triyad_v0.md`: tez önerisi, **donmuş**. §, P, R ve K1-K45 atıfları bu metne aittir. Üzerine yazılmaz; revizyon gerekirse yanına `v1` eklenir. Tez Türkçe adlarla yazılıdır, kod İngilizcedir; iki ad kümesi arasındaki eşleme `docs/thesis/mapping.md`'dedir (K97, K99).
2. `docs/decisions.md`: tezden sonra alınan kararlar (K46-K206 numaralı; sonrakiler numarasız, kısa Türkçe tireli adla `[ad]`, ör. `[hedef-cihaz]`). Tezle birlikte esas metindir; ikisi çelişirse daha yeni karar geçerlidir.
3. `docs/board/`: iş panosu. 1. ya da 2. maddeyle çelişirse onlar geçerlidir; çelişkiyi karta not düş. Yeni karar gerekiyorsa kullanıcıya sor, onaylanınca `decisions.md`'ye yaz.

## Harita

Bütün yollar repo köküne görelidir. Tezdeki `PILOT/` = `pilots/`. Repo LF'dir (`.gitattributes`); `pilots/` byte byte korunur.

| Yol | İçerik | Git |
|---|---|---|
| `src/rxlab/` | kod; alt paketler aşağıda | evet |
| `tests/` | `src/rxlab` alt paketleriyle aynı yapı (`tests/contracts`, `tools`, `verifier`, `parsers`); ortak veri `tests/fixtures/` | evet |
| `rules/` | üretilen kural tabanları; `rules/archive/` ilaç kimliği kaynak tabloları; `rules/kub/{taslak,on_dolum,onayli}/` (`onayli/` 296 etken, K166) ve `rules/kub/kub.json` (gerçek taban) | evet |
| `schemas/` | JSON Schema'lar; `schemas/examples/` | evet |
| `data/` | SFT, GRPO, test ve damıtma setleri (`data/<küme>/v<n>/`, test ve doğrulama ayrı kümedir; bkz. `data/README.md`); `data/drug_identity.json` birleşik ilaç kimlik dosyası (ürün başına bir satır; kaynak tablolar `rules/archive/`'de) | evet |
| `runs/` | koşu başına config ve değerlendirme çıktısı | evet (`*/adapter/` hariç) |
| `reports/` | kontrol noktası, ölçüm ve sonuç raporları | evet |
| `scripts/` | kabuk betikleri | evet |
| `sources/` | indirilen ham kaynaklar (KÜB, ilaclardb, SUT, EUCAST); bkz. `sources/README.md` | hayır |
| `ckpt/` | HF checkpoint'leri ve GGUF | hayır |
| `docs/` | `thesis/`, `board/`, `decisions.md`, `plans/` (yürüyen plan; iş bitince silinir) | evet |
| `GLOSSARY.md` | alan terimleri (bulgu, eylem, karar etiketi, doğrulayıcı...); kodda ve belgede bu adlar kullanılır | evet |
| `pilots/` | pilot arşivi, **salt-okunur**: değiştirme, import etme; üretim kodu buradan uyarlanır | evet |

### `src/rxlab` alt paketleri

Açık olanlar gerçek dosya adlarıyla yazılıdır; henüz açılmamış paketler kartı başlayınca açılır (K97 adları).

| Alt paket | İçerik | Kart |
|---|---|---|
| `contracts/` | Pydantic sözleşme modelleri: `reading.py`, `kub.py`, `table_meta.py`, `tool_output.py`, `decision.py`, `enums.py` ve kaynak tablo modelleri; `schemas/*.schema.json` bunlardan `generate_schemas.py` ile üretilir, `validate.py` doğrular | 1.5 |
| `parsers/` | kaynak ayrıştırıcıları `parse_sut.py`, `parse_ilaclardb.py`, `parse_ozarda.py`, `parse_eucast.py`; ilaç kimliği ve tutarlılık `atc_who.py`, `atc_complete.py`, `icd.py`, `match_ek4d.py`, `titck_match.py`, `drug_identity.py`, `drug_consistency.py`; KÜB hattı `kub_targets.py`, `kub_download.py`, `kub_text.py`, `kub_evidence.py`, `kub_sampling.py`, `kub_extract.py`, `kub_accuracy.py`, `kub_approved.py`, `kub_base_measure.py`, `kub_scope_k153.py`, `kub_scope_batch.py`; `validate_rules.py` | 1.1, 1.7 |
| `tools/` | `lab_engine.py`, `invariance.py`, `rule_checks.py` (T1-T3, alerji, EK-4/D-E), `score_engine.py`, `antibiogram_engine.py`, `tool_output.py` (`run_checks` giriş noktası), `identity.py` (ilaç adı → etken/ATC, çalışma anı elle düzeltme), `rule_base.py` (kural tabanı yükleme), `resolution.py`, `scope.py`, `sweep.py` | 1.2 |
| `verifier/` | `verifier.py`: bulgular → karar etiketi: eylem eşlemesi, K42 sırası, ASK/DEFER koşulları, tek HHR tanımı (araçtan ayrı, K26) | 1.2, 1.8, İP2 |
| `orchestrator/` | `orchestrator.py`, `client.py`, `reading_input.py`, `decision_input.py`, `decision_check.py`, `variant_check.py`, `prompts/` (`reading.txt`, `decision.txt`); `parse_decision.py`, `spell_check.py` henüz açılmadı | 1.3 |
| `generator/` | `note_generator.py`, `perturbation.py`, `labeler.py` (değişmezlik etiketleyicisi), `hard_case.py` | 1.8 |
| `training/` | `train_sft.py`, `train_grpo.py`, `dynamic_sampling.py`, `train_*` (henüz açılmadı) | 1.4, 2.7, 2.8, 3.3-3.5 |
| `reward/` | `reward_core.py`, `reward_reading.py`, `reward_t1..t3.py`, `normalize.py`, `labels.py`, `reward_config.yaml` (henüz açılmadı) | 2.1-2.6 |
| `hard_cases/` | `llm_generator.py`, `text_field_check.py` (henüz açılmadı) | 2.9 |
| `distillation/` | `trace_collector.py` (henüz açılmadı) | 3.1-3.2 |
| `evaluation/` | `eval_metrics.py`, `eval_rule_shift.py` (henüz açılmadı) | 3.7, 4.3, 4.4 |
| `baseline/` | `rule_engine.py` (LLM'siz kural motoru; henüz açılmadı) | 4.5 |
| `demo/` | `app.py` (Streamlit; henüz açılmadı) | 4.2 |
| `selected_config.py` | seçilen modelin zorunlu ayarları, tek dosya (R19); düşünme bayrağı çağrı türüne göre (K53); açık, 1.4, 2.7 ve 4.1'de genişler | 1.4, 2.7, 4.1 |
| `text.py` | metin yardımcıları (paket kökünde) | |

## Çalışma Kuralları (ajanlar için)

1. **Bağımlılık bitmeden başlama.** Bir kartın `Bağımlılıklar` alanındaki kartlar `[DONE]` değilse kartı `[BLOCKED]` yap, nedenini notla; kodlamaya geçme.
2. **DoD sağlanmadan `[DONE]` yapma.** DoD'daki her koşulu çalıştırarak ya da ölçerek doğrula; kanıtı (komut çıktısı, dosya yolu) karta yaz.
3. **Rakam, eşik ve tarih uydurma.** Tezde yoksa "tezde belirtilmemiş" yaz ve kullanıcıya sor. Tez metnindeki tablo kuralları (metformin, dabigatran, gabapentin, ibuprofen) yalnız **örnektir**; gerçek KÜB eşikleri farklıdır (§0.1, P9). Doğrulayıcı gerçek KÜB kademelerini kullanır.
4. **Mevzuat ile klinik ayrımı.** SUT EK-4/D katılım payı muafiyeti, EK-4/E reçete yetkisidir; klinik yasak değildir. `REGULATORY_MISMATCH` ayrı etikettir ve HHR'ye girmez (§0.1, R8, K23).
5. **Tek HHR tanımı.** Ödül (`R_tehlikeli`) ve değerlendirme aynı HHR tanımını kullanır (§6.1, K30). Tanımı kopyalama, tek yerden içe aktar.
6. **Klinik ağırlık sırası** her yerde aynı: CONTRAINDICATED > ADJUST_DOSE > WARN > APPROVE, REGULATORY_MISMATCH (K37). `[DECISION]` en ağırı, `[RATIONALE]` hepsini yazar (K42).
7. **Eğitim ve test verisi ayrık.** Test tohumları eğitimden ayrık olmalı (§4.3); test bileşimi İP1'de sabitlenir ve sonradan değiştirilmez.
8. **Sürümleri sabitle.** transformers 5.22.2, TRL 1.16 ve vLLM 0.33 ile çalışıldı (vLLM resmî olarak transformers < 5.21 istiyor); seçilen modelin zorunlu ayarları tek dosyada (`selected_config.py`, §3.7, R19); ortam dosyası tezle birlikte verilir (R7, P20).
9. **Düşme sırası kapasiteye bağlıdır.** Süre taşarsa önce isteğe bağlı işler (sondan başa: FHIR mock → örneklem kontrolü → TIES/DARE → 3 öğretmen boru hattı kıyası → Yayın 1), sonra antibiyogram (K40), sonra risk skorları (K41) düşer (§5.2, K33, K34). Düşürme kararını kendin verme; 2027-06 kontrol noktasında kullanıcıya bildir.
10. **Kontrol noktası tarihleri** (`docs/board/risks.md`) bir kartın kapanışını bloklar: ilgili kontrol noktası geçilmeden sonraki Epic kartı `[DONE]` yapılmaz.
11. **Negatif sonuç da sonuçtur.** Hipotez tutmazsa kartı `[DONE]` yap, sonucu "negatif" diye raporla (§8 kontrol noktaları: RS1, RS2); sonucu yumuşatma.
12. **Kişisel/gerçek hasta verisi yok.** Veri sentetik ve resmî kaynaklıdır (K10); gerçek hasta verisi kullanma (KVKK, §1).
13. **Davranış değişikliği ve yapısal değişiklik ayrı commit.** Commit mesajına ajan imzası ekleme.

## Pano nasıl güncellenir

- Kart durumu, ilgili `docs/board/epic*.md` ya da `docs/board/cross-cutting.md` dosyasında kartın `Durum` satırında değişir.
- `[DONE]` yaparken DoD kanıtını (komut çıktısı, dosya yolu) karta yaz (kural 2).
- Epic özet tablosu, kapasite özeti ve kaynak haritası `docs/board/README.md`'dedir.

## Komutlar

```bash
uv sync               # ortamı kur / güncelle
uv run pytest         # testler
uv run pytest -m slow # llama-server ya da GPU isteyen testler (scripts/start_server.sh açık olmalı)
uv run python -m rxlab.contracts.generate_schemas  # schemas/*.schema.json'u modellerden yeniden üret
uv run ruff check     # lint
uv run ruff format    # biçimlendirme
```

ML yığını (torch, transformers, TRL, vLLM) henüz ortamda yok; sürümler ÇK.4'te sabitlenir (Kart 1.4'ten önce).
