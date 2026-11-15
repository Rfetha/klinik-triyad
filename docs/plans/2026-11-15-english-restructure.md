# Tam İngilizce Yeniden Adlandırma Planı (K96, K97)

Karar: K97. Dosya ve klasör adları, modüller, Python adları, JSON anahtarları ve karar etiketleri İngilizce olur; belge içeriği Türkçe kalır. K89 (birleşik ilaç kimlik dosyası) aynı çalışmada, yeni adlarla biter.

## Yürütme sırası (tek çalışma, katman katman; her katman sonunda `uv run pytest` ve `uv run ruff check` temiz)

1. **Yarım işi devral.** Durdurulmuş K89 ajanının üç commit'i (`6f7833f`, `9739fe8`, `532fa13`) ve commit'siz çalışma ağacı (birleşik dosya, `taban.py`, şema) yeni adlara göre yeniden yazılır; Türkçe ara adlar (`ilac_ilaclardb_ham` vb.) İngilizceye çevrilir.
2. **Yapısal commit A: klasör ve dosya adları** (`git mv`): ağaç aşağıda. `kaynak/` ve `ckpt/` git dışıdır, düz `mv`; `sources/` içindeki betik yolları güncellenir. `pilots/` içeriği dokunulmadan.
3. **Yapısal commit B: modül ve Python adları** (alt paketler, dosya adları, sınıf, işlev, alan adı; tüm import ve testler).
4. **Davranışsal commit C: JSON anahtarları, karar etiketleri, çıktı biçimi** (`KONTRENDIKASYON` vb.), şemalar yeniden üretilir, örnekler, `validate`; eşleme tablosu `docs/thesis/mapping.md`. Karşılaştırma testi: eski ve yeni adlarla aynı vaka kümesinde aynı karar.
5. **K89 davranış commit'leri** (birleşik dosya `data/` altında, `taban`/`baseline` bunu okur; eski yolla `onaysiz_tutarsiz_mi` ve `denetim_disi_mi` birebir karşılaştırma testi).
6. **Belgeler:** CLAUDE.md harita ve atıfları, README'ler, pano, plan, günlük, kararlar; yollar ve adlar yeni haliyle.
7. Bağımsız inceleme (ayrı ajan): kalan Türkçe ad taraması (`grep`), atıf bütünlüğü, tam test.

## Hedef ağaç

```
scripts/ sources/ rules/(archive/) schemas/(examples/) data/(drug_identity... gold/) runs/ reports/ ckpt/ pilots/
docs/{thesis/, decisions.md, board/, plans/}   GLOSSARY.md
src/rxlab/{contracts, parsers, tools, verifier, orchestrator, generator, training, reward,
           hard_cases, distillation, evaluation, baseline, demo, selected_config.py}
tests/ (src/rxlab ile aynı yapı)
```

## Kurallar

- Donmuş tez metni (`thesis_klinik_triyad_v0.md`) içerik olarak değişmez; yalnız yol ve dosya adı.
- `pilots/` içeriği byte byte aynı kalır (içindeki Türkçe adlar dahil).
- Alt ajan `git stash`, `git reset --hard`, `git checkout -- .`, `git clean` kullanmaz; yalnız kendi yollarını stage eder; ajan imzası yok.
- Rakam, etiket eşlemesi ve alan adı uydurma yok: çevirilecek adlar tek tek eşleme tablosundan gelir.
- Açık: dosya ve alan adlarının tam İngilizce karşılıkları (örn. `ilac_kimlik_birlesik` → `drug_identity`) uygulama başında bir eşleme listesi olarak yazılır ve kullanıcıya AskUserQuestion ile onaylatılır.
