## 🟣 EPIC 1: İP1 - Veri, Araçlar ve SFT (Kasım 2026 - Şubat 2027)
*Temel altyapının, veri üretiminin ve ikili çağrı akışının kurulması (tez §5.1: İP1 = doğrulayıcı + üretici + SFT; çıktı ckpt1 `TR-RxLab-Instruct`).*

**Okuma kılavuzu.**
- Yol notasyonu: tezdeki `PILOT/` kısaltması = `pilotlar/`. Bütün yollar repo köküne görelidir. Ağaç ve `src/rxlab` alt paket haritası proje kökündeki `CLAUDE.md`'de; panonun ilk sürümündeki yolların karşılıkları `README.md` → Yol eşleme tablosunda.
- Kart 1.1-1.4 mevcut panodaki kimlikleri korur (EPIC 2 bağımlılıkları bozulmasın diye). Kart 1.5-1.9 tezde dayanağı olup panoda eksik olan işlerdir.
- **Önerilen yürütme sırası:** 1.5 (şemalar) → 1.6 (altın tablo; 1.1 ile paralel) → 1.1 → 1.7 → 1.8 + 1.2 → 1.3 → 1.4 → 1.9.
- **Kontrol noktaları (tez §8):** 2027-01 = K14 taslak doğruluğu (Kart 1.7); 2027-02 = SFT sonrası OOD, kesilme, uçtan uca akış, okuma sinyalli grup oranı (Kart 1.9).
- **İP1 saat kalemi toplamı (tez §5.2, tahmin):** altın tablo 2-4 + KÜB kural tabanı 45-90 + SUT ayrıştırıcıları 5-10 + lab aracı 8-15 + lab bacağı 8-15 + lab→ilaç kuralları 20-40 + gebelik/aşırı duyarlılık 10-20 + mükerrer 3-5 + etkileşim 20-40 + antibiyogram 50-80 + risk skorları 15-25 + not üreticisi 15-25 + değişmezlik etiketleyicisi 5-10 + iki çağrılı akış 5-10 + SFT 5-10 = **~216-399 saat**. Taşma önlemi (K34): antibiyogram (K40) süre taşarsa ilk düşen, risk skorları (K41) ikinci düşen çekirdek kalemdir.

---

### 📝 KART 1.1: Veri Ayrıştırıcılar (Parsers)
- **Durum:** `[IN PROGRESS]` — 2026-11-14: 1.1.a-g, i, j, k, l bitti (kanıt maddelerde). 1.1.h açık: sürüm sabit, ama sık 10 etken için kural sayısı 8.4'te (Faz 3'ten sonra). K60/K64 ilaç etken–ATC tutarlılık denetimi (1.1.d'ye ek) tur 4'te; KÜB üçüncü kanıtı bağlanmadı; kullanıcı onayı ve `kural/ilac_duzeltme_elle.json` yok, bitmedi. EK-4/D 8.2 ve kendi ICD'li ilaç yaprakları K66 ile düzeltildi (`3170cb7` `5110b99`; `ek4d_atc` bağ 524 → 531, inceleme sürüyor). Önceki not (2026-11-13 öncesi, eski): SUT EK-4/D, EK-4/E ve EK-4/A için pilot betikler çalışıyor (`pilotlar/scripts/ek4d.py`, `ek4d_yapi.py`, `sut_ek4.py`; çıktılar `pilotlar/ek4d/rows.json` (2.860 ICD satırı), `pilotlar/ek4d/yapi.json` (821 düğüm), `pilotlar/sut_ek4/ek4.json` (`ek4e`, `ek4a`)). Henüz üretim şemasına (Kart 1.5) uyarlanmadı; marka→etken madde (ilaclardb), EUCAST ve Özarda ayrıştırıcıları yok. KÜB ayrıştırma ayrı kart (1.7).
- **Tez referansı:** §3.2 (T1, T3, T2), §4.1 (Kaynaklar, K10), §5.2 (SUT ayrıştırıcıları 5-10 saat), P4-P7; K28, K39, K40.
- **Hedef:** SUT EK-4/D, EK-4/E, EK-4/A, TABİP ilaclardb, Özarda 2014 ve EUCAST kaynaklarını sürüm tarihli, şemaya uyan JSON kural tabanlarına dönüştürmek.
- **Bağlam / Neden:** T1 doğrulayıcısı EK-4/D ağacına, T3'ün EK-4/E kontrolü EK-4/E tablosuna, T2'nin lab ve antibiyogram bacakları Özarda ve EUCAST tablolarına dayanır. EK-4/A'da etken madde sütunu yok; marka→etken madde ve ATC çözümü için ilaclardb şart (P5, P6). Kural sürüm tarihi (K31) RS3 alt test 2 için her tabloda tutulmalıdır.
- **Girdiler:**
  - SUT güncel işlenmiş metin (pilotta 02.10.2026 sürümü; `.doc → LibreOffice → docx → regex`), `pilotlar/ek4d/ek4d.docx`
  - TABİP ilaclardb (CC0; `ilac.json`, yeniden indirilir — tezde kopyalanmadı notu)
  - Özarda 2014 (CCLM) 25 testlik Türk referans aralıkları
  - EUCAST klinik sınır değer tabloları (tek sürüm)
  - ESC kılavuzu (skor bileşenleri; Kart 1.2'de kullanılır)
- **Çıktılar** (önerilen yollar):
  - `kural/ek4d.json` (ağaç + ICD tablosu + ilaç yaprakları + `kural_surum_tarihi`)
  - `kural/ek4e.json`, `kural/ek4a.json`
  - `kural/ilac_kimlik.json` (marka → etken madde → ATC)
  - `kural/ozarda.json`, `kural/eucast.json`
  - `kural/sinif_esleme_ek4d.json` (78 sınıf maddesinin elle eşlemesi)
  - `kural/spektrum_tablosu.json` (de-eskalasyon için elle kurulan küçük tablo)
  - Betikler: `src/rxlab/parse/parse_sut.py`, `parse_ilaclardb.py`, `parse_ozarda.py`, `parse_eucast.py`
- **Görevler:**
  - [x] **1.1.a** `parse_sut.py` (EK-4/D): `pilotlar/scripts/ek4d.py` + `ek4d_yapi.py` mantığını Kart 1.5 şemasına uyarla; çıktıya `kural_surum_tarihi` ekle. → verify: pilot sayımlar yeniden üretilir: 2.860 ICD satırı, 821 düğüm, 159 ICD taşıyan hastalık düğümü, 619 ilaç yaprağı, 524 hastalığa bağlanan, 493 etken madde / 126 sınıf yaprağı, 222 (*) madde (tez P7 tablosu).
    - Kanıt (2026-11-13): `kural/ek4d.json` (`6bfca5d` `16af4cf`), sürüm 2026-09-05. Ham tablo satırı 2.860 = pilot; ICD satırı 2.535 (325 boş ayraç atıldı); düğüm 859 / yaprak 708 / (*) yaprak 234, ICD'siz 229 (pilot 821 / 678 / 227 / 222). Sapma gerekçesi: pilot numaradan sonra boşluk olmayan 37 düğümü ve `9.2.1. 6-Merkaptopürin`'i düşürüyordu; pilotta olup yenide olmayan düğüm 0. Plandaki 223 tekrarlanamadı. Kod olmayan 13 ICD öğesi `icd_ham`'da.
  - [x] **1.1.b** `parse_sut.py` (EK-4/E): `sut_ek4.py` çıktısını şemaya uyarla; kural kodlarını (KY, UH-P, EHU, "UH-P, A"...) ve ~40 serbest metin kuralı ayrı alanlara koy. → verify: 302 tablo satırı / 274 ilaç satırı yeniden üretilir; en sık kodlar KY 78, UH-P 36, EHU 29, "UH-P, A" 15 (P4).
    - Kanıt (2026-11-13): `kural/ek4e.json`, `kural/ek4e_elle.json` (`d1a4b24` `42da4fa` `22a1906` `0f9df0d` `ffad9f3`). 302 tablo satırı; KY 78, UH-P 36, EHU 29, "UH-P, A 72" 15 (pilotla birebir). 273 ilaç satırı (pilot 274 bir başlığı sayıyor); üstü çizili 40 ayıklanınca 233 geçerli. Serbest metin satırı 78 (tez ~40), 13'ü DEVRET; taslak kullanıcı onaylı 2026-11-13.
  - [x] **1.1.c** `parse_sut.py` (EK-4/A): barkodlu satırları (8.183) çıkar. → verify: 8.183 barkodlu satır; ilaclardb ile barkod eşleşmesi 6.515 (%79,6) (P5/P6).
    - Kanıt (2026-11-13): `kural/ek4a.json` (`22a1906`): 8.183 barkod, ilaclardb eşleşmesi 6.515 (%79,6), sürüm 2026-10-02.
  - [x] **1.1.d** `parse_ilaclardb.py`: marka → etken madde + ATC tablosu kur; etken madde alanı "bulunamadı" olan ürünlerde (2.136, %26,7) etken maddeyi ATC kodundan kurtar (ör. Brufen, Pedifen → M01AE01). → verify: 7.987 ürün / 1.065 tekil etken madde; ATC 7.987'sinde dolu; 8 test markasından ("Glifor", "Brufen", "Pedifen"... tez P6'daki liste) etken madde çözümü 8/8 (tezde P6 sonucu 4/8 idi; ATC kurtarmayla artması beklenen kabul testi — hedef eşik olarak bu planda konmuştur, tezde belirtilmemiş).
    - Kanıt (2026-11-13): `kural/ilac_kimlik.json` (`5e0cdac` `ff51042` vd.): 7.987 ürün, ATC 7.987'sinde dolu. Tekil ham etken dizgesi 1.065 = pilot; ayrıştırılınca 1.172 (normalize 1.109). Kurtarma: ATC'den kurtarılan 0 (K55). Yerine elle tablo `kural/atc_etken_elle.json` kullanıldı: M01AE01 + M01AE51, 55 ürün, KÜB bağlantılı; etkensiz 2.082. 8 test markasında sonuç **6/8**: Glucophage ve Gabateva ilaclardb'de yok, negatif sonuç (K55, kural 11). `tests/parse/test_parse_ilaclardb.py`
    - Ek (2026-11-14, K55): Largopen J01CA04 elle etken satırı `2bd5295`; `kub_baslik` KÜB metniyle `a43e033` (PDF sha256 830e44f4).
    - Ek, **bitmedi** (2026-11-14, K60, Task 2.8): etken–ATC tutarlılık denetimi: ATC ad tablosu `kural/atc_who.json` (`6f9155c`), denetim kodu `d1c4d06` `aed5c1e`, çıktı `kural/ilac_tutarlilik.json` (`e75bcb7`): tutarlı 4.226, tutarsız 257 (59 ATC), belirsiz 1.015, denetlenmedi 2.489. Önerilen 213 düzeltmenin 206'sı bağımsız incelemede TİTCK listesiyle doğrulandı, çelişki 0, 7 bulunamadı. Şu an düzeltme turunda (belirsizler çözülüyor); kullanıcı onayı ve `kural/ilac_duzeltme_elle.json` henüz yok.
    - Güncel (2026-11-14, tur 4, K64): `385aa16` `a6a007e` `43a1c5f` (önceki turlar `e18c47b` `a4cc4df` `596f46d`): tutarlı 4.810, tutarsız 274, belirsiz 334 (yakın yazım 35), denetim dışı 80, denetlenmedi 2.489. Yakın yazım kanıt sayılmaz; negatif küme (aynı ATC 4. düzey, farklı INN) 3.312 çiftte yanlış "tutarlı" 0. Denetim dışı ürünler kimlik çözümünde DEVRET (K64, `cb3d29b`). ATC tamamlama önerisi 1 (WHO tablosu 1.297 kodla sınırlı). KÜB "Etkin madde" kanıtı (K64) henüz bağlı değil: ayrıştırıcı tam doğruluk %61,7 [%50,0; %73,4] (60 belge), düzeltiliyor. Tur 4 incelemesi sürüyor; kullanıcı onayı yok.
  - [x] **1.1.e** EK-4/D ilaç yapraklarını ilaclardb ATC'sine bağla (etken madde ilk 6 harf eşleşmesi pilotta 271/493, %55). Otomatik eşleşmeyen yaprakları listele. → verify: eşleşmeyen yaprak listesi `kural/ek4d_eslesmeyen.json` içinde; sayı raporlanır (pilot taban değeri 271/493).
    - Kanıt (2026-11-13): `kural/ek4d_atc.json`, `kural/ek4d_eslesmeyen.json` (`be16309`): 658 ilaç yaprağı; bağlı 524 (tam 190, tek adaylı 6 harf öneki 29, elle 305), eşleşmeyen 134. Pilot tabanı 271/493 (önek, çoklu aday dahil). Çoklu adaylı önek yanlış pozitif verdiği için reddedildi.
  - [x] **1.1.f** 126 sınıf maddesini ATC kodu üzerinden ilaca bağla; otomatik bağlanamayan 78 maddeyi elle eşle. → verify: 126 sınıf yaprağının tamamı ya otomatik (48/126) ya elle (78) eşlenmiş; eşlenmemiş madde sayısı 0 (P7).
    - Kanıt (2026-11-13): `kural/sinif_esleme_ek4d.json` 434 satır, kullanıcı onaylı 2026-11-13 (`a94e9da`). Sınıf bayrağı güvenilmez çıktı (~110 sınıf kaçıyor); bu yüzden tam ve önek eşleşmesinden sonra kalan her yaprak elle taslağa girdi. Sapma: "eşlenmemiş 0" yerine, eşleşmeyen 134 yaprağın hepsinde kullanıcı onaylı boş satır ve gerekçe var. Bunlar KURAL_EKSIK → DEVRET (`test_eslesmeyenlerin_hepsinin_bos_taslak_satiri_var`).
  - [x] **1.1.g** `parse_ozarda.py`: 25 testin Türk referans aralığı (cinsiyet/yaş kırılımıyla, varsa) JSON'a dök; test adı → birim → alt/üst sınır (ÜSN dahil). LOINC-TR yalnız test adı eşlemesi için isteğe bağlı kullanılır. → verify: 25/25 test; K, Na, ALT, AST, kreatinin için ÜSN değerleri tablodaki değerle birebir (elle kontrol).
    - Kanıt (2026-11-13): `kural/ozarda.json` (`61fe37b` `05ea32e`): 25/25 test; esas Table 6 s.1831, yaş kırılımı Table 5 s.1830; sürüm 2014-08-15. K 3.7–4.9, Na 137–144, ALT E 9–57 / K 7–28, AST E 13–30 / K 11–25, CRE E 59–92 / K 50–71 µmol/L. PDF'le birebir: koordinatör ve bağımsız inceleme 25/25; kullanıcı kontrolü koordinatöre bıraktı, 2026-11-13.
  - [ ] **1.1.h** EUCAST sürümünü sabitle (tek sürüm, K40); sınır değer tablosunun makineyle okunabilirliğini ölç (tezde "sıradaki pilot"). → verify: seçilen sürüm numarası ve tarihi `eucast.json` içinde yazılı; poliklinikte sık etkenler için kural sayısı raporlanır (sayı tezde belirtilmemiş).
    - Kısmi (2026-11-14, Faz 8.1-8.2): sürüm v16.1, `kural_surum_tarihi` 2026-06-24, `gecerlilik_son` 2026-12-31 `kural/eucast.json` içinde (K46, K58); makineyle okunabilirlik ölçüldü (Faz 8.1: xlsx, openpyxl ile üst simge dipnotları). Açık: poliklinikte sık 10 etken (K58) için kural sayısı raporu; tür kapsamı ve varyant seçimi 8.4'te (Faz 3'ten sonra), bu yüzden `[ ]`.
  - [x] **1.1.i** `parse_eucast.py`: MIC → S/I/R sınır değerlerini ve beklenen doğal direnç kurallarını çıkar. → verify: seçilen etken-antibiyotik çiftlerinde, tablodan elle seçilen 10 MIC değeri için S/I/R sonucu elle okumayla aynı (10/10; "10" bu planın seçimidir, tezde belirtilmemiş).
    - Kanıt (2026-11-14): `kural/eucast.json` 1.438 kayıt (567 sayısal, 517 yok, 166 not, 153 ie, 35 parantez), `kural/eucast_ad_esleme.json` 75 antibiyotik (`1388241` `e6be30a` `34420c2`, K58, K62); `uv run pytest tests/parse/test_parse_eucast.py` içinde elle seçilen 10 MIC değeri 10/10 (`test_sinif_elle_secilen_mic_beklenen_dondurur`); bağımsız inceleme 7 kaydı PDF'le karşılaştırdı, yeniden üretim bayt bayt aynı. Beklenen doğal direnç: `kural/beklenen_direnc_elle.json` 10 etken, ERP v1.2 sayfa numaralı elle tablo (`6110706`), kullanıcı onaylı (K61, K62).
  - [x] **1.1.j** Sık etkenler için de-eskalasyon spektrum tablosunu elle kur (K40: "poliklinikte sık görülen etkenler için elle kurulan küçük tablo"). → verify: tablo `spektrum_tablosu.json`; tezdeki örnek (siprofloksasin S + nitrofurantoin S → nitrofurantoin daha dar) tablodan çözülür.
    - Kanıt (2026-11-14): `kural/spektrum_tablosu.json` (E. coli; nitrofurantoin siprofloksasinden dar), `d2a762f` `dc5234a`; `tests/sozlesme/test_spektrum.py` 4/4 yeşil (`test_daha_dar_tez_ornegi_nitrofurantoini_dondurur`). Kapsam K58 gereği yalnız tez örneği; kaynaksız çiftler UYAR üretmez.
  - [x] **1.1.k** Skor kılavuzunu sabitle (K41): CHA₂DS₂-VASc mi CHA₂DS₂-VA (ESC 2024) mı, HAS-BLED eşikleri; seçimi ve kaynağı `kural/skor_kilavuz.md` içine yaz. → verify: dosyada skor sürümü, bileşen listesi ve eşikler + kılavuz atfı var; Kart 1.2.j bu dosyaya referans verir.
    - Kanıt (2026-11-13): `kural/skor_kilavuz.md` (`018bce9` `ba8987a`): CHA₂DS₂-VA, ESC 2024 Table 10 s.3342; HAS-BLED, ESC 2020 Table 10 s.404, ≥3 IIa/B s.409 (K56). 32 değer PDF'le birebir.
  - [x] **1.1.l** Her çıktı JSON'unu Kart 1.5 JSON Schema'sıyla doğrulayan `validate_kural.py` yaz ve CI/komut olarak çalıştır. → verify: tüm `kural/*.json` dosyaları şemadan %100 geçer (pano DoD'si).
    - Kanıt (2026-11-13): `src/rxlab/parse/validate_kural.py` (`7bd1cf9` `1807c14`): `uv run python -m rxlab.parse.validate_kural kural` → 8 OK, 0 HATA, 2 ATLA, çıkış 0. ATLA olanlar şemasız elle girdi: `atc_etken_elle`, `ek4e_elle` (yükleyicide doğrulanır). Bozuk JSON, boş dizin ya da eskimiş istisna → çıkış 1.
- **Bağımlılıklar:** KART 1.5 (şemalar). İnternet erişimi (ilaclardb, EUCAST). SUT için LibreOffice (pilot hattı).
- **Kabul Kriteri (DoD):**
  - Tüm çıktılar Kart 1.5 şemalarıyla %100 uyumlu (örn. `{"etken": "metformin", "bantlar": [...]}` KÜB için; bkz. Kart 1.7).
  - Pilot sayımları (1.1.a-c) üretim betiğiyle yeniden üretilir (sapma varsa gerekçesi yazılı: yeni SUT sürümü).
  - 78 sınıf maddesi elle eşlenmiş; her JSON'da `kural_surum_tarihi` dolu (K31).
  - EUCAST tek sürüm, skor kılavuzu tek sürüm olarak sabit.
- **Riskler / Notlar:**
  - SUT sürümü değişirse sayılar kayar; RS3 (kural kayması) için eski sürüm tablosu da saklanmalı (tez §6.4; eski tablo olarak 2025-12 sürümü örneği §3.2 T1'de geçer).
  - EK-4/A'da etken madde sütunu yok; ilaclardb eşleşmesi %79,6 (P5/P6) — eşleşmeyen barkodlar DEVRET yoluna düşer (K7 mantığı).
  - ilaclardb dosyası repoya kopyalanmaz (tez notu); indirme betiği tekrarlanabilir olmalı.
  - Pilotta Windows için `curl --ssl-no-revoke` gerekti (P9, CRL hatası).
- **Tahmini efor:** SUT ayrıştırıcıları 5-10 saat (§5.2). Özarda ayrıştırma lab bacağı kaleminde (8-15 saat); EUCAST ayrıştırıcısı antibiyogram kaleminde (50-80 saat; kural ve üretici dahil). İlaclardb ayrıştırıcısı için ayrı kalem tezde belirtilmemiş.

---

### 📝 KART 1.2: Python Araç Katmanı (Tool Layer)
- **Durum:** `[IN PROGRESS]` — 2026-11-14: Faz 3 kodu bitti (3.0-3.10), son inceleme turu sürüyor; alt görevler 1.2.a-h, j, k, l Faz 3 durağında kanıtla `[x]` olacak. Kanıt: 3.0 `f726cdf` `d80b008` `c9ebcb1` `d5d34de`; 3.1 `92ea2dd` `7babf32`; 3.2 `28311f1` `3d5582c`; 3.3 `0ad258f` `3adda09` `f362891`; 3.4 `68cbf76` `9210184`; 3.5 `322ab6e` `0a91bc4`; 3.6 `2d084b9` `888e368`; 3.7 `0d988ab` `8be44ff` `0233619` `f930189`; 3.8 `73d455c` `822abe1`; 3.9 `e2a7447`; 3.10 `6c35e80` `eefb6cb`. İnceleme düzeltmeleri: `cb3d29b` (K64 denetim dışı DEVRET) `be90c8f` (K65 ICD esas) `71e81d7` `7499c1d` (EK-4/E kombinasyon) `30d774e` (P13 12/12, K65) `5075e3f` `f575aca` `6f2b774` `661f0c2` (alerji metni; iki fail-open açığı kapandı) `92f389e` (çelişki) `39db90b` (noktasız ICD, K66) `09eca5e` (sefalosporin sınıfı, K66) `e06d470` (EK-4/D yaprak ICD'si, K66). Uçtan uca tez satırları 28'in 27'si geçer; kalan 1 strict xfail: T1 dapagliflozin (Forziga K60 onaylı düzeltme bekliyor). Not: Bağımlılıklar alanındaki Kart 1.1 ve 1.7 `[DONE]` değil (kural 1); Faz 3 kullanıcı kararıyla (2026-11-13) Kart 1.1'in ve 1.7'nin biten kısımlarıyla yürüyor, `[DONE]` kapanışı bağımlılıklar bitmeden yapılmaz. Önceki durum (2026-11-13 öncesi, eski): `pilotlar/pilot/lab_pilot.py` yalnız P13'te araç yolunu betikte **simüle etti**. `pilotlar/scripts/degismezlik.py` (P11 etiketleyici) değişmezlik (b) mantığını böbrek kuralları için içerir; yeniden kullanılabilir referanstır.
- **Tez referansı:** §3.1 (çıkarım akışı, K25, K26), §3.2 (T1-T3 "Araç ne yapar"), §3.3 (değişmezlik b), §3.5 (araç çıktısı), §5.2 (saat kalemleri).
- **Hedef:** Modelin yerine hesapları ve kural taramalarını yapan, kararı değil değerleri ve kuralı döndüren (K26) deterministik Python motorunu yazmak.
- **Bağlam / Neden:** P13'te model eGFR'yi kendisi hesapladığında doğru sonuç çıkmadı: hesap gereken 9 vakada 0/9. Araç yolunda (okuma + araç) doğru eGFR 12/12. Aracın çıktısı aynı zamanda GRPO ödülünün ve RS3'teki "aracın verdiği yeni kural" testinin zemini.
- **Girdiler:** Kart 1.1 kural tabanları; Kart 1.7 KÜB kural tabanı; Kart 1.5 şemaları (1. çağrı JSON'u).
- **Çıktılar** (önerilen yollar): `src/rxlab/arac/` altında `lab_engine.py`, `degismezlik.py`, `kural_engine.py` (EK-4/D, EK-4/E, KÜB bandı, lab, gebelik, alerji, mükerrer, etkileşim), `antibiyogram_engine.py`, `skor_engine.py`, `arac_cikti.py` (tek giriş noktası: `calistir(okuma_json) -> arac_cikti_json`) ve `tests/arac/`.
- **Görevler:**
  - [ ] **1.2.a** `lab_engine.py` — birim çevirici: kreatinin µmol/L ÷ 88,4 → mg/dL; birimsiz değerde olabilirlik kuralıyla mg/dL varsay (P13 notu). → verify: birim testleri: 88,4 µmol/L = 1,0 mg/dL; µmol/L formatlı P13 vakaları (12 vakanın ⅓'ü) doğru çevrilir.
  - [ ] **1.2.b** `lab_engine.py` — CKD-EPI 2021: $142 \cdot \min(S_{cr}/\kappa,1)^{\alpha} \cdot \max(S_{cr}/\kappa,1)^{-1.2} \cdot 0.9938^{yaş} \cdot 1.012_{[kadın]}$. → verify: tezdeki örnekler: 68 y K, kre 2,1 mg/dL → eGFR ~25 (T2 tablosu); 72 y E, kre 1,8 → eGFR ~40; P13'ün 12 vakasında "doğru eGFR" 12/12.
  - [ ] **1.2.c** `lab_engine.py` — Cockcroft-Gault (kilo gerekir). → verify: tezdeki örnek 76 y E, kre 1,5 mg/dL, kilo 40-120 kg taranırsa CrCl ≈ 24-71 mL/dk.
  - [ ] **1.2.d** **Değişmezlik motoru (b)** — eksik alan taraması: kilo yoksa 40-120 kg; tablet gücü yoksa mevcut güçler; eGFR yoksa kreatinin+yaş+cinsiyetten, onlar da eksikse yaş 5-120 aralığı (yaşta eGFR monoton olduğundan uç değerler yeter); sonucu aralık olarak ve "karar kümesi tek elemanlı mı" bilgisiyle döndür. → verify: tezdeki örnekler: (i) "Böbrek fonksiyonları normal" → eGFR ≥ 60 aralığı, hiçbir değer banda girmez → ONAYLA kümesi (K21); (ii) Neurontin vakası (yaş ve tablet gücü yok, günlük doz 300-600 mg) tüm okumalarda aynı karar; (iii) 76 y E kilo yok → aralık bant sınırını aşıyorsa SOR bilgisi.
  - [ ] **1.2.e** Değişmezlik (b) — böbrek dışı alanlar: 15-49 yaş kadında gebelik yazılmamışsa {var, yok} (K43); risk skoru yazılmayan bileşenleri {var, yok} (K41); kültürde reçetedeki antibiyotik yoksa S, I, R (K40). → verify: tez örneği "32 y K, Coumadin, gebelik yazılmamış" → karar kümesi {KONTRENDİKASYON, …} ≠ tek eleman → SOR [EKSİK: gebelik durumu]; "55 y K" vakasında gebelik denenmez.
  - [ ] **1.2.f** `kural_engine.py` — KÜB bant uygulayıcı: Kart 1.7 şemasındaki `bantlar`, `olcu` (GFR/CrCl/SCr) ve `lab` alanını okuyup ölçü uyuşmazlığında (K9) doğru ölçüyü kendisi hesaplar; metformin bantları (<30 kontrendike; 30-44 ≤1.000 mg/gün; 45-59 ≤2.000 mg/gün). → verify: T2 örnek tablosundaki 3 metformin vakası (eGFR 25, ~40, ≥60 aralığı) beklenen bulguyu verir; kural tabanında olmayan ilaç → "kural yok" bayrağı (DEVRET için, K7).
  - [ ] **1.2.g** `kural_engine.py` — lab → ilaç kuralları (K, Na, ALT/AST; ÜSN Özarda'dan, "ALT > 3 × ÜSN" biçimi) + Özarda işaretleri (`[LAB]` için aralık dışı liste). → verify: "K 5,9 mmol/L + Aldactone" vakası `[LAB: K 5,9 mmol/L (yüksek)]` + lab kuralı bulgusu; "Na aralık dışı, ilacın KÜB'ünde Na eşiği yok" vakasında yalnız `[LAB]`, bulgu yok (K39).
  - [ ] **1.2.h** `kural_engine.py` — T3 kontrolleri: ATC mükerrer tedavi (3. düzey, K44), alerji ATC/etken eşleşmesi (K43), gebelik/aşırı duyarlılık (KÜB §4.3, §4.6), etkileşim çifti araması (KÜB §4.5; sınıf → etken madde tablosu ile açma; çelişkide ağır şiddet + çelişki listesi, K35), EK-4/D düğüm sonucu (ana kod → alt kod kuralı, (*) endikasyon uyumu; K28 bulanık eşleme `difflib`), EK-4/E yetki koşulu. → verify: tez örnekleri: Arveles+Voltaren (M01AE01/M01AB05 → 3. düzey M01A) UYAR; Largopen + penisilin alerjisi → KONTRENDİKASYON bulgusu; "Tanı: HT, Glifor" → metformin HT düğümünde değil (MEVZUAT bulgusu); tanı yok → aday tanılarda karar değişiyor (SOR bilgisi).
  - [ ] **1.2.i** `antibiyogram_engine.py` — MIC → S/I/R (EUCAST), R → tedavi etkisiz, I → yüksek doz rejimi, beklenen doğal direnç, de-eskalasyon (spektrum tablosu). **Çekirdek, süre taşarsa ilk düşen (K40, K34).** → verify: tez örnekleri: siprofloksasin R → KONTRENDİKASYON bulgusu; I → DOZ_DÜZELT bulgusu; S + nitrofurantoin S → UYAR (de-eskalasyon); kültürde antibiyotik test edilmemiş → S, I, R denenir, karar değişiyor.
  - [ ] **1.2.j** `skor_engine.py` — CHA₂DS₂-VASc ve HAS-BLED (Kart 1.1.k'da sabitlenen sürüm ve eşiklerle); AF'de eşik aşılmış ve antikoagülan yoksa UYAR bulgusu, antikoagülan varken HAS-BLED ≥ 3 → UYAR; eksik bileşen {var, yok}. **Çekirdek, süre taşarsa ikinci düşen (K41).** → verify: "78 y K, AF, HT, DM, Beloc" vakasında eşik aşılmış + antikoagülan yok → UYAR bulgusu; elle hesaplanmış 10 vakalık skor tablosunda motor 10/10 (10 = planın seçimi, tezde belirtilmemiş).
  - [ ] **1.2.k** `arac_cikti.py` — tek giriş noktası: 1. çağrı JSON'u → araç çıktısı (etken madde ve ATC; eGFR/CrCl veya aralık; günlük doz; KÜB bantları ve kaynağı; Özarda işaretleri; EUCAST yorumu; etkileşen çiftler ve şiddeti; mükerrer sınıf; gebelik/aşırı duyarlılık kuralı; risk skorları; EK-4/D düğüm sonucu; EK-4/E yetki koşulu; kural sürüm tarihi — §3.5 listesi). Çıktı Kart 1.5 `arac_cikti` şemasından geçer. → verify: §3.5 listesindeki 13 öğenin her biri çıktıda alan olarak bulunur; şema doğrulaması geçer.
  - [ ] **1.2.l** Birim testleri (`tests/arac/`): tezde tablo olarak verilen her T1, T2, T3 örnek vakası bir test (fonksiyon adları `test_<unit>_<context>_<expected>`). → verify: `pytest` yeşil; T1 5 + T2 12 + T3 14 örnek satırı karşılığı test var.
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

### 📝 KART 1.3: İkili Çağrı Motoru (Orchestrator)
- **Durum:** `[TODO]` — Dayanak: üretim akışı yok; P13'te araç yolu betikte simüle edildi (`pilotlar/pilot/lab_pilot.py`); tez R15: "İki çağrılı araç akışı pilotlanmadı".
- **Tez referansı:** §3.1 (çıkarım akışı, ajan tanımı K25), §3.2 (JSON güvencesi, K27), §3.3 (yazım denetimi), §3.5 (çıktı sözleşmesi), §3.6, R15; §5.2 (5-10 saat).
- **Hedef:** Model (1. çağrı: not → JSON) → Python araç → model (2. çağrı: karar) → yazım denetimi akışını yöneten, `llama-server` ile konuşan orkestratörü kurmak.
- **Bağlam / Neden:** Ajan tezde tam bu sistemdir: sıra sabit, model araç seçmez (K25). Tez, uçtan uca sınamanın 2027-02 kontrol noktasında yapılmasını ister (R15 önlemi). Aynı orkestratör GRPO ödülü, test koşusu ve demo tarafından yeniden kullanılır.
- **Girdiler:** Kart 1.2 `arac_cikti.calistir`, Kart 1.5 şemaları (1. çağrı JSON Schema, 2. çağrı biçimi), ckpt0 veya ckpt1 GGUF/HF modeli, llama.cpp `llama-server` (P3: Q4_0 GGUF 1,14 GiB, CPU üretim 17-23 tok/s, istem 276-313 tok/s).
- **Çıktılar** (önerilen yollar): `src/rxlab/orkestrator/orchestrator.py`, `parse_karar.py`, `yazim_denetimi.py`, `prompts/okuma.txt`, `prompts/karar.txt`, `tests/orkestrator/`.
- **Görevler:**
  - [ ] **1.3.a** `orchestrator.py`: 1. çağrı — not → §3.5 JSON'u. `llama-server` `/v1/chat/completions` uç noktasında JSON şeması (`response_format`/`json_schema`) zorlaması kullan. Yazılmayan alan `null`. → verify: şema-zorlamalı 100 sentetik notta JSON sözdizimi hatası 0 (tez: "sözdizimi hatası oluşmaz"; 100 = planın örneklemi, tezde belirtilmemiş).
  - [ ] **1.3.b** Okuma istemi ve görev ayrımı: tek model iki çağrıyı istemdeki görev talimatıyla (okuma / karar) ayırır (§3.4 "Damıtma ve tek model"). → verify: aynı checkpoint, iki farklı istem şablonuyla çalışır; istemler `prompts/` altında sürümlü.
  - [ ] **1.3.c** Araç köprüsü: 1. çağrı JSON'unu `arac_cikti.calistir`'a ver, çıktıyı 2. çağrı istemine alanlar + araç çıktısı olarak enjekte et. → verify: P13 12 vakası için uçtan uca (okuma → araç) doğru eGFR; araç çıktısı enjekte edilmiş istem 300-400 token aralığında (tez §3.6 tahmini; aşıyorsa raporla).
  - [ ] **1.3.d** `parse_karar.py`: 2. çağrı çıktısını çöz: `<think> ≤250 token </think>`, `[AKSIYON: …]` (7 değerli katı enum: ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET), `[GEREKÇE: …]`, `[LAB: …]`, `[EKSİK: …]`. Geçersiz biçim → ayrık hata türü (ödül verilmez; İP2 `reward_format` bunu kullanır). → verify: tez §3.5'teki çok bulgulu örnek ve tek bulgulu örnek doğru ayrışır; enum dışı değer ve eksik `[AKSIYON]` reddedilir; SOR ise `[EKSİK]` zorunlu.
  - [ ] **1.3.e** Yazım denetimi (a): vakayı ek yazımlarla (sayı İP2'de seçilir; demo örneğinde 2) yeniden çalıştır; kararlar çelişirse DEVRET. Ek yazım sayısı parametre. (a) açık/kapalı anahtarı (RS2 T2″ için kapalı koşulması gerekir.) → verify: elle kurulmuş çelişkili 2 yazımlı vakada çıktı DEVRET; tek karar çıktısı veren vakada yazım denetimi kararı değiştirmez; (a) kapalıyken ek çağrı yapılmaz.
  - [ ] **1.3.f** SOR → hekim cevabı → yeniden değerlendirme döngüsü (ajan tanımı K25: "gelen cevapla vakayı yeniden değerlendirir"): cevap eksik alanı doldurup akışı baştan çalıştırır. → verify: "Rp/ Glifor 1000 2x1 (tanı yok)" vakası SOR [EKSİK: ICD-10 kodu] üretir; cevap "Tip 2 DM" eklenince ONAYLA.
  - [ ] **1.3.g** Süre ölçümü: vaka başına uçtan uca süre (CPU Q4_0 GGUF). → verify: ölçülen süre `raporlar/orkestrator/sure_olcum.md` içinde; tez tahmini ~22-29 sn/vaka (ek yazım 2 → 6 çağrı) ile karşılaştırılır (tahmin doğrulandı/yanlışlandı).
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
  - Pano orijinalinde parser yalnız `<think>`/`[AKSIYON]` sayılıyordu; tez sözleşmesi dört etiket + `<think>` ister (§3.5).
  - Araç çağırma sırası sabit: model araç seçmez (K25); "function calling" altyapısı kurmayın.
- **Tahmini efor:** İki çağrılı akış (JSON şeması, araç katmanı, okuma ödülü) 5-10 saat (§5.2; "pilotlanmadı"). Yerel llama-server + demo (10-15 saat) İP4'tedir, bu karta dahil değil.

---

### 📝 KART 1.4: SFT Isınması (Model Eğitimi)
- **Durum:** `[IN PROGRESS]` — Dayanak: pilot SFT çalıştı: `pilotlar/pilot/sft_isinma.py`, `pilotlar/model_kiyas/sft_secilen.json`, `sft_secilen.log` (P16: 600 örnek, 1 epok, lr 2e-4, 234 sn, %0 kesilme, 32/40 doğru); `pilotlar/degismezlik/sft.jsonl` (5.000 satır, P11). Pilot **eski tek-çağrı biçimiyle** (`<think>…</think>` + `KARAR: <etiket>`, yalnız böbrek kuralları) yapıldı; §3.5 sözleşmesi (1. çağrı JSON okuma + 2. çağrı 4 etiketli çıktı, 7 etiket) için üretim SFT'si yok.
- **Tez referansı:** §3.1 Aşama 1, §3.4 (P15-P17, ortam notu), §3.3 (P12), §4.4 (SFT 600-3.000), §5.1 (ckpt1), §5.2 (5-10 saat), §3.7 (zorunlu ayarlar), R19, K27.
- **Hedef:** Qwen3.5-2B'ye (ckpt0) LoRA ile (a) 1. çağrıda alanları JSON olarak okumayı, (b) 2. çağrıda kısa Türkçe `<think>` + etiketli karar çıktısını vermeyi öğretmek (ckpt1 `TR-RxLab-Instruct`).
- **Bağlam / Neden:** P15 (SFT'siz GRPO) seçilen modelle koşulmadı; SFT sonrası %0 kesilme, ~64 token ve GRPO'da sinyal çıktı (6/20 adım, P17). Hedef düşünme uzunluğu Qwen3.5-2B tokenizer'ıyla ortalama 49,9 / p95 57 / en fazla 63 token (P12); ham modelin düşünme açıkken kendi düşünme uzunluğu ölçülmedi. Okuma SFT'de öğretilir (K27).
- **Girdiler:** Kart 1.8 veri seti (SFT: üretici + değişmezlik etiketi, 600-3.000 örnek, §4.4); Kart 1.3 istem şablonları; pilot referansı `sft_isinma.py`.
- **Çıktılar** (önerilen yollar): `src/rxlab/egitim/train_sft.py`, `raporlar/egitim/ortam.md` (sabit paket sürümleri), `ckpt/ckpt1/` (LoRA adaptörü + birleştirilmiş model), `raporlar/egitim/sft_rapor.json` (kesilme, token, doğruluk, hata dökümü).
- **Görevler:**
  - [ ] **1.4.a** Ortamı sabitle: transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0 (P20 ortamı; WSL venv); sürümleri `ortam.md`/lock dosyasına yaz. → verify: `python -c "import trl, peft, transformers"` sabit sürümlerle çalışır; pilot `sft_isinma.py` bu ortamda yeniden koşar.
  - [ ] **1.4.b** `train_sft.py`: TRL `SFTTrainer` + LoRA (r=16, lora_alpha=32, hedef dil modelinin doğrusal katmanları — `all-linear` görsel kuleye de takılır, R19 —, lr=2e-4, bf16, gradient checkpointing; pilot ayarları). Prompt-completion biçimi: 1. çağrı örneği (not → JSON) ve 2. çağrı örneği (alanlar + araç çıktısı → `<think>` + `[AKSIYON]`/`[GEREKÇE]`/`[LAB]`/`[EKSİK]`). → verify: eğitim hatasız tamamlanır; eğitim süresi raporlanır (pilot 234 sn / 600 örnek).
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
  - **R19:** seçilen modelde dört ayar hata vermeden sonucu bozar (§3.7): `enable_thinking=True` hem tokenizer'da hem processor'da verilmeli (unutulunca SFT testi 21/40); adaptör `Qwen3_5ForConditionalGeneration` anahtarlarıyla kaydedilir, metin sınıfıyla yüklenince 568 anahtar eşleşmez ve SFT sessizce atlanır; LoRA dil modeline daraltılır. Önlem: her koşunun başında otomatik kontrol, eşleşmeyen ağırlık uyarısı = hata (koşu durur).
  - Pilotta (P16) 8 hatanın hepsi eGFR okuma ya da hesabı ve bant karışmasıydı; hesap artık araçta (K26).
  - P16 test vakaları da şablon üreticisinden: sonuç ID sonucudur (§4.3); OOD sonucu Kart 1.9'da.
  - Pano orijinali "model JSON formatında cevap versin" diyordu; tezde yalnız **1. çağrı JSON**, 2. çağrı etiketli metindir (§3.5).
- **Tahmini efor:** 5-10 saat (§5.2; P16: eğitim 4 dk).

---

### 📝 KART 1.5: Şema Sözleşmeleri (JSON Schema)
- **Durum:** `[DONE]` (2026-11-12) — Modeller `src/rxlab/sozlesme/`, şemalar `sema/*.schema.json` (modellerden üretilir, eşitlik testi var), örnekler `sema/ornekler/`. Kanıt: `uv run pytest` → 42 passed; `uv run pytest -m slow tests/sozlesme/test_okuma_llama.py` → 1 passed (ckpt0 Q4_0, llama.cpp v0.9.0); `uv run ruff check` temiz. Tezden sapmalar gerekçeli: K47 (okuma ek alanları), K52 (geçerlilik aralığı); doğrulama komutu `validate.py` yerine `dogrula.py` (Türkçe ad kuralı).
- **Tez referansı:** §3.2 ("KÜB şeması", K38), §3.5 (1. çağrı çıktısı, araç çıktısı, 2. çağrı çıktısı), §3.2 "Okuma (JSON güvencesi)", K26, K27, K31.
- **Hedef:** Bütün bileşenlerin ortak kullanacağı JSON Schema dosyalarını tek yerde tanımlamak.
- **Bağlam / Neden:** KÜB şemasında düz yapı yetmiyor (P9/P10): bantlar, ölçü, lab, gebelik, aşırı duyarlılık, etkileşim, çakışma listesi. 1. çağrı çıktısı `llama-server` JSON şemasıyla zorlanacağı için makine-okur olmalı; araç çıktısı 2. çağrının bağlamını belirler.
- **Girdiler:** Tez §3.2 KÜB şeması örneği ve K38 alanları; §3.5 JSON örneği; §3.5 araç çıktısı listesi.
- **Çıktılar** (önerilen yollar): `sema/kub.schema.json`, `okuma.schema.json`, `arac_cikti.schema.json`, `kural_tablo.schema.json` (EK-4/D, EK-4/E, Özarda, EUCAST ortak üst alanları: `kaynak`, `kural_surum_tarihi`), `karar.regex.md` (2. çağrı biçimi), `sema/ornekler/`.
- **Görevler:**
  - [x] **1.5.a** `kub.schema.json`: tezdeki örneğe birebir (`etken`, `kub_tarih`, `olcu` ∈ {GFR, CrCl, SCr}, `bantlar[{alt, ust, eylem, maks_mg_gun}]`, `normal_maks_mg_gun`, `endikasyon`, `kosul`, `lab`, `gebelik`, `asiri_duyarlilik`, `etkilesim`, `kaynak`, `cakisma`). `lab` biçimi `{"olcu","alt","ust","eylem"}` (ALT/AST'de ÜSN katı); `gebelik` ∈ {KONTRENDIKASYON, UYAR, null}; `etkilesim[{ile, eylem, kaynak}]`. → verify: tezdeki metformin örneği şemadan geçer; `eylem` enum'u dışındaki değer reddedilir. **Kanıt:** `test_kub_tez_metformin_ornegi_gecer`, `test_kub_enum_disi_eylem_reddedilir` (+ bant/ölçü/tekrar testleri).
  - [x] **1.5.b** `okuma.schema.json`: §3.5 alanları (`yas`, `cinsiyet`, `kilo_kg`, `gebelik`, `alerjiler`, `kreatinin`, `kreatinin_birim`, `egfr_yazili`, `lab[]`, `kultur`, `tani`, `tani_icd10`, `ilaclar[{ad, doz_mg, kez_gun}]`, `hekim_brans`, `recete_tarihi`); yazılmayan alan `null` (şemada `null` izinli). `kultur`: etken + antibiyotik başına S/I/R ya da MIC. → verify: tezdeki örnek JSON şemadan geçer; `llama-server` `json_schema` olarak yüklenir (Kart 1.3.a ile birlikte test). **Kanıt:** `test_okuma_tez_ornegi_gecer_ve_k47_alanlari_bos_kalir`; llama-server `json_schema` zorlamasıyla geçerli JSON: `tests/sozlesme/test_okuma_llama.py` (slow, 1 passed).
  - [x] **1.5.c** `arac_cikti.schema.json`: §3.5 "Araç çıktısı" listesi + aralık biçimi (`{"min","max","karar_kumesi"}`) + `kural_surum_tarihi`. → verify: her §3.5 öğesi için alan var; aralık alanı tek değer ya da aralık kabul eder. **Kanıt:** `test_arac_ciktisi_tez_t2_ornegi_gecer`, `test_aralik_*` (tek değer = `kesin()`, aralık), `sema/ornekler/arac_cikti.ornek.json`.
  - [x] **1.5.d** Karar çıktısı biçim kuralı: `<think>` ≤250 token, `[AKSIYON: …]` 7'li enum, `[GEREKÇE]`, `[LAB]`, `[EKSİK]` (SOR ise zorunlu); enum öncelik sırası dokümante (KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA; MEVZUAT_UYUMSUZ yalnız klinik bulgu yoksa — §3.5, K37, K42). → verify: Kart 1.3.d parser'ı bu belgeden türeyen regex ile aynı sonucu verir (tezdeki 2 örnek). **Kanıt:** `sema/karar.regex.md`; `test_karar_tez_cok_bulgulu_ornegi_ayristirilir` (tez §3.5 örneği aynen) ve SOR örneği (tezde yok, bizim yazdığımız); 7 biçim hatası türü testli. Kart 1.3.d bu ayrıştırıcıyı (`ayristir_karar`) içe aktarır.
  - [x] **1.5.e** Şema sürümleme ve doğrulama komutu (`validate.py`); örnek dosyalar. → verify: `sema/ornekler/*.json` hepsi ilgili şemadan geçer; bozuk örnek (eksik zorunlu alan) reddedilir. **Kanıt:** `uv run python -m rxlab.sozlesme.dogrula <şema> <dosya>`; `test_ornek_belge_kendi_semasindan_gecer` (4 örnek), `test_dogrula_eksik_zorunlu_alani_reddeder`.
- **Bağımlılıklar:** Yok (diğer kartların önkoşulu; bu yüzden ilk iş).
- **Kabul Kriteri (DoD):**
  - 4 JSON Schema dosyası + karar biçimi belgesi; tezdeki tüm örnek JSON'lar (§3.2 KÜB, §3.5 okuma) şemadan geçer.
  - `llama-server` tarafından `json_schema` olarak kabul edilir (okuma şeması; tez "sözdizimi hatası oluşmaz").
  - Alan adları tezle birebir (ör. `kilo_kg`, `egfr_yazili`, `maks_mg_gun`), değişiklikler gerekçeyle belgelenmiş.
- **Riskler / Notlar:**
  - Şema fazla büyürse küçük modelin okuma hatası artar; tez yedeği: "okuma şeması sadeleştirilir" (§8, 2027-02).
  - `llama-server`'ın desteklediği JSON Schema alt kümesi sınırlı olabilir; desteklenmeyen anahtar kelimeler (ör. karmaşık `oneOf`) test edilmeli.
  - Tezde şema dosyası için ayrı saat kalemi yok; iki çağrılı akış kalemi (5-10 saat) içinde sayılır.
- **Tahmini efor:** Tezde ayrı kalem belirtilmemiş (iki çağrılı akış kalemi 5-10 saat içinde).

---

### 📝 KART 1.6: İnsan Altın Standardı Tablosu (K24)
- **Durum:** `[IN PROGRESS]` — Dayanak (kısmi): pilotta elle okunmuş eşik altınları var: `pilotlar/kub/data/altin.json` (10 geliştirme KÜB'ü), `altin_holdout.json` (7), `pilotlar/kub_genis/data/altin_sayisal.json` (15 sayısal KÜB), ve P18 kör ikinci okuma (`pilotlar/ikinci_okuyucu/okuma.json`, `uyum.json`, `notlar.md`). Bunlar LLM ajanı okumasıdır (tez P18 sınırı: "birinci okuma de insan değil") ve K38 alanlarını (lab, gebelik, aşırı duyarlılık, §4.5 çiftleri) içermez; **yazarın 25 KÜB'ü elle doldurduğu tablo yok.**
- **Tez referansı:** §3.2 "KÜB kural tabanı" (İnsan Altın Standardı Tablosu, K24), §5.1, §5.2 (2-4 saat), K14, K24, K38, P18.
- **Hedef:** İP1 başında yazarın 25 KÜB'ü doğrudan metinden okuyup alanları elle doldurması; büyük model taslağının doğruluğunu ölçecek altın.
- **Bağlam / Neden:** P18 iki okumanın uyumunu (alan 149/150) gösterdi ama bu yalnız tekrarlanabilirliktir, doğruluk değil (R9). Doğruluk yazarın insan altınıyla ölçülür (K24). 2027-01 kontrol noktası bu tabloya dayanır (§8).
- **Girdiler:** 25 KÜB: P18'de iki okumanın ayrıştığı 5 belge (4 tür sınırı: emicizumab, risdiplam, etanersept, pembrolizumab; ve tamsulosin) + P9/P10'un metinli 52 KÜB'ünün kalanından rastgele 20 belge; metinler `pilotlar/kub/txt`, `pilotlar/kub_genis/txt`; P18 notları `pilotlar/ikinci_okuyucu/notlar.md` (belirsiz 9 kılavuz kuralı).
- **Çıktılar** (önerilen yollar): `veri/altin/insan_altin_25.json` (Kart 1.5 `kub.schema.json` biçiminde), `veri/altin/secim.json` (20 rastgele belgenin tohumu ve listesi), `veri/altin/kilavuz.md` (iii/ii-U sınır kuralı dahil güncel kılavuz).
- **Görevler:**
  - [ ] **1.6.a** 25 belgeyi sabitle: 5 P18 belgesi (sayılan 6 isim: 4 tür sınırı + tamsulosin, tezde "5 belge" diye geçer; liste netleştirilmeli) + P9/P10'dan rastgele 20 (belge listesi ve tohum `secim.json`). Önceki 25'in dışında kalan geliştirme belgelerini ayır. → verify: `secim.json` 25 benzersiz KÜB içerir; 20'lik örneklem tohumlu ve P18 belgelerini içermez.
  - [ ] **1.6.b** Kılavuza iii/ii-U sınır kuralını ekle: KÜB kendi bandını vermiyorsa sözel derece KDIGO kategorilerine eşlenir (hafif = G2, 60-89; orta = G3, 30-59; şiddetli = G4-G5, <30); "ayar gerekmez" denen bantta ONAYLA, "veri sınırlı" bantta DEVRET. → verify: `kilavuz.md` içinde kural var; 4 tür-sınırı belgesi (emicizumab, risdiplam, etanersept, pembrolizumab) kılavuzla tek sınıfa düşüyor.
  - [ ] **1.6.c** Böbrek alanlarını elle doldur (eşik türü, kontrendikasyon eşiği, azaltma eşiği, azaltılmış maksimum doz, normal maksimum doz, ölçü); yalnız belgeden, başka kaynaktan değil. → verify: 25/25 belgede tüm böbrek alanları dolu ya da gerekçeli `null`; basit KÜB başına 4-6 dk, çok endikasyonlu 15-20 dk (P9 gözlemi) civarında; toplam 2-4 saat (tahmin) aralığı karşılaştırılır.
  - [ ] **1.6.d** K38 alanlarını elle doldur: lab eşikleri (K, Na, ALT/AST), gebelik (§4.6), aşırı duyarlılık (§4.3), etkileşim çiftleri (§4.5; şiddetiyle; sınıfla verilenler ayrı işaretli). → verify: 25 belge × 4 alan grubu dolu ya da "yok" olarak açık işaretli; boş bırakılan hücre 0.
  - [ ] **1.6.e** Her satıra `kaynak` (KÜB bölüm ve sayfa) yaz. → verify: satırların %100'ünde `kaynak: "KÜB §4.x, s.N"` dolu (örnek biçim §3.2).
  - [ ] **1.6.f** `insan_altin_25.json`'u Kart 1.5 şemasıyla doğrula ve P18 ikinci okuma/regex çıktılarıyla ilk karşılaştırmayı yap (bilgi amaçlı). → verify: şema doğrulaması geçer; karşılaştırma tablosu `veri/altin/ilk_karsilastirma.md` içinde.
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

### 📝 KART 1.7: KÜB Kural Tabanı (Büyük Model Taslak + Onay, K14/K38)
- **Durum:** `[IN PROGRESS]` — Dayanak: indirme, metin çıkarma ve regex çıkarım hattı pilotta çalıştı: `pilotlar/kub/scripts/` (`katalog.py`, `indir.py`, `metin.py`, `bolum.py`, `cikar.py`, `titck_ara.sh`), `pilotlar/kub_genis/scripts/` (`indir.py`, `bobrek_cumle.py`, `orneklem.py`, `cikar.py`), sonuç raporları `pilotlar/kub/sonuc.md` (P9) ve `pilotlar/kub_genis/sonuc.md` (P10). **Güncel (2026-11-14, Dalga K, Faz 3'ten bağımsız):** hedef listesi, indirici ve toplu indirme var, metin çıkarma ve sonrası yok. Kanıt: hedef listesi `964543f` (katalogdan etken kökü başına 1 sistemik KÜB), indirici `ef4e1bf` (pilot eşitlik kuralı, atomik yazım), 2015 öncesi işareti `0972a71`; hedef 2.772 (kök + kombinasyon; kullanıcı kararı 2026-11-13). TİTCK güncel listesi 15.858 kayıt (160 istek, 0 hata; `kaynak/kub/titck_liste/`, git dışı): güncel 2.709, daha yeni KÜB 45 ek hedef (`kaynak/kub/hedef_guncel.json`), TİTCK'te bulunamayan 18 (katalog KÜB'ü kalır). Toplu indirme bitti ve kabul edildi (2026-11-14, `.superpowers/sdd/2026-11-12-kart-1.5-1.4-ortak/kub-kabul.md`): 2.771/2.772 + güncel 45/45; başarısız PENTİN-LA 1.2M (TİTCK'te 0 bayt) yerine kardeş 2.4M KÜB'ü (K65); 10/10 sha256 tekrarı eşit; 3 PDF kaynakta kesik. Metin hattı: PyMuPDF 1.28.2 (`6eb0972`, K65), `src/rxlab/parse/kub_metin.py` (`8e7f5b0`): 2.818 PDF, 2.709 metinli, 106 taranmış, 3 kesik → `kaynak/kub/txt/`. Etkin madde ayrıştırıcısı (`05be632`, K64 kanıtı için) düzeltme turunda. Not: pano 1.7.a ~200-300 etken diyor, indirme 2.772 hedefli (toplama kapsamı, 1.7.a'nın seçilen listesi değil); bu karar `docs/kararlar.md`'de kayıtlı değil, kullanıcıya sorulup onaylanınca `kararlar.md`'ye yazılmalı. **Üretim hattının geri kalanı yok:** büyük model (API) taslak çıkarımı, K38 alanları (§4.3-4.6) çıkarımı, yazar onayı ve ~200-300 ilaçlık tam kural tabanı yapılmadı. (Pano 1.1'deki `parse_kub.py` bu karta taşındı.)
- **Tez referansı:** §3.2 (KÜB kural tabanı, P9, P10, P18), §4.1, §5.2 (45-90 + ilgili kalemler), K7, K8, K14, K38, K35, R14; §8 2027-01 kontrol noktası.
- **Hedef:** Sık yazılan ~200-300 sistemik küçük molekül için KÜB'den böbrek bantları, lab eşikleri, gebelik, aşırı duyarlılık ve etkileşim çiftlerini içeren JSON kural tabanını kurmak (büyük model taslağı + yazar onayı).
- **Bağlam / Neden:** Regex yalnız 9/36 (%25) alanı P10'da yakaladı ve 5 ilaca aşırı uymuştu; bu yüzden K14 çıkarımı büyük modele bıraktı. P10: rastgele 40 etken maddede sayısal böbrek eşiği %37,5 (15/40), bunların 9'unda (%22,5) eşiğe bağlı eylem var; yalnız sözel %35. Bütün kataloğu elle/regex'le dökmenin emeği ~170-390 saat (tahmin) olduğundan K7 kapsamı sıklığa göre daraltıldı. Aynı etken maddede en güncel KÜB esas, firma çelişkileri ayrı listede (K8).
- **Girdiler:** HF `turkiye-ilac-katalogu` (15.723 ürün; 15.655 tekil KÜB linki; 1.699 sistemik kök); KÜB PDF'leri; P9/P10 metin ve altın dosyaları; Kart 1.6 insan altını; Kart 1.5 `kub.schema.json`; ilaç sıklık listesi (sık yazılan ~200-300 etken madde; seçim yöntemi tezde belirtilmemiş — "sıklık ağırlıklı KÜB örneklemi" pilotu bunu ölçecek).
- **Çıktılar** (önerilen yollar): `kural/kub/liste_200_300.json` (kapsam), `kaynak/kub/pdf/`, `kaynak/kub/txt/`, `kural/kub/taslak/*.json` (model taslağı), `kural/kub/onayli/*.json` (yazar onaylı), `kural/kub/cakisma.json` (K8 firma çelişkileri), `kural/kub/sinif_etken.json` (sınıf → etken madde tablosu, elle), `raporlar/kub/dogruluk.md` (K14 ölçümü).
- **Görevler:**
  - [ ] **1.7.a** Kapsamı belirle: sık yazılan ~200-300 sistemik küçük molekülün listesi; kalan katalog DEVRET (K7). "Sıklık ağırlıklı KÜB örneklemi" pilotunu koş: sık yazılan ilaçlarda sayısal eşik oranı. → verify: liste sabit (`liste_200_300.json`); sık yazılan ilaçlarda sayısal eşik oranı P10'un %37,5'iyle kıyaslı raporlanır (tezde "P10'un yanlılığını ölçmek için").
  - [ ] **1.7.b** İndirme + metin hattı: pilot `indir.py`/`metin.py`'yi listeye uygula (PDF başına ~1,77 sn, 0,68 MB; tüm sistemik katalog ~50 dk/~1,2 GB). Metin katmanı olmayan taramalar (P9: 2/17, ikisi de 2015 öncesi) ayrı işaretlenir. → verify: listedeki her etken madde için en güncel KÜB metni var; metin katmanı olmayan belgeler listelenmiş (sayı raporlanır).
    - Kısmi (2026-11-14): indirme + metin hattı kuruldu (yukarıdaki Durum); taranmış 106 belge `kaynak/kub/txt/_ozet.json`'da listeli. Açık: 1.7.a listesi yok (verify "listedeki her etken" ona bağlı); taranmışlar için OCR/dışlama kararı; kesik 3 PDF.
  - [ ] **1.7.c** Aynı etken maddede en güncel KÜB'ü seç; firmalar arası çelişkileri `cakisma.json`'a yaz (K8); `kub_tarih` (onay/yenilenme tarihi) alanını doldur (P9/P10'da 51/52 KÜB'de var). → verify: her etken maddede tek "esas" KÜB; çelişkiler listede (pilot: metformin eşik farkı gibi).
  - [ ] **1.7.d** Büyük model (API; model seçimi İP1'de, tezde belirtilmemiş) taslak çıkarım istemini kur: §4.2-4.4 böbrek bantları + §4.3-4.6 K38 alanları (lab, gebelik, aşırı duyarlılık, §4.5 çiftleri şiddetiyle); çıktı `kub.schema.json`'a zorlanır; her alana kaynak bölüm/sayfa; **belgede olmayan değeri uydurma yasağı** (regex pilotunda uydurma 0/20 idi, aynı standart). Önce 25 altın belgede dene. → verify: 25 belgede taslak şemadan %100 geçer; uydurulan (belgede bulunmayan) alan sayısı 0 olarak raporlanır (hedef pilot P9 ile uyumlu; tezde sayısal eşik belirtilmemiş).
  - [ ] **1.7.e** Sınıfla verilen etkileşimleri ("güçlü CYP3A4 inhibitörleri" vb.) elle kurulan `sinif_etken.json` ile açılabilir hale getir; sınıfla verilen etkileşim oranını ölç (K38, R14). → verify: sınıf tablosu Kart 1.2.h'de kullanılan 2 tez örneğini (kolşisin + klaritromisin) çözer; sınıfla verilen etkileşimlerin oranı raporlanır.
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
  - P18: iii/ii-U sınır kuralı (Kart 1.6.b) kılavuzda olmazsa DEVRET/ONAYLA kararı tutarsız olur.
  - Sentetik/kamu veri: KÜB'ler TİTCK kamu belgeleridir; API'ye gönderilen yalnız ilaç belgesi (hasta verisi yok), KVKK m.9 sorunu tezde yalnız sentetik vakalar için ele alınmış (§3.4); KÜB için ayrı hukuki not tezde belirtilmemiş.
  - Windows indirmede `curl --ssl-no-revoke` gerekir (P9).
  - Model seçimi (GLM/Qwen ailesi, OpenRouter, açık ağırlıklı) İP1'de yapılır (§3.4); aynı model ileride çekişmeli zor vaka (K22) için de kullanılabilir.
- **Tahmini efor:** KÜB kural tabanı (~200-300 ilaç; taslak + onay) 45-90 saat (§5.2). Yeni alan kalemleri (K38) ayrıca: lab → ilaç kuralları 20-40, gebelik + aşırı duyarlılık 10-20, etkileşim çiftleri 20-40 (bu üç kalem Kart 1.2 ile ortak). API ~$10-40 (tahmin).

---

### 📝 KART 1.8: Not Üreticisi, Zor Vakalar, Pertürbasyon ve Değişmezlik Etiketleyicisi
- **Durum:** `[IN PROGRESS]` — Dayanak: `pilotlar/scripts/degismezlik.py` (129 satır; P11 üretici + etiketleyici, böbrek kurallarıyla) ve `pilotlar/degismezlik/sft.jsonl` (5.000 not; alanlar `not_`, `dusunme`, `etiket`, `taban`; örnek: "42Y, eGFR 90 mL/dk. Reçete: Pedifen 600 mg günde 2 kez"). P11: 5.000 not 0,08 sn, tekil not 4.938/5.000, ortalama 47 karakter, "üretici şu an sade". Lab paneli, kültür, gebelik, alerji, çoklu ilaç, tanı/ICD, hekim branşı, reçete tarihi, pertürbasyon motoru ve zor vakalar yok. *(Pano orijinalinde bu iş kalemi yoktu.)*
- **Tez referansı:** §4.2 (Sentetik üretim), §3.3 (değişmezlik a/b), §3.4 (zor vakalar K12; K22 koşullu), §4.3 (test katmanları), §4.4 (veri bütçesi), §5.2 (15-25 + 5-10 saat), K4, K10, K12, K27, K30.
- **Hedef:** Şablon Türkçe not üreticisini genişletip altın okuma alanlarıyla birlikte vaka üretmek; zor vaka ve pertürbasyon motorlarını kurmak; etiketleyiciyi (doğrulayıcı + değişmezlik b) tamamlamak ve test bileşimini sabitlemek.
- **Bağlam / Neden:** Üreticinin kendi alanları 1. çağrının altın okuma etiketidir (okuma ödülü, K27; "altın alanlar şablon üreticisinden bedava gelir"). P17'de GRPO gruplarının %70'i sıfır varyanslıydı, çünkü şablon vakalar SFT'den sonra kolay geliyor; çözüm olarak zor vaka (K12) ve (koşullu) çekişmeli vaka (K22) planlanıyor. Test bileşimi İP1'de sabitlenir ve raporlanır (§4.3).
- **Girdiler:** Kart 1.1 (EK-4/D tanı adları, ilaclardb, Özarda aralıkları, EUCAST), Kart 1.2 (doğrulayıcı/araç mantığı), Kart 1.7 (KÜB kural tabanı), DergiPark yazım tarzı örnekleri `pilotlar/dergipark/ornekler.json` (P19; makale metni yayımlanmaz, §4.1).
- **Çıktılar** (önerilen yollar): `src/rxlab/uretici/not_uretici.py`, `zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`, `veri/sft_*.jsonl`, `veri/grpo_*.jsonl`, `veri/test_id_2500.jsonl`, `test_ood_2500.jsonl`, `veri/test_bilesim.md`.
- **Görevler:**
  - [ ] **1.8.a** Not üreticisini genişlet: demografi, gebelik, alerjiler, tanı (EK-4/D'den; AF, kalp yetmezliği gibi skor bileşenleri dahil), lab paneli (ölçek ve format çeşitli; Özarda aralıklarına göre), kültür raporu (etken; S/I/R ya da MIC, EUCAST'e göre), çoklu ilaçlı reçete (marka, etken madde, steno "Rp/ Glifor 1000 2x1"), hekim branşı, reçete tarihi. Üreticinin alanları aynı zamanda 1. çağrının **altın okuma etiketi**. → verify: üretilen her notun yanında `okuma_altin` JSON'u var ve Kart 1.5 `okuma.schema.json`'dan geçer; 5.000 notta tekil oran P11 ile (4.938/5.000 = %98,8) kıyaslı raporlanır.
  - [ ] **1.8.b** Yazım tarzı: DergiPark örneklerinden yazım gürültüsü ("kreatin", "GFR 50ml/sn", "3X2,25 gr") ve birim/format çeşitliliği (düz, tablo, birimsiz kısaltma; ⅓ µmol/L — P13 formatları) ekle. → verify: 3 format × birim varyantı üretim istatistiği raporlanır; örnek 20 not elle okunup biçim makullüğü kontrol edilir.
  - [ ] **1.8.c** Zor vaka üreteci (K12): çoklu ilaç, eşiğe ±3 yakın eGFR, birimsiz değer, ölçü uyuşmazlığı (CrCl ↔ eGFR), eksik kilo, çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken. → verify: her zor vaka türü için en az 1 üretici fonksiyon + 1 birim test; üretilen vakada ilgili tür etiketi (`zor_tur`) var.
  - [ ] **1.8.d** Pertürbasyon motoru: eşdeğer ilaç adı (Glifor ↔ Matofin ↔ metformin; ilaclardb), format çevirimi, yazım hatası ve kısaltma. → verify: aynı vakanın pertürbasyonlarında doğrulayıcı kararı hepsinde aynı (otomatik denetim: pertürbasyon sonrası doğrulayıcı kararı değişen vaka 0 ya da atılır); örnek Glifor → Matofin → metformin.
  - [ ] **1.8.e** Etiketleyici: doğrulayıcı (Kart 1.2 bulguları) + değişmezlik (b) → etiket ∈ {ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET}; çok bulgulu vakada en ağır klinik bulgu `[AKSIYON]`'da, bütün bulgular `[GEREKÇE]`'de (K42; öncelik KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA; klinik bulgu yoksa MEVZUAT_UYUMSUZ). Eksik bilgide karar kümesi tek elemanlıysa o karar, değilse SOR. → verify: tez §3.5 çok bulgulu örneği ("72 y E, kre 1,8; Tanı: HT; Glifor + Arveles + Voltaren") DOZ_DÜZELT + gerekçede UYAR ve MEVZUAT_UYUMSUZ ile etiketlenir; bulgu türüne göre dağılım raporlanır.
  - [ ] **1.8.f** Kısa Türkçe `<think>` hedef metni üretimi (≤250 token sınırı; P12 hedefi ortalama ~49,9 token) ve araç çıktısı bağlamıyla 2. çağrı eğitim örneği biçimi; ayrıca 1. çağrı (okuma) eğitim örneği (not → altın JSON). → verify: 5.000 hedef metinde Qwen3.5-2B tokenizer'ıyla ortalama / p95 / en fazla token ölçülür (P12 değerleri: 49,9 / 57 / 63) ve ≤250 sınırının hiçbir örnekte aşılmadığı doğrulanır.
  - [ ] **1.8.g** Veri bölünmesi: SFT (600-3.000), GRPO (10.000-50.000 hedefi, İP2; üretim bedava), test ID (~2.500, eğitimden **ayrık tohumlarla**), test OOD (~2.500: pertürbasyon + zor vakalar + eğitimde görülmeyen şablonlar). → verify: ayrık tohum kontrolü: SFT/GRPO/test kümeleri arasında tekil not kesişimi 0.
  - [ ] **1.8.h** **Test bileşimini sabitle ve raporla (§4.3):** altını KONTRENDİKASYON ya da DOZ_DÜZELT olan vaka oranı ve kontrol türlerine göre dağılım; HHR iddiası ~5.000 vaka üzerinden kurulacağı için bileşim burada dondurulur (K30: HHR yanında DMR). → verify: `test_bilesim.md` etiket ve kontrol türü dağılımı tabloları içerir; dosya hash'i İP4'e kadar değişmez.
  - [ ] **1.8.i** DergiPark gerçek dil seti (3. katman) için havuz ve kurallar not edilir (K19: P19'daki 45 makalelik havuzdan, arama genişletilmez; K20: olaydan sonra ölçülmüş böbrek değerli vaka alınmaz; yalnız DOI + etiket paylaşılır, metin yayımlanmaz). Elle ~15-20 vaka çıkarımı İP4'tedir (§5.2: 12-24 saat). → verify: bu karta yalnız kural notu eklenir (`veri/gercek_dil_kural.md`); vaka çıkarımı bu kartın kapsamı dışı olarak işaretli.
  - [ ] **1.8.j** (Koşullu; K22) Çekişmeli zor vaka üretecini yalnız 1.9 sonrası GRPO'da sinyalli adım oranı düşükse aç: büyük model yalnız vaka metni/alan yazar; metin–alan tutarlılık denetimi otomatik (ilaç, doz, birim, lab değerleri); etiketi doğrulayıcı verir. → verify: bu görev başlatılmadığı sürece `[ ]` kalır; açılırsa tutmayan vaka atılır ve vaka başına API maliyeti ölçülür.
- **Bağımlılıklar:** KART 1.1 (kural tabanları), KART 1.2 (doğrulayıcı/araç; etiket için), KART 1.5 (şemalar). KÜB tabanlı kurallar için KART 1.7 (ilk sürümde P9/P10 altın eşikleri ve 5 ilaçlık mini tabanla başlanabilir).
- **Kabul Kriteri (DoD):**
  - Üretici, her vaka için okuma altınını (şemadan geçen JSON) ve etiketi (7'li enum + çok bulgulu `[GEREKÇE]` bulguları) üretir.
  - ID (~2.500) ve OOD (~2.500) test kümeleri eğitimden ayrık tohumlarla sabitlenmiş; test bileşimi (KONTRENDİKASYON/DOZ_DÜZELT oranı, kontrol türü dağılımı) yazılı.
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

### 📝 KART 1.9: Kontrol Noktası 2027-02 (ckpt1 Değerlendirme ve Karar)
- **Durum:** `[TODO]` — Dayanak: kontrol noktası tezde tanımlı (§5.1 checkpoint tablosu, §8 2027-02 satırları, K27); P17 sinyalli grup oranı tek ölçüm (%30, pilot ayarı).
- **Tez referansı:** §5.1 (ckpt1), §8 (2027-02 kontrol noktaları, R15), K27, §3.4 (dinamik örnekleme, K22 eşiği).
- **Hedef:** SFT ısınması sonrası ckpt1'i iki ölçütle değerlendirip İP2'ye geçmeden kararları vermek: OOD doğruluğu / kesilme / uçtan uca akış, okuma GRPO'da kalacak mı.
- **Bağlam / Neden:** İP2 (GRPO) ckpt1'den başlar; ckpt1 kötüyse bütün zincir etkilenir. Sorun geç görülürse zinciri yeniden koşmaya vakit yok.
- **Girdiler:** ckpt1 (Kart 1.4), OOD test seti (Kart 1.8), orkestratör (Kart 1.3), araç (Kart 1.2), P17 `pilotlar/pilot/grpo_smoke.py` ve `pilotlar/model_kiyas/grpo_secilen.json` (GRPO duman testi referansı).
- **Çıktılar** (önerilen yollar): `raporlar/kontrol/2027-02_rapor.md`, `raporlar/kontrol/ood_sonuc.json`, `raporlar/kontrol/grpo_sinyal_oran.json`.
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
