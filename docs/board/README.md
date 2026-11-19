# 📋 TR-RxLab-Agent Kanban Proje Panosu

Bu belge, otonom kodlama asistanları (Claude Code, Cursor, Aider vb.) için İş Paketleri (İP) bazlı, Kanban tarzı eyleme geçirilebilir bir görev listesidir.

Esas metin: `docs/thesis/thesis_klinik_triyad_v0.md` (tez §, P, R, K atıfları o metne aittir; tez donmuştur) ve sonraki kararlar için `docs/decisions.md` (K46+). Pano bunlarla çelişirse **tez ve karar kaydı geçerlidir**; çelişkiyi karta not düş. Öncelik kuralının tamamı proje kökündeki `CLAUDE.md`'de.

## Dosyalar

| Dosya | İçerik |
|---|---|
| [`epic1-data-tools-sft.md`](epic1-data-tools-sft.md) | EPIC 1 / İP1: Kart 1.1-1.10 |
| [`epic2-verifiers-grpo.md`](epic2-verifiers-grpo.md) | EPIC 2 / İP2: Kart 2.1-2.14 ve pano-tez tutarsızlıkları |
| [`epic3-distillation.md`](epic3-distillation.md) | EPIC 3 / İP3: Kart 3.1-3.8 |
| [`epic4-deployment.md`](epic4-deployment.md) | EPIC 4 / İP4: Kart 4.1-4.9 |
| [`risks.md`](risks.md) | Riskler ve kontrol noktaları |
| [`cross-cutting.md`](cross-cutting.md) | Çapraz kesen işler: ÇK.1-ÇK.4 |
| [`../../CLAUDE.md`](../../CLAUDE.md) | Çalışma kuralları (ajanlar için), belge önceliği, ağaç ve alt paket haritası |

## Durum Etiketleri

`[TODO]`, `[IN PROGRESS]`, `[BLOCKED]`, `[DONE]`

Kart başlığı, `Durum` satırındaki etiketi kutu ve büyük etiketle gösterir (2026-11-14):

| `Durum` | Başlık |
|---|---|
| `[DONE]` | `### [x] 📝 KART N.Y: … — ✅ BİTTİ` |
| `[IN PROGRESS]` | `### [~] 📝 KART N.Y: … — 🔄 DEVAM EDİYOR` |
| `[TODO]` | `### [ ] 📝 KART N.Y: … — ⏳ SIRADA` |
| `[BLOCKED]` | `### [!] 📝 KART N.Y: … — ⛔ BLOKLU` |

Kompakt yazım kuralı:
- Biten kart kısa özete iner: ne üretildi, DoD kanıtı, sapmalar.
- Biten alt görev (`- [x]`) tek satıra iner: çıktı + commit + kanıt atfı (`reports/epic1-evidence.md` §madde). Tam metin oraya değiştirilmeden taşınır.
- Bitmemiş alt görevler ve kartlar bütün alanlarıyla geniş kalır.
- Devam eden kartın `Durum` satırı "Güncel" paragrafıyla başlar. Geçmiş kayıtlar kanıt arşivine taşınır, kartta tek satır atıf kalır.
- Anlık ayrıntı yürüyen plandadır (`docs/plans/`, Durum tablosu) ve iş günlüğündedir.

## Kimlik Kuralı

- **Epic:** `EPIC N` (N = İP numarası, 1-4).
- **Kart:** `N.Y` (örn. `2.1`); N = Epic, Y = epic içi sıra.
- **Görev:** `N.Y.a` (örn. `1.2.b`); a, b, c... kart içi görev sırası. Görevler kartın `Görevler` listesinde bu kimlikle anılır.
- **Çapraz kesen iş:** `ÇK.N` (Epic'lere bağlı değil; `cross-cutting.md`).
- Bağımlılıklar kart ya da görev kimliğiyle yazılır (`1.2`, `1.2.b`, `ÇK.1`).

## Kart Şablonu

Her kartta şu alanlar bulunur (boşsa "yok" yaz, alanı silme):

| Alan | Anlamı |
|---|---|
| **Durum** | Yukarıdaki dört etiketten biri |
| **Tez referansı** | İlgili tez § (ve varsa P pilot, R risk, K karar) atıfları |
| **Hedef** | Kartın tek cümlelik amacı |
| **Bağlam / Neden** | Tezdeki gerekçe; neden bu kart, neden bu şekilde |
| **Girdiler / Çıktılar** | Karta girerken elde olması gereken artefaktlar / bittiğinde üretilen dosya ve veriler |
| **Görevler** | `- [ ] N.Y.a ...` onay kutulu alt görevler |
| **Bağımlılıklar** | Başlamadan önce `[DONE]` olması gereken kart/görevler |
| **DoD** | Kabul kriteri; ölçülebilir, doğrulanabilir koşullar |
| **Riskler / Notlar** | İlgili R atıfları, düşme sırası, koşullu/isteğe bağlı işaretleri |
| **Tahmini efor** | Saat aralığı (tahmin; tez §5.2'den). Tezde yoksa "tezde belirtilmemiş" |

## Epic Özet Tablosu

| Epic | Durum (2026-11-16) | Dönem | Kart | Ana çıktı | Kontrol noktası |
|---|---|---|---|---|---|
| EPIC 1: İP1, Veri, Araçlar ve SFT | [~] DEVAM EDİYOR. **Faz 10 durağı (2026-11-20): Kart 1.8 `[DONE]`** (dört veri dosyası `9b49668`, test bileşimi ve hash `57d3eb2`, K172-K179; `uv run pytest` dizin başına 1.993 geçti + 6 xfail, ruff temiz, `validate_rules` 18 OK; kalan: 1.3.g-h, 1.4 (sırada Faz 6.3), 1.9, 1.10, ÇK.4). Önceki: 1.1, 1.2, 1.5, 1.6 ve 1.7 `[DONE]` (1.1, 1.2, 1.7 Faz 9 durağında 2026-11-17, K161; 1.7: K14 negatif; taban K162 ile 100, K166 ile 296 etken (`rules/kub/onayli/`, ürün kapsamı %17,3 → %31,8 → %56,0); Faz 10 10.0 kararları K170-K171, 10.1+ sırada). K163/K165 kimlik düzeltmeleri bitti. 1.10 (etkileşim partneri eşleme iyileştirmesi) `[TODO]`. Kalanlar: 1.3.g-h, 1.4, 1.8.g-h, 1.9 (1.3 a-f bitti; 1.8 a-f, i bitti). Ölçüm 2026-11-16: `uv run pytest` 1.480 geçti, ruff temiz, `validate_rules` 16 OK | Kasım 2026 - Şubat 2027 | 1.1-1.10 | KÜB/SUT/EUCAST kural tabanı, araç katmanı, iki çağrılı akış, ckpt1 `TR-RxLab-Instruct` | 2027-01 (KÜB taslağı doğruluğu); 2027-02 (OOD doğruluk, kesilme, uçtan uca akış; okuma GRPO'da kalır mı) |
| EPIC 2: İP2, Doğrulayıcılar ve Öğretmen GRPO | [ ] SIRADA | Mart - Haziran 2027 | 2.1-2.14 | T1, T2, T3, T2′ (ckpt2), ödül fonksiyonları | 2027-06 (T2 GRPO'nun SFT'ye göre HHR/USR iyileşmesi; harcanan saat) |
| EPIC 3: İP3, Çoklu Öğretmen Damıtması | [ ] SIRADA | Temmuz - Ekim 2027 | 3.1-3.8 | ckpt3 `TR-RxLab-Agent`, TABAN, GRPO'suz SFT tabanı, kural kayması sonuçları | 2027-10 (öğrenci ile TABAN farkı) |
| EPIC 4: İP4, Dağıtım ve Arayüz | [ ] SIRADA | Kasım 2027 - Şubat 2028 (Ocak-Şubat tampon) | 4.1-4.9 | ckpt4 GGUF, Streamlit demo, üç katmanlı test ve istatistik | Ayrı kontrol noktası tezde belirtilmemiş |

Not: Tez §5.1'e göre 2028 Ocak-Şubat tampon planın parçasıdır; 2028'de tez yazımı, Yayın 2 (gönderim 2028 baharı) ve savunma vardır (kart karşılığı: ÇK.3).

## Epiclar Arası Bağımlılık Şeması

```mermaid
flowchart LR
  E1["EPIC 1 / İP1<br/>Veri, araçlar, SFT<br/>(ckpt1)"] --> E2["EPIC 2 / İP2<br/>T1, T2, T3 GRPO<br/>(ckpt2)"]
  E2 --> E3["EPIC 3 / İP3<br/>Damıtma, taban, kural kayması<br/>(ckpt3)"]
  E3 --> E4["EPIC 4 / İP4<br/>GGUF, demo, test<br/>(ckpt4)"]
  E1 -. "test bileşimi sabitlenir" .-> CK1["ÇK.1 Değerlendirme setleri"]
  CK1 --> E4
  E2 -. "RS2 sonuçları" .-> CK3["ÇK.3 Yayın"]
  E3 -. "RS1, RS3" .-> CK3
  E4 -. "tam sonuçlar" .-> CK3
  E4 --> CK2["ÇK.2 İstatistik"]
  CK2 --> CK3
```

Ardışık sıra: İP1 → İP2 → İP3 → İP4 (checkpoint zinciri ckpt0 → ckpt1 → ckpt2 → ckpt3 → ckpt4; tez §5.1). Yayın 1 İP3 ile paralel yazılır (§5.1, §7).

## Saat ve Kapasite Özeti (tez §5.2, tüm değerler tahmin)

| Kalem | Saat |
|---|---|
| Kapasite, Kasım 2026 - Aralık 2027 (~61 hafta; okul döneminde haftada 3-5 saat, tatilde ~10 saat) | ~290-390 |
| 2028 Ocak-Şubat tamponu (~8 hafta, haftada 5-10 saat) | ~40-80 |
| Kapasite, tamponla | ~330-470 |
| Çekirdek iş toplamı | ~317-580 |
| Koşullu (çekişmeli zor vaka üreteci, yalnız sinyalli adım oranı düşük kalırsa; K22) | ~5-10 |
| İsteğe bağlı toplam (hepsi yapılırsa) | ~31-90 |
| Hepsi birden (koşullu dahil) | ~353-680 |
| Antibiyogram + risk skorları düşerse çekirdek | ~252-475 |
| İP1-İP2 tahmini (2027-06 kontrol noktası eşiği) | ~248-452 |

Çekirdek üst tahmin tamponlu kapasiteyi ~110 saat aşar; alt tahmin sığar (§5.2). Takvim esnektir (K17, K34).

**GPU ve maliyet (§5.3, K16):** ana iş yerel GPU'da ($0; RTX 5070 Ti Laptop, 12 GB); Modal L40S yalnız paralel koşu veya acil durumda (~$1,95/saat; tavan $150). Koşu sayısı ~9-15. API ile KÜB taslağı ~$10-40 (tahmin).

---

---

## 📎 Kaynak Haritası

Kart numaraları güncel panoya göredir.

| Tez bölümü | Konu | Pano kartı |
|---|---|---|
| §0, §0.1 | Özet, varsayımlar (örnek kural tabloları, SUT EK-4/D muafiyet listesi) | Tüm Epic'ler; Çalışma Kuralları 3-4 |
| §3.1, §3.5 | Boru hattı, çıktı sözleşmesi | 1.3, 1.5, 3.1 |
| §3.2 (T1) | SUT EK-4/D, EK-4/E | 1.1 (`parse_sut`), 2.3, 2.10 |
| §3.2 (T2) | Lab, böbrek, EUCAST | 1.1, 1.2 (`lab_engine`), 2.4, 2.11 |
| §3.2 (T3) | Etkileşim, gebelik, ATC, risk skorları | 1.2 (`score_engine`), 2.5, 2.12 |
| §3.2 (KÜB kural tabanı) | KÜB çıkarımı, İnsan Altın Standardı | 1.6, 1.7, ÇK.1 |
| §3.3 | Değişmezlik ilkesi (a, b) | 1.2 (aralık taraması), 1.8, 4.2, ÇK.2 |
| §3.4 | GRPO, ödül, dinamik örnekleme | 2.1, 2.2, 2.7, 2.8, 2.9 |
| §3.6 | Dağıtım, yerel demo | 4.1, 4.2 |
| §3.7 | Model seçimi (P20, K45), zorunlu ayarlar (R19) | 1.4, 2.7, 4.1, ÇK.4 |
| §4.1-4.2 | Kaynaklar, sentetik üretim | 1.1, 1.2, 1.8 |
| §4.3 | Değerlendirme setleri | ÇK.1, 4.3 |
| §4.4 | Veri bütçesi | ÇK.1, 1.4, 2.8 |
| §5.1 | Takvim, checkpoint sırası | Epic özet tablosu; 1.9, 2.14, 3.8, 4.1 |
| §5.2 | Saat ve kapasite | Panonun üstü (kapasite özeti); kartların "Tahmini efor" alanı |
| §5.3 | GPU ve maliyet | 2.7, 3.3, ÇK.4 |
| §6.1 | Metrikler | 4.4, ÇK.2 |
| §6.2 | İstatistik | ÇK.2, 4.4 |
| §6.3 | Karşılaştırma matrisi | 3.4, 3.5, 3.8, 4.4, 4.5, ÇK.2 |
| §6.4 | Kural kayması deneyi (RS3) | 3.6, 3.7 |
| §7 | Yayın stratejisi | ÇK.3 |
| §8 | Riskler ve kontrol noktaları | Riskler bölümü; 1.9, 2.14, 3.8 |
| Karar kaydı (K…) | Kararlar | Kartların "Tez referansı" alanı |

---

## Yol eşleme tablosu

Panonun ilk sürümündeki yolların yeni ağaçtaki karşılıkları. Pano metni bu tabloya göre güncellendi; dizinsiz dosya adlarının yeri `CLAUDE.md`'deki alt paket haritasındadır.

| Panonun ilk sürümünde | Yeni yer |
|---|---|
| `PILOT/...` | `pilots/...` (tez donmuş; tezde `PILOT/` kalır) |
| `rxlab/{parse,arac,orkestrator,uretici,egitim}/*.py`, `rxlab/orkestrator/prompts/` | `src/rxlab/{parsers,tools,orchestrator,generator,training}/`, `src/rxlab/orchestrator/prompts/` (K97 adları) |
| `rxlab/<x>/tests/` | `tests/<x>/` (`<x>` K97 paket adı) |
| `rxlab/kural/`, `rxlab/sema/` | `rules/`, `schemas/` |
| `rxlab/veri/`, `data/<x>/` | `data/`, `data/<x>/` |
| `rxlab/altin/` | `data/altin/` (henüz yok; K101 gereği alt klasör adı kart açılırken İngilizce yazılır) |
| `rxlab/kub/{pdf,txt}/` | `sources/kub/{pdf,txt}/` |
| `rxlab/kub/{taslak,onayli}/`, `rxlab/kub/{cakisma,sinif_etken,liste_200_300}.json` | `rules/kub/...` (henüz yok; K101 gereği alt klasör adları kart açılırken İngilizce yazılır; envanter önerisi: draft/approved) |
| `rxlab/kub/dogruluk.md`, `rxlab/orkestrator/sure_olcum.md`, `rxlab/egitim/{ortam.md,sft_rapor.json}` | `reports/...` (alt klasör adları kart açılırken yazılır) |
| `rxlab/kontrol/`, `docs/ip2_kapanis.md` | `reports/kontrol/` (henüz yok; K101 gereği ad kart açılırken İngilizce yazılır; envanter önerisi: checkpoint) |
| `rxlab/ckpt/`, `deploy/models/` | `ckpt/` |
| `reward/<dosya>` | `src/rxlab/reward/<dosya>` |
| `distill/`, `hard_cases/` (`api_maliyet.json` hariç), `eval/` (test hariç), `baselines/`, `demo/` | `src/rxlab/{distillation,hard_cases,evaluation,baseline,demo}/` |
| `eval/test_*.py` | `tests/evaluation/` |
| `hard_cases/api_maliyet.json`, `deploy/*.md` | `reports/...` (alt klasör adları kart açılırken yazılır) |
| `deploy/*.sh` | `scripts/` |
| `demo/requirements.txt` | `pyproject.toml` içinde `demo` bağımlılık grubu |
| `runs/<x>/` | `runs/<x>/` |
| `configs/` | `runs/configs/` |
| `results/<x>` | `reports/<x>` |
| `tests/test_reward_*.py`, `tests/test_t{1,2,3}.py` | `tests/reward/` |
| `tests/test_merge_findings.py` | `tests/distillation/` |
| Kart 1.2'deki dizinsiz `tests/` | `tests/tools/` |
