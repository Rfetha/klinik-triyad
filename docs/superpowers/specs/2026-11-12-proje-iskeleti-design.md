# Proje iskeleti ve doküman düzeni (tasarım)

**Tarih:** 2026-11-12
**Kapsam:** Kod yazmaya başlamadan önce `klinik-triyad` reposunun dosya ağacını, doküman düzenini, git ve hafif Python ortamını kurmak. Tez kartlarının hiçbiri (1.1 ...) bu işin parçası değildir.

## 1. Kararlar

| # | Konu | Karar |
|---|---|---|
| D1 | Dokümanlar | Tez önerisi tek dosya ve **donmuş** referanstır. Kanban epic başına dosyalara bölünür. "Çalışma Kuralları" proje `CLAUDE.md`'sine taşınır. |
| D2 | Pilot arşivi | Windows'taki `pilotlar/` repoya **olduğu gibi** kopyalanır, git'e işlenir, değiştirilmez. Üretim kodu pilotlardan uyarlanır, pilotları import etmez. |
| D3 | Ağaç | Kod (`src/rxlab/`) ile veri, kural ve checkpoint ayrı köklerdedir. Ham kaynaklar ve checkpoint'ler git dışıdır. |
| D4 | Git | Yalnız yerel repo; uzak depo kararı sonraya kalır. Kimlik: `Rfetha <36928188+Rfetha@users.noreply.github.com>` (WSL'de giriş yapılmış GitHub hesabı). Commit'lerde ajan imzası yok. |
| D5 | Ortam | uv + `pyproject.toml`, Python 3.12. Yalnız hafif bağımlılıklar (`jsonschema`; dev grubu: `pytest`, `ruff`). ML yığınının sabitlenmesi ÇK.4 kartında kalır ve Kart 1.4'ten önce yapılır. |
| D6 | Satır sonu | Bizim dosyalarımız LF (`.gitattributes`). `pilotlar/` byte byte korunur (`-text`), çünkü 94/159 dosyası CRLF ve KÜB metinlerine (`.txt`) dayanan çıktılar karakter konumu içerebilir. |
| D7 | Belge önceliği | Tez v0 + `docs/kararlar.md` (K46+) > pano. Pano tezle çelişirse çelişki karta not düşülür. Yeni karar gerekiyorsa kullanıcıya sorulur ve `kararlar.md`'ye yazılır. |

## 2. Dosya ağacı

```
klinik-triyad/
├── CLAUDE.md                 # proje kuralları + harita
├── README.md                 # ne, kurulum, ağaç
├── pyproject.toml  uv.lock  .python-version
├── .gitignore  .gitattributes  .editorconfig
├── src/rxlab/                # KOD; alt paketler kartı başlayınca açılır (§3)
├── tests/                    # src/rxlab alt paketleriyle aynı yapı
├── kural/                    # üretilen kural tabanları; kural/kub/{taslak,onayli}/   (git)
├── sema/                     # JSON Schema'lar; sema/ornekler/                         (git)
├── veri/                     # sft/grpo/test/damıtma jsonl; veri/altin/                (git)
├── kosular/                  # koşu başına config + değerlendirme çıktısı (runs/)      (git)
├── raporlar/                 # kontrol noktası, ölçüm, sonuç raporları (results/)      (git)
├── betikler/                 # kabuk betikleri (sunucu başlatma, indirme)              (git)
├── kaynak/                   # KÜB pdf/txt, ilaclardb, SUT .doc, EUCAST          (git dışı)
├── ckpt/                     # HF checkpoint'ler ve GGUF                          (git dışı)
├── docs/
│   ├── tez/                  # tez_klinik_triyad_v0.md (donmuş), drawio, brifing html/pdf
│   ├── pano/                 # bölünmüş kanban (§4)
│   ├── kararlar.md           # K46'dan devam eden karar kaydı
│   └── superpowers/specs/    # tasarım belgeleri
├── pilotlar/                 # salt-okunur arşiv (tezdeki PILOT/)
└── .is-gunlugu/              # iş günlüğü                                         (git dışı)
```

- `kaynak/`, `kural/`, `sema/`, `veri/`, `kosular/`, `raporlar/` klasörlerinin her birinde ne konacağını anlatan birkaç satırlık `README.md` olur. `kaynak/README.md` ayrıca neyin nereden indirileceğini listeler.
- `kosular/` ve `betikler/` ilk sunulan ağaçta yoktu. Panonun EPIC 2-4 kısmında geçen `runs/` ve `deploy/*.sh` yolları için eklendi.
- `veri/` git'te tutulur, çünkü test bileşimi İP1'de sabitlenir (çalışma kuralı 7). Boyut ~50 MB'ı aşarsa yeniden değerlendirilir.
- PNG plan (9 MB) alınmaz; drawio'dan yeniden üretilebilir.

## 3. `src/rxlab` alt paket haritası

Alt paketler şimdi açılmaz (YAGNI); bu harita CLAUDE.md'de durur.

| Alt paket | İçerik | Kart |
|---|---|---|
| `parse/` | `parse_sut.py`, `parse_ilaclardb.py`, `parse_ozarda.py`, `parse_eucast.py`, `parse_kub.py`, `validate_kural.py` | 1.1, 1.7 |
| `arac/` | `lab_engine.py`, `degismezlik.py`, `kural_engine.py`, `antibiyogram_engine.py`, `skor_engine.py`, `arac_cikti.py` | 1.2 |
| `orkestrator/` | `orchestrator.py`, `parse_karar.py`, `yazim_denetimi.py`, `prompts/` | 1.3 |
| `uretici/` | `not_uretici.py`, pertürbasyon, değişmezlik etiketleyicisi | 1.8 |
| `egitim/` | `train_sft.py`, `train_grpo.py`, `dynamic_sampling.py`, `train_*` | 1.4, 2.7, 2.8, 3.3-3.5 |
| `odul/` | `reward_core.py`, `reward_okuma.py`, `reward_t1..t3.py`, `normalize.py`, `etiketler.py`, `config_odul.yaml` | 2.1-2.6 |
| `zor_vaka/` | `llm_uretici.py`, `metin_alan_denetimi.py` | 2.9 |
| `damitma/` | `trace_collector.py` | 3.1-3.2 |
| `degerlendirme/` | `eval_metrics.py`, `eval_rule_shift.py` | 3.7, 4.3, 4.4 |
| `taban/` | `rule_engine.py` (LLM'siz kural motoru) | 4.5 |
| `demo/` | `app.py` (Streamlit) | 4.2 |
| `secilen_ayar.py` | seçilen modelin zorunlu ayarları, tek dosya (R19) | 1.4, 2.7, 4.1 |

## 4. Pano bölünmesi (`docs/pano/`)

| Dosya | Orijinal panodaki bölümler |
|---|---|
| `README.md` | başlık + giriş, Durum Etiketleri, Kimlik Kuralı, Kart Şablonu, Epic Özet Tablosu, Bağımlılık Şeması, Saat ve Kapasite Özeti, Kaynak Haritası + **yol eşleme tablosu (§5)** |
| `epic1-veri-araclar-sft.md` | EPIC 1 (okuma kılavuzu, Kart 1.1-1.9) |
| `epic2-dogrulayicilar-grpo.md` | EPIC 2 (Kart 2.1-2.14) + "Pano ile tez arasındaki tutarsızlıklar (EPIC 2)" |
| `epic3-damitma.md` | EPIC 3 (Kart 3.1-3.8, Epic Kapanış Kontrolü) |
| `epic4-dagitim.md` | EPIC 4 (Kart 4.1-4.9) |
| `riskler.md` | Riskler ve Kontrol Noktaları |
| `capraz-kesen.md` | Çapraz Kesen İşler (ÇK.1-ÇK.4) |
| (CLAUDE.md) | Çalışma Kuralları (ajanlar için), metin aynen |

**İçerik kuralı:** metin birebir korunur. Yalnız şu değişiklikler yapılır:
1. Dizin içeren yollar §5'e göre yeniden yazılır. Dizinsiz dosya adları (`reward_core.py`, `secilen_ayar.py` ...) değişmez; yerleri §3'teki haritadan bulunur.
2. Girişteki "Esas metin" satırı yeni yol (`docs/tez/...`) ve D7 önceliğiyle güncellenir.
3. EPIC 1 okuma kılavuzundaki "`PILOT/` = `yüksek-tez/...`" ve "önerilen kök `rxlab/` (yalnız öneri)" cümleleri kesinleşen ağaca göre güncellenir.
4. Bölünmeyle boşa düşen konum atıfları dosya adına çevrilir: Kimlik Kuralı'ndaki "panonun sonunda" → `capraz-kesen.md`; 10. çalışma kuralındaki "aşağıdaki Riskler bölümü" → `docs/pano/riskler.md`.
5. README'nin başına parçaları ve CLAUDE.md'yi listeleyen bir "Dosyalar" bölümü, sonuna "Yol eşleme tablosu" bölümü eklenir. Çalışma Kuralları bölümü README'den çıkar.

## 5. Yol eşleme tablosu

| Panoda | Yeni yer |
|---|---|
| `PILOT/...` | `pilotlar/...` (tez donmuş; tezde `PILOT/` kalır) |
| `rxlab/{parse,arac,orkestrator,uretici,egitim}/*.py`, `rxlab/orkestrator/prompts/` | `src/rxlab/<aynı>/` |
| `rxlab/<x>/tests/` | `tests/<x>/` |
| `rxlab/kural/`, `rxlab/sema/` | `kural/`, `sema/` |
| `rxlab/veri/`, `data/<x>/` | `veri/`, `veri/<x>/` |
| `rxlab/altin/` | `veri/altin/` |
| `rxlab/kub/{pdf,txt}/` | `kaynak/kub/{pdf,txt}/` |
| `rxlab/kub/{taslak,onayli}/`, `rxlab/kub/{cakisma,sinif_etken,liste_200_300}.json` | `kural/kub/...` |
| `rxlab/kub/dogruluk.md`, `rxlab/orkestrator/sure_olcum.md`, `rxlab/egitim/{ortam.md,sft_rapor.json}` | `raporlar/{kub,orkestrator,egitim}/...` |
| `rxlab/kontrol/`, `docs/ip2_kapanis.md` | `raporlar/kontrol/` |
| `rxlab/ckpt/`, `deploy/models/` | `ckpt/` |
| `reward/<dosya>` (yalnız gerçek dosya yolları; `reward/length/zero_std/...` bir metrik listesidir, değişmez) | `src/rxlab/odul/<dosya>` |
| `distill/`, `hard_cases/` (`api_maliyet.json` hariç), `eval/` (test hariç), `baselines/`, `demo/` | `src/rxlab/{damitma,zor_vaka,degerlendirme,taban,demo}/` |
| `eval/test_*.py` | `tests/degerlendirme/` |
| `hard_cases/api_maliyet.json`, `deploy/*.md` | `raporlar/{zor_vaka,dagitim}/` |
| `deploy/*.sh` | `betikler/` |
| `demo/requirements.txt` | `pyproject.toml` içinde `demo` bağımlılık grubu |
| `runs/<x>/` | `kosular/<x>/` |
| `configs/` | `kosular/configs/` |
| `results/<x>` | `raporlar/<x>` |
| `tests/test_reward_*.py`, `tests/test_t{1,2,3}.py` | `tests/odul/` |
| `tests/test_merge_findings.py` | `tests/damitma/` |
| Kart 1.2 çıktılarındaki dizinsiz `tests/` (`rxlab/arac/tests/` kastediliyor) | `tests/arac/` |

## 6. Proje `CLAUDE.md`

Kısa tutulur:
1. Proje, tek paragraf (tez başlığı, omurga model, ajan akışı).
2. Belge önceliği (D7).
3. Ağaç haritası, `PILOT/` = `pilotlar/`, §3 alt paket haritası.
4. Çalışma kuralları 1-13 (panodan aynen).
5. Pano nasıl güncellenir: kart durumu ilgili epic dosyasında değişir, kanıt karta yazılır.
6. Komutlar: `uv sync`, `uv run pytest`, `uv run ruff check`, `uv run ruff format`.

## 7. Ortam ve repo dosyaları

- **uv** `~/.local/bin`'e kurulur. `.python-version` = `3.12`.
- **`pyproject.toml`:** `name = "rxlab"`, `requires-python = ">=3.12,<3.13"`, bağımlılık `jsonschema`, dev grubu `pytest` + `ruff`, `uv_build` backend (src düzeni), `[tool.pytest.ini_options] testpaths = ["tests"]`, `[tool.ruff] target-version = "py312"`.
- **`.gitignore`:** `.venv/`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.ruff_cache/`, `kaynak/*` (`kaynak/README.md` hariç), `ckpt/`, `kosular/*/adapter/` (LoRA ağırlıkları), `*.gguf`, `*.safetensors`, `*.bin`, `*.pt`, `wandb/`, `.env`, `.is-gunlugu/`, `.vscode/`, `.idea/`, `*.swp`, `.DS_Store`, `Thumbs.db`, `*:Zone.Identifier`.
- **`.gitattributes`:** `* text=auto eol=lf`; `*.docx *.pdf *.png *.gguf *.safetensors binary`; `pilotlar/** -text`.
- **`.editorconfig`:** UTF-8, LF, son satırda newline, sondaki boşluklar silinir; `*.py` 4 boşluk; `*.md` için sondaki boşluk silme kapalı.
- `src/rxlab/__init__.py` (yalnız docstring) ve `tests/test_paket.py` (paketin import edildiğini doğrulayan tek test).

## 8. Commit sırası

0. Bu tasarım belgesi.
1. **İçe aktarım:** tez, pano, drawio, brifing html/pdf ve `pilotlar/` kök dizinde, olduğu gibi + `.gitattributes`.
2. **Doküman düzeni** (yapısal): `git mv` ile `docs/tez/`, pano bölünmesi + yol eşleme, `CLAUDE.md`, `docs/kararlar.md`.
3. **Proje iskeleti:** pyproject, uv.lock, `.python-version`, `.gitignore`, `.editorconfig`, `src/rxlab/`, `tests/`, klasör README'leri, kök README.

## 9. Kabul kontrolleri

1. `pilotlar/`: 159 dosya, Windows kopyasıyla byte byte aynı (`diff -r`, CR yok sayılmadan).
2. Pano: bölme betiğinden bağımsız bir doğrulama betiği, orijinaldeki her `##` bölümünü parçalarda (ya da CLAUDE.md'de) aynı başlıklı bölümle satır satır karşılaştırır. Satır sayıları eşittir. Farklı her satır ya yalnız yol belirteçlerinde farklıdır ya da §4'teki 2-4. maddelerin listelenen satırlarındandır. Ayrıca orijinaldeki her `##`/`###` başlığı, parçalarda ya da CLAUDE.md'de tam bir kez geçer.
3. `docs/pano/` içinde eski biçim yol kalmaz: `rxlab/` yalnız `src/rxlab/` olarak; `PILOT/`, `data/`, `runs/`, `results/`, `reward/`, `deploy/` hiç geçmez.
4. `uv sync` başarılı; `uv run pytest` yeşil; `uv run ruff check` temiz.
5. `git check-ignore` `kaynak/x` ve `ckpt/x` için eşleşir, `kaynak/README.md` için eşleşmez. `git ls-files --eol` bizim dosyalarımızda `i/crlf` göstermez. `git log` içinde `Co-Authored-By`, `Claude-Session`, `Generated with` geçmez.

## 10. Kapsam dışı

- Tez kartlarının uygulanması (1.1 ...), ML yığını (ÇK.4), uzak depo.
- `pilotlar/` içeriğinin düzeltilmesi ya da yeniden adlandırılması.
- Tez metninde değişiklik.
