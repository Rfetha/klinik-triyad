# Proje İskeleti ve Doküman Düzeni: Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `klinik-triyad` reposunu spec'teki ağaca, doküman düzenine, git kurallarına ve hafif uv ortamına kavuşturmak (üç commit).

**Architecture:** Önce orijinaller olduğu gibi içe aktarılır (commit 1). Sonra tek seferlik bir Python betiği panoyu `## ` başlıklarına göre böler, yolları spec §5'e göre çevirir ve CLAUDE.md'yi üretir. Bölme betiğinden bağımsız bir doğrulama betiği sonucu orijinalle karşılaştırır (commit 2). En son uv ile `src/rxlab` paketi ve repo dosyaları kurulur (commit 3).

**Tech Stack:** git 2.43, Python 3.12.3 (stdlib), uv, pytest, ruff, jsonschema.

**Spec:** `docs/superpowers/specs/2026-11-12-proje-iskeleti-design.md`

## Global Constraints

- Repo kökü: `/home/ersoy/code/klinik-triyad`. Windows kaynağı: `W="/mnt/c/Users/Ferha/resources/yüksek-tez/klinik-triyad-prototip"`.
- Git kimliği: `Rfetha <36928188+Rfetha@users.noreply.github.com>` (global ayarlı). Yalnız yerel repo; push yok.
- Commit mesajlarında `Co-Authored-By`, `Claude-Session`, `Generated with` ya da oturum bağlantısı **yok** (global CLAUDE.md §12, pano kuralı 13).
- `pilotlar/` byte byte korunur: içeriği, adı ve satır sonu değişmez.
- Bizim yazdığımız bütün metin dosyaları UTF-8 + LF + son satırda newline.
- Tez metni (`tez_klinik_triyad_v0.md`) değişmez, yalnız taşınır.
- Python: `requires-python = ">=3.12,<3.13"`. Bağımlılık: `jsonschema`; dev: `pytest`, `ruff`. ML yığını eklenmez.
- Tek seferlik araçlar ve iş günlüğü `.is-gunlugu/` altında (git dışı, `.git/info/exclude` ile).
- Her task sonunda `.is-gunlugu/iskelet.txt` güncellenir (global CLAUDE.md §13).
- Bu plan ve spec güncellemesi Task 1'den önce ayrı bir commit'tir; task'lardaki `git status` beklentileri buna dayanır.

---

### Task 1: Orijinalleri içe aktar (commit 1)

**Files:**
- Create: `.gitattributes`
- Create (kopya): `klinik_triyad_brifing.html`, `klinik_triyad_brifing.pdf`, `pilotlar/` (159 dosya)
- Add (mevcut): `tez_klinik_triyad_v0.md`, `kanban_proje_plan_tr_rxlab_agent.md`, `klinik_triyad_plan.drawio`

**Interfaces:**
- Consumes: yok
- Produces: kök dizinde orijinal dosyalar; Task 2 bunları `git mv` ile taşır ve panoyu girdi olarak kullanır.

- [ ] **Step 1: WSL kopyalarının Windows ile aynı olduğunu doğrula**

```bash
cd /home/ersoy/code/klinik-triyad
W="/mnt/c/Users/Ferha/resources/yüksek-tez/klinik-triyad-prototip"
for f in tez_klinik_triyad_v0.md kanban_proje_plan_tr_rxlab_agent.md klinik_triyad_plan.drawio; do cmp "$f" "$W/$f" && echo "AYNI $f"; done
```

Expected: üç satır `AYNI ...`. Fark çıkarsa dur ve kullanıcıya sor.

- [ ] **Step 2: Brifing ve pilot arşivini kopyala**

```bash
cd /home/ersoy/code/klinik-triyad
W="/mnt/c/Users/Ferha/resources/yüksek-tez/klinik-triyad-prototip"
cp "$W/klinik_triyad_brifing.html" "$W/klinik_triyad_brifing.pdf" .
chmod 644 klinik_triyad_brifing.html klinik_triyad_brifing.pdf
rsync -a --no-perms --no-owner --no-group --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r "$W/pilotlar/" pilotlar/
```

- [ ] **Step 3: Kopyanın byte byte aynı olduğunu doğrula (spec §9 madde 1)**

```bash
cd /home/ersoy/code/klinik-triyad
W="/mnt/c/Users/Ferha/resources/yüksek-tez/klinik-triyad-prototip"
diff -r "$W/pilotlar" pilotlar && echo "pilotlar AYNI"
find pilotlar -type f | wc -l
cmp klinik_triyad_brifing.html "$W/klinik_triyad_brifing.html" && cmp klinik_triyad_brifing.pdf "$W/klinik_triyad_brifing.pdf" && echo "brifing AYNI"
```

Expected: `pilotlar AYNI`, `159`, `brifing AYNI`.

- [ ] **Step 4: `.gitattributes` yaz**

`/home/ersoy/code/klinik-triyad/.gitattributes`:

```
* text=auto eol=lf
*.docx binary
*.pdf binary
*.png binary
*.gguf binary
*.safetensors binary
pilotlar/** -text
```

- [ ] **Step 5: Stage et ve indeksi doğrula**

```bash
cd /home/ersoy/code/klinik-triyad
git add .gitattributes tez_klinik_triyad_v0.md kanban_proje_plan_tr_rxlab_agent.md klinik_triyad_plan.drawio klinik_triyad_brifing.html klinik_triyad_brifing.pdf pilotlar
git ls-files pilotlar | wc -l
git ls-files --eol pilotlar | grep -cE 'i/(crlf|mixed)'
git ls-files --eol -- ':!pilotlar' | grep -E 'i/(crlf|mixed)' || echo "pilotlar dışında CRLF yok"
git status --short | grep -v '^A ' || echo "yalnız eklenenler"
```

Expected: `159`, `94` (CR içeren dosyalar: tamamı CRLF ya da karışık), `pilotlar dışında CRLF yok`, `yalnız eklenenler`. (`.is-gunlugu/` exclude'da olduğu için görünmez.)

- [ ] **Step 6: Commit**

```bash
cd /home/ersoy/code/klinik-triyad
git commit -q -m "İçe aktar: tez v0, pano, plan diyagramı, brifing ve pilot arşivi (değişmeden)"
git log --oneline -1
```

- [ ] **Step 7: İş günlüğünü güncelle**

`.is-gunlugu/iskelet.txt` içinde `[ ] Commit 1 içe aktarım` → `[x] Commit 1 içe aktarım (<kısa hash>)`.

---

### Task 2: Doküman düzeni (commit 2)

**Files:**
- Create (araç, git dışı): `.is-gunlugu/pano_dogrula.py`, `.is-gunlugu/pano_bol.py`, `.is-gunlugu/pano_orijinal.md`
- Move: `tez_klinik_triyad_v0.md`, `klinik_triyad_plan.drawio`, `klinik_triyad_brifing.html`, `klinik_triyad_brifing.pdf` → `docs/tez/`
- Create (betik çıktısı): `docs/pano/{README,epic1-veri-araclar-sft,epic2-dogrulayicilar-grpo,epic3-damitma,epic4-dagitim,riskler,capraz-kesen}.md`, `CLAUDE.md`
- Create: `docs/kararlar.md`
- Delete: `kanban_proje_plan_tr_rxlab_agent.md`

**Interfaces:**
- Consumes: Task 1'in kök dizindeki dosyaları.
- Produces: `CLAUDE.md` (Task 3'teki README buna bağlantı verir), `docs/pano/README.md`, `docs/kararlar.md`.

- [ ] **Step 1: Orijinal panoyu araç girdisi olarak sakla**

```bash
cd /home/ersoy/code/klinik-triyad
cp kanban_proje_plan_tr_rxlab_agent.md .is-gunlugu/pano_orijinal.md
```

- [ ] **Step 2: Doğrulama betiğini yaz (önce test)**

`/home/ersoy/code/klinik-triyad/.is-gunlugu/pano_dogrula.py`:

````python
"""Bölünmüş panoyu orijinalle karşılaştırır; pano_bol.py'nin kurallarını kullanmaz.

Kullanım: python3 -I .is-gunlugu/pano_dogrula.py <orijinal_pano.md> <repo_koku>
Kontroller spec §9 madde 2 ve 3'tür. Fark listesi .is-gunlugu/pano_fark.txt'ye yazılır.
"""

import re
import sys
from pathlib import Path

# Why: yol belirteci = içinde '/' olan kesintisiz dizgi; backtick, boşluk ve tırnak sınırdır
YOL = re.compile(r"[\w.*{}<>…,~-]*/[\w./*{}<>…,~-]*")
# Spec §4 madde 2-4'te elle düzenlenen satırlar ve `demo/requirements.txt` satırı (orijinal satır no)
ELLE_SATIRLAR = {5, 16, 47, 107, 168, 1059}
YENI_BOLUMLER = {"## Dosyalar", "## Yol eşleme tablosu"}
ESKI_YOL = re.compile(
    r"(?<![\w/.-])(rxlab/|PILOT/|data/|runs/|results/|reward/(?!length)|deploy/|distill/"
    r"|hard_cases/|eval/|baselines/|configs/|demo/)|yüksek-tez"
)
IZINLI_ESKI_YOL = "tezdeki `PILOT/` kısaltması"
PANO_DOSYALARI = [
    "README.md",
    "epic1-veri-araclar-sft.md",
    "epic2-dogrulayicilar-grpo.md",
    "epic3-damitma.md",
    "epic4-dagitim.md",
    "riskler.md",
    "capraz-kesen.md",
]


def oku(yol):
    return list(enumerate(yol.read_text(encoding="utf-8").splitlines(), 1))


def bolumlere_ayir(satirlar):
    """[(no, metin)] listesini '## ' başlıklarına göre böler; ilk başlıktan öncesi '' anahtarında."""
    sonuc, anahtar = {"": []}, ""
    for no, satir in satirlar:
        if satir.startswith("## "):
            anahtar = satir
            assert anahtar not in sonuc, f"çift başlık: {anahtar}"
            sonuc[anahtar] = []
        sonuc[anahtar].append((no, satir))
    return sonuc


def sondaki_boslari_at(satirlar):
    while satirlar and not satirlar[-1][1].strip():
        satirlar = satirlar[:-1]
    return satirlar


def main():
    orijinal, kok = Path(sys.argv[1]), Path(sys.argv[2])
    pano = kok / "docs" / "pano"
    hatalar, farklar = [], []
    orj = bolumlere_ayir(oku(orijinal))

    parca = {}
    for ad in PANO_DOSYALARI:
        for baslik, satirlar in bolumlere_ayir(oku(pano / ad)).items():
            if baslik == "" and ad != "README.md":
                if sondaki_boslari_at(satirlar):
                    hatalar.append(f"{ad}: ilk başlıktan önce metin var")
                continue
            if baslik in YENI_BOLUMLER:
                continue
            if baslik in parca:
                hatalar.append(f"bölüm iki kez: {baslik}")
            parca[baslik] = (ad, satirlar)
    claude = bolumlere_ayir(oku(kok / "CLAUDE.md"))
    for baslik in orj:
        if baslik and baslik in claude:
            if baslik in parca:
                hatalar.append(f"bölüm iki kez: {baslik}")
            parca[baslik] = ("CLAUDE.md", claude[baslik])

    for baslik in parca:
        if baslik not in orj:
            hatalar.append(f"beklenmeyen bölüm: {baslik} ({parca[baslik][0]})")

    sayac = {"yol": 0, "elle": 0}
    for baslik, orj_satirlar in orj.items():
        etiket = baslik or "(giriş)"
        if baslik not in parca:
            hatalar.append(f"bölüm yok: {etiket}")
            continue
        ad, yeni_satirlar = parca[baslik]
        a, b = sondaki_boslari_at(orj_satirlar), sondaki_boslari_at(yeni_satirlar)
        if len(a) != len(b):
            hatalar.append(f"{etiket}: satır sayısı {len(a)} != {len(b)} ({ad})")
            continue
        for (no, eski), (_, yeni) in zip(a, b):
            if eski == yeni:
                continue
            if no in ELLE_SATIRLAR:
                tur = "elle"
            elif YOL.sub("<P>", eski) == YOL.sub("<P>", yeni):
                tur = "yol"
            else:
                tur = "HATA"
                hatalar.append(f"satır {no}: yol dışı fark ({ad})")
            sayac[tur] = sayac.get(tur, 0) + 1
            farklar.append(f"[{tur}] {no} ({ad})\n  - {eski}\n  + {yeni}")

    hedefler = [pano / ad for ad in PANO_DOSYALARI] + [kok / "CLAUDE.md"]
    tum_metin = [s for h in hedefler for _, s in oku(h)]
    basliklar = [s for _, s in oku(orijinal) if s.startswith(("## ", "### "))]
    for b in basliklar:
        adet = tum_metin.count(b)
        if adet != 1:
            hatalar.append(f"başlık {adet} kez: {b}")

    eski_yol_sayisi = 0
    for ad in PANO_DOSYALARI:
        for baslik, satirlar in bolumlere_ayir(oku(pano / ad)).items():
            if baslik == "## Yol eşleme tablosu":
                continue
            for no, satir in satirlar:
                if ESKI_YOL.search(satir) and IZINLI_ESKI_YOL not in satir:
                    eski_yol_sayisi += 1
                    hatalar.append(f"eski yol: {ad}:{no}: {satir.strip()[:100]}")

    (kok / ".is-gunlugu" / "pano_fark.txt").write_text("\n".join(farklar) + "\n", encoding="utf-8")
    print(f"bölüm: {len(orj) - sum(1 for b in orj if b not in parca)}/{len(orj)} eşleşti")
    print(f"değişen satır: yol {sayac['yol']}, elle {sayac['elle']}")
    print(f"başlık: {len(basliklar)} adet kontrol edildi")
    print(f"eski yol: {eski_yol_sayisi}")
    for h in hatalar:
        print("HATA:", h)
    print("SONUÇ:", "GEÇTİ" if not hatalar else f"KALDI ({len(hatalar)} hata)")
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()
````

- [ ] **Step 3: Doğrulamanın şu an kaldığını gör**

```bash
cd /home/ersoy/code/klinik-triyad
python3 -I .is-gunlugu/pano_dogrula.py .is-gunlugu/pano_orijinal.md .
```

Expected: `FileNotFoundError` (`docs/pano/README.md` yok), çıkış kodu ≠ 0.

- [ ] **Step 4: Bölme betiğini yaz**

`/home/ersoy/code/klinik-triyad/.is-gunlugu/pano_bol.py`:

````python
"""Panoyu docs/pano/ altına böler, yolları yeni ağaca çevirir ve CLAUDE.md'yi üretir.

Kullanım: python3 -I .is-gunlugu/pano_bol.py <orijinal_pano.md> <repo_koku>
Tek seferlik araç; spec: docs/superpowers/specs/2026-11-12-proje-iskeleti-design.md §4-§6.
"""

import re
import sys
from pathlib import Path

# Why: yol başı; öncesinde harf, '/', '.' ya da '-' varsa (ör. `pilotlar/kub/data/`) yol başı değildir
B = r"(?<![\w/.-])"

# Sıra önemli: özel kurallar genelden önce gelir (spec §5).
YOL_KURALLARI = [
    (B + r"rxlab/kub/(pdf|txt)/", r"kaynak/kub/\1/"),
    (B + r"rxlab/kub/dogruluk\.md", "raporlar/kub/dogruluk.md"),
    (B + r"rxlab/kub/", "kural/kub/"),
    (B + r"rxlab/orkestrator/sure_olcum\.md", "raporlar/orkestrator/sure_olcum.md"),
    (B + r"rxlab/egitim/(ortam\.md|sft_rapor\.json)", r"raporlar/egitim/\1"),
    (B + r"rxlab/(arac|orkestrator)/tests/", r"tests/\1/"),
    (B + r"rxlab/(parse|arac|orkestrator|uretici|egitim)/", r"src/rxlab/\1/"),
    (B + r"rxlab/(kural|sema|veri)/", r"\1/"),
    (B + r"rxlab/altin/", "veri/altin/"),
    (B + r"rxlab/kontrol/", "raporlar/kontrol/"),
    (B + r"rxlab/ckpt/", "ckpt/"),
    (B + r"PILOT/", "pilotlar/"),
    # Why: `reward/length/zero_std/clip/kl/loss` bir metrik listesidir, yol değildir
    (B + r"reward/(?=reward_|normalize|etiketler|config_odul)", "src/rxlab/odul/"),
    (B + r"distill/", "src/rxlab/damitma/"),
    (B + r"hard_cases/api_maliyet\.json", "raporlar/zor_vaka/api_maliyet.json"),
    (B + r"hard_cases/", "src/rxlab/zor_vaka/"),
    (B + r"eval/test_", "tests/degerlendirme/test_"),
    (B + r"eval/", "src/rxlab/degerlendirme/"),
    (B + r"baselines/", "src/rxlab/taban/"),
    (r"`demo/requirements\.txt`", "`pyproject.toml` `demo` grubu"),
    (B + r"demo/", "src/rxlab/demo/"),
    (B + r"deploy/models/", "ckpt/"),
    (B + r"deploy/(?=[\w-]+\.md)", "raporlar/dagitim/"),
    (B + r"deploy/", "betikler/"),
    (B + r"docs/ip2_kapanis\.md", "raporlar/kontrol/ip2_kapanis.md"),
    (B + r"tests/(test_(?:reward_|t[123]\.py))", r"tests/odul/\1"),
    (B + r"tests/(test_merge_findings)", r"tests/damitma/\1"),
    (B + r"data/", "veri/"),
    (B + r"runs/", "kosular/"),
    (B + r"results/", "raporlar/"),
    (B + r"configs/", "kosular/configs/"),
]

# Orijinal satır no -> (beklenen önek, yeni satır). Bu satırlara yol kuralı uygulanmaz.
TAM_SATIR = {
    107: (
        "- Yol notasyonu: `PILOT/`",
        "- Yol notasyonu: tezdeki `PILOT/` kısaltması = `pilotlar/`. Bütün yollar repo köküne "
        "görelidir. Ağaç ve `src/rxlab` alt paket haritası proje kökündeki `CLAUDE.md`'de; "
        "panonun ilk sürümündeki yolların karşılıkları `README.md` → Yol eşleme tablosunda.\n",
    ),
}

# (orijinal satır no, eski alt dizgi, yeni alt dizgi); yol kurallarından sonra uygulanır.
ALT_DIZGI = [
    (
        5,
        "Esas metin: `tez_klinik_triyad_v0.md` (tez §, P, R, K atıfları o metne aittir). "
        "Pano ile tez çelişirse **tez geçerlidir**; çelişkiyi karta not düş.",
        "Esas metin: `docs/tez/tez_klinik_triyad_v0.md` (tez §, P, R, K atıfları o metne aittir; "
        "tez donmuştur) ve sonraki kararlar için `docs/kararlar.md` (K46+). Pano bunlarla "
        "çelişirse **tez ve karar kaydı geçerlidir**; çelişkiyi karta not düş. Öncelik kuralının "
        "tamamı proje kökündeki `CLAUDE.md`'de.",
    ),
    (16, "(Epic'lere bağlı değil; panonun sonunda).", "(Epic'lere bağlı değil; `capraz-kesen.md`)."),
    (47, "(aşağıdaki Riskler bölümü)", "(`docs/pano/riskler.md`)"),
    (168, "ve `tests/`.", "ve `tests/arac/`."),
]

DOSYALAR = """## Dosyalar

| Dosya | İçerik |
|---|---|
| [`epic1-veri-araclar-sft.md`](epic1-veri-araclar-sft.md) | EPIC 1 / İP1: Kart 1.1-1.9 |
| [`epic2-dogrulayicilar-grpo.md`](epic2-dogrulayicilar-grpo.md) | EPIC 2 / İP2: Kart 2.1-2.14 ve pano-tez tutarsızlıkları |
| [`epic3-damitma.md`](epic3-damitma.md) | EPIC 3 / İP3: Kart 3.1-3.8 |
| [`epic4-dagitim.md`](epic4-dagitim.md) | EPIC 4 / İP4: Kart 4.1-4.9 |
| [`riskler.md`](riskler.md) | Riskler ve kontrol noktaları |
| [`capraz-kesen.md`](capraz-kesen.md) | Çapraz kesen işler: ÇK.1-ÇK.4 |
| [`../../CLAUDE.md`](../../CLAUDE.md) | Çalışma kuralları (ajanlar için), belge önceliği, ağaç ve alt paket haritası |

"""

YOL_ESLEME = """## Yol eşleme tablosu

Panonun ilk sürümündeki yolların yeni ağaçtaki karşılıkları. Pano metni bu tabloya göre güncellendi; dizinsiz dosya adlarının yeri `CLAUDE.md`'deki alt paket haritasındadır.

| Panonun ilk sürümünde | Yeni yer |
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
| `reward/<dosya>` | `src/rxlab/odul/<dosya>` |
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
| Kart 1.2'deki dizinsiz `tests/` | `tests/arac/` |
"""

CLAUDE_BAS = """# klinik-triyad · TR-RxLab-Agent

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
| `docs/` | `tez/`, `pano/`, `kararlar.md`, `superpowers/` (tasarım ve planlar) | evet |
| `pilotlar/` | pilot arşivi, **salt-okunur**: değiştirme, import etme; üretim kodu buradan uyarlanır | evet |

### `src/rxlab` alt paketleri

Alt paket, kartı başlayınca açılır.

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

"""

CLAUDE_SON = """## Pano nasıl güncellenir

- Kart durumu, ilgili `docs/pano/epic*.md` ya da `docs/pano/capraz-kesen.md` dosyasında kartın `Durum` satırında değişir.
- `[DONE]` yaparken DoD kanıtını (komut çıktısı, dosya yolu) karta yaz (kural 2).
- Epic özet tablosu, kapasite özeti ve kaynak haritası `docs/pano/README.md`'dedir.

## Komutlar

```bash
uv sync               # ortamı kur / güncelle
uv run pytest         # testler
uv run ruff check     # lint
uv run ruff format    # biçimlendirme
```

ML yığını (torch, transformers, TRL, vLLM) henüz ortamda yok; sürümler ÇK.4'te sabitlenir (Kart 1.4'ten önce).
"""


def yollari_cevir(satir):
    for desen, yeni in YOL_KURALLARI:
        satir = re.sub(desen, yeni, satir)
    return satir


def satirlari_donustur(satirlar):
    sonuc = []
    for no, satir in enumerate(satirlar, 1):
        if no in TAM_SATIR:
            onek, yeni = TAM_SATIR[no]
            assert satir.startswith(onek), (no, satir[:80])
            sonuc.append(yeni)
        else:
            sonuc.append(yollari_cevir(satir))
    for no, eski, yeni in ALT_DIZGI:
        assert sonuc[no - 1].count(eski) == 1, (no, eski)
        sonuc[no - 1] = sonuc[no - 1].replace(eski, yeni)
    return sonuc


def bolumlere_ayir(satirlar):
    """'## ' başlıklarına göre böler; ilk başlıktan önceki kısım '' anahtarındadır."""
    bolumler, anahtar = {"": []}, ""
    for satir in satirlar:
        if satir.startswith("## "):
            anahtar = satir.rstrip("\n")
            assert anahtar not in bolumler, anahtar
            bolumler[anahtar] = []
        bolumler[anahtar].append(satir)
    return bolumler


def main():
    orijinal, kok = Path(sys.argv[1]), Path(sys.argv[2])
    satirlar = orijinal.read_text(encoding="utf-8").splitlines(keepends=True)
    bolumler = bolumlere_ayir(satirlari_donustur(satirlar))
    kullanilan = set()

    def al(parca):
        eslesen = [k for k in bolumler if k and parca in k]
        assert len(eslesen) == 1, (parca, eslesen)
        kullanilan.add(eslesen[0])
        return "".join(bolumler[eslesen[0]])

    dosyalar = {
        "README.md": "".join(bolumler[""])
        + DOSYALAR
        + al("Durum Etiketleri")
        + al("Kimlik Kuralı")
        + al("Kart Şablonu")
        + al("Epic Özet Tablosu")
        + al("Epiclar Arası")
        + al("Saat ve Kapasite")
        + al("Kaynak Haritası")
        + YOL_ESLEME,
        "epic1-veri-araclar-sft.md": al("EPIC 1:"),
        "epic2-dogrulayicilar-grpo.md": al("EPIC 2:") + al("Pano ile tez arasındaki"),
        "epic3-damitma.md": al("EPIC 3:"),
        "epic4-dagitim.md": al("EPIC 4:"),
        "riskler.md": al("Riskler ve Kontrol"),
        "capraz-kesen.md": al("Çapraz Kesen"),
    }
    claude = CLAUDE_BAS + al("Çalışma Kuralları") + CLAUDE_SON
    eksik = set(bolumler) - {""} - kullanilan
    assert not eksik, eksik

    pano = kok / "docs" / "pano"
    pano.mkdir(parents=True, exist_ok=True)
    for ad, metin in dosyalar.items():
        (pano / ad).write_text(metin.rstrip("\n") + "\n", encoding="utf-8")
    (kok / "CLAUDE.md").write_text(claude.rstrip("\n") + "\n", encoding="utf-8")
    print(f"yazıldı: {len(dosyalar)} pano dosyası + CLAUDE.md")


if __name__ == "__main__":
    main()
````

- [ ] **Step 5: Tez paketini `docs/tez/` altına taşı**

```bash
cd /home/ersoy/code/klinik-triyad
mkdir -p docs/tez
git mv tez_klinik_triyad_v0.md klinik_triyad_plan.drawio klinik_triyad_brifing.html klinik_triyad_brifing.pdf docs/tez/
```

- [ ] **Step 6: Bölme betiğini çalıştır**

```bash
cd /home/ersoy/code/klinik-triyad
python3 -I .is-gunlugu/pano_bol.py .is-gunlugu/pano_orijinal.md .
ls docs/pano
```

Expected: `yazıldı: 7 pano dosyası + CLAUDE.md`; listede 7 dosya. `AssertionError` çıkarsa betikteki ilgili satır/dizgi orijinalle karşılaştırılıp düzeltilir, betik yeniden çalıştırılır.

- [ ] **Step 7: Doğrulamayı çalıştır (spec §9 madde 2 ve 3)**

```bash
cd /home/ersoy/code/klinik-triyad
python3 -I .is-gunlugu/pano_dogrula.py .is-gunlugu/pano_orijinal.md .
```

Expected:
```
bölüm: 16/16 eşleşti
değişen satır: yol <N>, elle 6
başlık: 60 adet kontrol edildi
eski yol: 0
SONUÇ: GEÇTİ
```
`HATA:` satırı varsa: hata bölme betiğindeyse betik düzeltilip Step 6'dan tekrarlanır; doğrulamanın kendisi yanlışsa nedeni iş günlüğüne yazılıp kullanıcıya sorulur.

- [ ] **Step 8: Fark listesini gözden geçir**

```bash
cd /home/ersoy/code/klinik-triyad
grep -c '^\[yol\]' .is-gunlugu/pano_fark.txt
grep -A2 '^\[elle\]' .is-gunlugu/pano_fark.txt
```

Expected: 6 `[elle]` kaydı (satır 5, 16, 47, 107, 168, 1059) ve her birinin `+` satırı Step 4'teki metinle aynı. `[yol]` kayıtlarından rastgele 10 tanesi okunur; her biri spec §5'teki bir satıra karşılık gelir.

- [ ] **Step 9: Karar kaydını yaz**

`/home/ersoy/code/klinik-triyad/docs/kararlar.md`:

```markdown
# Karar kaydı (K46+)

Tez önerisindeki K1-K45, `docs/tez/tez_klinik_triyad_v0.md` sonundaki "Karar kaydı" bölümündedir. Tez donmuş olduğu için sonraki kararlar burada, numara sırasıyla devam eder.

Biçim (tezdeki kayıtla aynı):

- **K46** (YYYY-AA-GG, kararı veren) Karar. Gerekçe. Etkilediği tez bölümü ya da kart (§…, Kart …).

## Kararlar

Henüz kayıt yok.
```

- [ ] **Step 10: Orijinal panoyu kaldır, stage et, durumu doğrula**

```bash
cd /home/ersoy/code/klinik-triyad
git rm -q kanban_proje_plan_tr_rxlab_agent.md
git add CLAUDE.md docs/pano docs/kararlar.md
git status --short
```

Expected: `docs/tez/` altındaki 4 dosya için `R` (rename), `kanban_proje_plan_tr_rxlab_agent.md` için `D`, `CLAUDE.md`, `docs/kararlar.md` ve 7 pano dosyası için `A`. Başka satır yok (plan ve spec önceki commit'te).

- [ ] **Step 11: Commit**

```bash
cd /home/ersoy/code/klinik-triyad
git commit -q -m "Doküman düzeni: tezi docs/tez'e taşı, panoyu epic başına böl, CLAUDE.md ve karar kaydını ekle

Pano yolları yeni ağaca çevrildi (eşleme: docs/pano/README.md, Yol eşleme tablosu).
Çalışma kuralları panodan CLAUDE.md'ye taşındı."
git log --oneline -1
```

- [ ] **Step 12: İş günlüğünü güncelle**

`.is-gunlugu/iskelet.txt`: `[x] Commit 2 doküman düzeni (<kısa hash>)`; doğrulama çıktısındaki `yol <N>` sayısını "DÜZELTİLENLER"in altına yaz.

---

### Task 3: Proje iskeleti (commit 3)

**Files:**
- Create: `pyproject.toml`, `uv.lock`, `.python-version` (uv üretir), `src/rxlab/__init__.py`
- Test: `tests/test_paket.py`
- Create: `.gitignore`, `.editorconfig`, `README.md`
- Create: `kaynak/README.md`, `kural/README.md`, `sema/README.md`, `veri/README.md`, `kosular/README.md`, `raporlar/README.md`, `betikler/README.md`

**Interfaces:**
- Consumes: `CLAUDE.md`, `docs/pano/README.md`, `docs/kararlar.md` (Task 2; README bağlantıları).
- Produces: kurulabilir `rxlab` paketi (`import rxlab`), `uv run pytest` / `uv run ruff check` komutları.

- [ ] **Step 1: uv'yi kur**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
~/.local/bin/uv --version
```

Expected: `uv <sürüm>`. (`~/.local/bin` zaten PATH'te; `claude` da orada.)

- [ ] **Step 2: Paket testini yaz**

`/home/ersoy/code/klinik-triyad/tests/test_paket.py`:

```python
import rxlab


def test_rxlab_kurulu_ortamda_import_edilir_ve_docstring_tasir():
    assert rxlab.__doc__
```

- [ ] **Step 3: uv ile kütüphane iskeletini üret**

```bash
cd /home/ersoy/code/klinik-triyad
uv init --lib --name rxlab --python 3.12 --vcs none --no-readme --author-from none
ls src/rxlab
```

Expected: `__init__.py  py.typed`; kökte `pyproject.toml` ve `.python-version` (`3.12`). `--author-from` bu uv sürümünde yoksa bu bayrak olmadan çalıştırılır ve `pyproject.toml`'daki `authors` satırı Step 6'da silinir.

- [ ] **Step 4: Testin kaldığını gör**

```bash
cd /home/ersoy/code/klinik-triyad
uv add --dev pytest ruff
uv run pytest -q
```

Expected: `FAILED tests/test_paket.py::test_rxlab_kurulu_ortamda_import_edilir_ve_docstring_tasir` (`assert None`), çünkü uv'nin ürettiği `__init__.py`'de docstring yok.

- [ ] **Step 5: Paket gövdesini yaz**

`/home/ersoy/code/klinik-triyad/src/rxlab/__init__.py` (uv'nin ürettiği `hello()` silinir):

```python
"""TR-RxLab-Agent: Türkçe akılcı ilaç ve laboratuvar güvenlik ajanı."""
```

```bash
cd /home/ersoy/code/klinik-triyad
rm src/rxlab/py.typed
```

- [ ] **Step 6: `pyproject.toml`'u son haline getir**

`[build-system]` bloğu uv'nin ürettiği gibi kalır. Geri kalan şu hale gelir (`uv add` satırlarının sürüm alt sınırlarını uv yazar):

```toml
[project]
name = "rxlab"
version = "0.1.0"
description = "TR-RxLab-Agent: Türkçe akılcı ilaç ve laboratuvar güvenlik ajanı (yüksek lisans tezi)"
readme = "README.md"
requires-python = ">=3.12,<3.13"
dependencies = []

[dependency-groups]
dev = [
    "pytest>=…",   # uv add'in yazdığı alt sınır
    "ruff>=…",     # uv add'in yazdığı alt sınır
]

[build-system]
# uv init'in ürettiği blok, değiştirilmez

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
target-version = "py312"
# Why: pilot betikleri salt-okunur arşivdir; lint/format dışında kalır
extend-exclude = ["pilotlar"]
```

Ardından çalışma bağımlılığı:

```bash
cd /home/ersoy/code/klinik-triyad
uv add jsonschema
grep -A3 '^dependencies' pyproject.toml
```

Expected: `dependencies = [ "jsonschema>=…" ]`.

- [ ] **Step 7: Testin geçtiğini ve lint'in temiz olduğunu gör (spec §9 madde 4)**

```bash
cd /home/ersoy/code/klinik-triyad
uv sync
uv run pytest -q
uv run ruff check
uv run ruff format --check
```

Expected: `1 passed`; `All checks passed!`; `2 files already formatted` (ya da format hatası yok).

- [ ] **Step 8: `.gitignore` yaz**

`/home/ersoy/code/klinik-triyad/.gitignore`:

```gitignore
# Python
.venv/
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/

# Git dışı kaynaklar ve modeller
kaynak/*
!kaynak/README.md
ckpt/
kosular/*/adapter/
*.gguf
*.safetensors
*.bin
*.pt
wandb/

# Gizli ve yerel
.env
.is-gunlugu/

# Editör ve işletim sistemi
.vscode/
.idea/
*.swp
.DS_Store
Thumbs.db
*:Zone.Identifier
```

- [ ] **Step 9: `.editorconfig` yaz**

`/home/ersoy/code/klinik-triyad/.editorconfig`:

```ini
root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true

[*.py]
indent_style = space
indent_size = 4

[*.md]
trim_trailing_whitespace = false

[pilotlar/**]
charset = unset
end_of_line = unset
insert_final_newline = unset
trim_trailing_whitespace = unset
```

- [ ] **Step 10: Kök README'yi yaz**

`/home/ersoy/code/klinik-triyad/README.md`:

````markdown
# klinik-triyad · TR-RxLab-Agent

Deterministik doğrulayıcılar, değişmezlik etiketli GRPO ve modüler çoklu öğretmen damıtması ile küçük dil modelinin Türkçe akılcı ilaç ve laboratuvar güvenlik ajanına dönüşümü (yüksek lisans tezi, Dokuz Eylül Üniversitesi).

## Kurulum

```bash
uv sync
uv run pytest
```

Python 3.12, paket yöneticisi [uv](https://docs.astral.sh/uv/). ML yığını henüz ortamda yok (pano ÇK.4).

## Belgeler

- Tez önerisi: [`docs/tez/tez_klinik_triyad_v0.md`](docs/tez/tez_klinik_triyad_v0.md)
- İş panosu: [`docs/pano/README.md`](docs/pano/README.md)
- Karar kaydı (K46+): [`docs/kararlar.md`](docs/kararlar.md)
- Çalışma kuralları, belge önceliği, ağaç ve alt paket haritası: [`CLAUDE.md`](CLAUDE.md)
````

- [ ] **Step 11: Klasör README'lerini yaz**

`/home/ersoy/code/klinik-triyad/kaynak/README.md`:

```markdown
# kaynak/

İndirilen ham kaynaklar. **Git dışıdır** (yalnız bu dosya izlenir); hepsi yeniden indirilebilir.

| Alt klasör | Kaynak | Kart |
|---|---|---|
| `kub/pdf/`, `kub/txt/` | TİTCK KÜB belgeleri ve çıkarılmış metinleri | 1.7 |
| `ilaclardb/` | TABİP ilaclardb (CC0, `ilac.json`) | 1.1 |
| `sut/` | SUT ve ekleri (EK-4/D'nin .doc aslı, EK-4/E, EK-4/A) | 1.1 |
| `eucast/` | EUCAST klinik sınır değer tabloları (tek sürüm, K40) | 1.1 |
| `ozarda/` | Özarda 2014 (CCLM) Türk referans aralıkları | 1.1 |
| `dergipark/` | DergiPark olgu sunumları (gerçek dil dilimi) | ÇK.1 |

Pilot indirme betikleri: `pilotlar/kub/scripts/indir.py`, `pilotlar/kub_genis/scripts/indir.py`, `pilotlar/dergipark/scripts/fetch_articles.py`. Üretim karşılıkları ilgili kartta `src/rxlab/parse/` altına gelir.
```

`/home/ersoy/code/klinik-triyad/kural/README.md`:

```markdown
# kural/

Ayrıştırıcıların ürettiği, sürüm tarihli JSON kural tabanları (`kural_surum_tarihi`, K31). Şemaları `sema/` altında.

- SUT EK-4/D, EK-4/E, EK-4/A; ilaç kimliği (marka → etken madde → ATC); Özarda; EUCAST; skor kılavuzu (Kart 1.1)
- `kub/taslak/`: büyük model KÜB taslakları; `kub/onayli/`: insan onaylı KÜB kuralları (Kart 1.7)
```

`/home/ersoy/code/klinik-triyad/sema/README.md`:

```markdown
# sema/

JSON Schema dosyaları (Kart 1.5): kural tabanları, 1. çağrının okuma JSON'u, araç çıktısı. `ornekler/`: şemadan geçmesi gereken örnek belgeler.
```

`/home/ersoy/code/klinik-triyad/veri/README.md`:

```markdown
# veri/

Üretilen veri setleri (jsonl): SFT, GRPO, test (ID, OOD, gerçek dil), damıtma izleri, kural kayması vakaları. `altin/`: İnsan Altın Standardı Tablosu (Kart 1.6).

Test bileşimi İP1'de sabitlenir ve sonradan değiştirilmez (çalışma kuralı 7).
```

`/home/ersoy/code/klinik-triyad/kosular/README.md`:

```markdown
# kosular/

Eğitim koşuları: koşu başına bir klasör (ör. `t1/`, `t2/`, `t2prime/`, `t3/`, `taban/`, `agent/`), içinde config ve değerlendirme çıktısı. `configs/`: koşu şablonları. `*/adapter/` (LoRA ağırlıkları) git dışıdır; checkpoint'ler `ckpt/` altındadır.
```

`/home/ersoy/code/klinik-triyad/raporlar/README.md`:

```markdown
# raporlar/

Kontrol noktası raporları (`kontrol/`), ölçümler (süre, gecikme, KÜB taslak doğruluğu) ve sonuç tabloları (RS1-RS3, metrikler; ham model çıktıları `raw/`).
```

`/home/ersoy/code/klinik-triyad/betikler/README.md`:

```markdown
# betikler/

Kabuk betikleri: `llama-server` başlatma (`start_server.sh`, Kart 4.1), GGUF dönüştürme. Python kodu burada değil, `src/rxlab/` altındadır.
```

- [ ] **Step 12: Git kurallarını doğrula (spec §9 madde 5)**

```bash
cd /home/ersoy/code/klinik-triyad
mkdir -p ckpt && touch kaynak/x ckpt/x
git check-ignore -v kaynak/x ckpt/x
git check-ignore kaynak/README.md || echo "kaynak/README.md izleniyor"
rm kaynak/x ckpt/x
git add -A
git status --short
git ls-files --eol -- ':!pilotlar' | grep -E 'i/(crlf|mixed)' || echo "pilotlar dışında CRLF yok"
```

Expected: iki `check-ignore` eşleşmesi; `kaynak/README.md izleniyor`; status'ta yalnız Task 3 dosyaları (`A`): `.editorconfig`, `.gitignore`, `.python-version`, `README.md`, `pyproject.toml`, `uv.lock`, `src/rxlab/__init__.py`, `tests/test_paket.py`, 7 klasör README'si. `.venv/` ve `.is-gunlugu/` görünmez. `pilotlar dışında CRLF yok`.

- [ ] **Step 13: Commit**

```bash
cd /home/ersoy/code/klinik-triyad
git commit -q -m "Proje iskeleti: uv ortamı, rxlab paketi, git kuralları ve klasör README'leri"
git log --oneline
```

- [ ] **Step 14: Son kabul (spec §9, hepsi bir arada)**

```bash
cd /home/ersoy/code/klinik-triyad
W="/mnt/c/Users/Ferha/resources/yüksek-tez/klinik-triyad-prototip"
diff -r "$W/pilotlar" pilotlar && echo "1 GEÇTİ"
python3 -I .is-gunlugu/pano_dogrula.py .is-gunlugu/pano_orijinal.md . | tail -1
uv run pytest -q | tail -1 && uv run ruff check
git log --format=%B | grep -iE 'co-authored-by|claude-session|generated with|claude\.ai/code' || echo "5 imza yok"
git status --short | wc -l
```

Expected: `1 GEÇTİ`; `SONUÇ: GEÇTİ`; `1 passed`; `All checks passed!`; `5 imza yok`; `0` (çalışma ağacı temiz).

- [ ] **Step 15: İş günlüğünü kapat**

`.is-gunlugu/iskelet.txt`: Commit 3 ve kabul kontrollerini `[x]` yap. Kullanıcıya `.is-gunlugu/` klasörünün (günlük + tek seferlik araçlar) silinip silinmeyeceğini sor (global CLAUDE.md §13).
