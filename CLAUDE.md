# klinik-triyad · TR-RxLab-Agent

Yüksek lisans tezi (Dokuz Eylül Üniversitesi, Bilgisayar Bilimleri): `Qwen/Qwen3.5-2B`, Türkçe poliklinik notundaki reçeteyi üç açıdan (T1 tanı ↔ ilaç, T2 lab ↔ ilaç, T3 ilaç ↔ ilaç ve hasta) denetleyen yerel bir ajana dönüştürülür. Akış iki çağrılıdır ve sırası sabittir: model notu okuyup JSON yazar → Python aracı değerleri hesaplar ve kuralı getirir → model kararı verir. Eğitim: SFT ısınması → üç öğretmen GRPO → tek öğrenciye damıtma.

## Belge önceliği

1. `docs/tez/tez_klinik_triyad_v0.md`: tez önerisi, **donmuş**. §, P, R ve K1-K45 atıfları bu metne aittir. Üzerine yazılmaz; revizyon gerekirse yanına `v1` eklenir.
2. `docs/kararlar.md`: tezden sonra alınan kararlar (K46+). Tezle birlikte esas metindir; ikisi çelişirse daha yeni karar geçerlidir.
3. `docs/pano/`: iş panosu. 1. ya da 2. maddeyle çelişirse onlar geçerlidir; çelişkiyi karta not düş. Yeni karar gerekiyorsa kullanıcıya sor, onaylanınca `kararlar.md`'ye yaz.

## Harita

Bütün yollar repo köküne görelidir. Tezdeki `PILOT/` = `pilotlar/`. Repo LF'dir (`.gitattributes`); `pilotlar/` byte byte korunur.

| Yol | İçerik | Git |
|---|---|---|
| `src/rxlab/` | kod; alt paketler aşağıda | evet |
| `tests/` | `src/rxlab` alt paketleriyle aynı yapı | evet |
| `kural/` | üretilen kural tabanları; `kural/kub/{taslak,onayli}/` | evet |
| `sema/` | JSON Schema'lar; `sema/ornekler/` | evet |
| `veri/` | SFT, GRPO, test ve damıtma setleri; `veri/altin/` | evet |
| `kosular/` | koşu başına config ve değerlendirme çıktısı | evet (`*/adapter/` hariç) |
| `raporlar/` | kontrol noktası, ölçüm ve sonuç raporları | evet |
| `betikler/` | kabuk betikleri | evet |
| `kaynak/` | indirilen ham kaynaklar (KÜB, ilaclardb, SUT, EUCAST); bkz. `kaynak/README.md` | hayır |
| `ckpt/` | HF checkpoint'leri ve GGUF | hayır |
| `docs/` | `tez/`, `pano/`, `kararlar.md`, `plan/` (yürüyen plan; iş bitince silinir) | evet |
| `SOZLUK.md` | alan terimleri (bulgu, eylem, karar etiketi, doğrulayıcı...); kodda ve belgede bu adlar kullanılır | evet |
| `pilotlar/` | pilot arşivi, **salt-okunur**: değiştirme, import etme; üretim kodu buradan uyarlanır | evet |

### `src/rxlab` alt paketleri

Alt paket, kartı başlayınca açılır.

| Alt paket | İçerik | Kart |
|---|---|---|
| `sozlesme/` | Pydantic sözleşme modelleri: okuma, KÜB kuralı, kural tablosu üst verisi, araç çıktısı, karar biçimi; `sema/*.schema.json` bunlardan üretilir | 1.5 |
| `parse/` | kaynak ayrıştırıcıları `parse_sut.py`, `parse_ilaclardb.py`, `parse_ozarda.py`, `parse_eucast.py`; ilaç kimliği ve tutarlılık `atc_who.py`, `atc_tamamla.py`, `icd.py`, `esle_ek4d.py`, `titck_esle.py`, `ilac_tutarlilik.py`; KÜB hattı `kub_hedef.py`, `kub_indir.py`, `kub_metin.py`, `kub_kaniti.py`, `kub_orneklem.py` (KÜB kural ayrıştırıcısı 1.7'de açılır); `validate_kural.py` | 1.1, 1.7 |
| `arac/` | `lab_engine.py`, `degismezlik.py`, `kural_engine.py` (T1-T3, alerji, EK-4/D-E), `skor_engine.py`, `arac_cikti.py` (`calistir` giriş noktası), `kimlik.py` (ilaç adı → etken/ATC, çalışma anı elle düzeltme), `taban.py` (kural tabanı yükleme), `cozum.py`, `kapsam.py`, `tarama.py`; `antibiyogram_engine.py` 1.2.i'de açılır | 1.2 |
| `orkestrator/` | `orchestrator.py`, `parse_karar.py`, `yazim_denetimi.py`, `prompts/` | 1.3 |
| `uretici/` | `not_uretici.py`, pertürbasyon, değişmezlik etiketleyicisi | 1.8 |
| `egitim/` | `train_sft.py`, `train_grpo.py`, `dynamic_sampling.py`, `train_*` | 1.4, 2.7, 2.8, 3.3-3.5 |
| `odul/` | `reward_core.py`, `reward_okuma.py`, `reward_t1..t3.py`, `normalize.py`, `etiketler.py`, `config_odul.yaml` | 2.1-2.6 |
| `zor_vaka/` | `llm_uretici.py`, `metin_alan_denetimi.py` | 2.9 |
| `damitma/` | `trace_collector.py` | 3.1-3.2 |
| `degerlendirme/` | `eval_metrics.py`, `eval_rule_shift.py` | 3.7, 4.3, 4.4 |
| `taban/` | `rule_engine.py` (LLM'siz kural motoru) | 4.5 |
| `demo/` | `app.py` (Streamlit) | 4.2 |
| `dogrulayici/` | bulgular → karar etiketi: eylem eşlemesi, K42 sırası, SOR/DEVRET koşulları, tek HHR tanımı (araçtan ayrı, K26) | 1.2, 1.8, İP2 |
| `secilen_ayar.py` | seçilen modelin zorunlu ayarları, tek dosya (R19); düşünme bayrağı çağrı türüne göre (K53) | 1.4, 2.7, 4.1 |

## Çalışma Kuralları (ajanlar için)

1. **Bağımlılık bitmeden başlama.** Bir kartın `Bağımlılıklar` alanındaki kartlar `[DONE]` değilse kartı `[BLOCKED]` yap, nedenini notla; kodlamaya geçme.
2. **DoD sağlanmadan `[DONE]` yapma.** DoD'daki her koşulu çalıştırarak ya da ölçerek doğrula; kanıtı (komut çıktısı, dosya yolu) karta yaz.
3. **Rakam, eşik ve tarih uydurma.** Tezde yoksa "tezde belirtilmemiş" yaz ve kullanıcıya sor. Tez metnindeki tablo kuralları (metformin, dabigatran, gabapentin, ibuprofen) yalnız **örnektir**; gerçek KÜB eşikleri farklıdır (§0.1, P9). Doğrulayıcı gerçek KÜB kademelerini kullanır.
4. **Mevzuat ile klinik ayrımı.** SUT EK-4/D katılım payı muafiyeti, EK-4/E reçete yetkisidir; klinik yasak değildir. `MEVZUAT_UYUMSUZ` ayrı etikettir ve HHR'ye girmez (§0.1, R8, K23).
5. **Tek HHR tanımı.** Ödül (`R_tehlikeli`) ve değerlendirme aynı HHR tanımını kullanır (§6.1, K30). Tanımı kopyalama, tek yerden içe aktar.
6. **Klinik ağırlık sırası** her yerde aynı: KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA, MEVZUAT_UYUMSUZ (K37). `[AKSIYON]` en ağırı, `[GEREKÇE]` hepsini yazar (K42).
7. **Eğitim ve test verisi ayrık.** Test tohumları eğitimden ayrık olmalı (§4.3); test bileşimi İP1'de sabitlenir ve sonradan değiştirilmez.
8. **Sürümleri sabitle.** transformers 5.22.2, TRL 1.16 ve vLLM 0.33 ile çalışıldı (vLLM resmî olarak transformers < 5.21 istiyor); seçilen modelin zorunlu ayarları tek dosyada (`secilen_ayar.py`, §3.7, R19); ortam dosyası tezle birlikte verilir (R7, P20).
9. **Düşme sırası kapasiteye bağlıdır.** Süre taşarsa önce isteğe bağlı işler (sondan başa: FHIR mock → örneklem kontrolü → TIES/DARE → 3 öğretmen boru hattı kıyası → Yayın 1), sonra antibiyogram (K40), sonra risk skorları (K41) düşer (§5.2, K33, K34). Düşürme kararını kendin verme; 2027-06 kontrol noktasında kullanıcıya bildir.
10. **Kontrol noktası tarihleri** (`docs/pano/riskler.md`) bir kartın kapanışını bloklar: ilgili kontrol noktası geçilmeden sonraki Epic kartı `[DONE]` yapılmaz.
11. **Negatif sonuç da sonuçtur.** Hipotez tutmazsa kartı `[DONE]` yap, sonucu "negatif" diye raporla (§8 kontrol noktaları: RS1, RS2); sonucu yumuşatma.
12. **Kişisel/gerçek hasta verisi yok.** Veri sentetik ve resmî kaynaklıdır (K10); gerçek hasta verisi kullanma (KVKK, §1).
13. **Davranış değişikliği ve yapısal değişiklik ayrı commit.** Commit mesajına ajan imzası ekleme.

## Pano nasıl güncellenir

- Kart durumu, ilgili `docs/pano/epic*.md` ya da `docs/pano/capraz-kesen.md` dosyasında kartın `Durum` satırında değişir.
- `[DONE]` yaparken DoD kanıtını (komut çıktısı, dosya yolu) karta yaz (kural 2).
- Epic özet tablosu, kapasite özeti ve kaynak haritası `docs/pano/README.md`'dedir.

## Komutlar

```bash
uv sync               # ortamı kur / güncelle
uv run pytest         # testler
uv run pytest -m slow # llama-server ya da GPU isteyen testler (betikler/start_server.sh açık olmalı)
uv run python -m rxlab.sozlesme.sema_uret  # sema/*.schema.json'u modellerden yeniden üret
uv run ruff check     # lint
uv run ruff format    # biçimlendirme
```

ML yığını (torch, transformers, TRL, vLLM) henüz ortamda yok; sürümler ÇK.4'te sabitlenir (Kart 1.4'ten önce).
