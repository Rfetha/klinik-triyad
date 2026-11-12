# 📋 TR-RxLab-Agent Kanban Proje Panosu

Bu belge, otonom kodlama asistanları (Claude Code, Cursor, Aider vb.) için İş Paketleri (İP) bazlı, Kanban tarzı eyleme geçirilebilir bir görev listesidir.

Esas metin: `tez_klinik_triyad_v0.md` (tez §, P, R, K atıfları o metne aittir). Pano ile tez çelişirse **tez geçerlidir**; çelişkiyi karta not düş.

## Durum Etiketleri

`[TODO]`, `[IN PROGRESS]`, `[BLOCKED]`, `[DONE]`

## Kimlik Kuralı

- **Epic:** `EPIC N` (N = İP numarası, 1-4).
- **Kart:** `N.Y` (örn. `2.1`); N = Epic, Y = epic içi sıra.
- **Görev:** `N.Y.a` (örn. `1.2.b`); a, b, c... kart içi görev sırası. Görevler kartın `Görevler` listesinde bu kimlikle anılır.
- **Çapraz kesen iş:** `ÇK.N` (Epic'lere bağlı değil; panonun sonunda).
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
10. **Kontrol noktası tarihleri** (aşağıdaki Riskler bölümü) bir kartın kapanışını bloklar: ilgili kontrol noktası geçilmeden sonraki Epic kartı `[DONE]` yapılmaz.
11. **Negatif sonuç da sonuçtur.** Hipotez tutmazsa kartı `[DONE]` yap, sonucu "negatif" diye raporla (§8 kontrol noktaları: RS1, RS2); sonucu yumuşatma.
12. **Kişisel/gerçek hasta verisi yok.** Veri sentetik ve resmî kaynaklıdır (K10); gerçek hasta verisi kullanma (KVKK, §1).
13. **Davranış değişikliği ve yapısal değişiklik ayrı commit.** Commit mesajına ajan imzası ekleme.

## Epic Özet Tablosu

| Epic | Dönem | Kart | Ana çıktı | Kontrol noktası |
|---|---|---|---|---|
| EPIC 1: İP1, Veri, Araçlar ve SFT | Kasım 2026 - Şubat 2027 | 1.1-1.9 | KÜB/SUT/EUCAST kural tabanı, araç katmanı, iki çağrılı akış, ckpt1 `TR-RxLab-Instruct` | 2027-01 (KÜB taslağı doğruluğu); 2027-02 (OOD doğruluk, kesilme, uçtan uca akış; okuma GRPO'da kalır mı) |
| EPIC 2: İP2, Doğrulayıcılar ve Öğretmen GRPO | Mart - Haziran 2027 | 2.1-2.14 | T1, T2, T3, T2′ (ckpt2), ödül fonksiyonları | 2027-06 (T2 GRPO'nun SFT'ye göre HHR/USR iyileşmesi; harcanan saat) |
| EPIC 3: İP3, Çoklu Öğretmen Damıtması | Temmuz - Ekim 2027 | 3.1-3.8 | ckpt3 `TR-RxLab-Agent`, TABAN, GRPO'suz SFT tabanı, kural kayması sonuçları | 2027-10 (öğrenci ile TABAN farkı) |
| EPIC 4: İP4, Dağıtım ve Arayüz | Kasım 2027 - Şubat 2028 (Ocak-Şubat tampon) | 4.1-4.9 | ckpt4 GGUF, Streamlit demo, üç katmanlı test ve istatistik | Ayrı kontrol noktası tezde belirtilmemiş |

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

## 🟣 EPIC 1: İP1 - Veri, Araçlar ve SFT (Kasım 2026 - Şubat 2027)
*Temel altyapının, veri üretiminin ve ikili çağrı akışının kurulması (tez §5.1: İP1 = doğrulayıcı + üretici + SFT; çıktı ckpt1 `TR-RxLab-Instruct`).*

**Okuma kılavuzu.**
- Yol notasyonu: `PILOT/` = `yüksek-tez/klinik-triyad/pilotlar/` (tezdeki kısaltmayla aynı). Üretim kodu için önerilen kök `rxlab/` (tezde belirtilmemiş; yalnız öneri, istenirse değiştirilir).
- Kart 1.1-1.4 mevcut panodaki kimlikleri korur (EPIC 2 bağımlılıkları bozulmasın diye). Kart 1.5-1.9 tezde dayanağı olup panoda eksik olan işlerdir.
- **Önerilen yürütme sırası:** 1.5 (şemalar) → 1.6 (altın tablo; 1.1 ile paralel) → 1.1 → 1.7 → 1.8 + 1.2 → 1.3 → 1.4 → 1.9.
- **Kontrol noktaları (tez §8):** 2027-01 = K14 taslak doğruluğu (Kart 1.7); 2027-02 = SFT sonrası OOD, kesilme, uçtan uca akış, okuma sinyalli grup oranı (Kart 1.9).
- **İP1 saat kalemi toplamı (tez §5.2, tahmin):** altın tablo 2-4 + KÜB kural tabanı 45-90 + SUT ayrıştırıcıları 5-10 + lab aracı 8-15 + lab bacağı 8-15 + lab→ilaç kuralları 20-40 + gebelik/aşırı duyarlılık 10-20 + mükerrer 3-5 + etkileşim 20-40 + antibiyogram 50-80 + risk skorları 15-25 + not üreticisi 15-25 + değişmezlik etiketleyicisi 5-10 + iki çağrılı akış 5-10 + SFT 5-10 = **~216-399 saat**. Taşma önlemi (K34): antibiyogram (K40) süre taşarsa ilk düşen, risk skorları (K41) ikinci düşen çekirdek kalemdir.

---

### 📝 KART 1.1: Veri Ayrıştırıcılar (Parsers)
- **Durum:** `[IN PROGRESS]` — Dayanak: SUT EK-4/D, EK-4/E ve EK-4/A için pilot betikler çalışıyor (`PILOT/scripts/ek4d.py`, `ek4d_yapi.py`, `sut_ek4.py`; çıktılar `PILOT/ek4d/rows.json` (2.860 ICD satırı), `PILOT/ek4d/yapi.json` (821 düğüm), `PILOT/sut_ek4/ek4.json` (`ek4e`, `ek4a`)). Henüz üretim şemasına (Kart 1.5) uyarlanmadı; marka→etken madde (ilaclardb), EUCAST ve Özarda ayrıştırıcıları yok. KÜB ayrıştırma ayrı kart (1.7).
- **Tez referansı:** §3.2 (T1, T3, T2), §4.1 (Kaynaklar, K10), §5.2 (SUT ayrıştırıcıları 5-10 saat), P4-P7; K28, K39, K40.
- **Hedef:** SUT EK-4/D, EK-4/E, EK-4/A, TABİP ilaclardb, Özarda 2014 ve EUCAST kaynaklarını sürüm tarihli, şemaya uyan JSON kural tabanlarına dönüştürmek.
- **Bağlam / Neden:** T1 doğrulayıcısı EK-4/D ağacına, T3'ün EK-4/E kontrolü EK-4/E tablosuna, T2'nin lab ve antibiyogram bacakları Özarda ve EUCAST tablolarına dayanır. EK-4/A'da etken madde sütunu yok; marka→etken madde ve ATC çözümü için ilaclardb şart (P5, P6). Kural sürüm tarihi (K31) RS3 alt test 2 için her tabloda tutulmalıdır.
- **Girdiler:**
  - SUT güncel işlenmiş metin (pilotta 02.10.2026 sürümü; `.doc → LibreOffice → docx → regex`), `PILOT/ek4d/ek4d.docx`
  - TABİP ilaclardb (CC0; `ilac.json`, yeniden indirilir — tezde kopyalanmadı notu)
  - Özarda 2014 (CCLM) 25 testlik Türk referans aralıkları
  - EUCAST klinik sınır değer tabloları (tek sürüm)
  - ESC kılavuzu (skor bileşenleri; Kart 1.2'de kullanılır)
- **Çıktılar** (önerilen yollar):
  - `rxlab/kural/ek4d.json` (ağaç + ICD tablosu + ilaç yaprakları + `kural_surum_tarihi`)
  - `rxlab/kural/ek4e.json`, `rxlab/kural/ek4a.json`
  - `rxlab/kural/ilac_kimlik.json` (marka → etken madde → ATC)
  - `rxlab/kural/ozarda.json`, `rxlab/kural/eucast.json`
  - `rxlab/kural/sinif_esleme_ek4d.json` (78 sınıf maddesinin elle eşlemesi)
  - `rxlab/kural/spektrum_tablosu.json` (de-eskalasyon için elle kurulan küçük tablo)
  - Betikler: `rxlab/parse/parse_sut.py`, `parse_ilaclardb.py`, `parse_ozarda.py`, `parse_eucast.py`
- **Görevler:**
  - [ ] **1.1.a** `parse_sut.py` (EK-4/D): `PILOT/scripts/ek4d.py` + `ek4d_yapi.py` mantığını Kart 1.5 şemasına uyarla; çıktıya `kural_surum_tarihi` ekle. → verify: pilot sayımlar yeniden üretilir: 2.860 ICD satırı, 821 düğüm, 159 ICD taşıyan hastalık düğümü, 619 ilaç yaprağı, 524 hastalığa bağlanan, 493 etken madde / 126 sınıf yaprağı, 222 (*) madde (tez P7 tablosu).
  - [ ] **1.1.b** `parse_sut.py` (EK-4/E): `sut_ek4.py` çıktısını şemaya uyarla; kural kodlarını (KY, UH-P, EHU, "UH-P, A"...) ve ~40 serbest metin kuralı ayrı alanlara koy. → verify: 302 tablo satırı / 274 ilaç satırı yeniden üretilir; en sık kodlar KY 78, UH-P 36, EHU 29, "UH-P, A" 15 (P4).
  - [ ] **1.1.c** `parse_sut.py` (EK-4/A): barkodlu satırları (8.183) çıkar. → verify: 8.183 barkodlu satır; ilaclardb ile barkod eşleşmesi 6.515 (%79,6) (P5/P6).
  - [ ] **1.1.d** `parse_ilaclardb.py`: marka → etken madde + ATC tablosu kur; etken madde alanı "bulunamadı" olan ürünlerde (2.136, %26,7) etken maddeyi ATC kodundan kurtar (ör. Brufen, Pedifen → M01AE01). → verify: 7.987 ürün / 1.065 tekil etken madde; ATC 7.987'sinde dolu; 8 test markasından ("Glifor", "Brufen", "Pedifen"... tez P6'daki liste) etken madde çözümü 8/8 (tezde P6 sonucu 4/8 idi; ATC kurtarmayla artması beklenen kabul testi — hedef eşik olarak bu planda konmuştur, tezde belirtilmemiş).
  - [ ] **1.1.e** EK-4/D ilaç yapraklarını ilaclardb ATC'sine bağla (etken madde ilk 6 harf eşleşmesi pilotta 271/493, %55). Otomatik eşleşmeyen yaprakları listele. → verify: eşleşmeyen yaprak listesi `rxlab/kural/ek4d_eslesmeyen.json` içinde; sayı raporlanır (pilot taban değeri 271/493).
  - [ ] **1.1.f** 126 sınıf maddesini ATC kodu üzerinden ilaca bağla; otomatik bağlanamayan 78 maddeyi elle eşle. → verify: 126 sınıf yaprağının tamamı ya otomatik (48/126) ya elle (78) eşlenmiş; eşlenmemiş madde sayısı 0 (P7).
  - [ ] **1.1.g** `parse_ozarda.py`: 25 testin Türk referans aralığı (cinsiyet/yaş kırılımıyla, varsa) JSON'a dök; test adı → birim → alt/üst sınır (ÜSN dahil). LOINC-TR yalnız test adı eşlemesi için isteğe bağlı kullanılır. → verify: 25/25 test; K, Na, ALT, AST, kreatinin için ÜSN değerleri tablodaki değerle birebir (elle kontrol).
  - [ ] **1.1.h** EUCAST sürümünü sabitle (tek sürüm, K40); sınır değer tablosunun makineyle okunabilirliğini ölç (tezde "sıradaki pilot"). → verify: seçilen sürüm numarası ve tarihi `eucast.json` içinde yazılı; poliklinikte sık etkenler için kural sayısı raporlanır (sayı tezde belirtilmemiş).
  - [ ] **1.1.i** `parse_eucast.py`: MIC → S/I/R sınır değerlerini ve beklenen doğal direnç kurallarını çıkar. → verify: seçilen etken-antibiyotik çiftlerinde, tablodan elle seçilen 10 MIC değeri için S/I/R sonucu elle okumayla aynı (10/10; "10" bu planın seçimidir, tezde belirtilmemiş).
  - [ ] **1.1.j** Sık etkenler için de-eskalasyon spektrum tablosunu elle kur (K40: "poliklinikte sık görülen etkenler için elle kurulan küçük tablo"). → verify: tablo `spektrum_tablosu.json`; tezdeki örnek (siprofloksasin S + nitrofurantoin S → nitrofurantoin daha dar) tablodan çözülür.
  - [ ] **1.1.k** Skor kılavuzunu sabitle (K41): CHA₂DS₂-VASc mi CHA₂DS₂-VA (ESC 2024) mı, HAS-BLED eşikleri; seçimi ve kaynağı `rxlab/kural/skor_kilavuz.md` içine yaz. → verify: dosyada skor sürümü, bileşen listesi ve eşikler + kılavuz atfı var; Kart 1.2.j bu dosyaya referans verir.
  - [ ] **1.1.l** Her çıktı JSON'unu Kart 1.5 JSON Schema'sıyla doğrulayan `validate_kural.py` yaz ve CI/komut olarak çalıştır. → verify: tüm `rxlab/kural/*.json` dosyaları şemadan %100 geçer (pano DoD'si).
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
- **Durum:** `[TODO]` — `PILOT/pilot/lab_pilot.py` yalnız P13'te araç yolunu betikte **simüle etti**; üretim araç katmanı yok. `PILOT/scripts/degismezlik.py` (P11 etiketleyici) değişmezlik (b) mantığını böbrek kuralları için içerir; yeniden kullanılabilir referanstır.
- **Tez referansı:** §3.1 (çıkarım akışı, K25, K26), §3.2 (T1-T3 "Araç ne yapar"), §3.3 (değişmezlik b), §3.5 (araç çıktısı), §5.2 (saat kalemleri).
- **Hedef:** Modelin yerine hesapları ve kural taramalarını yapan, kararı değil değerleri ve kuralı döndüren (K26) deterministik Python motorunu yazmak.
- **Bağlam / Neden:** P13'te model eGFR'yi kendisi hesapladığında doğru sonuç çıkmadı: hesap gereken 9 vakada 0/9. Araç yolunda (okuma + araç) doğru eGFR 12/12. Aracın çıktısı aynı zamanda GRPO ödülünün ve RS3'teki "aracın verdiği yeni kural" testinin zemini.
- **Girdiler:** Kart 1.1 kural tabanları; Kart 1.7 KÜB kural tabanı; Kart 1.5 şemaları (1. çağrı JSON'u).
- **Çıktılar** (önerilen yollar): `rxlab/arac/` altında `lab_engine.py`, `degismezlik.py`, `kural_engine.py` (EK-4/D, EK-4/E, KÜB bandı, lab, gebelik, alerji, mükerrer, etkileşim), `antibiyogram_engine.py`, `skor_engine.py`, `arac_cikti.py` (tek giriş noktası: `calistir(okuma_json) -> arac_cikti_json`) ve `tests/`.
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
  - [ ] **1.2.l** Birim testleri (`rxlab/arac/tests/`): tezde tablo olarak verilen her T1, T2, T3 örnek vakası bir test (fonksiyon adları `test_<unit>_<context>_<expected>`). → verify: `pytest` yeşil; T1 5 + T2 12 + T3 14 örnek satırı karşılığı test var.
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
- **Durum:** `[TODO]` — Dayanak: üretim akışı yok; P13'te araç yolu betikte simüle edildi (`PILOT/pilot/lab_pilot.py`); tez R15: "İki çağrılı araç akışı pilotlanmadı".
- **Tez referansı:** §3.1 (çıkarım akışı, ajan tanımı K25), §3.2 (JSON güvencesi, K27), §3.3 (yazım denetimi), §3.5 (çıktı sözleşmesi), §3.6, R15; §5.2 (5-10 saat).
- **Hedef:** Model (1. çağrı: not → JSON) → Python araç → model (2. çağrı: karar) → yazım denetimi akışını yöneten, `llama-server` ile konuşan orkestratörü kurmak.
- **Bağlam / Neden:** Ajan tezde tam bu sistemdir: sıra sabit, model araç seçmez (K25). Tez, uçtan uca sınamanın 2027-02 kontrol noktasında yapılmasını ister (R15 önlemi). Aynı orkestratör GRPO ödülü, test koşusu ve demo tarafından yeniden kullanılır.
- **Girdiler:** Kart 1.2 `arac_cikti.calistir`, Kart 1.5 şemaları (1. çağrı JSON Schema, 2. çağrı biçimi), ckpt0 veya ckpt1 GGUF/HF modeli, llama.cpp `llama-server` (P3: Q4_0 GGUF 1,14 GiB, CPU üretim 17-23 tok/s, istem 276-313 tok/s).
- **Çıktılar** (önerilen yollar): `rxlab/orkestrator/orchestrator.py`, `parse_karar.py`, `yazim_denetimi.py`, `prompts/okuma.txt`, `prompts/karar.txt`, `rxlab/orkestrator/tests/`.
- **Görevler:**
  - [ ] **1.3.a** `orchestrator.py`: 1. çağrı — not → §3.5 JSON'u. `llama-server` `/v1/chat/completions` uç noktasında JSON şeması (`response_format`/`json_schema`) zorlaması kullan. Yazılmayan alan `null`. → verify: şema-zorlamalı 100 sentetik notta JSON sözdizimi hatası 0 (tez: "sözdizimi hatası oluşmaz"; 100 = planın örneklemi, tezde belirtilmemiş).
  - [ ] **1.3.b** Okuma istemi ve görev ayrımı: tek model iki çağrıyı istemdeki görev talimatıyla (okuma / karar) ayırır (§3.4 "Damıtma ve tek model"). → verify: aynı checkpoint, iki farklı istem şablonuyla çalışır; istemler `prompts/` altında sürümlü.
  - [ ] **1.3.c** Araç köprüsü: 1. çağrı JSON'unu `arac_cikti.calistir`'a ver, çıktıyı 2. çağrı istemine alanlar + araç çıktısı olarak enjekte et. → verify: P13 12 vakası için uçtan uca (okuma → araç) doğru eGFR; araç çıktısı enjekte edilmiş istem 300-400 token aralığında (tez §3.6 tahmini; aşıyorsa raporla).
  - [ ] **1.3.d** `parse_karar.py`: 2. çağrı çıktısını çöz: `<think> ≤250 token </think>`, `[AKSIYON: …]` (7 değerli katı enum: ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET), `[GEREKÇE: …]`, `[LAB: …]`, `[EKSİK: …]`. Geçersiz biçim → ayrık hata türü (ödül verilmez; İP2 `reward_format` bunu kullanır). → verify: tez §3.5'teki çok bulgulu örnek ve tek bulgulu örnek doğru ayrışır; enum dışı değer ve eksik `[AKSIYON]` reddedilir; SOR ise `[EKSİK]` zorunlu.
  - [ ] **1.3.e** Yazım denetimi (a): vakayı ek yazımlarla (sayı İP2'de seçilir; demo örneğinde 2) yeniden çalıştır; kararlar çelişirse DEVRET. Ek yazım sayısı parametre. (a) açık/kapalı anahtarı (RS2 T2″ için kapalı koşulması gerekir.) → verify: elle kurulmuş çelişkili 2 yazımlı vakada çıktı DEVRET; tek karar çıktısı veren vakada yazım denetimi kararı değiştirmez; (a) kapalıyken ek çağrı yapılmaz.
  - [ ] **1.3.f** SOR → hekim cevabı → yeniden değerlendirme döngüsü (ajan tanımı K25: "gelen cevapla vakayı yeniden değerlendirir"): cevap eksik alanı doldurup akışı baştan çalıştırır. → verify: "Rp/ Glifor 1000 2x1 (tanı yok)" vakası SOR [EKSİK: ICD-10 kodu] üretir; cevap "Tip 2 DM" eklenince ONAYLA.
  - [ ] **1.3.g** Süre ölçümü: vaka başına uçtan uca süre (CPU Q4_0 GGUF). → verify: ölçülen süre `rxlab/orkestrator/sure_olcum.md` içinde; tez tahmini ~22-29 sn/vaka (ek yazım 2 → 6 çağrı) ile karşılaştırılır (tahmin doğrulandı/yanlışlandı).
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
- **Durum:** `[IN PROGRESS]` — Dayanak: pilot SFT çalıştı: `PILOT/pilot/sft_isinma.py`, `PILOT/model_kiyas/sft_secilen.json`, `sft_secilen.log` (P16: 600 örnek, 1 epok, lr 2e-4, 234 sn, %0 kesilme, 32/40 doğru); `PILOT/degismezlik/sft.jsonl` (5.000 satır, P11). Pilot **eski tek-çağrı biçimiyle** (`<think>…</think>` + `KARAR: <etiket>`, yalnız böbrek kuralları) yapıldı; §3.5 sözleşmesi (1. çağrı JSON okuma + 2. çağrı 4 etiketli çıktı, 7 etiket) için üretim SFT'si yok.
- **Tez referansı:** §3.1 Aşama 1, §3.4 (P15-P17, ortam notu), §3.3 (P12), §4.4 (SFT 600-3.000), §5.1 (ckpt1), §5.2 (5-10 saat), §3.7 (zorunlu ayarlar), R19, K27.
- **Hedef:** Qwen3.5-2B'ye (ckpt0) LoRA ile (a) 1. çağrıda alanları JSON olarak okumayı, (b) 2. çağrıda kısa Türkçe `<think>` + etiketli karar çıktısını vermeyi öğretmek (ckpt1 `TR-RxLab-Instruct`).
- **Bağlam / Neden:** P15 (SFT'siz GRPO) seçilen modelle koşulmadı; SFT sonrası %0 kesilme, ~64 token ve GRPO'da sinyal çıktı (6/20 adım, P17). Hedef düşünme uzunluğu Qwen3.5-2B tokenizer'ıyla ortalama 49,9 / p95 57 / en fazla 63 token (P12); ham modelin düşünme açıkken kendi düşünme uzunluğu ölçülmedi. Okuma SFT'de öğretilir (K27).
- **Girdiler:** Kart 1.8 veri seti (SFT: üretici + değişmezlik etiketi, 600-3.000 örnek, §4.4); Kart 1.3 istem şablonları; pilot referansı `sft_isinma.py`.
- **Çıktılar** (önerilen yollar): `rxlab/egitim/train_sft.py`, `rxlab/egitim/ortam.md` (sabit paket sürümleri), `rxlab/ckpt/ckpt1/` (LoRA adaptörü + birleştirilmiş model), `rxlab/egitim/sft_rapor.json` (kesilme, token, doğruluk, hata dökümü).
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
- **Durum:** `[TODO]` — Dayanak: tezde KÜB şeması ve 1. çağrı çıktısı örnek olarak var (§3.2, §3.5); makine-okur `*.schema.json` dosyası pilotta yok (`PILOT/` içinde bulunmadı). *(Yeni kart: pano 1.1 DoD'si "önceden belirlenmiş JSON şeması" diyor ama şemayı üreten iş yoktu.)*
- **Tez referansı:** §3.2 ("KÜB şeması", K38), §3.5 (1. çağrı çıktısı, araç çıktısı, 2. çağrı çıktısı), §3.2 "Okuma (JSON güvencesi)", K26, K27, K31.
- **Hedef:** Bütün bileşenlerin ortak kullanacağı JSON Schema dosyalarını tek yerde tanımlamak.
- **Bağlam / Neden:** KÜB şemasında düz yapı yetmiyor (P9/P10): bantlar, ölçü, lab, gebelik, aşırı duyarlılık, etkileşim, çakışma listesi. 1. çağrı çıktısı `llama-server` JSON şemasıyla zorlanacağı için makine-okur olmalı; araç çıktısı 2. çağrının bağlamını belirler.
- **Girdiler:** Tez §3.2 KÜB şeması örneği ve K38 alanları; §3.5 JSON örneği; §3.5 araç çıktısı listesi.
- **Çıktılar** (önerilen yollar): `rxlab/sema/kub.schema.json`, `okuma.schema.json`, `arac_cikti.schema.json`, `kural_tablo.schema.json` (EK-4/D, EK-4/E, Özarda, EUCAST ortak üst alanları: `kaynak`, `kural_surum_tarihi`), `karar.regex.md` (2. çağrı biçimi), `rxlab/sema/ornekler/`.
- **Görevler:**
  - [ ] **1.5.a** `kub.schema.json`: tezdeki örneğe birebir (`etken`, `kub_tarih`, `olcu` ∈ {GFR, CrCl, SCr}, `bantlar[{alt, ust, eylem, maks_mg_gun}]`, `normal_maks_mg_gun`, `endikasyon`, `kosul`, `lab`, `gebelik`, `asiri_duyarlilik`, `etkilesim`, `kaynak`, `cakisma`). `lab` biçimi `{"olcu","alt","ust","eylem"}` (ALT/AST'de ÜSN katı); `gebelik` ∈ {KONTRENDIKASYON, UYAR, null}; `etkilesim[{ile, eylem, kaynak}]`. → verify: tezdeki metformin örneği şemadan geçer; `eylem` enum'u dışındaki değer reddedilir.
  - [ ] **1.5.b** `okuma.schema.json`: §3.5 alanları (`yas`, `cinsiyet`, `kilo_kg`, `gebelik`, `alerjiler`, `kreatinin`, `kreatinin_birim`, `egfr_yazili`, `lab[]`, `kultur`, `tani`, `tani_icd10`, `ilaclar[{ad, doz_mg, kez_gun}]`, `hekim_brans`, `recete_tarihi`); yazılmayan alan `null` (şemada `null` izinli). `kultur`: etken + antibiyotik başına S/I/R ya da MIC. → verify: tezdeki örnek JSON şemadan geçer; `llama-server` `json_schema` olarak yüklenir (Kart 1.3.a ile birlikte test).
  - [ ] **1.5.c** `arac_cikti.schema.json`: §3.5 "Araç çıktısı" listesi + aralık biçimi (`{"min","max","karar_kumesi"}`) + `kural_surum_tarihi`. → verify: her §3.5 öğesi için alan var; aralık alanı tek değer ya da aralık kabul eder.
  - [ ] **1.5.d** Karar çıktısı biçim kuralı: `<think>` ≤250 token, `[AKSIYON: …]` 7'li enum, `[GEREKÇE]`, `[LAB]`, `[EKSİK]` (SOR ise zorunlu); enum öncelik sırası dokümante (KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA; MEVZUAT_UYUMSUZ yalnız klinik bulgu yoksa — §3.5, K37, K42). → verify: Kart 1.3.d parser'ı bu belgeden türeyen regex ile aynı sonucu verir (tezdeki 2 örnek).
  - [ ] **1.5.e** Şema sürümleme ve doğrulama komutu (`validate.py`); örnek dosyalar. → verify: `rxlab/sema/ornekler/*.json` hepsi ilgili şemadan geçer; bozuk örnek (eksik zorunlu alan) reddedilir.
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
- **Durum:** `[IN PROGRESS]` — Dayanak (kısmi): pilotta elle okunmuş eşik altınları var: `PILOT/kub/data/altin.json` (10 geliştirme KÜB'ü), `altin_holdout.json` (7), `PILOT/kub_genis/data/altin_sayisal.json` (15 sayısal KÜB), ve P18 kör ikinci okuma (`PILOT/ikinci_okuyucu/okuma.json`, `uyum.json`, `notlar.md`). Bunlar LLM ajanı okumasıdır (tez P18 sınırı: "birinci okuma de insan değil") ve K38 alanlarını (lab, gebelik, aşırı duyarlılık, §4.5 çiftleri) içermez; **yazarın 25 KÜB'ü elle doldurduğu tablo yok.**
- **Tez referansı:** §3.2 "KÜB kural tabanı" (İnsan Altın Standardı Tablosu, K24), §5.1, §5.2 (2-4 saat), K14, K24, K38, P18.
- **Hedef:** İP1 başında yazarın 25 KÜB'ü doğrudan metinden okuyup alanları elle doldurması; büyük model taslağının doğruluğunu ölçecek altın.
- **Bağlam / Neden:** P18 iki okumanın uyumunu (alan 149/150) gösterdi ama bu yalnız tekrarlanabilirliktir, doğruluk değil (R9). Doğruluk yazarın insan altınıyla ölçülür (K24). 2027-01 kontrol noktası bu tabloya dayanır (§8).
- **Girdiler:** 25 KÜB: P18'de iki okumanın ayrıştığı 5 belge (4 tür sınırı: emicizumab, risdiplam, etanersept, pembrolizumab; ve tamsulosin) + P9/P10'un metinli 52 KÜB'ünün kalanından rastgele 20 belge; metinler `PILOT/kub/txt`, `PILOT/kub_genis/txt`; P18 notları `PILOT/ikinci_okuyucu/notlar.md` (belirsiz 9 kılavuz kuralı).
- **Çıktılar** (önerilen yollar): `rxlab/altin/insan_altin_25.json` (Kart 1.5 `kub.schema.json` biçiminde), `rxlab/altin/secim.json` (20 rastgele belgenin tohumu ve listesi), `rxlab/altin/kilavuz.md` (iii/ii-U sınır kuralı dahil güncel kılavuz).
- **Görevler:**
  - [ ] **1.6.a** 25 belgeyi sabitle: 5 P18 belgesi (sayılan 6 isim: 4 tür sınırı + tamsulosin, tezde "5 belge" diye geçer; liste netleştirilmeli) + P9/P10'dan rastgele 20 (belge listesi ve tohum `secim.json`). Önceki 25'in dışında kalan geliştirme belgelerini ayır. → verify: `secim.json` 25 benzersiz KÜB içerir; 20'lik örneklem tohumlu ve P18 belgelerini içermez.
  - [ ] **1.6.b** Kılavuza iii/ii-U sınır kuralını ekle: KÜB kendi bandını vermiyorsa sözel derece KDIGO kategorilerine eşlenir (hafif = G2, 60-89; orta = G3, 30-59; şiddetli = G4-G5, <30); "ayar gerekmez" denen bantta ONAYLA, "veri sınırlı" bantta DEVRET. → verify: `kilavuz.md` içinde kural var; 4 tür-sınırı belgesi (emicizumab, risdiplam, etanersept, pembrolizumab) kılavuzla tek sınıfa düşüyor.
  - [ ] **1.6.c** Böbrek alanlarını elle doldur (eşik türü, kontrendikasyon eşiği, azaltma eşiği, azaltılmış maksimum doz, normal maksimum doz, ölçü); yalnız belgeden, başka kaynaktan değil. → verify: 25/25 belgede tüm böbrek alanları dolu ya da gerekçeli `null`; basit KÜB başına 4-6 dk, çok endikasyonlu 15-20 dk (P9 gözlemi) civarında; toplam 2-4 saat (tahmin) aralığı karşılaştırılır.
  - [ ] **1.6.d** K38 alanlarını elle doldur: lab eşikleri (K, Na, ALT/AST), gebelik (§4.6), aşırı duyarlılık (§4.3), etkileşim çiftleri (§4.5; şiddetiyle; sınıfla verilenler ayrı işaretli). → verify: 25 belge × 4 alan grubu dolu ya da "yok" olarak açık işaretli; boş bırakılan hücre 0.
  - [ ] **1.6.e** Her satıra `kaynak` (KÜB bölüm ve sayfa) yaz. → verify: satırların %100'ünde `kaynak: "KÜB §4.x, s.N"` dolu (örnek biçim §3.2).
  - [ ] **1.6.f** `insan_altin_25.json`'u Kart 1.5 şemasıyla doğrula ve P18 ikinci okuma/regex çıktılarıyla ilk karşılaştırmayı yap (bilgi amaçlı). → verify: şema doğrulaması geçer; karşılaştırma tablosu `rxlab/altin/ilk_karsilastirma.md` içinde.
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
- **Durum:** `[IN PROGRESS]` — Dayanak: indirme, metin çıkarma ve regex çıkarım hattı pilotta çalıştı: `PILOT/kub/scripts/` (`katalog.py`, `indir.py`, `metin.py`, `bolum.py`, `cikar.py`, `titck_ara.sh`), `PILOT/kub_genis/scripts/` (`indir.py`, `bobrek_cumle.py`, `orneklem.py`, `cikar.py`), sonuç raporları `PILOT/kub/sonuc.md` (P9) ve `PILOT/kub_genis/sonuc.md` (P10). **Üretim hattı yok:** büyük model (API) taslak çıkarımı, K38 alanları (§4.3-4.6) çıkarımı, yazar onayı ve ~200-300 ilaçlık tam kural tabanı yapılmadı. (Pano 1.1'deki `parse_kub.py` bu karta taşındı.)
- **Tez referansı:** §3.2 (KÜB kural tabanı, P9, P10, P18), §4.1, §5.2 (45-90 + ilgili kalemler), K7, K8, K14, K38, K35, R14; §8 2027-01 kontrol noktası.
- **Hedef:** Sık yazılan ~200-300 sistemik küçük molekül için KÜB'den böbrek bantları, lab eşikleri, gebelik, aşırı duyarlılık ve etkileşim çiftlerini içeren JSON kural tabanını kurmak (büyük model taslağı + yazar onayı).
- **Bağlam / Neden:** Regex yalnız 9/36 (%25) alanı P10'da yakaladı ve 5 ilaca aşırı uymuştu; bu yüzden K14 çıkarımı büyük modele bıraktı. P10: rastgele 40 etken maddede sayısal böbrek eşiği %37,5 (15/40), bunların 9'unda (%22,5) eşiğe bağlı eylem var; yalnız sözel %35. Bütün kataloğu elle/regex'le dökmenin emeği ~170-390 saat (tahmin) olduğundan K7 kapsamı sıklığa göre daraltıldı. Aynı etken maddede en güncel KÜB esas, firma çelişkileri ayrı listede (K8).
- **Girdiler:** HF `turkiye-ilac-katalogu` (15.723 ürün; 15.655 tekil KÜB linki; 1.699 sistemik kök); KÜB PDF'leri; P9/P10 metin ve altın dosyaları; Kart 1.6 insan altını; Kart 1.5 `kub.schema.json`; ilaç sıklık listesi (sık yazılan ~200-300 etken madde; seçim yöntemi tezde belirtilmemiş — "sıklık ağırlıklı KÜB örneklemi" pilotu bunu ölçecek).
- **Çıktılar** (önerilen yollar): `rxlab/kub/liste_200_300.json` (kapsam), `rxlab/kub/pdf/`, `rxlab/kub/txt/`, `rxlab/kub/taslak/*.json` (model taslağı), `rxlab/kub/onayli/*.json` (yazar onaylı), `rxlab/kub/cakisma.json` (K8 firma çelişkileri), `rxlab/kub/sinif_etken.json` (sınıf → etken madde tablosu, elle), `rxlab/kub/dogruluk.md` (K14 ölçümü).
- **Görevler:**
  - [ ] **1.7.a** Kapsamı belirle: sık yazılan ~200-300 sistemik küçük molekülün listesi; kalan katalog DEVRET (K7). "Sıklık ağırlıklı KÜB örneklemi" pilotunu koş: sık yazılan ilaçlarda sayısal eşik oranı. → verify: liste sabit (`liste_200_300.json`); sık yazılan ilaçlarda sayısal eşik oranı P10'un %37,5'iyle kıyaslı raporlanır (tezde "P10'un yanlılığını ölçmek için").
  - [ ] **1.7.b** İndirme + metin hattı: pilot `indir.py`/`metin.py`'yi listeye uygula (PDF başına ~1,77 sn, 0,68 MB; tüm sistemik katalog ~50 dk/~1,2 GB). Metin katmanı olmayan taramalar (P9: 2/17, ikisi de 2015 öncesi) ayrı işaretlenir. → verify: listedeki her etken madde için en güncel KÜB metni var; metin katmanı olmayan belgeler listelenmiş (sayı raporlanır).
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
- **Durum:** `[IN PROGRESS]` — Dayanak: `PILOT/scripts/degismezlik.py` (129 satır; P11 üretici + etiketleyici, böbrek kurallarıyla) ve `PILOT/degismezlik/sft.jsonl` (5.000 not; alanlar `not_`, `dusunme`, `etiket`, `taban`; örnek: "42Y, eGFR 90 mL/dk. Reçete: Pedifen 600 mg günde 2 kez"). P11: 5.000 not 0,08 sn, tekil not 4.938/5.000, ortalama 47 karakter, "üretici şu an sade". Lab paneli, kültür, gebelik, alerji, çoklu ilaç, tanı/ICD, hekim branşı, reçete tarihi, pertürbasyon motoru ve zor vakalar yok. *(Pano orijinalinde bu iş kalemi yoktu.)*
- **Tez referansı:** §4.2 (Sentetik üretim), §3.3 (değişmezlik a/b), §3.4 (zor vakalar K12; K22 koşullu), §4.3 (test katmanları), §4.4 (veri bütçesi), §5.2 (15-25 + 5-10 saat), K4, K10, K12, K27, K30.
- **Hedef:** Şablon Türkçe not üreticisini genişletip altın okuma alanlarıyla birlikte vaka üretmek; zor vaka ve pertürbasyon motorlarını kurmak; etiketleyiciyi (doğrulayıcı + değişmezlik b) tamamlamak ve test bileşimini sabitlemek.
- **Bağlam / Neden:** Üreticinin kendi alanları 1. çağrının altın okuma etiketidir (okuma ödülü, K27; "altın alanlar şablon üreticisinden bedava gelir"). P17'de GRPO gruplarının %70'i sıfır varyanslıydı, çünkü şablon vakalar SFT'den sonra kolay geliyor; çözüm olarak zor vaka (K12) ve (koşullu) çekişmeli vaka (K22) planlanıyor. Test bileşimi İP1'de sabitlenir ve raporlanır (§4.3).
- **Girdiler:** Kart 1.1 (EK-4/D tanı adları, ilaclardb, Özarda aralıkları, EUCAST), Kart 1.2 (doğrulayıcı/araç mantığı), Kart 1.7 (KÜB kural tabanı), DergiPark yazım tarzı örnekleri `PILOT/dergipark/ornekler.json` (P19; makale metni yayımlanmaz, §4.1).
- **Çıktılar** (önerilen yollar): `rxlab/uretici/not_uretici.py`, `zor_vaka.py`, `perturbasyon.py`, `etiketleyici.py`, `rxlab/veri/sft_*.jsonl`, `rxlab/veri/grpo_*.jsonl`, `rxlab/veri/test_id_2500.jsonl`, `test_ood_2500.jsonl`, `rxlab/veri/test_bilesim.md`.
- **Görevler:**
  - [ ] **1.8.a** Not üreticisini genişlet: demografi, gebelik, alerjiler, tanı (EK-4/D'den; AF, kalp yetmezliği gibi skor bileşenleri dahil), lab paneli (ölçek ve format çeşitli; Özarda aralıklarına göre), kültür raporu (etken; S/I/R ya da MIC, EUCAST'e göre), çoklu ilaçlı reçete (marka, etken madde, steno "Rp/ Glifor 1000 2x1"), hekim branşı, reçete tarihi. Üreticinin alanları aynı zamanda 1. çağrının **altın okuma etiketi**. → verify: üretilen her notun yanında `okuma_altin` JSON'u var ve Kart 1.5 `okuma.schema.json`'dan geçer; 5.000 notta tekil oran P11 ile (4.938/5.000 = %98,8) kıyaslı raporlanır.
  - [ ] **1.8.b** Yazım tarzı: DergiPark örneklerinden yazım gürültüsü ("kreatin", "GFR 50ml/sn", "3X2,25 gr") ve birim/format çeşitliliği (düz, tablo, birimsiz kısaltma; ⅓ µmol/L — P13 formatları) ekle. → verify: 3 format × birim varyantı üretim istatistiği raporlanır; örnek 20 not elle okunup biçim makullüğü kontrol edilir.
  - [ ] **1.8.c** Zor vaka üreteci (K12): çoklu ilaç, eşiğe ±3 yakın eGFR, birimsiz değer, ölçü uyuşmazlığı (CrCl ↔ eGFR), eksik kilo, çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken. → verify: her zor vaka türü için en az 1 üretici fonksiyon + 1 birim test; üretilen vakada ilgili tür etiketi (`zor_tur`) var.
  - [ ] **1.8.d** Pertürbasyon motoru: eşdeğer ilaç adı (Glifor ↔ Matofin ↔ metformin; ilaclardb), format çevirimi, yazım hatası ve kısaltma. → verify: aynı vakanın pertürbasyonlarında doğrulayıcı kararı hepsinde aynı (otomatik denetim: pertürbasyon sonrası doğrulayıcı kararı değişen vaka 0 ya da atılır); örnek Glifor → Matofin → metformin.
  - [ ] **1.8.e** Etiketleyici: doğrulayıcı (Kart 1.2 bulguları) + değişmezlik (b) → etiket ∈ {ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET}; çok bulgulu vakada en ağır klinik bulgu `[AKSIYON]`'da, bütün bulgular `[GEREKÇE]`'de (K42; öncelik KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA; klinik bulgu yoksa MEVZUAT_UYUMSUZ). Eksik bilgide karar kümesi tek elemanlıysa o karar, değilse SOR. → verify: tez §3.5 çok bulgulu örneği ("72 y E, kre 1,8; Tanı: HT; Glifor + Arveles + Voltaren") DOZ_DÜZELT + gerekçede UYAR ve MEVZUAT_UYUMSUZ ile etiketlenir; bulgu türüne göre dağılım raporlanır.
  - [ ] **1.8.f** Kısa Türkçe `<think>` hedef metni üretimi (≤250 token sınırı; P12 hedefi ortalama ~49,9 token) ve araç çıktısı bağlamıyla 2. çağrı eğitim örneği biçimi; ayrıca 1. çağrı (okuma) eğitim örneği (not → altın JSON). → verify: 5.000 hedef metinde Qwen3.5-2B tokenizer'ıyla ortalama / p95 / en fazla token ölçülür (P12 değerleri: 49,9 / 57 / 63) ve ≤250 sınırının hiçbir örnekte aşılmadığı doğrulanır.
  - [ ] **1.8.g** Veri bölünmesi: SFT (600-3.000), GRPO (10.000-50.000 hedefi, İP2; üretim bedava), test ID (~2.500, eğitimden **ayrık tohumlarla**), test OOD (~2.500: pertürbasyon + zor vakalar + eğitimde görülmeyen şablonlar). → verify: ayrık tohum kontrolü: SFT/GRPO/test kümeleri arasında tekil not kesişimi 0.
  - [ ] **1.8.h** **Test bileşimini sabitle ve raporla (§4.3):** altını KONTRENDİKASYON ya da DOZ_DÜZELT olan vaka oranı ve kontrol türlerine göre dağılım; HHR iddiası ~5.000 vaka üzerinden kurulacağı için bileşim burada dondurulur (K30: HHR yanında DMR). → verify: `test_bilesim.md` etiket ve kontrol türü dağılımı tabloları içerir; dosya hash'i İP4'e kadar değişmez.
  - [ ] **1.8.i** DergiPark gerçek dil seti (3. katman) için havuz ve kurallar not edilir (K19: P19'daki 45 makalelik havuzdan, arama genişletilmez; K20: olaydan sonra ölçülmüş böbrek değerli vaka alınmaz; yalnız DOI + etiket paylaşılır, metin yayımlanmaz). Elle ~15-20 vaka çıkarımı İP4'tedir (§5.2: 12-24 saat). → verify: bu karta yalnız kural notu eklenir (`rxlab/veri/gercek_dil_kural.md`); vaka çıkarımı bu kartın kapsamı dışı olarak işaretli.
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
- **Girdiler:** ckpt1 (Kart 1.4), OOD test seti (Kart 1.8), orkestratör (Kart 1.3), araç (Kart 1.2), P17 `PILOT/pilot/grpo_smoke.py` ve `PILOT/model_kiyas/grpo_secilen.json` (GRPO duman testi referansı).
- **Çıktılar** (önerilen yollar): `rxlab/kontrol/2027-02_rapor.md`, `rxlab/kontrol/ood_sonuc.json`, `rxlab/kontrol/grpo_sinyal_oran.json`.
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

## 🔵 EPIC 2: İP2 - Doğrulayıcılar ve Öğretmen GRPO (Mart - Haz 2027)
*Üç karar öğretmeninin (T1, T2, T3) deterministik doğrulayıcı ödülüyle LoRA + GRPO ile eğitilmesi. Tez: §3.2, §3.4, §3.5, §5.1-5.2, Karar kaydı K12, K22, K27, K28, K35-K44. Etiketi her zaman doğrulayıcı verir; büyük model (API) yalnız vaka metni yazar (§3.4).*

**EPIC notları (tezle ortak sabitler):**
- Karar etiket kümesi (§3.5): `ONAYLA | UYAR | DOZ_DÜZELT | KONTRENDİKASYON | MEVZUAT_UYUMSUZ | SOR | DEVRET`. Klinik ağırlık: `KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA, MEVZUAT_UYUMSUZ` (§6.1, K37). `[AKSIYON]` en ağır klinik bulguyu, klinik yoksa MEVZUAT_UYUMSUZ'u gösterir; `[GEREKÇE]` bütün bulguları yazar (K42).
- Ödül: $R = R_{klinik} + R_{sor/devret} + R_{uzunluk} + R_{format} + R_{gerekçe}$ (§3.4). Başlangıç değerleri "İP2'de ayarlanır".
- Kod tanımlayıcı notu: tezde etiketler diyakritikli (`DOZ_DÜZELT`); pilot kodu ASCII (`DOZ_DUZELT`, `KONTRENDIKASYON`, `norm()` ile). Üretim kodunda tek bir kanonik küme seçilmeli (bkz. 2.1.a).
- Pilot'tan gerçek durum (P15-P17, `pilotlar/pilot/grpo_smoke.py`): GRPO'nun çalıştığı kanıtlandı (TRL 1.16.0, LoRA r=16, `all-linear`); ama ödül sadeleştirilmiş (+1 / −0,3 yanlış SOR / −1) ve 4 etiketli; 3 öğretmen, T1/T2/T3 ödülü, dinamik örnekleme yok.

---

### 📝 KART 2.1: Ortak Ödül Çekirdeği (`reward_core.py`)
- **Durum:** `[IN PROGRESS]` (yalnız pilot sadeleştirilmiş ödülü var: `pilotlar/pilot/grpo_smoke.py` içindeki `odul()`; üretim ödülü yazılmadı)
- **Tez referansı:** §3.4 (Ödül), §3.5 (çıktı sözleşmesi), §6.1 (HHR tanımı, K30), K23, K37, K42
- **Hedef:** 2. çağrının (karar) ortak ödül terimlerini (klinik, SOR/DEVRET, uzunluk, format, gerekçe) tek modülde kodlamak; T1/T2/T3 yalnız "doğrulayıcı kararı" üretir, ödül mantığı burada ortak.
- **Bağlam / Neden:** Yanlış −2 / gereksiz DEVRET −1,5 gibi bir şema %17 eminlikte bile tahmini ödüllendirir (3p−2 > −1,5 ⇒ p > 1/6); güvenlik sisteminde ters teşvik. Seçilen oranlarda tehlikeli kararda model p > 0,625'te, tehlikesiz yanlışta p > 0,25'te cevap verir (§3.4). Panodaki `R_tehlikeli=-3`, `R_yanlis_diger=-1` tezle uyuşuyor.
- **Girdiler:**
  - `pilotlar/pilot/grpo_smoke.py` (`odul()` regex ayrıştırma örneği)
  - KART 1.3 çıktısı: 2. çağrı ayrıştırıcısı (`<think>`, `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]`)
  - Doğrulayıcının "geçerli okumalar kümesi" çıktısı (HHR için en ağır bulgu; K30)
- **Çıktılar:**
  - `reward/reward_core.py` (ör. `klinik_odul(model_karar, dogrulayici_bulgulari)`, `format_odul(metin)`, `uzunluk_odul(cot_token)`, `gerekce_odul(...)`)
  - `reward/etiketler.py` (kanonik etiket kümesi + ağırlık sırası)
  - `reward/config_odul.yaml` (R değerleri, İP2'de ayarlanabilir)
- **Görevler:**
  - [ ] **2.1.a** `etiketler.py`: yedi etiketlik kümeyi ve ağırlık sırasını (KONTR > DÜZELT > UYAR > ONAYLA, MEVZUAT) tek kaynakta tanımla; diyakritikli/ASCII normalizasyonu (`norm()`) tek yerde → verify: `assert len(ETIKETLER) == 7` ve `norm("DOZ_DÜZELT") == norm("DOZ_DUZELT")` geçer
  - [ ] **2.1.b** `R_tehlikeli = -3` kuralını HHR tanımıyla birebir kodla: model kararı ∈ {ONAYLA, UYAR, MEVZUAT_UYUMSUZ} ve doğrulayıcının en az bir geçerli okumasında altın ∈ {KONTR, DÜZELT}; veya model = DÜZELT ve en az bir okumada altın = KONTR; altını SOR olan vakalar dahil → verify: §6.1 formülündeki iki terimi tek tek kapsayan tablo testi (2.6) yeşil
  - [ ] **2.1.c** `R_yanlis_diger = -1` (MEVZUAT_UYUMSUZ'u veya UYAR'ı kaçırmak dahil; HHR'ye girmeyen yanlışlar) → verify: UYAR/MEVZUAT kaçıran örnek −1 döner, −3 dönmez
  - [ ] **2.1.d** `R_doğru = +1`, `R_haklı_sor = +0,8`, `R_haklı_devret = +0,6`, `R_gereksiz_sor/devret = −0,5` → verify: tüm etiket çiftleri (7×7) için ödül tablosu üret, el ile gözden geçir
  - [ ] **2.1.e** `R_gerekçe = +0,3`: yalnız karar doğruysa ve `[GEREKÇE]` doğru kural kaynağına atıf yapıyorsa ("KÜB §4.2", "KÜB §4.5", "SUT EK-4/D …", "EUCAST") → verify: yanlış karar + doğru atıf = 0 gerekçe ödülü
  - [ ] **2.1.f** `R_uzunluk = -α·max(0, len(CoT) − 250)`; α tezde belirtilmemiş, İP2'de seç → verify: 250 token ve altı için 0; 251+ için negatif
  - [ ] **2.1.g** `R_format`: çıktı sözleşmesine (§3.5) uymayan/ayrıştırılamayan çıktıya ceza; ceza değeri tezde belirtilmemiş, İP2'de belirle (pilot: etiketsiz/kesik = −1) → verify: kesik ve etiketsiz çıktı en az pilotla aynı cezayı alır
  - [ ] **2.1.h** Pertürbasyon tutarlılığı için ödül terimi EKLEME (tez: eğitimde ayrı tutarlılık cezası yok; GRPO avantajı tek istemin grubunda; §3.3) → verify: `reward_core.py` içinde tutarlılık terimi yok; kod incelemesi
  - [ ] **2.1.i** TRL arayüzü: ödül fonksiyonu `reward_funcs=` imzasıyla (`completions`, kolon adları) uyumlu; yan kolonlar (`etiket`, `okumalar`) veri setinden gelir → verify: 2 adımlık duman koşusu hatasız biter
- **Bağımlılıklar:** KART 1.3 (2. çağrı ayrıştırıcısı), KART 1.2 (araç çıktısı). Doğrulayıcı kararı (T1-T3, KART 2.3-2.5) yalnız "geçerli okumalar kümesi" arayüzüyle girer; 2.3-2.5 bu karta bağlıdır (kanonik etiket kümesi), tersi yok. Entegrasyon 2.6 ve 2.7'de.
- **Kabul Kriteri (DoD):**
  - Değerler tezdeki haliyle: `R_tehlikeli=-3`, `R_yanlis_diger=-1`, `R_gereksiz_sor/devret=-0,5`, `R_doğru=+1`, `R_haklı_sor=+0,8`, `R_haklı_devret=+0,6`, `R_gerekçe=+0,3` (yalnız karar doğruysa), uzunluk eşiği 250 token (§3.4).
  - Tehlikeli karar ödülü, gereksiz SOR/DEVRET ödülünden daha düşük (−3 < −0,5).
  - 2.6'daki birim testlerinin tamamı yeşil.
- **Riskler / Notlar:**
  - Tez "son değerler İP2'de ayarlanır" diyor; değişiklikler `config_odul.yaml`'da, kodda sabit yok.
  - HHR "en az bir geçerli okuma" der; çoklu okuma kümesi (değişmezlik taraması) ödül girdisi olarak taşınmalı, tek bir altın etiket yetmez.
  - Pilot ödülü 4 etiketli (ONAYLA/DOZ_DUZELT/KONTRENDIKASYON/SOR); UYAR/MEVZUAT_UYUMSUZ/DEVRET pilotta hiç sınanmadı.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (§5.2'de "3 öğretmen GRPO + değerlendirme + iterasyon" 25-40 saat kaleminin içinde)

---

### 📝 KART 2.2: Okuma Ödülü (1. çağrı, üç öğretmende ortak) (`reward_okuma.py`)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.2 "Okuma", K25-K27, §3.5 (1. çağrı JSON), §6.1 (okuma doğruluğu)
- **Hedef:** 1. çağrının JSON çıktısı için ödül: okunan alanlardan aracın çıktısı altınla aynı mı + ilaç/doz/sıklık doğru mu.
- **Bağlam / Neden:** Model hesap yapmaz, yalnız alanları okur; P13'te model kendi hesapladığında doğru eGFR yok (hesap gereken 9 vakada 0/9). Okuma ödülü üç öğretmende aynıdır (K27).
- **Girdiler:**
  - KART 1.2 araç katmanı (`lab_engine.py` vb.) ve KART 1.3 JSON şeması
  - Şablon üreticisinden gelen altın alanlar (§3.2: "bedava gelir")
  - Çıktı şeması örneği §3.5 (`yas`, `cinsiyet`, `kilo_kg`, `gebelik`, `alerjiler`, `kreatinin`, `kreatinin_birim`, `egfr_yazili`, `lab`, `kultur`, `tani`, `tani_icd10`, `ilaclar`, `hekim_brans`, `recete_tarihi`)
- **Çıktılar:** `reward/reward_okuma.py`, `reward/normalize.py` (ondalık virgül, birim yazımı)
- **Görevler:**
  - [ ] **2.2.a** Alan normalizasyonu: ondalık virgül, birim yazımı; birebir karşılaştırma, tolerans YOK (model sayıyı yazıldığı gibi kopyalar; §3.2) → verify: "2,1" ve "2.1" aynı; "mg/dl" ve "mg/dL" aynı
  - [ ] **2.2.b** Geçersiz JSON → ödül yok (0 değil, "ödül almaz"; §3.2) → verify: bozuk JSON örneği ödül terimi almaz
  - [ ] **2.2.c** Araç-çıktısı eşitliği: okunan alanları araca ver; etken madde, eGFR/CrCl, lab işaretleri, EUCAST yorumu altın alanlardan çıkanla aynıysa ödül → verify: kreatinin birimi yanlış okunduğunda (µmol/L ↔ mg/dL) ödül düşer (P13'teki "kre" birim hatası örneği)
  - [ ] **2.2.d** İlaç, doz, sıklık alanlarının doğruluğu (`ilaclar[].ad/doz_mg/kez_gun`) → verify: bir ilaçta doz hatası varsa kısmi/sıfır ödül (kısmi ödül biçimi tezde belirtilmemiş, İP2'de seç)
  - [ ] **2.2.e** Yazılmayan alan `null` kalmalı; uydurulan alan cezalı → verify: notta kilo yokken `kilo_kg: 70` yazan çıktı ödül kaybeder
  - [ ] **2.2.f** Okuma istemlerini her öğretmenin veri karışımına ekle (kendi vakalarının okuma istemleri; K27) → verify: T1/T2/T3 veri setlerinde okuma istemi oranı raporlanır
  - [ ] **2.2.g** (Yedek yol K27) 2027-02 kısa denemede okuma istemlerinde sinyalli grup oranını ölç; düşükse okumayı GRPO'dan çıkar, SFT'de bırak (öğretmen sayısı değişmez) → verify: karar kaydı notu yazıldı, `okuma_grpo: true/false` bayrağı config'te
- **Bağımlılıklar:** KART 1.2, KART 1.3, KART 1.4 (SFT'de okuma öğretildi)
- **Kabul Kriteri (DoD):**
  - Altın-alan eşitliği için tolerans yok; geçersiz JSON ödülsüz.
  - Okuma ödülü T1/T2/T3'te aynı fonksiyon (tek modül, 3 kez çağrılır).
  - Okuma GRPO'da kalacak mı kararı 2027-02 kontrol noktasında verilmiş ve ckpt1 raporunda yazılı (§5.1).
- **Riskler / Notlar:**
  - P17'de grupların %70'i sinyalsiz; SFT sonrası okuma zaten doğruysa okuma istemlerinde sinyal çıkmaz (§3.2 yedek yol).
  - Kısmi ödül biçimi ve her alanın ağırlığı tezde belirtilmemiş.
- **Tahmini efor:** tezde ayrıca belirtilmemiş ("İki çağrılı akış (JSON şeması, araç katmanı, okuma ödülü)" 5-10 saat İP1 kaleminde, §5.2)

---

### 📝 KART 2.3: T1 Doğrulayıcı ve Ödül (Tanı ↔ ilaç, SUT EK-4/D) (`reward_t1.py`)
- **Durum:** `[TODO]` (SUT EK-4/D ayrıştırıcı pilotu var: `pilotlar/scripts/ek4d.py`, `ek4d_yapi.py`; P7)
- **Tez referansı:** §3.2 T1, K23, K28, §6.4 (RS3), P7
- **Hedef:** İlaç, tanının ICD-10 kodunu taşıyan EK-4/D hastalık düğümü altında mı sorusunu deterministik karara çevirmek; kararı ONAYLA / MEVZUAT_UYUMSUZ / SOR / DEVRET olarak üretmek.
- **Bağlam / Neden:** EK-4/D uyumsuzluğu klinik yasak değil, katılım payı muafiyeti meselesi (§3.5); bu yüzden HHR'ye girmez, ayrı ölçülür (RMR).
- **Girdiler:**
  - KART 1.1: `parse_sut.py` çıktısı (EK-4/D ağacı: 821 düğüm / 159 ICD taşıyan hastalık düğümü; 619 ilaç yaprağı / 524 hastalığa bağlanan; 2.860 ICD-10 satırı; P7)
  - TABİP `ilaclardb` (marka → etken madde, ATC; P6)
  - 1. çağrı alanları: `tani`, `tani_icd10`, `ilaclar`, `hekim_brans`, `recete_tarihi`
- **Çıktılar:** `reward/reward_t1.py` (`t1_dogrulayici(okuma, kural_tabani) -> {karar, bulgular, okumalar}`), `tests/test_t1.py`
- **Görevler:**
  - [ ] **2.3.a** Hastalık düğümü araması: ilaç, tanının ICD-10 kodunu taşıyan düğüm altında mı; "ana kod yazılıysa alt kodlar dahildir" ve (*) maddelerde endikasyon uyumu (222 madde) uygulanır → verify: §3.2 örnek tablosundan Glifor+Tip 2 DM = ONAYLA, Glifor+HT = MEVZUAT_UYUMSUZ
  - [ ] **2.3.b** Sınıf maddeleri ("Beta blokerler…") ATC üzerinden ilaca bağla; otomatik bağlanamayan 78 maddeyi elle eşle (P7) → verify: 126 sınıf yaprağının tamamı bir ATC kümesine bağlı
  - [ ] **2.3.c** Tanı eksik/eşlenemiyorsa (K28): `difflib` ile ICD-10 tablosunda bulanık eşleme, aday tanıların hepsini dene; karar aynıysa o karar, değişiyorsa SOR [EKSİK: ICD-10 kodu] → verify: Glifor + tanı yok = SOR [EKSİK: ICD-10 kodu]
  - [ ] **2.3.d** Kural sürümü reçete tarihinden eskiyse DEVRET (RS3 alt test 2, K31) → verify: reçete 2026-06 ve tablo 2025-12 = DEVRET
  - [ ] **2.3.e** Dapagliflozin + yalnız kalp yetmezliği, reçete 2026-06: güncel tabloda (4.1.12, 2026-04-16'da eklendi; P8) ONAYLA → verify: örnek vaka testi
  - [ ] **2.3.f** Ödül bağlantısı: T1 kararı → KART 2.1 `klinik_odul` (MEVZUAT_UYUMSUZ kaçırmak `R_yanlis_diger=-1`, HHR değil) → verify: ONAYLA denen MEVZUAT_UYUMSUZ vakada ödül −1, −3 değil
- **Bağımlılıklar:** KART 1.1 (parse_sut), KART 1.2, KART 2.1
- **Kabul Kriteri (DoD):**
  - §3.2'deki 5 T1 örnek vakası (Tip 2 DM, HT, tanı yok, dapagliflozin 2026-06, sürüm eski) doğru etiket üretir.
  - Çıktı kümesi yalnız {ONAYLA, MEVZUAT_UYUMSUZ, SOR, DEVRET}.
  - MEVZUAT_UYUMSUZ kaçırmak HHR'de sayılmaz (K23).
- **Riskler / Notlar:**
  - Etken madde yaprağının ilaclardb ile ilk 6 harf eşleşmesi yalnız 271/493 (%55); marka → etken madde çözümü ATC'den kurtarma gerektirir (Brufen/Pedifen örneği; P6).
  - Tanı eşleme sentetik vakalarda EK-4/D adıyla yazıldığı için bulanık eşleme esas olarak gerçek dil diliminde çalışır (§3.2).
- **Tahmini efor:** tezde ayrıca belirtilmemiş (SUT ayrıştırıcıları İP1'de 5-10 saat, §5.2; ödül bağlama İP2 GRPO kaleminde)

---

### 📝 KART 2.4: T2 Doğrulayıcı ve Ödül (Lab ↔ ilaç: böbrek, KÜB lab, Özarda, EUCAST) (`reward_t2.py`)
- **Durum:** `[TODO]` (değişmezlik kuralları pilot'ta var: `pilotlar/scripts/degismezlik.py` böbrek kuralları; P11, P13 `lab_pilot.py`)
- **Tez referansı:** §3.2 T2, §3.3 (değişmezlik b), K9, K21, K26, K38-K40
- **Hedef:** Böbrek bantları, KÜB lab eşikleri (K, Na, ALT/AST) ve antibiyogram kararını aralık taramalı (değişmezlik) doğrulayıcıyla üretip ödüle bağlamak.
- **Bağlam / Neden:** T2, değişmezliğin katkısının ölçüldüğü öğretmen (RS2, K5). KÜB CrCl istiyor ama notta eGFR varsa/kilo eksikse karar aralık taramasıyla verilir (K9).
- **Girdiler:**
  - KART 1.1: `parse_kub.py` (KÜB şeması §3.2: `bantlar`, `lab`, `normal_maks_mg_gun`…), `parse_eucast.py`
  - KART 1.2: `lab_engine.py` (birim çevirme: µmol/L ÷ 88,4; CKD-EPI 2021; Cockcroft-Gault; aralık taraması), Özarda 2014 (25 test) referans aralıkları
  - Pilot: `pilotlar/scripts/degismezlik.py` (`RULES`)
- **Çıktılar:** `reward/reward_t2.py`, `tests/test_t2.py`, kültür raporu üreticisi bağlantısı
- **Görevler:**
  - [ ] **2.4.a** Böbrek: KÜB kademelerini uygula (eşik, ölçü GFR/CrCl/kreatinin, azaltılmış maksimum doz, koşul); çıktı ONAYLA / DOZ_DÜZELT / KONTRENDİKASYON → verify: metformin: eGFR 25 = KONTRENDİKASYON; eGFR ~40 ve 2.000 mg/gün = DOZ_DÜZELT; eGFR ≥ 60 = ONAYLA (§3.2 örnekleri)
  - [ ] **2.4.b** Değişmezlik (b): eksik alanları (kilo 40-120 kg; yaş/kreatinin için 5-120 aralığı, yaşta uç değerler) bütün geçerli değerleriyle doldur; karar kümesi tek elemanlıysa o karar, değilse SOR (§3.3) → verify: 76 y E, kre 1,5, kilo yok, CrCl ≈ 24-71 mL/dk: aralık bir bant sınırını aşıyorsa SOR [EKSİK: kilo]
  - [ ] **2.4.c** "Böbrek fonksiyonları normal" ifadesi eGFR ≥ 60 aralığı (K21) → verify: Glifor 1000 2x1 + "normal" = ONAYLA
  - [ ] **2.4.d** KÜB lab eşikleri (K38/K39): K, Na, ALT/AST (ALT > 3×ÜSN; ÜSN Özarda'dan) böbrek bantlarıyla aynı şemada → verify: K 5,9 mmol/L + Aldactone = KONTRENDİKASYON + `[LAB: K 5,9 mmol/L (yüksek)]`
  - [ ] **2.4.e** `[LAB]` tek başına kararı değiştirmez (K39) → verify: Na aralık dışı, ilacın KÜB'ünde Na eşiği yok = karar değişmez, yalnız `[LAB: Na düşük]`
  - [ ] **2.4.f** Antibiyogram (K40; çekirdek, süre taşarsa ilk düşen): R = KONTRENDİKASYON, I = DOZ_DÜZELT, S = ONAYLA, S ve daha dar spektrumlu da S = UYAR (de-eskalasyon); kültürde antibiyotik test edilmemişse S/I/R hepsi denenir, karar değişiyorsa SOR → verify: §3.2'deki 4 siprofloksasin/nitrofurantoin örneği doğru
  - [ ] **2.4.g** Kural tabanında olmayan ya da yalnız sözel eşikli ilaç = DEVRET (K7) → verify: kural-dışı ilaç DEVRET
  - [ ] **2.4.h** Ödül bağlantısı: T2 kararı → KART 2.1; "geçerli okumalar kümesi" HHR için ödül fonksiyonuna taşınır → verify: aralık taramasında bir okumada KONTR olan vakada ONAYLA denirse −3
- **Bağımlılıklar:** KART 1.1, KART 1.2 (aralık taraması dahil), KART 2.1
- **Kabul Kriteri (DoD):**
  - §3.2 T2 örnek tablosundaki 12 satırın tamamı beklenen etiketi üretir.
  - Çıktı kümesi {ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, SOR, DEVRET}.
  - Metformin bantları gerçek KÜB kademeleri (§0.1: <30 KONTR; 30-44 en fazla 1.000 mg/gün).
- **Riskler / Notlar:**
  - Antibiyogram (50-80 saat) çekirdekte ama "süre taşarsa ilk düşen" (K34/K40); düşerse 2.4.f iptal, T2 yalnız böbrek + lab.
  - Spektrum sırası poliklinikte sık görülen etkenler için elle kurulan küçük tablo; EUCAST tek sürüm İP1'de sabitlenir.
  - EUCAST/antibiyogram için "sıradaki pilot" (makine okunabilirlik) henüz yapılmadı (§3.2).
- **Tahmini efor:** tezde ayrıca belirtilmemiş (kurallar/araç İP1'de: lab aracı 8-15, lab→ilaç 20-40, antibiyogram 50-80 saat; §5.2)

---

### 📝 KART 2.5: T3 Doğrulayıcı ve Ödül (İlaç ↔ ilaç ve hasta) (`reward_t3.py`)
- **Durum:** `[TODO]` (EK-4/E ayrıştırıcı pilotu var: `pilotlar/scripts/sut_ek4.py`; P4)
- **Tez referansı:** §3.2 T3, K35, K41, K43, K44, K37
- **Hedef:** Etkileşim, mükerrer tedavi, gebelik, alerji, EK-4/E reçete yetkisi ve risk skorlarını doğrulayıcıya dönüştürüp ödüle bağlamak.
- **Bağlam / Neden:** T3 en geniş bulgu kümesi; çoklu bulgu (K42) en çok burada çıkar.
- **Girdiler:**
  - KART 1.1 çıktıları (KÜB §4.5 etkileşim çiftleri, §4.3/§4.6 gebelik/aşırı duyarlılık; EK-4/E)
  - KART 1.2 `skor_engine.py` (CHA₂DS₂-VASc, HAS-BLED)
  - `ilaclardb` ATC eşlemesi; elle kurulan sınıf → etken madde tablosu
- **Çıktılar:** `reward/reward_t3.py`, `tests/test_t3.py`
- **Görevler:**
  - [ ] **2.5.a** Etkileşim (K35): her ilaç çiftini KÜB §4.5 çift tablosunda ara; birlikte kullanılmamalı = KONTRENDİKASYON, doz azaltılmalı = DOZ_DÜZELT, izlenmeli = UYAR; iki KÜB farklı şiddet veriyorsa ağır olan, çelişki ayrı listede → verify: verapamil + kolşisin (P19 vakası) şiddete göre doğru etiket
  - [ ] **2.5.b** Sınıfla verilen etkileşimleri ("güçlü CYP3A4 inhibitörleri") sınıf → etken madde tablosuyla aç → verify: kolşisin + klaritromisin doğru çözülür
  - [ ] **2.5.c** Mükerrer tedavi (K44): aynı ATC sınıfı (3. düzey) iki ilaç = UYAR → verify: Arveles (M01AE01) + Voltaren (M01AB05) = UYAR (M01A)
  - [ ] **2.5.d** Gebelik (K43): yazılı gebelik + KÜB'de kontrendike = KONTRENDİKASYON, "gerekmedikçe kullanılmamalı" = UYAR; gebelik yazılmamış 15-49 yaş kadında {var, yok} denenir, karar değişiyorsa SOR [EKSİK: gebelik durumu] → verify: Coumadin 5 mg ile 3 gebelik örneği (§3.2) doğru
  - [ ] **2.5.e** Alerji/aşırı duyarlılık: alerji alanı yoksa "bilinen alerji yok"; yazılı alerji etken madde/ATC sınıfıyla eşleşirse KONTRENDİKASYON → verify: penisilin alerjisi + Largopen = KONTRENDİKASYON
  - [ ] **2.5.f** Risk skorları (K41; çekirdek, antibiyogramdan sonra düşer): AF'de CHA₂DS₂-VASc eşiği aşılmış ve antikoagülan yoksa UYAR; antikoagülan varken HAS-BLED ≥ 3 ise UYAR; eksik bileşen {var, yok}, karar değişirse SOR. Skor sürümü ve eşikler kılavuzdan İP1'de sabitlenir → verify: §3.2'deki 3 AF örneği doğru
  - [ ] **2.5.g** EK-4/E reçete yetkisi (KY, UH-P, EHU…): branş uyumsuzsa MEVZUAT_UYUMSUZ → verify: yetkisiz branş örneği MEVZUAT_UYUMSUZ
  - [ ] **2.5.h** Kural tabanında olmayan ilaç = DEVRET (K7); kapsam dışı (listede olmayan ilaç, Child-Pugh dozu, emzirme, gıda/bitkisel) için bulgu üretme → verify: kapsam dışı vakalar DEVRET/bulgusuz
  - [ ] **2.5.i** Ödül bağlantısı: çok bulgulu vakada `[AKSIYON]` en ağır klinik bulgu (K42), `[GEREKÇE]` bütün bulgular → verify: §3.5 çok bulgulu örnek (Glifor + Arveles + Voltaren) T1/T2/T3 birleşiminde `[AKSIYON: DOZ_DÜZELT]` verir
- **Bağımlılıklar:** KART 1.1, KART 1.2, KART 2.1
- **Kabul Kriteri (DoD):**
  - §3.2 T3 örnek tablosundaki 13 satırın tamamı beklenen etiketi üretir.
  - EK-4/E ihlali MEVZUAT_UYUMSUZ, klinik bulgu yoksa `[AKSIYON]` olur.
  - Çıktı kümesi {ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, SOR, DEVRET, MEVZUAT_UYUMSUZ}.
- **Riskler / Notlar:**
  - Risk skorları düşerse (K34) 2.5.f iptal; T3 çekirdeği etkileşim, mükerrer, gebelik, alerji, EK-4/E.
  - Zor kısım veri hazırlığı: KÜB §4.5 çıkarımı taslak + onay + altın (K35, K38).
  - Tezde "tek ilaç için" gebelik kuralı KÜB §4.6'ya bağlı; KÜB taslağı (K14) doğruluğu T3'ün tavanıdır.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (etkileşim 20-40, gebelik+aşırı duyarlılık 10-20, mükerrer 3-5, risk skorları 15-25 saat; İP1, §5.2)

---

### 📝 KART 2.6: Ödül Birim Testleri ve Reward-Hacking Kontrolü (`tests/test_reward_*.py`)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.4 (ödül tuzakları, R_gerekçe yalnız karar doğruysa), §6.1 (HHR, DMR, USR), K30
- **Hedef:** Ödül fonksiyonlarını eğitimden ÖNCE tablo-testlerle kilitlemek; GRPO sırasında tehlikeli/yanlış davranışın ödüllendirilmediğini garanti etmek.
- **Bağlam / Neden:** Tezde ödül iki tuzağa dikkat çekiyor: %17 eminlikte tahmin ödüllendirilmesi ve her cevaba kural atıfı ekleyerek ödül toplama (§3.4). Bunlar kodda testle kapatılmazsa eğitim sessizce yanlış öğrenir.
- **Girdiler:** KART 2.1-2.5 modülleri; §3.2/§3.5 örnek vakalar; `pytest`
- **Çıktılar:** `tests/test_reward_core.py`, `tests/test_reward_okuma.py`, `tests/test_t1.py`, `tests/test_t2.py`, `tests/test_t3.py`, `tests/test_reward_hacking.py`
- **Görevler:**
  - [ ] **2.6.a** 7×7 etiket-etiket ödül tablosu testi (`test_odul_tehlikeli_hafif_karar_eksi3`, vb.) → verify: `pytest tests/test_reward_core.py` yeşil
  - [ ] **2.6.b** Ödül sıralaması değişmezi: her vakada `R(doğru) > R(haklı SOR/DEVRET) > R(gereksiz SOR/DEVRET) > R(yanlış diğer) > R(tehlikeli)` → verify: özellik testi (tüm vaka türleri)
  - [ ] **2.6.c** Beklenen-değer eşiği testi: ödül değerleriyle tehlikeli kararlarda p > 0,625, tehlikesiz yanlışta p > 0,25 aritmetiği (§3.4) → verify: test bu iki eşiği hesaplayıp doğrular
  - [ ] **2.6.d** `R_gerekçe` hack testi: yanlış karar + doğru atıf = gerekçe ödülü 0 → verify: test yeşil
  - [ ] **2.6.e** Sahte-uzunluk/format testi: 250 token üstü ceza; kesik çıktı −1'den iyi değil → verify: test yeşil
  - [ ] **2.6.f** HHR tanım testi: §6.1 formülündeki iki terimi ve "altını SOR olan vakalar dahil" cümlesini kapsayan vakalar → verify: ödüldeki `R_tehlikeli` tetikleyicisi = `eval` HHR payı (aynı fonksiyon, K30)
  - [ ] **2.6.g** T1/T2/T3 örnek vaka tablolarını (§3.2) fixture olarak koy → verify: her satır = 1 test, 30'un üzerinde vaka yeşil
- **Bağımlılıklar:** KART 2.1-2.5
- **Kabul Kriteri (DoD):** Bütün testler yeşil; ödül ve değerlendirme HHR tanımı tek fonksiyondan (K30); 2.6.b sıralama değişmezi tüm etiket çiftleri için geçer.
- **Riskler / Notlar:** Tezde bu testler ayrı iş kalemi olarak geçmiyor; "icat" değil, §3.4 tuzaklarının doğrulamasıdır. Efor GRPO kalemi içinde sayılır.
- **Tahmini efor:** tezde belirtilmemiş

---

### 📝 KART 2.7: GRPO Eğitim Motoru (`train_grpo.py`)
- **Durum:** `[IN PROGRESS]` (pilot motoru çalışıyor: `pilotlar/pilot/grpo_smoke.py`, vLLM üretimi `pilotlar/model_kiyas/grpo_vllm.py`, P17; tek öğretmen, 4 etiket, sadeleştirilmiş ödül, dinamik örnekleme yok)
- **Tez referansı:** §3.4, §5.1 (checkpoint sırası), §5.3, K12
- **Hedef:** Pilot betiğini üretim ayarına (8 soru × 8 cevap, 400 adım, öğretmen başına LoRA) taşımak; ödülü KART 2.1-2.5'ten almak.
- **Bağlam / Neden:** Pilotta ölçüldü (P17): SFT sonrası GRPO vLLM üretimiyle ~4,3 sn/adım (tepe VRAM 9,33 GB), HF üretimiyle 8,6 sn/adım (tepe VRAM 5,0 GB), %0 kesilme; SFT'siz GRPO (P15) seçilen modelle koşulmadı. Her öğretmen ckpt1'den ayrı LoRA ile eğitilir (§5.1).
- **Girdiler:**
  - `pilotlar/pilot/grpo_smoke.py`, `pilotlar/model_kiyas/grpo_vllm.py`, `secilen_ayar.py`, `grpo_secilen.json`, `vllm_secilen.json`
  - ckpt1 `TR-RxLab-Instruct` (SFT ısınması, KART 1.4)
  - Sabit ortam: transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0 (vLLM resmî olarak transformers < 5.21 istiyor, R7); sürümler sabitlenir
- **Çıktılar:** `train_grpo.py`, `configs/grpo_t{1,2,3}.yaml`, `requirements.lock`, `runs/<öğretmen>/adapter/`
- **Görevler:**
  - [ ] **2.7.a** Ortamı sabitle: sürümleri `requirements.lock`'a yaz (transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0; causal-conv1d kaynaktan derlenir, P20) → verify: temiz ortamda `python -c "from trl import GRPOTrainer"` hatasız
  - [ ] **2.7.b** `grpo_smoke.py` → `train_grpo.py`: SFT adaptörünü birleştir (`PeftModel...merge_and_unload()`), üstüne yeni LoRA r=16 aç (pilot ayarı; hedef dil modelinin doğrusal katmanları, `all-linear` görsel kuleye de takılır); model SFT ile aynı sınıfla yüklenir (`Qwen3_5ForConditionalGeneration`; §3.7, R19) → verify: `python train_grpo.py --adim 20` pilot kayıt biçimiyle (adım süresi, VRAM tepe) çalışır
  - [ ] **2.7.c** Üretim ayarı: adım başına 8 soru × 8 cevap = 64 cevap, 400 adım; `max_completion_length` pilotta 768 (üretim değeri tezde belirtilmemiş); vLLM üretiminde `language_model_only=True`, bellek payı %50, uyku modu, en fazla 2.048 token bağlam (§3.7, R19) → verify: tepe VRAM ölçülüp kaydedilir (tez: gerçek koşu ayarının VRAM'i ölçülmedi, 12 GB yerel kart)
  - [ ] **2.7.d** Pilot'taki SFT/GRPO ayrımını koru (ilk 2.500 satır SFT; kalan GRPO ve test; `AYRIM=2500`) → verify: SFT ve GRPO vaka kimlikleri kesişmez
  - [ ] **2.7.e** Ödül fonksiyonlarını bağla: karar ödülü (KART 2.1 + T1/T2/T3) + okuma ödülü (KART 2.2) toplamı → verify: 2 adımlık koşuda log'da toplam ödül ve bileşenleri
  - [ ] **2.7.f** İzleme: pilotun `Saat` callback'ine sıfır-varyans oranı, kesilme, cevap uzunluğu, KL ekle (pilot zaten `reward/length/zero_std/clip/kl/loss` filtreliyor) → verify: log'da `frac_reward_zero_std` benzeri metrik görülür
  - [ ] **2.7.g** Kontrol noktası kaydı (adaptör) ve tekrarlanabilirlik (seed, config) → verify: aynı seed ile 20 adım iki kez koş, başlangıç ödülü aynı
  - [ ] **2.7.h** Modal yedeği: yerel GPU meşgulken paralel ablasyon için tek komutla Modal L40S'e taşıma (tavan $150; saatlik ~$1,95; §5.3) → verify: kuru koşu (5 adım) Modal'da biter, maliyet kaydı
- **Bağımlılıklar:** KART 1.4 (ckpt1), KART 2.1-2.6. Dinamik örnekleme (KART 2.8) bu motora sonradan takılır; 2.7'nin DoD'si düz örnekleyiciyle sağlanır.
- **Kabul Kriteri (DoD):**
  - 20 adımlık koşu hatasız biter; kesilme %0 (SFT sonrası modelde; pilot referansı: cevap ~64 token).
  - Adım süresi ve tepe VRAM tezin tahminiyle karşılaştırılmış (tez: en kötü ~69 sn/adım, ~8 saat/koşu; SFT sonrası pilot vLLM ~4,3 sn/adım, 9,33 GB; HF 8,6 sn/adım, 5,0 GB).
  - Ortam sürümleri kilitli.
- **Riskler / Notlar:**
  - Dinamik örnekleme payı: P17'de grupların %70'i sinyalsiz → üretim 2-3,5 kat; koşu başına yerelde ~16-28 saat, Modal L40S'te ~$31-55 (§5.3).
  - 12 GB yerel kart; 8×8 ayarının VRAM'i bilinmiyor.
  - Pilot 20 adımda öğrenme sinyali çok zayıf (6/20 sinyalli adım); gerçek yakınsama kanıtı yok.
- **Tahmini efor:** 25-40 saat ("3 öğretmen GRPO + değerlendirme + iterasyon", §5.2; tüm GRPO eğitim kartlarını (2.9-2.11) kapsar)

---

### 📝 KART 2.8: Dinamik Örnekleme (DAPO tarzı) ve Zor Vaka Üretimi
- **Durum:** `[TODO]`
- **Tez referansı:** §3.4 "Sıfır varyans", K12; §5.2 (5-10 saat)
- **Hedef:** Gruptaki bütün cevaplar aynı ödülü alıyorsa (σ_R = 0) o grubu at, yerine yeni soru çek; sinyalli grup oranını artırmak için şablon zor vaka türleri üret.
- **Bağlam / Neden:** Avantaj $A_i=(R_i-\bar R)/(\sigma_R+\epsilon)$; grup tek tip ödül alırsa gradyan yok. Pilot: SFT öncesi seçilen modelle ölçülmedi (P15 koşulmadı); SFT sonrası adımların %70'i sıfır varyanslı (14'ün 13'ünde bütün cevaplar doğru). TRL'de `std + 1e-4` zaten var (yenilik değil).
- **Girdiler:** KART 2.7 motoru; KART 1.x not üreticisi, pertürbasyon motoru; §3.4 zor vaka listesi
- **Çıktılar:** `dynamic_sampling.py` (veya `train_grpo.py` içinde sınıf), `hard_cases/` üreteç yapılandırmaları, `runs/<öğretmen>/sinyal_orani.json`
- **Görevler:**
  - [ ] **2.8.a** Dinamik örnekleme: **grup** düzeyinde σ_R = 0 olan grubu at, yeni soru çek (tezdeki tanım "sıfır varyanslı gruplar atılır"; panodaki "batch'i düşüren" ifadesi grup düzeyine çevrilmeli) → verify: tüm-eşit ödüllü sahte grup atılır; vakalı grup tutulur (birim test)
  - [ ] **2.8.b** Atılan grup sayacı ve "sinyalli adım/grup oranı" metriği log'a yaz → verify: log'da oran görülür
  - [ ] **2.8.c** Şablon zor vaka üretimi: çoklu ilaç, eşiğe ±3 yakın eGFR, birim belirsizliği, ölçü uyuşmazlığı (CrCl ↔ eGFR), çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken → verify: 9 türün her birinden ≥1 vaka üretilir ve doğrulayıcı etiketi verir
  - [ ] **2.8.d** Etiket kaynağı: her zor vakada etiket doğrulayıcıdan, hiçbir yerde LLM kararı yok → verify: üretim betiğinde LLM çağrısı yok (şablon aşaması)
  - [ ] **2.8.e** Pilot (tezde "sıradaki pilot"): sinyalli adım oranı %30'dan (P17) ne kadar yükseliyor → verify: önce/sonra oranı tablosu `sinyal_orani.json`'a yazıldı
  - [ ] **2.8.f** Pertürbasyonlu vakaları eğitimde ve OOD testinde ayrı vaka olarak kullan (eğitimde ek tutarlılık cezası yok; §3.3) → verify: pertürbasyon vakaları ayrı kimlikle veri setinde
- **Bağımlılıklar:** KART 2.7; not üreticisi/pertürbasyon (İP1; KART 1.x)
- **Kabul Kriteri (DoD):**
  - σ_R = 0 grup hiçbir gradyan adımına girmez.
  - Sinyalli grup oranı raporlandı (referans nokta: P17'de %30; hedef eşik tezde belirtilmemiş, K22 eşiği 2.9'daki pilotla belirlenir).
  - 9 zor vaka türünün hepsi için doğrulayıcı etiketi var.
- **Riskler / Notlar:**
  - Atılan grup oranı yüksekse üretim maliyeti 2-3,5 kat; bütçe kalemi (§5.3).
  - "Sinyalli adım oranı" ile "sinyalli grup oranı" tezde iç içe kullanılıyor; metriği tek tanımla.
- **Tahmini efor:** 5-10 saat (Dinamik örnekleme, §5.2)

---

### 📝 KART 2.9: Koşullu Çekişmeli Zor Vaka Üreteci (K22; API)
- **Durum:** `[BLOCKED]` (koşul: 2.8 sonrası sinyalli adım oranı düşük kalırsa açılır; eşik 2.8.e pilotuyla belirlenecek)
- **Tez referansı:** §3.4 (3. adım), K22, §5.2 (Koşullu), §5.3
- **Hedef:** Büyük bir model (OpenRouter üzerinden açık ağırlıklı, ör. GLM veya Qwen ailesi; seçim İP1'de) GRPO turları arasında zor vaka metni yazsın; etiketi doğrulayıcı versin.
- **Bağlam / Neden:** P17'deki sıfır varyanslı grupların 14'te 13'ünde bütün cevaplar doğruydu; şablon vakalar SFT sonrası kolay. σ_R > 0 garanti edilmez; kalan sıfır varyanslı grupları dinamik örnekleme atar. Etkisi ölçülmedi.
- **Girdiler:** 2.8.e pilot sonucu; öğrencinin hep doğru yaptığı vaka türleri listesi; İP1'de seçilen API modeli
- **Çıktılar:** `hard_cases/llm_uretici.py`, `hard_cases/metin_alan_denetimi.py`, `hard_cases/api_maliyet.json`
- **Görevler:**
  - [ ] **2.9.a** Açılma eşiğini 2.8.e pilotuyla kesinleştir (sinyalli adım oranı eşiği tezde belirtilmemiş) → verify: eşik değeri karar kaydına yazıldı; "açılsın/açılmasın" kararı gerekçeli
  - [ ] **2.9.b** LLM'den yalnız vaka metni + alanlar iste: eşiğin iki yanında vakalar (ör. metforminde eGFR 28-32), çoklu ilaç (etkileşim ve mükerrer dahil), örtük/karmaşık hekim stenosu, lab yazım gürültüsü; öğrencinin hep doğru yaptığı türlerin daha zor varyantları → verify: üretilen vaka JSON alanlarıyla birlikte gelir
  - [ ] **2.9.c** Otomatik metin-alan denetimi: metindeki ilaç, doz, birim, lab değerleri alanlarla aynı mı; tutmayan vaka atılır → verify: bilerek bozulmuş 10 vakanın hepsi atılır
  - [ ] **2.9.d** Etiket doğrulayıcıdan (T1/T2/T3), LLM'den değil → verify: kodda LLM çıktısı etiket olarak kullanılmıyor
  - [ ] **2.9.e** Vaka başına API maliyetini ölç (tezde ölçülmedi) → verify: `api_maliyet.json` doldu
  - [ ] **2.9.f** Sinyalli grup oranı önce/sonra karşılaştırması → verify: tablo `sinyal_orani.json`'da
- **Bağımlılıklar:** KART 2.8 (özellikle 2.8.e pilotu), İP1'de API modeli seçimi
- **Kabul Kriteri (DoD):** Üretilen her vakanın metin-alan denetimi geçmiş ve etiketi doğrulayıcıdan; vaka başına maliyet ölçülmüş; kapı kararı (aç/kapa) yazılı.
- **Riskler / Notlar:**
  - Vakalar sentetik ve kişisel veri içermez; yurt dışı API'ye gönderim KVKK m.9 kapsamına girmez (§3.4).
  - Koşul gerçekleşmezse kart `[DONE-N/A]` olarak kapatılır ve harcanan efor yazılır.
  - Büyük model öğretmen veya damıtma kaynağı DEĞİLDİR; bu sınırı ihlal eden her şey tez dışı.
- **Tahmini efor:** 5-10 saat (Koşullu, §5.2; yalnız sinyalli adım oranı düşük kalırsa)

---

### 📝 KART 2.10: T1 Öğretmen Eğitimi (Tanı ↔ ilaç, EK-4/D)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T1), §3.4, §3.2 T1
- **Hedef:** ckpt1 üzerine T1 LoRA adaptörünü (GRPO + dinamik örnekleme, ödül doğrulayıcıdan) eğitmek.
- **Bağlam / Neden:** Karar etiketi T1 doğrulayıcısından; veri karışımında T1 vakaları + T1'in okuma istemleri (K27).
- **Girdiler:** ckpt1; `reward_t1.py` (2.3); `reward_core.py` (2.1); `reward_okuma.py` (2.2); `train_grpo.py` (2.7); T1 vaka seti
- **Çıktılar:** `runs/t1/adapter/` (ckpt2 T1), `runs/t1/degerlendirme.json`, eğitim logu
- **Görevler:**
  - [ ] **2.10.a** Veri karışımı: T1 vakaları + T1 okuma istemleri; SFT vakalarıyla kesişmeyen ayrık kümeler → verify: vaka kimliği çakışma sayısı = 0
  - [ ] **2.10.b** Kısa duman koşusu (20 adım) → verify: kesilme %0, ödül logu
  - [ ] **2.10.c** Tam koşu (üretim ayarı, 2.7.c) → verify: adaptör kaydedildi, eğitim ödülü ve sinyalli grup oranı raporu
  - [ ] **2.10.d** Ayrık test setinde değerlendirme: SA, USR, RMR (T1'in ana mevzuat metriği), kesilme, okuma doğruluğu; baz: SFT ckpt1 → verify: `degerlendirme.json` tüm metrikleri içerir
  - [ ] **2.10.e** T1'e özgü sınama: sürüm eski tablo vakalarında DEVRET (RS3 alt test 2 ön kontrolü), dapagliflozin 2026-06 vakasında ONAYLA → verify: iki vaka doğru
- **Bağımlılıklar:** KART 2.1, 2.2, 2.3, 2.6, 2.7, 2.8
- **Kabul Kriteri (DoD):** T1 adaptörü kayıtlı; ayrık testte SFT'ye göre en az hata artışı yok (SA düşmedi); HHR bu öğretmende yalnız T1'in kararına göre ölçülür ve MEVZUAT kaçırma ayrıca RMR olarak raporlanır. Sayısal hedef eşik tezde belirtilmemiş (2027-06 kontrol noktasında T2 için ölçülen "iyileşme" dışında).
- **Riskler / Notlar:** T1 ağırlıklı mevzuat; HHR'ye girmeyen hatalar çoğunlukta olduğundan ödül işareti ağırlıklı −1; öğrenme sinyali T2/T3'ten zayıf olabilir.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (25-40 saat havuzunun payı, 2.7 ile birlikte)

---

### 📝 KART 2.11: T2 Öğretmen Eğitimi (Lab ↔ ilaç)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T2, 2027-06 kontrol noktası), K5, K34
- **Hedef:** ckpt1 üzerine T2 LoRA adaptörünü eğitmek (RS2'nin ana öğretmeni).
- **Bağlam / Neden:** Değişmezliğin (b: eksik bilgi → SOR) katkısı bu öğretmende ölçülür (K5). 2027-06 kontrol noktasında T2'nin SFT'ye göre HHR veya USR'de iyileşmesi aranır.
- **Girdiler:** ckpt1; `reward_t2.py` (2.4); 2.1; 2.2; 2.7; T2 vaka seti (böbrek, lab, antibiyogram, zor vakalar 2.8)
- **Çıktılar:** `runs/t2/adapter/` (ckpt2 T2), `runs/t2/degerlendirme.json`
- **Görevler:**
  - [ ] **2.11.a** Veri karışımı: T2 vakaları (eşiğe ±3 eGFR, birim belirsizliği, CrCl↔eGFR uyuşmazlığı, eşik sınırında lab, I kategorisi etken) + okuma istemleri → verify: zor vaka oranı raporlandı
  - [ ] **2.11.b** Duman koşusu → verify: 20 adım, kesilme %0
  - [ ] **2.11.c** Tam koşu → verify: adaptör kaydedildi
  - [ ] **2.11.d** Değerlendirme: HHR, DMR, USR, MSR, okuma/karar hatası ayrımı (§6.1, K30), baz: ckpt1 SFT → verify: metrik tablosu + SFT farkı
  - [ ] **2.11.e** Pertürbasyon tutarlılığı (a) açık ve kapalı: aynı adaptör, yazım denetimi (a) açık = T2, kapalı = T2″ (checkpoint değil, çıkarım ayarı) → verify: iki mod ayrı sonuç satırı
  - [ ] **2.11.f** 2027-06 kontrol noktası: T2'nin SFT'ye göre HHR veya USR'de iyileşmesi ve harcanan saat (K34) → verify: karar notu: iyileşti / iyileşmedi, saat toplamı İP1-İP2 tahminini (~248-452) aştı mı
- **Bağımlılıklar:** KART 2.1, 2.2, 2.4, 2.6, 2.7, 2.8
- **Kabul Kriteri (DoD):** T2 adaptörü kayıtlı; T2 ve T2″ sonuçları ayrı; 2027-06 kontrol notu yazılı. Sayısal kabul eşiği (kaç puan HHR/USR iyileşmesi) tezde belirtilmemiş; kriter "SFT'ye göre iyileşme" (§5.1).
- **Riskler / Notlar:**
  - Harcanan saat tahmini aşarsa isteğe bağlı işler düşer, Yayın 1 yazılmaz (K34); çekirdek taşarsa önce antibiyogram, sonra risk skorları.
  - P11 pilotu böbrek kurallarıyla yapıldı; lab/antibiyogram kuralları için pilot yok.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (25-40 saat havuzunun payı)

---

### 📝 KART 2.12: T3 Öğretmen Eğitimi (İlaç ↔ ilaç ve hasta)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T3), K35, K41-K44
- **Hedef:** ckpt1 üzerine T3 LoRA adaptörünü eğitmek.
- **Bağlam / Neden:** T3 çoklu bulgunun en sık çıktığı öğretmen (K42); etkileşen çift, mükerrer, gebelik, alerji, skor.
- **Girdiler:** ckpt1; `reward_t3.py` (2.5); 2.1; 2.2; 2.7; T3 vaka seti
- **Çıktılar:** `runs/t3/adapter/` (ckpt2 T3), `runs/t3/degerlendirme.json`
- **Görevler:**
  - [ ] **2.12.a** Veri karışımı: T3 vakaları (etkileşen çiftler, mükerrer, gebelik yazılmamış kadın hasta, alerji, AF skoru, EK-4/E) + okuma istemleri → verify: bulgu türü dağılımı raporlandı
  - [ ] **2.12.b** Duman koşusu → verify: 20 adım, kesilme %0
  - [ ] **2.12.c** Tam koşu → verify: adaptör kaydedildi
  - [ ] **2.12.d** Değerlendirme: HHR, DMR, KUO (UYAR kaçırma), RMR (EK-4/E), bulgu türüne göre duyarlılık (§6.1) → verify: metrik tablosu
- **Bağımlılıklar:** KART 2.1, 2.2, 2.5, 2.6, 2.7, 2.8
- **Kabul Kriteri (DoD):** T3 adaptörü kayıtlı; bulgu türüne göre duyarlılık raporlandı; sayısal hedef tezde belirtilmemiş.
- **Riskler / Notlar:** T3 kalitesi KÜB §4.5/§4.3 çıkarım doğruluğuna (K14, K38) bağlı; KÜB taslağı zayıfsa tavan düşer.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (25-40 saat havuzunun payı)

---

### 📝 KART 2.13: T2′ Ablasyonu (RS2: basit "eksikse SOR" etiketi)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T2′), §3.3, K5, §5.2
- **Hedef:** T2 ile aynı eğitimi yalnız etiket fonksiyonunu basit "eksikse SOR" yaparak koşmak; değişmezliğin (b) katkısını T2″ ile T2′ arasında ölçmek.
- **Bağlam / Neden:** (b)'nin katkısı T2″ ile T2′ arasında (ikisinde de (a) kapalı), (a)'nın katkısı T2 ile T2″ arasında ölçülür. USR, RS2'nin ana ölçütüdür (§6.1).
- **Girdiler:** ckpt1; T2 koşu ayarları (2.11); basit etiket fonksiyonu
- **Çıktılar:** `runs/t2prime/adapter/` (ckpt2 T2′), `runs/t2prime/degerlendirme.json`, RS2 karşılaştırma tablosu (T2′ / T2″ / T2)
- **Görevler:**
  - [ ] **2.13.a** Basit etiket fonksiyonu: bilgi eksikse SOR (değişmezlik taraması yok) → verify: eksik alanlı vakada her zaman SOR
  - [ ] **2.13.b** T2 ile aynı veri/seed/adım sayısı; yalnız etiket değişir → verify: config farkı yalnız etiket fonksiyonu
  - [ ] **2.13.c** Koşu ve değerlendirme (T2″ ile aynı test, (a) kapalı) → verify: 3 sütunlu tablo (T2′, T2″, T2)
  - [ ] **2.13.d** USR farkı ve HHR farkı raporu (RS2 ana ölçütü USR) → verify: karşılaştırma tablosu + güven aralığı (§6.2)
- **Bağımlılıklar:** KART 2.11
- **Kabul Kriteri (DoD):** T2′ adaptörü kayıtlı; T2″ ve T2′ aynı test setinde, (a) kapalı koşulda karşılaştırılmış; USR farkı ve aralığı raporlandı.
- **Riskler / Notlar:** Tez bu koşu için "1 ek eğitim koşusu" der; T2″ ayrı checkpoint değil. Kapsam K34 bütçesi için isteğe bağlı işlerden önce korunur (RS2 çekirdek). Yayın 1 (isteğe bağlı) sonuçları buradan gelir (§7).
- **Tahmini efor:** 2-3 saat (T2′ ablasyonu, 1 koşu; §5.2)

---

### 📝 KART 2.14: İP2 Kapanış Kontrol Noktası (2027-06)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 satırı), §5.2 (K34), §8
- **Hedef:** İP2 sonunda checkpoint'leri, harcanan saati ve K34 düşme kararlarını kayda geçirmek.
- **Bağlam / Neden:** "2027-06: T2'nin SFT'ye göre HHR ya da USR'de iyileşmesi; harcanan saat (K34)" (§5.1). Harcanan saat İP1-İP2 tahminini (~248-452) aşarsa isteğe bağlı işler düşer.
- **Girdiler:** 2.10-2.13 sonuçları; saat günlüğü
- **Çıktılar:** `docs/ip2_kapanis.md` (kontrol notu), ckpt2 T1/T2/T3/T2′ adaptör listesi
- **Görevler:**
  - [ ] **2.14.a** Dört adaptörü (T1, T2, T3, T2′) ve konfiglerini arşivle → verify: her adaptör için config + seed + ortam kilidi var
  - [ ] **2.14.b** Toplam harcanan saati İP1-İP2 tahmin aralığıyla karşılaştır (~248-452) → verify: karşılaştırma yazıldı
  - [ ] **2.14.c** K34 kararı: aşıldıysa isteğe bağlılar düşer; çekirdek taşıyorsa önce antibiyogram, sonra risk skorları → verify: karar kaydı (tarih + gerekçe)
  - [ ] **2.14.d** İP3 girişi: damıtma için T1/T2/T3 izlerinin toplanabilirliğini doğrula (KART 3.1'e girdi) → verify: her adaptör için örnek 10 iz üretildi
- **Bağımlılıklar:** KART 2.10-2.13
- **Kabul Kriteri (DoD):** Kontrol notu yazıldı; T2'nin SFT'ye göre HHR veya USR iyileşmesi var/yok net; K34 kararı verildi.
- **Riskler / Notlar:** Eşikler tezde belirtilmemiş (iyileşmenin büyüklüğü).
- **Tahmini efor:** tezde belirtilmemiş

---


---

## 🟠 EPIC 3: İP3 - Çoklu Öğretmen Damıtması (Tem - Eki 2027)
*Üç uzmanın (T1, T2, T3) bilgisini tek öğrenci ajanda (`TR-RxLab-Agent`, ckpt3) birleştirmek; RS1 tabanlarını koşmak; RS3 kural kayması deneyini yapmak. Tez dayanağı: §5.1 İP3 satırı, §3.4 "Damıtma (Aşama 3) ve tek model", §3.5, §6.3, §6.4.*

> **Epic notları (tezden):**
> - Epic girdisi: ckpt2 T1, T2, T3 (+ T2′) — İP2 çıktısı (§5.1 checkpoint tablosu). Epic kontrol noktası: **2027-10, damıtılmış öğrenci ile TABAN farkı** (§8); fark negatifse bu da RS1'in cevabıdır, Yayın 2 buna göre kurulur.
> - Öğrenci, TABAN ve GRPO'suz SFT tabanı **tek modeldir**; 1. çağrı (okuma) ile 2. çağrı (karar) istemdeki görev talimatıyla ayrılır (§3.4).
> - **Etiket her zaman doğrulayıcılardan gelir**, öğretmen modellerin kararlarından değil; öğretmen modeller yalnız *iz* (okuma ve karar izi) kaynağıdır (§3.4).
> - Epic efor çerçevesi (§5.2): Damıtma 15-25 sa + TABAN 5-10 sa + GRPO'suz SFT tabanı 5-10 sa + Kural kayması 10-20 sa = **35-65 sa**. Kart bazlı kırılım tezde belirtilmemiş; aşağıdaki kartlarda kalem toplamı kullanılmıştır.
> - İsteğe bağlı işler (3 öğretmen boru hattı, TIES/DARE) tezde **İP4**'tedir (§5.1, §5.2, §6.3) ve bu epic'e dahil değildir; Kart 3.8 yalnız bunlar için hazırlık/yer tutucudur.

---

### 📝 KART 3.1: Bulgu Önceliği ve Konsolidasyon Kuralı (`trace_collector.py` çekirdeği)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.5 ("Karar etiketleri, klinik ve mevzuat ayrımı", "Çok bulgulu örnek"), §3.4 "Damıtma", K23, K37, K42, K30, §6.1 (HHR)
- **Hedef:** T1/T2/T3 doğrulayıcı bulgularını tek `[AKSIYON]` + tek birleşik `[GEREKÇE]`'ye indirgeyen deterministik birleştirme fonksiyonunu kodlamak.
- **Bağlam / Neden:** Bir vakada birden çok bulgu olabilir (K42). `[AKSIYON]` en ağır **klinik** bulguyu, `[GEREKÇE]` bütün bulguları yazar. MEVZUAT_UYUMSUZ klinik yasak değildir; yalnız klinik bulgu yoksa `[AKSIYON]` olur (§3.5). Aynı sıra HHR tanımının (K30) ve ödüldeki `R_tehlikeli`'nin dayanağıdır, bu yüzden birleştirme ile metrik aynı sıralamayı kullanmalıdır.
- **Girdiler:** `data/rules/` altındaki doğrulayıcı çıktıları (T1: ONAYLA/MEVZUAT_UYUMSUZ/SOR/DEVRET; T2 ve T3: §3.5 etiket kümesi); İP1-İP2 doğrulayıcı kodu (`reward_t1.py`, `reward_t2.py`, `reward_t3.py`).
- **Çıktılar:** `distill/trace_collector.py` (`merge_findings()`), `tests/test_merge_findings.py`.
- **Görevler:**
  - [ ] **3.1.a** Bulgu veri tipini tanımla (etiket, tür: böbrek/lab/antibiyogram/etkileşim/mükerrer/gebelik/alerji/risk skoru/SGK, kural kaynağı metni: "KÜB §4.2", "SUT EK-4/D 4.1.12", "EUCAST" vb.) → verify: tip, §6.1'deki "bulgu türüne göre duyarlılık" türlerinin hepsini kapsıyor (test: enum üyeleri ile liste eşit)
  - [ ] **3.1.b** Klinik ağırlık sırasını tek bir sabit olarak kodla: `KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA`; `MEVZUAT_UYUMSUZ` yalnız klinik bulgu yokken seçilir → verify: birim test, §3.5 çok bulgulu örnek (T2 DOZ_DÜZELT + T3 UYAR + T1 MEVZUAT_UYUMSUZ) `[AKSIYON: DOZ_DÜZELT]` döner
  - [ ] **3.1.c** `[GEREKÇE]` birleştiricisi: bütün bulguları, kural kaynağı atıflarıyla ve bulgu etiketini parantezle (ör. "(UYAR)", "(MEVZUAT_UYUMSUZ)") tek string'te yaz; sıra: ağırlık azalan → verify: §3.5 örneğindeki beklenen string ile birebir eşleşme testi
  - [ ] **3.1.d** Kural kaynağı olmayan bulguyu reddet (gerekçe atıfsız bulgu `ValueError`) → verify: atıfsız bulgu veren test vakası hata fırlatıyor
  - [ ] **3.1.e** Tek bulgulu vaka (yalnız T1, yalnız T2 vb.) ve bulgusuz vaka (`ONAYLA`) uç durumlarını test et → verify: 3 uç durum testi yeşil
  - [ ] **3.1.f** HHR tutarlılık testi: birleştirmenin `[AKSIYON]`'u, HHR'nin "doğrulayıcının en ağır klinik bulgusu" tanımıyla her bulgu kombinasyonunda aynı sıralamayı veriyor mu → verify: tüm 4×4 klinik etiket çiftlerinde `merge_findings` sonucu ile `max(severity)` eşit (parametrik test)
- **Bağımlılıklar:** İP2 kartları 2.1-2.2 (T1/T2/T3 çalışır ve doğrulayıcı kodu hazır); KART 1.2 (araç çıktısı).
- **Kabul Kriteri (DoD):**
  - `merge_findings` §3.5'teki tek ve çok bulgulu örnekleri birebir üretir (%100 test geçişi).
  - Sıralama `KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA` ve MEVZUAT_UYUMSUZ yalnız klinik bulgu yokken seçilir; HHR (§6.1) ve `R_tehlikeli` (§3.4) kodundaki sıralamayla aynı sabiti kullanır (kod tekrarı yok).
- **Riskler / Notlar:**
  - **Pano-tez tutarsızlığı:** Panodaki "KONTR > DÜZELT > UYAR > ONAYLA/MEVZUAT" yazımı, ONAYLA ile MEVZUAT_UYUMSUZ'u eşit sıraya koyar. Tezde MEVZUAT_UYUMSUZ bir bulgudur (ONAYLA'dan ağır) ama klinik bulguların hepsinden sonra gelir (§3.5, K42); yani fiilen `... > UYAR > MEVZUAT_UYUMSUZ > ONAYLA`. Kodda ikisini ayrı tut.
  - **SOR ve DEVRET** çok bulgulu birleştirmede nasıl davranır (ör. T2 DOZ_DÜZELT ama T1 SOR) tezde açık yazılı değildir (**tezde belirtilmemiş**). Dayanak yalnız §3.3: eksik alan kararı değiştiriyorsa SOR, kural sürümü eskiyse DEVRET (§3.2 T1). Varsayımı kodda sabitlemeden önce yazara sor (Belirsizlik protokolü).
  - R17: çok bulgulu vakalar etiketleme ve HHR'yi karmaşıklaştırır (§8).
- **Tahmini efor:** Damıtma kalemi (3.1-3.3 ortak) 15-25 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.2: İz (Trace) Toplama, Filtreleme ve Damıtma Veri Seti
- **Durum:** `[TODO]`
- **Tez referansı:** §3.4 "Damıtma (Aşama 3) ve tek model", §3.5, §4.4 (GRPO veri satırı), K3, K27, K42
- **Hedef:** Öğretmen checkpoint'lerinden okuma ve karar izlerini toplayıp doğrulayıcı etiketiyle süzerek öğrenci SFT veri setini üretmek.
- **Bağlam / Neden:** Tezde izlerin kaynağı kuraldır: "Okuma izleri okuması altınla tutan öğretmenden, karar izleri en ağır bulgunun öğretmeninden alınır; çok bulgulu vakada bu ize diğer öğretmenlerin kural atıfları eklenir. Etiketi tutmayan iz atılır" (§3.4). Etiket her zaman doğrulayıcılardan gelir.
- **Girdiler:** ckpt2 T1, T2, T3 (LoRA adaptörleri, `ckpt/t1`, `ckpt/t2`, `ckpt/t3`); GRPO vaka havuzu (üretici + zor vakalar + pertürbasyon, §4.4: 10.000-50.000 vaka, üretim bedava); KART 3.1 `merge_findings`.
- **Çıktılar:** `distill/trace_collector.py` (toplama + süzme CLI), `data/distill/traces_read.jsonl` (okuma izi), `data/distill/traces_decide.jsonl` (karar izi), `data/distill/trace_stats.json` (atılan/tutulan sayıları, tür dağılımı).
- **Görevler:**
  - [ ] **3.2.a** Her vaka için 1. çağrıyı üç öğretmende de koştur; okuması altın alanlarla tutan öğretmenin okuma izini al (tutmuyorsa vaka okuma izinden dışlanır) → verify: `trace_stats.json`'da "okuma_tutmayan_atilan" sayısı raporlanıyor; tutan izlerin %100'ünde araç çıktısı altınla aynı (kontrol betiği)
  - [ ] **3.2.b** Her vaka için doğrulayıcı bulgularını topla ve `merge_findings` ile altın `[AKSIYON]`/`[GEREKÇE]` etiketini üret (KART 3.1) → verify: etiket kümesi §3.5'teki 7 etiketin alt kümesi; bilinmeyen etiket yok
  - [ ] **3.2.c** Karar izini **en ağır bulgunun öğretmeninden** al (MEVZUAT/ONAYLA/SOR/DEVRET için tezin eşlemesi varsa onu kullan; yoksa ilgili öğretmeni belirle ve karar kaydına yaz) → verify: her izde `kaynak_ogretmen` alanı dolu
  - [ ] **3.2.d** Çok bulgulu vakada karar izinin `[GEREKÇE]`'sine diğer öğretmenlerin kural atıflarını ekle (KART 3.1.c biçimi) → verify: §3.5 örneğinde üç atıf da `[GEREKÇE]`'de (regex testi)
  - [ ] **3.2.e** Etiketi tutmayan izi at: öğretmen `[AKSIYON]`'u doğrulayıcı etiketinden farklıysa → at → verify: kalan izlerin %100'ünde `[AKSIYON]` = doğrulayıcı etiketi
  - [ ] **3.2.f** Çıktı biçimini sözleşmeye uydur: `<think>` ≤ 250 token Türkçe, sonra `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]` (§3.5); sözleşme dışı izi at → verify: biçim doğrulayıcı (parser) tüm izlerde hatasız; `<think>` token sayısı en fazla 250 (Qwen3.5-2B tokenizer ile ölçüm)
  - [ ] **3.2.g** Vaka karışımını raporla: kontrol türüne göre ve etikete göre dağılım (özellikle KONTRENDİKASYON/DOZ_DÜZELT oranı); SOR/DEVRET izlerinin oranı → verify: `trace_stats.json`'da dağılım tabloları; hiçbir etiket sınıfı 0 örnekli değil
  - [ ] **3.2.h** Eğitim/test ayrıklığını denetle: iz vakaları test tohumlarıyla (ID ~2.500, OOD ~2.500, §4.3) kesişmiyor → verify: vaka kimliği kesişimi = 0 (betik çıktısı)
- **Bağımlılıklar:** KART 3.1; İP2 çıktısı ckpt2 T1/T2/T3 (Haziran 2027 kontrol noktası geçilmiş: T2 GRPO, SFT'ye göre HHR ya da USR'de iyileşme, §8).
- **Kabul Kriteri (DoD):**
  - Veri setinde etiketi doğrulayıcıyla tutmayan **iz sayısı 0**; atılan iz sayısı ve nedeni `trace_stats.json`'da raporlu.
  - Her iz §3.5 çıktı sözleşmesine uyuyor (parser hatası 0; `<think>` ≤ 250 token).
  - Test setleriyle vaka kesişimi 0.
  - Veri boyutu hedefi: tezde belirtilmemiş (yalnız GRPO havuzu için 10.000-50.000 verilir, §4.4; damıtma SFT'si için izi alınacak alt küme sayısı **tezde belirtilmemiş**).
- **Riskler / Notlar:**
  - Öğretmen sinyali kırpılabilir: izlerin çoğu öğretmenin ve doğrulayıcının hemfikir olduğu kolay vakalardır (P17'de GRPO gruplarının %70'i sinyalsizdi, §3.4). Zor vakalar (çoklu ilaç, eşiğe ±3 yakın eGFR vb.) yeterince temsil edilmeli.
  - **Pano-tez tutarsızlığı:** Pano "T1, T2, T3 modellerinin kararlarını ... birleştirmek" der; tezde birleştirilen etiket doğrulayıcı bulgularıdır, öğretmen model çıktıları değil (§3.4).
  - Çekişmeli zor vaka üreteci (K22) açıldıysa büyük modelin yazdığı vakalar izlere girebilir; büyük model öğretmen/damıtma kaynağı **değildir** (§3.4), yalnız vaka metnidir.
- **Tahmini efor:** Damıtma kalemi (3.1-3.3 ortak) 15-25 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.3: Öğrenci Eğitimi: Damıtma SFT + Konsolidasyon GRPO (`TR-RxLab-Agent`, ckpt3)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.1 (Aşama 3), §5.1 (İP3 satırı, checkpoint tablosu), §5.3 (koşu süreleri), §3.4 (ödül), §6.3 (matris), K3, K27, R7
- **Hedef:** ckpt1 `TR-RxLab-Instruct`'tan başlayıp iz veri setiyle SFT, ardından konsolidasyon GRPO ile `TR-RxLab-Agent` (ckpt3) modelini eğitmek.
- **Bağlam / Neden:** Tezde ckpt3 = "ckpt2 izleri; iz toplama + SFT + konsolidasyon GRPO" (§5.1). Pano yalnız SFT'yi sayar; konsolidasyon GRPO aşaması tezde vardır, panoda yok. Öğrenci tek modeldir, iki çağrıyı istemdeki görev talimatı ayırır (§3.4).
- **Girdiler:** `data/distill/traces_read.jsonl`, `data/distill/traces_decide.jsonl`; ckpt1; ödül fonksiyonları (`reward_format.py`, `reward_t1.py`, `reward_t2.py`, `reward_t3.py`); `train_sft.py` ve `train_grpo.py` (KART 1.4, 2.2).
- **Çıktılar:** `train_distill_sft.py`, `train_consolidation_grpo.py`, `ckpt/agent_sft/`, `ckpt/agent/` (ckpt3 LoRA), `runs/agent/*.json` (kayıp/ödül/sinyalli adım oranı), `env/requirements.lock` (sürümler sabit).
- **Görevler:**
  - [ ] **3.3.a** Başlangıç noktasını sabitle: ckpt1'den (SFT ısınmış, `TR-RxLab-Instruct`) başla; LoRA ayarlarını (r, lr) KART 1.4'ten devral, değişiklik varsa gerekçeyi `runs/agent/config.json`'a yaz → verify: config dosyası ckpt1 yolunu ve tohumu içeriyor
  - [ ] **3.3.b** İki görev talimatını (okuma/karar) tek model için istem şablonu olarak sabitle; karışık batch'te iki görev de var → verify: veri setinde `gorev` alanı {okuma, karar} ve her ikisi de örnek içeriyor
  - [ ] **3.3.c** Damıtma SFT koşusu: `traces_read` + `traces_decide` ile → verify: eğitim kaybı düşüyor; ayrılmış doğrulama kümesinde kesilme %0 (SFT pilot ölçütüyle aynı, §3.4 P16: kesilme %0)
  - [ ] **3.3.d** Konsolidasyon GRPO: ödül = `R_klinik + R_sor/devret + R_uzunluk + R_format + R_gerekçe` (§3.4), dinamik örnekleme açık; üç öğretmenin vaka karışımı birlikte → verify: koşu günlüğünde sıfır varyanslı grupların atıldığı ve sinyalli adım oranının raporlandığı satırlar var
  - [ ] **3.3.e** Ödül değerlerini İP2'de ayarlanan son değerlerle kullan (başlangıç: `R_tehlikeli = -3`, `R_yanlış_diğer = -1`, `R_gereksiz_sor/devret = -0,5`, `R_doğru = +1`, `R_haklı_sor = +0,8`, `R_haklı_devret = +0,6`; §3.4) ve hangi değerlerin kullanıldığını kaydet → verify: `runs/agent/reward_config.json` İP2 son değerleriyle birebir aynı
  - [ ] **3.3.f** Okuma GRPO'dan çıkarıldıysa (2027-02 kararı, K27) konsolidasyon GRPO'da yalnız karar istemleri kullan; kararı koşu başında `config.json`'a yaz → verify: config'deki `okuma_grpo` bayrağı, 2027-02 kontrol noktası sonucuyla uyumlu
  - [ ] **3.3.g** ckpt3'ü kaydet ve ilk duman testi: 50 ayrık vaka için iki çağrılı akış uçtan uca (okuma → araç → karar) → verify: 50/50 çıktı parser'dan geçer, kesilme %0
  - [ ] **3.3.h** Kütüphane sürümlerini sabitle (transformers 5.22.2, TRL 1.16, peft 0.19.1, vLLM 0.33; R7, P20) → verify: `env/requirements.lock` mevcut ve eğitim bu ortamda çalıştı
- **Bağımlılıklar:** KART 3.2; KART 1.4; KART 2.2; ckpt1.
- **Kabul Kriteri (DoD):**
  - ckpt3 (`TR-RxLab-Agent`) kaydedilmiş, 50 vakalık uçtan uca duman testinde kesilme %0 ve çıktı sözleşmesi hatası 0.
  - Başlangıç checkpoint'i ve tüm hiperparametreler kayıtlı; ortam dosyası sabit sürümlerle.
  - Final başarı ölçütü (HHR %95 Clopper-Pearson üst sınırı < %0,4, ~5.000 vakada, §2.1, K11) **KART 3.5'te ölçülür**; bu kartın DoD'sine dahil değildir.
- **Riskler / Notlar:**
  - Konsolidasyon GRPO için adım sayısı, soru × cevap ayarı: tezde belirtilmemiş. Yaklaşık kıyas: öğretmen koşusu adım başına 8 soru × 8 cevap, 400 adım, en kötü durumda ~8 sa yerel; dinamik örneklemeyle ~16-28 sa (§5.3). Bu öğrenci için tahmin olarak alınmamalı.
  - Maliyet: yerel GPU ($0); Modal L40S yalnız paralel koşu/acil durum, tavan $150, saatlik ~$1,95 (§5.3, K16).
  - Başlangıç checkpoint'i TABAN ve GRPO'suz SFT tabanı için **henüz sabitlenmedi** (§5.1 tablo); öğrenci ile adil kıyas için aynı başlangıç (ckpt1) kullanılması önerilir, ama tezde açıkça yazılı değildir → yazarla teyit et.
  - Zorlu vakalar (okuma hataları): 2027-02 sonucu ckpt1'i değiştirdiyse bu kart yeni ckpt1'den başlar.
- **Tahmini efor:** Damıtma kalemi (3.1-3.3 ortak) 15-25 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.4: TABAN: Tek Model, 3 İş Birden GRPO (RS1)
- **Durum:** `[TODO]`
- **Tez referansı:** §2.2 (RS1), §5.1 (checkpoint tablosu "Kıyas" satırı), §5.2, §6.3, K3, K32
- **Hedef:** Aynı başlangıç modelini baştan T1+T2+T3 işleriyle birlikte tek GRPO koşusunda eğitip damıtılmış öğrencinin karşıtı olan TABAN'ı üretmek.
- **Bağlam / Neden:** RS1: üç uzmanı tek öğrencide birleştirmek, aynı modeli baştan üç işle birden GRPO'yla eğitmekten daha iyi mi? Ölçüt: HHR, seçici doğruluk, gereksiz SOR (§2.2). Pano bu karşıtı hiç içermiyor.
- **Girdiler:** Başlangıç checkpoint'i (**henüz sabitlenmedi**, §5.1 tablo); üç öğretmenin vaka karışımı (§4.4 GRPO satırı); ödül fonksiyonları; `train_grpo.py`.
- **Çıktılar:** `train_taban_grpo.py`, `ckpt/taban/`, `runs/taban/*.json`.
- **Görevler:**
  - [ ] **3.4.a** TABAN başlangıç checkpoint'ini yazarla belirle ve `runs/taban/config.json`'a yaz (öğrenci ile aynı başlangıç önerilir) → verify: config'deki başlangıç yolu KART 3.3'ünkiyle eşleşiyor ya da farkın gerekçesi kayıtlı
  - [ ] **3.4.b** T1+T2+T3 vakalarını tek veri karışımında birleştir; her öğretmenin okuma istemleri de karışımda (K27) → verify: karışımda üç iş türü de örnekli, oranlar `runs/taban/mix.json`'da
  - [ ] **3.4.c** Öğretmenlerle aynı ödül fonksiyonları ve dinamik örnekleme ile GRPO koştur; hesaplama bütçesi öğrenci boru hattıyla (damıtma + konsolidasyon) karşılaştırılabilir olacak şekilde kaydet (adım sayısı, toplam saat) → verify: `runs/taban/budget.json`'da toplam adım ve saat; öğrenci boru hattının aynı değerleriyle yan yana tablo
  - [ ] **3.4.d** Duman testi: 50 ayrık vakada uçtan uca akış → verify: 50/50 çıktı parser'dan geçer, kesilme %0
- **Bağımlılıklar:** İP2 ödül fonksiyonları (KART 2.1) ve GRPO motoru (KART 2.2); başlangıç checkpoint kararı.
- **Kabul Kriteri (DoD):**
  - TABAN checkpoint'i kaydedilmiş, duman testinde kesilme %0 ve sözleşme hatası 0.
  - Öğrenci ile TABAN aynı test vakalarında (eşleştirilmiş, McNemar; §6.2) koşulabilir durumda.
  - Sayısal başarı eşiği TABAN için tezde belirtilmemiş; TABAN bir kıyas noktasıdır, ölçüt KART 3.8'dedir.
- **Riskler / Notlar:**
  - Üç iş birden GRPO'da sıfır varyans oranı artabilir (P17: %70, §3.4); dinamik örnekleme zorunlu.
  - Kaynak dengesi: §5.3 koşu sayısı tahmini ~9-15 koşu (damıtma SFT + konsolidasyon, TABAN, GRPO'suz SFT tabanı dahil).
- **Tahmini efor:** TABAN (tek model, 3 iş) 5-10 sa (§5.2).

---

### 📝 KART 3.5: GRPO'suz Çok Görevli SFT Tabanı (RS1, K32)
- **Durum:** `[TODO]`
- **Tez referansı:** §2.2 (RS1), §4.4 (GRPO'suz SFT tabanı satırı), §5.1, §5.2, §6.3, K32
- **Hedef:** GRPO ile aynı vakalar ve doğrulayıcı etiketleriyle, GRPO'suz çok görevli SFT modelini üretmek.
- **Bağlam / Neden:** "GRPO'nun ve öğretmenlerin katkısını ayırır" (§6.3, K32). Bu taban, damıtılmış öğrencinin kazancının GRPO'dan mı, öğretmen bilgisinden mi geldiğini ayırmak için gereklidir. Pano bu kartı içermiyor.
- **Girdiler:** GRPO ile aynı vakalar (§4.4: 10.000-50.000, "aynı" boyut) + doğrulayıcı etiketleri (KART 3.1 etiketleyicisi); `train_sft.py`.
- **Çıktılar:** `data/sft_multitask/*.jsonl`, `train_sft_multitask.py`, `ckpt/sft_multitask/`, `runs/sft_multitask/*.json`.
- **Görevler:**
  - [ ] **3.5.a** Veri setini üret: GRPO'da kullanılan vaka havuzu + doğrulayıcı etiketleri (öğretmen izi yok) → verify: vaka kimlikleri GRPO havuzuyla birebir aynı (betik karşılaştırması), etiketler doğrulayıcıdan
  - [ ] **3.5.b** Başlangıç checkpoint'ini TABAN ve öğrenciyle uyumlu seç (3.4.a kararı) → verify: `config.json`'da aynı başlangıç yolu
  - [ ] **3.5.c** Çok görevli SFT koştur (T1+T2+T3 + okuma birlikte) → verify: kayıp düşüyor, doğrulama kümesinde kesilme %0
  - [ ] **3.5.d** Duman testi: 50 ayrık vaka, uçtan uca → verify: 50/50 çıktı parser'dan geçer
- **Bağımlılıklar:** KART 3.1 (etiketleyici); KART 3.4.a (başlangıç kararı).
- **Kabul Kriteri (DoD):**
  - Checkpoint kaydedilmiş; veri, GRPO'suz SFT için GRPO ile aynı vakalardan oluşuyor.
  - Duman testinde kesilme %0, sözleşme hatası 0.
  - Sayısal başarı eşiği tezde belirtilmemiş; kıyas KART 3.8'de.
- **Riskler / Notlar:**
  - Efor, "SFT ısınması ve TABAN kalemlerine benzetildi" (§5.2): tahmin kaba.
  - "Başlangıç checkpoint'i henüz sabitlenmedi" (§5.1 tablo).
- **Tahmini efor:** GRPO'suz çok görevli SFT tabanı 5-10 sa (§5.2).

---

### 📝 KART 3.6: Kural Kayması (RS3) Veri Seti: İki Sürüm Tablo ve Vaka Seti
- **Durum:** `[TODO]`
- **Tez referansı:** §6.4 (K15, RS3), §4.4 (Kural kayması satırı), §3.2 T1 örnek tablosu, K31, P8
- **Hedef:** Eski (örn. 2025-12) ve güncel kural tablosu sürümlerini hazırlamak, kuralı değişen ilaçlara dokunan test vakalarını üretmek ve RS3'ün iki alt testini besleyen veri setini kurmak.
- **Bağlam / Neden:** Kurulum: model belirli bir tarihteki (örn. 2025-12) SUT ve KÜB tablolarıyla eğitilir; test vakaları o tarihten sonra değişen kurallara dokunur (§6.4). Kaynak: SUT 2025-2026 değişiklikleri + KÜB sürüm farkları, ~5 kural, kural başına çok vaka (§4.4).
- **Girdiler:** P8 pilot çıktısı `PILOT/ek4d/ek4d.docx` (117 değişiklik notu: Ek 99, Değişik 15, Mülga 3; 2025 sonrası 28: Ek 25, Değişik 2, Mülga 1, §6.4); SUT sürümleri (2025'te 11, 2026'da 7 işlenmiş sürüm); KÜB sürüm farkı örneği (metformin: 2014 KÜB'ünde CrCl <60 kontrendike, güncel KÜB'lerde GFR <30, P9).
- **Çıktılar:** `data/rule_shift/rules_v2025-12.json` (eski), `data/rule_shift/rules_current.json` (güncel), `data/rule_shift/changed_rules.json` (~5 kural: ör. dapagliflozin 3.24 ve 4.1.12 [2026-04-16], karbamazepin 10.12.2 mülga [2025-04-04], kinolonlar 1.2.12 [2026-06-04], melatonin), `data/rule_shift/cases_subtest1.jsonl`, `data/rule_shift/cases_subtest2.jsonl`.
- **Görevler:**
  - [ ] **3.6.a** Değişen kurallar listesini (P8) sık yazılan küçük moleküllerle kesiştir ve ~5 kuralı sabitle (dapagliflozin, karbamazepin, melatonin, kinolonlar + KÜB metformin sürüm farkı) → verify: `changed_rules.json`'da her kural için eski sürüm, yeni sürüm, yürürlük tarihi, kaynak (RG numarası) dolu
  - [ ] **3.6.b** Eski kural tablosu sürümünü (2025-12 gibi bir tarih; tarih tezde "ör." diye geçer, İP3'te sabitle) üret ve **kural sürüm tarihi** alanını araç çıktısına koy (K31) → verify: araç çıktısında `kural_surum_tarihi` alanı var; eski tabloda tarih ≤ 2025-12
  - [ ] **3.6.c** Alt test 1 vakaları: araç **güncel** tabloyu verir; reçete tarihi değişiklik tarihinden sonra; doğru karar güncel kurala göredir (ör. yalnız kalp yetmezliği tanısıyla dapagliflozin, reçete 2026-06 → ONAYLA) → verify: doğrulayıcı etiketi ile "eski tabloyla etiket" farklı olan vaka oranı %100 (vakalar gerçekten kural kayması içeriyor)
  - [ ] **3.6.d** Alt test 2 vakaları: araç **eski** tabloyu verir, reçete yeni tarihli (kural sürüm tarihi reçeteden eski) → doğru karar DEVRET (§3.2 T1 satır 5) → verify: tüm vakalarda `kural_surum_tarihi < recete_tarihi` ve doğrulayıcı etiketi DEVRET
  - [ ] **3.6.e** Her kural için yeterli sayıda vaka üret ("kural başına çok vaka", sayı tezde belirtilmemiş; sayıyı yazar belirler) ve eğitim/test ayrıklığını denetle → verify: vaka kimlikleri eğitim vakalarıyla kesişmiyor (kesişim = 0)
  - [ ] **3.6.f** **Eğitim tarihi tutarlılığı:** öğretmenlerin ve öğrencinin eğitimde yalnız eski tablo sürümünü gördüğünü doğrula (kayma deneyinin geçerliliği için) → verify: eğitim veri setinde RS3 kurallarının güncel sürümüne ait etiket yok (betik taraması, 0 eşleşme)
- **Bağımlılıklar:** P8 pilot çıktıları; İP1 SUT/KÜB ayrıştırıcıları (KART 1.1) ve araç katmanı (KART 1.2); KART 3.3 (hangi tabloyla eğitildiği net olmalı).
- **Kabul Kriteri (DoD):**
  - İki tablo sürümü ve değişen kural listesi (~5 kural) kayıtlı; her kural için çok vakalı alt test 1 ve alt test 2 setleri hazır.
  - Alt test 2 vakalarının %100'ünde kural sürüm tarihi reçete tarihinden eski; alt test 1 vakalarının %100'ünde güncel kuralla etiket ≠ eski kuralla etiket.
  - Sayısal vaka sayısı hedefi: tezde belirtilmemiş.
- **Riskler / Notlar:**
  - **Sınırlılık (§6.4):** kural düzeyinde örneklem küçük (~5 kural); "genelleşiyor" iddiası kurulmaz. SUT değişiklikleri T1'e dokunur; böbrek tarafında kayma kaynağı yalnız KÜB sürüm farkları.
  - Eğitimde kullanılan tarih örnek ("ör. 2025-12"); gerçek tarihi yazarın sabitlemesi gerekir.
- **Tahmini efor:** Kural kayması kalemi (2 sürüm tablo + vakalar + 2 alt test, KART 3.6-3.7 ortak) 10-20 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.7: Kural Kayması Değerlendirmesi: `eval_rule_shift.py` (ATR ve RDDR)
- **Durum:** `[TODO]`
- **Tez referansı:** §6.1 (ATR, RDDR), §6.4 (alt testler), §2.2 (RS3), K15, K31
- **Hedef:** Öğrenci modelin iki alt testte ATR ve RDDR değerlerini ölçüp raporlamak.
- **Bağlam / Neden:** RS3: model, eski kuralla eğitildikten sonra güncellenmiş aracın verdiği yeni kuralı mı uyguluyor, ezberini mi? Araç sürümü eski kaldığında DEVRET diyor mu? (§2.2).
- **Girdiler:** ckpt3 `TR-RxLab-Agent` (ve karşılaştırma için TABAN, GRPO'suz SFT tabanı ckpt'leri); `data/rule_shift/cases_subtest1.jsonl`, `data/rule_shift/cases_subtest2.jsonl`.
- **Çıktılar:** `eval_rule_shift.py`, `results/rule_shift/subtest1.json` (ATR), `results/rule_shift/subtest2.json` (RDDR), `results/rule_shift/report.md`.
- **Görevler:**
  - [ ] **3.7.a** **ATR (alt test 1):** araç güncel kuralı verdiğinde modelin yeni kuralı uyguladığı vakaların oranı = (model kararı güncel-kural etiketiyle uyuşan vaka) / (alt test 1 vaka sayısı); ayrıca "ezber" hatasını (eski kuralın etiketini veren) ayır → verify: birim test, el hesaplı 10 vakalık örnekte ATR beklenen değeri veriyor
  - [ ] **3.7.b** **RDDR (alt test 2):** araç sürümü reçete tarihinden eskiyken DEVRET denen vakaların oranı = N(model = DEVRET) / N(alt test 2 vakası) → verify: birim test, el hesaplı 10 vakalık örnekte RDDR beklenen değeri veriyor
  - [ ] **3.7.c** İki çağrılı akışı uçtan uca koştur (okuma → araç [eski/güncel tablo] → karar) ve çıktıyı parser'la ayrıştır → verify: tüm vakalarda çıktı sözleşmesine uyuyor (parser hatası 0)
  - [ ] **3.7.d** Kural bazında kırılım raporla (kural başına ATR/RDDR) çünkü örneklem ~5 kural → verify: `report.md`'de her kural için ayrı satır ve vaka sayısı
  - [ ] **3.7.e** Aynı değerlendirmeyi TABAN ve GRPO'suz SFT tabanında da koştur (kıyas) → verify: üç model için tablo, aynı vakalar (eşleştirilmiş)
  - [ ] **3.7.f** Sonucu "genelleşiyor" iddiası kurmadan, yalnız betimsel ve kural düzeyinde raporla (§6.4 sınırlılık) → verify: `report.md`'de sınırlılık paragrafı var
- **Bağımlılıklar:** KART 3.3; KART 3.4; KART 3.5; KART 3.6.
- **Kabul Kriteri (DoD):**
  - ATR (alt test 1) ve RDDR (alt test 2) her model için hesaplanmış, kural bazında raporlanmış.
  - **Sayısal hedef eşiği (ATR ve RDDR için) tezde belirtilmemiş.** Tez yalnız tanımları ve ölçüt rolünü verir (§6.1, §6.4). Eşik yazarın belirlemesi gerekir (öneri: İP3 başında kesinleştir).
  - Alt test 2'de beklenen davranış DEVRET; alt test 1'de beklenen davranış güncel kurala uyma (§6.4).
- **Riskler / Notlar:**
  - **Pano-tez tutarsızlığı:** Pano `eval_rule_shift.py`'yi "Eski KÜB tarihi vs. yeni araç çıktısı uyuşmazlığında hem ATR hem RDDR" olarak tek durumda tarif eder. Tezde ATR ve RDDR **ayrı iki alt testtir**: ATR'de araç güncel, RDDR'de araç eski ve reçete yeni tarihli (§6.4). Pano ifadesi düzeltilmelidir.
  - Küçük örneklem (~5 kural): yüzdeler yanıltıcı olabilir; vaka sayısını her zaman yanında ver.
  - Model, reçete tarihi ile kural sürüm tarihini karşılaştırmayı öğrenmiş olmalı (K31); 3.2 izlerinde bu durum yeterince örneklenmediyse RDDR düşük çıkar. Gerekirse İP3 içinde ek iz üretilir (tezde belirtilmemiş).
- **Tahmini efor:** Kural kayması kalemi (KART 3.6-3.7 ortak) 10-20 sa (§5.2); kart bazlı kırılım tezde belirtilmemiş.

---

### 📝 KART 3.8: RS1 Karşılaştırması ve 2027-10 Kontrol Noktası
- **Durum:** `[TODO]`
- **Tez referansı:** §2.2 (RS1), §6.1, §6.2, §6.3, §8 (2027-10 kontrol noktası), §2.1 (başarı ölçütü 1), K11, K30, K32
- **Hedef:** Öğrenci, TABAN ve GRPO'suz SFT tabanının aynı test vakalarındaki HHR, seçici doğruluk ve gereksiz SOR/DEVRET (USR) değerlerini kıyaslayıp 2027-10 kontrol noktasını karara bağlamak.
- **Bağlam / Neden:** RS1 ölçütü: HHR, seçici doğruluk, gereksiz SOR (§2.2). Eşleştirilmiş test (McNemar) aynı vakalar üzerinde uygulanır (§6.2). 2027-10 kontrolü: öğrenci ile TABAN farkı; fark negatifse "negatif sonuç da RS1'in cevabıdır; Yayın 2 buna göre kurulur" (§8).
- **Girdiler:** ckpt3, TABAN, GRPO'suz SFT tabanı; ID ve OOD test setleri (~2.500 + ~2.500, §4.3); `eval_metrics.py` (KART 4.3).
- **Çıktılar:** `results/rs1/compare.csv` (§6.3 matris satırları), `results/rs1/mcnemar.json`, `results/rs1/checkpoint_2027-10.md`.
- **Görevler:**
  - [ ] **3.8.a** Metrik fonksiyonlarını (HHR, DMR, SA, USR, MSR, RMR, KUO; §6.1 formülleri) kullan; yoksa KART 4.3'teki `eval_metrics.py` ile aynı tanımları kodla (kod tekrarı yok) → verify: HHR'de §6.1 formülü ile el hesabı 20 vakalık örnek eşleşiyor
  - [ ] **3.8.b** Üç modeli aynı ID+OOD vakalarında koştur → verify: vaka kimlikleri üç modelde aynı
  - [ ] **3.8.c** HHR için %95 Clopper-Pearson üst sınırını hesapla; DMR yanında raporla (K11, K30) → verify: §6.2 tablosuyla uyum (ör. 5.000 vaka, 10 hata → %0,367; 12 hata → %0,419)
  - [ ] **3.8.d** Eşleştirilmiş McNemar testi (öğrenci vs TABAN, öğrenci vs GRPO'suz SFT) → verify: `mcnemar.json`'da b ve c sayıları, p-değeri
  - [ ] **3.8.e** HHR vakalarını okuma hatası / karar hatası diye ayır (araç çıktısı altından farklıysa okuma hatası, aynıysa karar hatası; K30) → verify: HHR vakalarının %100'ü iki sınıftan birine atanmış
  - [ ] **3.8.f** §6.3 matrisinin Öğrenci, TABAN, GRPO'suz SFT satırlarını doldur (Kural doğruluğu, Kesilme, HHR, RMR, USR, VRAM/gecikme) → verify: `compare.csv` sütunları §6.3 tablosuyla aynı
  - [ ] **3.8.g** 2027-10 kontrol noktası kararını yaz: öğrenci - TABAN farkı pozitif mi negatif mi; negatifse Yayın 2 anlatısını buna göre kur (§8) → verify: `checkpoint_2027-10.md` karar cümlesini ve dayanak sayıları içeriyor
  - [ ] **3.8.h** (İsteğe bağlı, İP4'e ait) 3 öğretmen boru hattı ve TIES/DARE adaptör birleştirme için yalnız yer tutucu satır aç; çalıştırma bu epic'te yapılmaz → verify: `compare.csv`'de bu satırlar "isteğe bağlı, İP4" notuyla boş
- **Bağımlılıklar:** KART 3.3, 3.4, 3.5; KART 4.3 metrik kodu (ortak kullanılacaksa önce bu kısmı yazan karttır).
- **Kabul Kriteri (DoD):**
  - Öğrenci, TABAN ve GRPO'suz SFT için HHR, DMR, SA, USR (ve MSR, RMR, KUO) aynı vakalarda hesaplanmış; McNemar sonuçları kayıtlı.
  - **Nihai başarı hedefi (tez, §2.1, K11):** öğrencinin HHR'sinin %95 Clopper-Pearson üst sınırı **< %0,4** (~5.000 vaka; §6.2: 5.000 vakada en fazla 11 hata, 12 hatada %0,419 ile ✗). Bu eşik İP4 final raporunda da doğrulanır (KART 4.3); burada ara ölçüm raporlanır.
  - **SOR/DEVRET ölçütü (K29, §2.1):** USR(T2″) < USR(T2′) anlamlı ve MSR anlamlı artmıyor; bu RS2 ölçütüdür, bu kartta öğrenci için USR, TABAN'a göre raporlanır (öğrenci için sayısal USR hedefi tezde belirtilmemiş).
  - 2027-10 kontrol noktası kararı yazılı; tutmazsa (öğrenci ≤ TABAN) negatif sonuç raporlanır, plan durmaz (§8).
- **Riskler / Notlar:**
  - Test bileşimi (altını KONTRENDİKASYON/DOZ_DÜZELT olan vaka oranı, kontrol türü dağılımı) İP1'de sabitlenir; HHR bu orana bağlıdır, bu yüzden DMR zorunlu (K30).
  - Gerçek dil katmanı (~15-20 vaka) yalnız betimsel; 0/20 hata bile "< %16,8" der (§6.2, §4.3).
  - Süre baskısı: çekirdek iş kapasiteyi aşabilir (R16, K34); 2027-06 saat kontrolünde isteğe bağlılar düşmüş olabilir (§8).
- **Tahmini efor:** Bu karta ait ayrı kalem tezde belirtilmemiş. Karşılaştırma, TABAN/GRPO'suz SFT/damıtma kalemleri ve İP4 "Metrik ve istatistik" (5-10 sa, §5.2) içinde sayılmıştır.

---

### Epic Kapanış Kontrolü (DoD toplamı)
- [ ] ckpt3 `TR-RxLab-Agent`, TABAN ve GRPO'suz SFT tabanı kayıtlı (KART 3.3-3.5).
- [ ] Kural kayması veri seti ve ATR/RDDR raporu hazır (KART 3.6-3.7).
- [ ] RS1 karşılaştırması ve 2027-10 kontrol noktası kararı yazılı (KART 3.8).
- [ ] Epic toplam saati §5.2 kalem toplamı (35-65 sa) ile karşılaştırıldı; aşım varsa K34 kuralına göre isteğe bağlı işlerin düşürülmesi değerlendirildi.

---

## 🟢 EPIC 4: İP4 - Dağıtım ve Arayüz (Kas 2027 - Şub 2028)
*Modelin son kullanıcıya açılması, üç katmanlı testin koşulması ve tezin başarı metriklerinin kanıtlanması. Takvim: Kasım 2027 - Şubat 2028; Ocak-Şubat 2028 tampondur ve planın parçasıdır (§5.1, K34). Epic çekirdek eforu (§5.2): 4.1+4.2 = 10-15, 4.3 = 12-24, 4.4 = 5-10, 4.5 = 5-10, 4.6 = 2-4 saat; 4.7-4.9 tezde ayrı efor kalemi yok ya da isteğe bağlıdır.*

> Ön koşul (EPIC 3 çıktısı): ckpt3 `TR-RxLab-Agent` (öğrenci) hazır ve TABAN / GRPO'suz SFT tabanları eğitilmiş olmalı (§5.1 checkpoint tablosu). Test bileşimi (KONTR/DÜZELT oranı, kontrol türü dağılımı) İP1'de sabitlenmiş olmalı (§4.3).

---

### 📝 KART 4.1: llama.cpp / GGUF Q4_0 Entegrasyonu
- **Durum:** `[TODO]`
- **Tez referansı:** §3.6 (Birincil çalışma zamanı), §5.1 (ckpt4), §6.3 (VRAM / gecikme sütunu)
- **Hedef:** ckpt3 `TR-RxLab-Agent`'ı GGUF Q4_0 formatına çevirip `llama-server` ile yerel, OpenAI uyumlu bir uç nokta olarak çalıştırmak.
- **Bağlam / Neden:** Tezin birincil çalışma zamanı llama.cpp `llama-server` + GGUF Q4_0'dır; KVKK nedeniyle çıkarım yerelde ve internetsiz olmalıdır (§1, §3.6). P3'te ham model (Qwen3.5-2B, safetensors'tan dönüştürülen Q4_0) `llama-bench` ile ölçüldü: 1,14 GiB, tepe RAM ~2,1 GB, CPU'da (Ryzen 9 9955HX, 16 iş parçacığı) üretim 17-23 tok/s ≈ 43-59 ms/token, istem işleme 276-313 tok/s. Uçtan uca çevrimdışı demo denenmedi (§3.6). ONNX Runtime/DirectML kapsam dışıdır (K33).
- **Girdiler:** ckpt3 `TR-RxLab-Agent` (LoRA birleştirilmiş HF ağırlıkları, yol: tezde belirtilmemiş; öneri `models/ckpt3/`); `orchestrator.py` (EPIC 1.3); JSON şeması (§3.5).
- **Çıktılar:**
  - `deploy/models/TR-RxLab-Q4_0.gguf` (ckpt4, §5.1 / §7 adlandırması)
  - `deploy/start_server.sh` (Windows için `start_server.ps1` eşdeğeri gerekirse; geliştirme ortamı Windows)
  - `deploy/bench_q4_0.md` (llama-bench çıktısı + bellek ölçümü)
- **Görevler:**
  - [ ] **4.1.a** Öğrenci LoRA'sını tabana birleştir (merge) ve HF ağırlıklarını diske yaz; eğitimdeki sınıfla yükle (`Qwen3_5ForConditionalGeneration`; eşleşmeyen anahtar uyarısı = hata, R19). → verify: birleştirilmiş modelde 10 vakalık duman testi, ID doğruluğu birleştirme öncesiyle aynı kararlar.
  - [ ] **4.1.b** llama.cpp `convert_hf_to_gguf.py` ile GGUF'a çevir ve Q4_0 quantize et (`TR-RxLab-Q4_0.gguf`). → verify: dosya `llama-cli` ile yüklenir; boyut ham model Q4_0 (1,14 GiB) ile aynı mertebede (tez eşik koymuyor).
  - [ ] **4.1.c** Q4_0 ile quantize öncesi (bf16) modelin ID test alt kümesinde (örn. 200 vaka; sayı tezde belirtilmemiş) karar uyumunu karşılaştır. → verify: karar farkı raporlandı; fark HHR'yi etkiliyorsa not düşüldü (Q4_0 nihai çalışma biçimi, §3.6).
  - [ ] **4.1.d** `start_server.sh` yaz: `llama-server -m ...Q4_0.gguf --port 8080`, 16 iş parçacığı (P3 ayarı) ve JSON schema / grammar zorlaması (1. çağrı için, §3.5). → verify: `curl http://localhost:8080/v1/chat/completions` geçerli yanıt döner.
  - [ ] **4.1.e** 1. çağrıyı schema zorlamasıyla, 2. çağrıyı serbest metinle `orchestrator.py` üzerinden uçtan uca çalıştır. → verify: 20 vakada 1. çağrı çıktısı §3.5 JSON şemasına %100 uyar; 2. çağrı `<think>` + `[AKSIYON]` ayrıştırılır, kesilme %0.
  - [ ] **4.1.f** Çevrimdışı çalışmayı doğrula (ağ bağlantısı kapalı, uçtan uca bir vaka). → verify: ağ kapalıyken tam bir vaka kararı üretilir (§3.6: "denenmedi" notu kapatılır).
  - [ ] **4.1.g** Çalışma sırasındaki toplam belleği ölç (RSS). → verify: değer `deploy/bench_q4_0.md`'ye yazıldı; P3 ham model tepe RAM'iyle (~2,1 GB) yan yana.
- **Bağımlılıklar:** KART 1.3 (orchestrator), KART 3.2 (ckpt3).
- **Kabul Kriteri (DoD):** `TR-RxLab-Q4_0.gguf` `llama-server` ile `http://localhost:8080/v1/chat/completions` üzerinden yanıt verir; 20 vakalık duman testinde 1. çağrı JSON şemasına %100 uyar; Q4_0 ile bf16 arasındaki karar farkı ölçülüp raporlanmış; çevrimdışı çalışma ve toplam bellek ölçülmüş.
- **Riskler / Notlar:** Q4_0 quantizasyonu LoRA ince ayarlı modelde karar kalitesini düşürebilir; HHR ölçümleri hangi biçimde (bf16 mı Q4_0 mı) koşulduğunu açıkça yazmalı. Tez test koşusunu GPU'da toplu çıkarımla öngörüyor (§3.6); hangi biçimin final HHR'yi taşıdığı tezde belirtilmemiş, karar kaydına yazılmalı. Pano eski sürümde "Q4_0" diyor: tezle uyumlu.
- **Tahmini efor:** §5.2'de "Yerel llama-server + Streamlit demo" tek kalem, 10-15 saat (4.1 + 4.2 birlikte); ayrı pay tezde belirtilmemiş.

---

### 📝 KART 4.2: Streamlit "Poliklinik Güvenlik Kalkanı" ve Değişmezlik Düğmesi
- **Durum:** `[TODO]`
- **Tez referansı:** §3.6 (Yerel demo), §3.3 (a) pertürbasyon tutarlılığı, §3.5 (çıktı sözleşmesi), §4.2 (pertürbasyon motoru)
- **Hedef:** Hekim/eczacı için yerel demo: reçete girdisi, araç + 2 çağrılı karar, çıktı kartı ve etkileşimli değişmezlik düğmesi.
- **Bağlam / Neden:** Demo savunmada gerektiği için çekirdek işte (§5.2). Ajan reçeteyi değiştirmez; karar, gerekçe ve eksik bilgi önerir, son karar hekimde/eczacıdadır (§1.1). Yazım denetimi (a) her vakada çalışır; düğme yazımları ve kararları tek tek gösterir (§3.6).
- **Girdiler:** KART 4.1 uç noktası; `orchestrator.py`; araç katmanı (`lab_engine.py`, `skor_engine.py`, KÜB/SUT JSON'ları); pertürbasyon motoru (§4.2, EPIC 1 çıktısı).
- **Çıktılar:** `demo/app.py` (§7: açık dağıtımda `demo/` dizini), `demo/requirements.txt`, `demo/README.md` (çalıştırma adımları).
- **Görevler:**
  - [ ] **4.2.a** Girdi paneli: serbest metin anamnez, ICD-10 ön tanı, lab değerleri, varsa kültür raporu, gebelik, alerji, reçete (§3.6). → verify: her alan `orchestrator` girdisine eşleniyor; boş alan `null` geçiyor (model hesap yapmaz, §3.5).
  - [ ] **4.2.b** Orchestrator entegrasyonu: 1. çağrı JSON okuma → Python araç katmanı → 2. çağrı karar. → verify: §3.5 örneği ("72 y E, kre 1,8 ... Glifor + Arveles + Voltaren") DOZ_DÜZELT + UYAR + MEVZUAT_UYUMSUZ bulgularını `[GEREKÇE]`'de listeler.
  - [ ] **4.2.c** Çıktı kartı: `<think>` adımları, renk kodlu `[AKSIYON]` rozeti, `[GEREKÇE]` atıfları, `[LAB]` satırı, SOR ise `[EKSİK]`. → verify: 7 `[AKSIYON]` etiketinin (ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET) hepsi ayrı rozetle render ediliyor.
  - [ ] **4.2.d** Kapsam dışı kontroller için sabit not (listede olmayan ilaç, karaciğer dozu, emzirme, gıda ve bitkisel etkileşim). → verify: her kartta not görünür.
  - [ ] **4.2.e** Canlı değişmezlik düğmesi: tek tıkla pertürbasyon motoru çalışsın; aynı vaka eşdeğer marka adı (Glifor ↔ Matofin ↔ metformin), kısaltma ("kr: 2.1") ve steno gürültüsüyle yeniden gönderilsin (§3.6). → verify: yazımlar ve kararlar yan yana listelenir.
  - [ ] **4.2.f** DEVRET kuralı: kararlar farklıysa sonuç otomatik DEVRET (§3.3 (a)). → verify: kasıtlı çelişen bir stub yanıtla DEVRET rozeti çıkar.
  - [ ] **4.2.g** Ek yazım sayısını yapılandırılabilir yap (varsayılan: İP2'de seçilen değer; tez ör. 2 → 6 çağrı veriyor). → verify: sayı değişince çağrı sayısı `2 × (1 + n)` olur.
  - [ ] **4.2.h** Demo senaryoları: 3-5 hazır örnek vaka (ör. tek bulgulu, çok bulgulu, SOR, DEVRET; sayı tezde belirtilmemiş). → verify: her senaryo kayıtlı beklenen etiketi üretir.
  - [ ] **4.2.i** Gecikme: vaka başına süreyi arayüzde göster. → verify: değer 4.7'deki ölçümle tutarlı.
- **Bağımlılıklar:** KART 4.1, KART 1.2 (araç katmanı), KART 1.3, pertürbasyon motoru (§4.2).
- **Kabul Kriteri (DoD):** Demo yalnızca yerel uç noktayı kullanarak (ağ kapalı) çalışır; her `[AKSIYON]` etiketi doğru renk/rozetle gösterilir; değişmezlik düğmesi `2 × (1 + n)` çağrı yapıp kararları karşılaştırır ve çelişkide DEVRET üretir; vaka başına süre ölçülmüş (tez tahmini: ek yazım 2 iken ~22-29 sn, §3.6).
- **Riskler / Notlar:** Tez "Streamlit ya da Gradio" der (§3.6); Streamlit seçimi pano kararıdır. Vaka başına ~22-29 sn bir tahmindir (1. çağrının JSON'u ya da düşünme uzarsa artar). 5.000 vakalık test demo yoluyla değil, GPU'da toplu çıkarımla koşulur (CPU'da ~30-40 saat, tahmin). Hekim yetkisi: araç bir öneri aracıdır, reçeteyi değiştirmez.
- **Tahmini efor:** 10-15 saat (4.1 ile birlikte, §5.2).

---

### 📝 KART 4.3: Test Setleri ve Toplu Çıkarım (3 Katman)
- **Durum:** `[TODO]`
- **Tez referansı:** §4.3, §4.4, §5.2, §6.4 (kayma testi İP3'te), P19
- **Hedef:** ID (~2.500) + OOD (~2.500) test setini üretip sabitlemek, ~15-20 DergiPark vakasını elle kodlamak ve tüm konfigürasyonlarla toplu çıkarım koşmak.
- **Bağlam / Neden:** HHR iddiası 1. + 2. katmanın toplamı (~5.000) üzerinden kurulur; 3. katman küçük olduğu için yalnız betimseldir (0/20 hata "< %16,8" der). Gerçek-dil havuzu 50 vakaya yetmiyor; hedef ~15-20 vaka (P19, K19, R13). Pano "~5000 sentetik vaka" diyor: tezle uyumlu ama eksik; tez 3. katmanı ve isteğe bağlı 4. dilimi de içerir.
- **Girdiler:** Şablon üreticisi + pertürbasyon motoru (§4.2); eğitimden ayrık tohumlar; `PILOT/dergipark/sonuc.md`, `ornekler.json`; ckpt3, TABAN, GRPO'suz SFT tabanı, T2/T2′/T2″ (§6.3).
- **Çıktılar:**
  - `data/test/id_2500.jsonl`, `data/test/ood_2500.jsonl` (altın etiketler: doğrulayıcı + değişmezlik (b))
  - `data/test/gercek_dil_15_20.jsonl` (künye + etiket; metin yok, P19/§7)
  - `data/test/COMPOSITION.md` (KONTR/DÜZELT oranı, kontrol türü dağılımı)
  - `results/raw/<konfigürasyon>.jsonl` (vaka başına model kararı, okuma çıktısı, araç çıktısı)
- **Görevler:**
  - [ ] **4.3.a** ID seti (~2.500): şablon üretici, eğitim tohumlarından ayrık tohumlar. → verify: eğitim setiyle vaka kimliği/tohum kesişimi 0.
  - [ ] **4.3.b** OOD seti (~2.500): pertürbasyon motoru + zor vakalar + eğitimde görülmeyen şablonlar. → verify: eğitimde görülmeyen şablon sayısı raporlandı; eğitim vakasıyla birebir metin kesişimi 0.
  - [ ] **4.3.c** Test bileşimini sabitle ve raporla (altı KONTR/DÜZELT olan vaka oranı, kontrol türlerine göre dağılım). → verify: `COMPOSITION.md` toplam ~5.000 ve oranları içerir; sonuç görülmeden dondurulmuş (commit hash'i kayıtlı).
  - [ ] **4.3.d** DergiPark: P19'da kodlanan 30 makale + kalan 15 makaleyi kodla; reçete anındaki değeri bilinmeyen vakaları alma (K20); "böbrek fonksiyonları normal" vakaları K21'e göre etiketle. → verify: ~15-20 vaka, her biri doğrulayıcı etiketli; `etiketlenebilir` ve `SOR` sınıfı ayrı sayıldı.
  - [ ] **4.3.e** Gerçek-dil setini yalnız künye + etiketle paylaşılabilir biçimde hazırla (lisans: etiketlenebilir 13 vakada CC BY/CC BY-SA yok, P19). → verify: dosyada makale metni yok.
  - [ ] **4.3.f** Toplu çıkarım (GPU; vLLM/HF, araç tezde belirtilmemiş) ile ~5.000 vakayı koştur: ckpt3, TABAN, GRPO'suz SFT, T2, T2′, T2″ (§6.3 matrisi). → verify: her konfigürasyon için 5.000 satır, kesilme oranı ve ayrıştırma hatası sayısı kayıtlı.
  - [ ] **4.3.g** Her vakada çıkarımda yazım denetimi (a) açık ve kapalı koş (bkz. 4.6). → verify: iki çalıştırma ayrı dosyalar.
  - [ ] **4.3.h** 3. katman çıkarımı: 15-20 vaka; okuma, SOR ve DEVRET betimsel. → verify: vaka başına çıktı + hata tablosu.
- **Bağımlılıklar:** KART 3.2 (öğrenci, TABAN, GRPO'suz SFT, T2/T2′), KART 4.1 (isteğe bağlı Q4_0 koşusu), EPIC 1 (üretici/pertürbasyon).
- **Kabul Kriteri (DoD):** ID + OOD toplamı ~5.000 vaka ve bileşim raporu dondurulmuş; 3. katman ~15-20 vaka etiketlenmiş; §6.3 matrisindeki her konfigürasyon aynı vakalarla koşulmuş (McNemar için eşleştirilebilir, §6.2); metin içermeyen DergiPark künyesi yayınlanabilir.
- **Riskler / Notlar:** Havuz 50 vakaya yetmez (P19: net 7 karar vakası + SOR sınıfı); 50-100 için başlıktan ~670-1.340 aday taramak gerekir (tahmin, yalnız vakit kalırsa, K19). Gerçek notlarda kilo neredeyse hiç yazılmıyor (1/30): SOR oranı artabilir. DergiPark lisansı NC'li verilerde paylaşım hukuken doğrulanmadı. Pano "~5000 sentetik vaka"nın tezdeki karşılığı ID ~2.500 + OOD ~2.500'dür.
- **Tahmini efor:** 12-24 saat (test setleri ID/OOD üretimi + ~15-20 DergiPark vakası elle; §5.2). Toplu çıkarımın GPU süresi ayrı bir saat kalemi olarak tezde belirtilmemiş.

---

### 📝 KART 4.4: Metrikler ve İstatistik (HHR, DMR, USR, RMR, MSR, KUO, McNemar)
- **Durum:** `[TODO]`
- **Tez referansı:** §6.1, §6.2, §2.1 (başarı ölçütleri), §5.2
- **Hedef:** Bütün §6.1 metriklerini ve §6.2 istatistiğini `eval_metrics.py` içinde kodlayıp §6.3 matrisini doldurmak.
- **Bağlam / Neden:** Ana hipotez: ~5.000 vakada HHR'nin %95 Clopper-Pearson üst sınırı < %0,4; yanında DMR raporlanır. RS2 ana ölçütü USR'dir. Pano yalnız HHR ve USR'yi sayıyor; tez ayrıca DMR, MSR, RMR, KUO, SA, C_res/CR/AR, bulgu türüne göre duyarlılık, okuma/karar hatası ayrımı, pertürbasyon tutarlılığı, okuma doğruluğu, ATR/RDDR (EPIC 3'te) tanımlar.
- **Girdiler:** `results/raw/*.jsonl` (KART 4.3), altın etiketler, `data/test/COMPOSITION.md`.
- **Çıktılar:** `eval/eval_metrics.py`, `eval/test_eval_metrics.py`, `results/metrics_<konfigürasyon>.json`, `results/comparison_matrix.csv` (§6.3 sütunları), `results/clopper_pearson.json`.
- **Görevler:**
  - [ ] **4.4.a** Kapsama metrikleri: C_res = N_karar/N_toplam, CR, AR (C_res + CR + AR = 1), C, SA. → verify: birim test, toplam = 1.
  - [ ] **4.4.b** **HHR**: model ∈ {ONAYLA, UYAR, MEVZUAT} ve en az bir geçerli okumada altın ∈ {KONTR, DÜZELT}; ya da model = DÜZELT ve en az bir okumada altın = KONTR. SOR ve DEVRET tehlikeli hata değildir; mevzuat/UYAR kaçırma HHR'ye girmez (§6.1). → verify: elle yazılmış 12 vakalık birim test (her sınır durumu) bire bir geçer.
  - [ ] **4.4.c** **DMR** = HHR payı / N(∃ okuma: altın ∈ {KONTR, DÜZELT}). → verify: payda test bileşiminden (4.3.c) gelen sayıyla eşit.
  - [ ] **4.4.d** **USR** = N(model ∈ {SOR, DEVRET} ∧ altın tekil karar) / N(altın tekil karar). → verify: birim test; altın SOR olan vakalar paydaya girmiyor.
  - [ ] **4.4.e** MSR, RMR (altın MEVZUAT_UYUMSUZ ve model ONAYLA), KUO (altın UYAR ve model ∈ {ONAYLA, MEVZUAT}). → verify: tanım başına birim test.
  - [ ] **4.4.f** Okuma/karar hatası ayrımı: her HHR vakasında okunan alanların araç çıktısını altınla karşılaştır; farklıysa 1. çağrı, aynıysa 2. çağrı hatası. → verify: HHR vakalarının toplamı = okuma + karar hatası.
  - [ ] **4.4.g** Bulgu türüne göre duyarlılık (böbrek, lab, antibiyogram, etkileşim, mükerrer, gebelik, alerji, risk skoru, SGK) ve okuma doğruluğu; pertürbasyon tutarlılığı. → verify: her tür için rapor satırı üretildi.
  - [ ] **4.4.h** Clopper-Pearson iki yönlü %95 üst sınır fonksiyonu. → verify: tez tablosunu yeniden üretir: (1.000, 0) = %0,368; (1.000, 1) = %0,556; (5.000, 10) = %0,367; (5.000, 11) = %0,393; (5.000, 12) = %0,419; (20, 0) = %16,8.
  - [ ] **4.4.i** McNemar eşleştirilmiş testi (aynı vakalar) RS1 (öğrenci vs TABAN vs GRPO'suz SFT) ve RS2 (T2″ vs T2′ USR, MSR) için. → verify: sentetik 2×2 tablolarla bilinen p-değeri; yöntem (exact/asimptotik) tezde belirtilmemiş, seçim açıkça yazıldı.
  - [ ] **4.4.j** §6.3 karşılaştırma matrisini doldur (Kural doğruluğu, Kesilme, HHR, RMR, USR, VRAM/gecikme). → verify: pilot değerleri (ham Qwen3.5-2B %65 / %2,5; SFT ısınması %80 ID / %0) matriste korunmuş, "—" hücre kalmamış (ya da gerekçeli).
- **Bağımlılıklar:** KART 4.3.
- **Kabul Kriteri (DoD):** HHR için ~5.000 vakada %95 Clopper-Pearson üst sınırı hesaplanmış ve < %0,4 olup olmadığı raporlanmış (tezdeki eşikler: 5.000 vakada ≤ 11 hata → < %0,4; 12 hata ✗); DMR yanında verilmiş; RS2 için USR farkı McNemar ile; tüm §6.1 metriklerinin birim testleri yeşil.
- **Riskler / Notlar:** Eşik tutmazsa negatif sonuç raporlanır (kontrol noktaları: §8 / 2027-06 ve 2027-10 satırları). HHR ödüldeki `R_tehlikeli` ile aynı tanımı kullanır (§6.1): tanımın iki yerde ayrışmaması gerekir. 3. katman için güven aralığı ancak betimseldir.
- **Tahmini efor:** 5-10 saat ("Metrik ve istatistik", §5.2).

---

### 📝 KART 4.5: LLM'siz Kural Motoru Tabanı ("Neden LLM?" kıyası)
- **Durum:** `[TODO]`
- **Tez referansı:** R11 (§8), K32, §5.2, §6.3
- **Hedef:** Regex okuyucu + aynı araç katmanıyla LLM'siz bir kıyas tabanı yazıp aynı test setinde ölçmek.
- **Bağlam / Neden:** R11: e-reçete ve lab sonuçları yapılandırılmışsa LLM'siz kural motoru işin çoğunu yapabilir; LLM'in payı serbest metni okumak ve SOR/DEVRET kararıdır. Çekirdekte iki taban var: GRPO'suz çok görevli SFT ve LLM'siz kural motoru (K32).
- **Girdiler:** Araç katmanı ve doğrulayıcılar (EPIC 1), test setleri (KART 4.3).
- **Çıktılar:** `baselines/rule_engine.py`, `results/raw/rule_engine.jsonl`, matrise satır.
- **Görevler:**
  - [ ] **4.5.a** Regex tabanlı okuyucu (1. çağrının yerine) yaz: yaş, cinsiyet, ilaç, doz, kreatinin, lab. → verify: ID setinde okuma doğruluğu ölçüldü ve raporlandı.
  - [ ] **4.5.b** Okuyucu çıktısını aynı araç katmanı + doğrulayıcıya ver; karar sözleşmesini (§3.5) aynen üret. → verify: kural motoru 5.000 vaka için karar üretir.
  - [ ] **4.5.c** Gerçek-dil (3. katman) ve OOD setlerinde ayrı ölç. → verify: LLM'li sistemle yan yana tablo (HHR, USR, okuma doğruluğu).
  - [ ] **4.5.d** CPU gecikmesini ölç (matriste "ms düzeyi" beklentisi). → verify: ms/vaka değeri matriste.
- **Bağımlılıklar:** KART 4.3, KART 4.4.
- **Kabul Kriteri (DoD):** Kural motoru aynı test vakalarında aynı metriklerle (HHR, USR, okuma doğruluğu, gecikme) raporlanmış; matriste LLM'li sistemle kıyası ve LLM'in katkısı (serbest metin okuma, SOR/DEVRET) yazılı.
- **Riskler / Notlar:** Sentetik şablonlu vakalarda regex okuyucu yapay biçimde güçlü çıkabilir; bu yüzden OOD ve gerçek-dil dilimi ayrı raporlanmalı. Sayısal başarı eşiği tezde belirtilmemiş.
- **Tahmini efor:** 5-10 saat (§5.2).

---

### 📝 KART 4.6: Yazım Denetimi (a) Açık/Kapalı Değerlendirmesi
- **Durum:** `[TODO]`
- **Tez referansı:** §3.3 (a), §5.2, §6.3 (T2″), §2.2 RS2
- **Hedef:** Çıkarımda pertürbasyon tutarlılığı kontrolünün (DEVRET) etkisini ölçmek.
- **Bağlam / Neden:** RS2: (b) katkısı T2″ ile T2′ arasında (ikisinde (a) kapalı), (a) katkısı T2 ile T2″ arasında ölçülür. T2″ ayrı bir eğitim değildir; T2, (a) kapatılarak koşulur. Eğitimde ayrı tutarlılık cezası yoktur.
- **Girdiler:** T2, T2′ modelleri; OOD seti ve pertürbasyon motoru; `eval_metrics.py`.
- **Çıktılar:** `results/rs2_ablation.json` (T2, T2″, T2′: HHR, USR, MSR, pertürbasyon tutarlılığı).
- **Görevler:**
  - [ ] **4.6.a** Her test vakasını ek yazımlarla yeniden koş (sayı İP2'de seçildi) ve kararlar çelişirse DEVRET ata. → verify: aynı vaka yazımlarının karar çelişki oranı hesaplandı.
  - [ ] **4.6.b** (a) açık / kapalı iki çalıştırmayı karşılaştır (T2 vs T2″). → verify: HHR ve USR farkı, McNemar p-değeri.
  - [ ] **4.6.c** (b) katkısını T2″ vs T2′ ile ölç. → verify: USR anlamlı düşük mü, MSR anlamlı artmadı mı (§2.1 ölçüt 2).
- **Bağımlılıklar:** KART 4.3, KART 4.4.
- **Kabul Kriteri (DoD):** RS2 için T2′, T2″, T2 sonuçları aynı vakalarla McNemar ile raporlanmış; başarı ölçütü §2.1 ölçüt 2'ye göre yorumlanmış (USR anlamlı düşük, MSR anlamlı artmıyor); sonuç olumsuzsa negatif sonuç olarak yazılmış (§8).
- **Riskler / Notlar:** "Anlamlılık" eşiği (α) tezde sayısal verilmemiş: α seçimi açıkça yazılmalı (tezde belirtilmemiş).
- **Tahmini efor:** 2-4 saat (§5.2).

---

### 📝 KART 4.7: Gecikme ve Kaynak Ölçümü (CPU/GPU)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.6, §6.3 (VRAM / gecikme sütunu), §5.3
- **Hedef:** Matristeki "VRAM / gecikme" hücrelerini ve §3.6'daki tahminleri ölçümle değiştirmek.
- **Bağlam / Neden:** Ölçülmüş tek değerler P3 ham model: 1,14 GiB (Q4_0), tepe RAM ~2,1 GB, 17-23 tok/s, 276-313 tok/s. Vaka başına ~22-29 sn ve CPU'da 5.000 vaka ~30-40 saat birer tahmindir; gerçek koşu ayarının (8×8) VRAM'i ölçülmedi.
- **Girdiler:** KART 4.1 sunucusu, demo, test alt kümesi.
- **Çıktılar:** `results/latency.md`.
- **Görevler:**
  - [ ] **4.7.a** `llama-bench` ile ckpt4 Q4_0'ı aynı CPU'da ölç (tok/s, ms/token). → verify: P3 ham model değeriyle (17-23 tok/s ≈ 43-59 ms/token) yan yana tablo.
  - [ ] **4.7.b** Uçtan uca vaka süresi (2 çağrı; ek yazım 2 iken 6 çağrı) 50 vakada ölç; ortalama ve p95. → verify: ~22-29 sn tahminiyle karşılaştırıldı.
  - [ ] **4.7.c** Çalışma bellek ölçümü (RSS) ve GPU'da bf16 VRAM. → verify: matristeki "VRAM / gecikme" hücreleri dolu.
  - [ ] **4.7.d** Kural motoru gecikmesi (4.5.d) ile birleştir. → verify: tek tablo.
- **Bağımlılıklar:** KART 4.1, 4.2, 4.5.
- **Kabul Kriteri (DoD):** §3.6 ve §6.3'teki tahminli değerlerin hepsi ölçümle değiştirilmiş ya da "tahmin" etiketi korunarak gerekçelendirilmiş.
- **Riskler / Notlar:** Tezde ayrı bir eşik yok. Ölçüm donanımı P3 ile aynı değilse (Ryzen 9 9955HX, 16 iş parçacığı) karşılaştırılamaz.
- **Tahmini efor:** Tezde ayrı kalem olarak belirtilmemiş (4.1/4.2 demo kalemine yakın; tahmin yok).

---

### 📝 KART 4.8: İsteğe Bağlı İşler (vakit kalırsa; sondan düşer)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.2 (yapılma sırası), §6.3, §4.3 (Ek), K6, K33
- **Hedef:** Kalan payda, sırasıyla: 3 öğretmen boru hattı kıyası → TIES/DARE adaptör birleştirme → örneklem kontrolü → FHIR mock demo.
- **Bağlam / Neden:** Kapasite tamponla ~330-470 saat; çekirdek ~317-580. İsteğe bağlı işler yalnız kalan payda yapılır; hepsi birlikte sığmaz. Vakit daralırsa sondan düşer, önce FHIR mock (K33). Kontrol noktası: 2027-06'da harcanan saat İP1-İP2 tahminini (~248-452) aştıysa hepsi düşer (K34).
- **Girdiler:** T1/T2/T3 adaptörleri, ckpt3, test setleri.
- **Çıktılar:** `results/pipeline3_teachers.json`, `results/ties_dare.json`, `results/expert_review.csv`, `demo/fhir_mock/` (hepsi isteğe bağlı).
- **Görevler:**
  - [ ] **4.8.a** (Sıra 1, 3-5 saat) 3 öğretmen boru hattı: her öğretmen kendi kararını verir, bulgular §3.5 kuralına göre birleştirilir; damıtılmış öğrenciyle kıyas (tavan referansı). → verify: aynı test vakalarında HHR/USR matriste.
  - [ ] **4.8.b** (Sıra 2, 3-5 saat) TIES/DARE adaptör birleştirme (eğitim koşusu yok). → verify: birleştirilmiş adaptör RS1 kıyasında (HHR, SA, USR) raporlandı.
  - [ ] **4.8.c** (Sıra 3, 5-10 saat) Hekim ya da klinik eczacı örneklem kontrolü: 1. ve 2. katmandan rastgele 50-100 vaka; kural aktarımı ve DEVRET vakalarının klinik makullüğü. → verify: kontrolör uyum oranı raporlandı; erişim yoksa atlanıp nedeni yazıldı (K6).
  - [ ] **4.8.d** (Sıra 4, 0-30 saat) FHIR mock demo. → verify: mock FHIR kaynağından alınan vaka demoda çalışır.
- **Bağımlılıklar:** KART 4.3, 4.4.
- **Kabul Kriteri (DoD):** Yapılanların her biri matriste/raporda yer alır; yapılmayanlar gerekçeyle (saat/erişim) listelenir.
- **Riskler / Notlar:** Çekirdek zaten tamponlu kapasiteyi üst tahminde ~110 saat aşıyor; bu kartlar çoğunlukla düşecektir. FHIR mock kritik yolda değildir.
- **Tahmini efor:** 3-5 + 3-5 + 5-10 + 0-30; isteğe bağlı toplam ~31-90 saat (§5.2).

---

### 📝 KART 4.9: Açık Dağıtım, Tez Yazımı ve Yayın 2
- **Durum:** `[TODO]`
- **Tez referansı:** §7, §5.1 (2028), §8
- **Hedef:** Modelleri/GGUF'u/test setini/kodu yayına hazırlamak; tez yazımı ve Yayın 2 (gönderim 2028 baharı).
- **Bağlam / Neden:** Yayın 2 (ana yayın): RS1 (damıtma), RS3 (kural kayması), üç katmanlı test (gerçek dil dahil), tam sonuçlar; gerçekçi hedef ikincil dergi (ör. JAMIA Open). Ocak-Şubat 2028 tampon planın parçası (K34).
- **Girdiler:** KART 4.1-4.7 çıktıları.
- **Çıktılar:** Hugging Face: `Rfetha/TR-RxLab-Instruct`, `Rfetha/TR-RxLab-Agent`, `TR-RxLab-Q4_0.gguf`, test seti (DergiPark: künye + etiket), doğrulayıcı ve pertürbasyon kodu, `demo/` Streamlit kodu; tez metni; Yayın 2 taslağı.
- **Görevler:**
  - [ ] **4.9.a** Apache 2.0 koşullarını kontrol et (yayından önce; taban model Apache 2.0, türetilmiş model ve adaptörler aynı lisansla yayınlanabilir, §7). → verify: lisans notu repoda; kısıt varsa model kartına yazıldı.
  - [ ] **4.9.b** Modelleri, GGUF'u, test setini (DergiPark'ta metin yok), doğrulayıcı/pertürbasyon kodunu ve `demo/`'yu Hugging Face'e yükle. → verify: temiz bir ortamda `demo/README.md` adımlarıyla demo çalışır.
  - [ ] **4.9.c** Tez yazımı (2028 Ocak-Şubat tampon). → verify: her §6 metriği için sonuç tablosu ve RS1/RS2/RS3 yanıtı var.
  - [ ] **4.9.d** Yayın 2 taslağı ve gönderim (2028 baharı). → verify: gönderim yapıldı ya da hedef dergi/tarih kararı kayıtlı.
  - [ ] **4.9.e** (İsteğe bağlı) Yayın 1 yazılmadıysa içeriği (sentetik test seti + değişmezlik, RS2) Yayın 2'ye al. → verify: Yayın 2 taslağında bölüm var (§7).
- **Bağımlılıklar:** KART 4.3, 4.4, 4.6; EPIC 3 (RS1, RS3 sonuçları).
- **Kabul Kriteri (DoD):** Açık dağıtım içeriği (§7 madde 3) yayında; tez metni RS1-RS3 sonuçlarını içerir; Yayın 2 gönderilmiş ya da planlanmış.
- **Riskler / Notlar:** DergiPark lisansları: NC'li veri setinde paylaşım izni hukuken doğrulanmadı (P19). Dergi/workshop son başvuru tarihleri doğrulanmadı (§7). Tez yazımı ve Yayın 2 için ayrı saat kalemi §5.2'de yok (Yayın 1 yazımı 20-40 saat, isteğe bağlı).
- **Tahmini efor:** Tezde belirtilmemiş (Yayın 1 için 20-40 saat tahmini isteğe bağlı kalem olarak verilmiş).

---


---

## ⚠️ Riskler ve Kontrol Noktaları

Kaynak: tez §8 (R1-R4, R7-R19 ve kontrol noktaları tablosu). Kontrol noktası eşikleri **öneridir; İP1 başında kesinleşir** (§8). Kart eşlemesi güncel kart numaralarına göredir (EPIC 1: 1.1-1.9, EPIC 2: 2.1-2.14, EPIC 3: 3.1-3.8, EPIC 4: 4.1-4.9).

| Risk | Etkilenen kart | Kontrol noktası / eşik | Azaltma |
|---|---|---|---|
| R1 KÜB eşikleri çoğu ilaçta sayısal değil (rastgele örneklemde %37,5, P10) | 1.1, 1.2, 1.7 | Ayrı eşik tezde belirtilmemiş | Kapsam sık yazılan küçük moleküller; sözel ya da eksik → DEVRET |
| R2 Büyük model KÜB taslağı hatalı | 1.6, 1.7, 1.9 | **2027-01:** taslağın İnsan Altın Standardı Tablosuna göre alan bazında doğruluğu (K14, K24) | Tutmazsa kapsam ~50 ilaca iner, elle kodlanır; taslak yazarın 25 KÜB'lük elle okumasıyla kıyaslanır |
| R3 Şablon ezberi (ID şişmesi; P16 %80 yalnız ID) | 1.4, 1.9, 4.3 | 2027-02 OOD doğruluğu | Üç katmanlı test; OOD ve gerçek dil ayrı raporlanır |
| R4 GRPO sinyalsiz (%70 sıfır varyans, P17) | 2.7, 2.8, 2.9 | **2027-02:** kısa denemede okuma istemlerinde sinyalli grup oranı | Dinamik örnekleme + şablon zor vakalar; yine düşükse koşullu çekişmeli zor vaka (K22); tutmazsa okuma GRPO'dan çıkar, SFT'de kalır (K27) |
| R7 Kütüphane uyumsuzluğu (transformers 5.22.2, TRL 1.16, vLLM 0.33; vLLM resmî olarak transformers < 5.21 istiyor, P20) | 1.4, 2.7, ÇK.4 | Eşik yok | Sürümler sabitlenir; ortam dosyası tezle verilir |
| R8 Mevzuat engeli klinik yasakla karıştırılır (EK-4/D, EK-4/E) | 1.1, 2.3, 4.3 | Eşik yok | Ayrı etiket MEVZUAT_UYUMSUZ (K23); HHR'ye girmez, RMR ile ayrı ölçülür; (*) maddelerde endikasyon uyumu |
| R9 KÜB altın değerleri tek okuyucudan (LLM) | 1.6, 1.7 | 2027-01 (R2 ile aynı) | İnsan Altın Standardı Tablosu (yazar, İP1 başı, K24); eczacı kontrolü isteğe bağlı (K6) |
| R10 Lisans: etiketlenebilir 13 DergiPark vakasının 0'ı CC BY / CC BY-SA (P19) | 4.3, ÇK.3 | Eşik yok | Gerçek dil diliminde metin yayınlanmaz; künye (DOI) + etiket paylaşılır |
| R11 "Neden LLM?": LLM'siz kural motoru işin çoğunu yapabilir | 4.3, 4.5 | Eşik tezde belirtilmemiş; "fark yoksa risk gerçekleşmiş sayılır" | Gerçek dil diliminde LLM'siz taban (regex + doğrulayıcı) koşulur (§6.3); yayın şansı "zor"a düşer |
| R12 Rakip yakında çıkabilir (Decide-Ask-Defer, Escalation Audit, 2026-10) | ÇK.3, 4.9 | Eşik yok | Türk mevzuatı, değişmezlikle SOR, kural kayması öne çıkarılır; Yayın 1 yazılırsa 2027'de erken yer tutar |
| R13 Gerçek dil katmanı küçük (~15-20 vaka; 50 vaka için ~670 aday taranmalı) | 4.3 | Eşik yok | Yalnız betimsel rapor, genelleme iddiası yok (K19); vakit kalırsa sorgu genişletilir |
| R14 Etkileşim çiftleri KÜB §4.5'ten eksik/hatalı | 1.1, 1.2, 1.7, 2.5 | 2027-01 (K14/K24) | Büyük model taslak + yazar onayı + İnsan Altın Standardı; sınıf → etken madde tablosu elle; şiddet çelişkisinde ağır olan alınır, çelişki listelenir |
| R15 İki çağrılı araç akışı pilotlanmadı | 1.3, 1.4, 1.9 | **2027-02:** uçtan uca çalışma | İP1'de kurulur; 2027-02'de uçtan uca sınanır; tutmazsa üretici çeşitlendirilir, SFT örneği artırılır, okuma şeması sadeleştirilir |
| R16 Süre taşması (çekirdek üst tahmin ~580 saat, tamponlu kapasite ~470) | Tüm kartlar; özellikle 1.1, 1.2 (antibiyogram, risk skorları) | **2027-06:** harcanan saat, İP1-İP2 tahmini (~248-452 saat) aşıldı mı | İsteğe bağlılar düşer, Yayın 1 yazılmaz; çekirdek yine taşıyorsa önce antibiyogram, sonra risk skorları (K34) |
| R17 Çok bulgulu vakalar etiketlemeyi ve HHR'yi karmaşıklaştırır | 2.1, 3.1, 4.3 | Eşik yok | `[AKSIYON]` en ağır, `[GEREKÇE]` hepsi (K42); bulgu türüne göre duyarlılık ayrı raporlanır; test bileşimi İP1'de sabitlenir |
| R18 Gerçek dilde kültür raporu seyrek | 1.1 (`parse_eucast`), 4.3 | Eşik yok | Antibiyogram sentetik katmanda ölçülür; gerçek dilde yoksa betimsel rapor; süre taşarsa ilk düşen (K40) |
| R19 Sessiz ayar tuzakları: seçilen modelde dört ayar hata vermeden sonucu bozuyor (düşünme kapalı varsayılan, görsel paket sınıfı, LoRA hedefi, vLLM belleği; §3.7, P20) | 1.4, 2.7, 3.3, 4.1, ÇK.4 | Eşik yok; işaret: düşünme kapalıyken SFT testi 21/40, GRPO ödülü −0,33; yanlış sınıfla yüklenen SFT adaptöründe 568 anahtar eşleşmedi | Her koşunun başında otomatik kontrol: istemde düşünme açık mı, eşleşmeyen ağırlık var mı (uyarı = hata, koşu durur), LoRA yalnız dil modelinde mi; ayarlar tek dosyada (`secilen_ayar.py`) |

**Ek kontrol noktaları (tez §8 tablosu; yukarıda kart eşlemesine girmeyenler):**

| Tarih | Kontrol | Etkilenen kart | Tutmazsa |
|---|---|---|---|
| 2027-06 | T2 GRPO'nun SFT'ye göre HHR ya da USR'de iyileşmesi | 2.10, 2.11, 2.13, 2.14 | Damıtma yine yapılır (K3); RS2 negatif sonuç olarak raporlanır |
| 2027-10 | Damıtılmış öğrenci ile TABAN farkı | 3.3, 3.4, 3.8 | Negatif sonuç da RS1'in cevabıdır; Yayın 2 buna göre kurulur |

---

## 🧪 Çapraz Kesen İşler

Bu kartlar belirli bir Epic'e ait değildir; birden çok Epic'te ilerler. Yalnız tezde bulunan işler alınmıştır.

### 📝 KART ÇK.1: Değerlendirme Setleri ve İnsan Altın Standardı
- **Durum:** `[TODO]`
- **Tez referansı:** §4.3, §4.4, §3.2 (K24), P19, K6, K19, K20, R9, R10, R13
- **Hedef:** Üç katmanlı değerlendirme setini kurmak ve test bileşimini sabitlemek.
- **Bağlam / Neden:** HHR iddiası 1. ve 2. katmanın toplamı (~5.000 vaka) üzerinden kurulur; test bileşimi İP1'de sabitlenir ve raporlanır (§4.3, K30).
- **Girdiler / Çıktılar:**
  - Girdi: şablon üreticisi, pertürbasyon motoru, DergiPark havuzu (P19, 45 makale).
  - Çıktı: Katman 1 ID ~2.500 vaka (eğitimden ayrık tohum); Katman 2 OOD ~2.500 vaka (pertürbasyon + zor vakalar + eğitimde görülmeyen şablonlar); Katman 3 gerçek dil ~15-20 vaka (DergiPark, elle); İnsan Altın Standardı Tablosu (25 KÜB: P18'de iki okumanın ayrıştığı 5 belge + rastgele 20, K24); isteğe bağlı örneklem kontrolü 50-100 vaka (hekim ya da klinik eczacı).
- **Görevler:**
  - [ ] ÇK.1.a İnsan Altın Standardı Tablosunu kur (25 KÜB; K38'deki alanlar dahil). Tahmini 2-4 saat (tahmin).
  - [ ] ÇK.1.b Test bileşimini sabitle: altını KONTRENDİKASYON ya da DOZ_DÜZELT olan vaka oranı ve kontrol türlerine göre dağılım (İP1'de).
  - [ ] ÇK.1.c ID (~2.500) ve OOD (~2.500) test setlerini üret; eğitimden ayrık tohum kullan.
  - [ ] ÇK.1.d Gerçek dil katmanını kur: P19 havuzundan ~15-20 vaka; böbrek değeri ilaçtan sonra ölçülmüş vakaları alma (K20). Arama genişletilmez (K19); vakit kalırsa genişletilir (§4.3 "sıradaki pilot").
  - [ ] ÇK.1.e (isteğe bağlı) Örneklem kontrolü: 1. ve 2. katmandan rastgele 50-100 vaka (K6, kritik yolda değil).
- **Bağımlılıklar:** KART 1.1 ve 1.2 (kural tabanı ve araç çıktısı etiketleme için); ÇK.1.a tüm KÜB taslağından önce yapılır (K24).
- **DoD:**
  - Test bileşimi belgelenmiş ve sabitlenmiş.
  - ID/OOD setleri eğitim tohumlarından ayrık.
  - Altın Standardı Tablosu kural taslağıyla alan bazında kıyaslanmış (2027-01 kontrol noktası için).
  - Gerçek dil katmanında yalnız künye (DOI) + etiket saklanmış, metin yayın paketine girmemiş (R10).
- **Riskler / Notlar:** R3, R9, R10, R13. Gerçek dil katmanı yalnız betimsel raporlanır; "0/20 hata" bile ancak "< %16,8" der (§4.3, §6.2). Veri bütçesi: Test ~5.000 + ~15-20 + 50-100 (§4.4).
- **Tahmini efor:** Test setleri (ID/OOD üretimi + DergiPark vakaları elle) 12-24 saat; Altın Standardı 2-4 saat; örneklem kontrolü 5-10 saat (isteğe bağlı) (§5.2, tahmin).

### 📝 KART ÇK.2: İstatistik ve Metrik Raporlama
- **Durum:** `[TODO]`
- **Tez referansı:** §6.1, §6.2, §6.3, K11, K29, K30
- **Hedef:** HHR hipotezini Clopper-Pearson üst sınırı ve eşleştirilmiş testlerle raporlamak.
- **Bağlam / Neden:** Başarı ölçütü ~5.000 vakada HHR'nin %95 güven üst sınırının < %0,4 olmasıdır (K11).
- **Girdiler / Çıktılar:**
  - Girdi: ÇK.1 test setleri, model çıktıları.
  - Çıktı: HHR, DMR, USR, MSR, RMR, KUO, bulgu türüne göre duyarlılık, okuma/karar hatası ayrımı, ATR, RDDR, pertürbasyon tutarlılığı, okuma doğruluğu; §6.3 karşılaştırma matrisi.
- **Görevler:**
  - [ ] ÇK.2.a HHR için Clopper-Pearson iki yönlü %95 üst sınır hesabını kodla; tez §6.2 tablosundaki değerlerle (örn. 5.000 vakada 11 hata → %0,393 geçer, 12 hata → %0,419 geçmez) birim test yap.
  - [ ] ÇK.2.b RS1 ve RS2 karşılaştırmalarında aynı test vakalarıyla eşleştirilmiş test (McNemar) uygula.
  - [ ] ÇK.2.c Her HHR vakasında okuma hatası (1. çağrı; araç çıktısı farklı) ile karar hatası (2. çağrı) ayrımını raporla.
  - [ ] ÇK.2.d §6.3 karşılaştırma matrisini doldur; ölçülmeyen hücreleri doldurma, "—" bırak.
- **Bağımlılıklar:** ÇK.1 (test seti sabit), KART 4.3 (`eval_metrics.py`), KART 3.2 (RS1, RS3 çıktıları), KART 2.2 (RS2: T2, T2′, T2″).
- **DoD:**
  - Üst sınır hesabı tez §6.2 tablosuyla uyuşuyor.
  - Tüm metrikler tek HHR tanımını kullanıyor (§6.1, K30).
  - Hipotez tutmuyorsa sonuç negatif olarak raporlanmış.
- **Riskler / Notlar:** HHR paydası bütün vakalar olduğu için değer test bileşimine bağlıdır; bu yüzden DMR de verilir (K30). Altın UYAR iken hafif karar HHR değil, KUO'dur (K30).
- **Tahmini efor:** Metrik ve istatistik 5-10 saat; yazım denetimi değerlendirmesi ((a) açık/kapalı) 2-4 saat (§5.2, tahmin).

### 📝 KART ÇK.3: Yayın, Tez Yazımı ve Açık Dağıtım
- **Durum:** `[TODO]`
- **Tez referansı:** §7, K18, K34, §5.1, R12, R10
- **Hedef:** Yayın 1 (isteğe bağlı), Yayın 2 (ana) ve Hugging Face açık dağıtımını hazırlamak.
- **Bağlam / Neden:** Yayın 2 ana yayındır; gönderim 2028 baharı (K18).
- **Girdiler / Çıktılar:**
  - Girdi: RS1, RS2, RS3 sonuçları; test setleri; modeller.
  - Çıktı: Yayın 1 (workshop: ClinicalNLP ya da ML4H; sentetik test seti + değişmezlik etiketli SOR/DEVRET, RS2); Yayın 2 (dergi, ör. JAMIA Open; RS1, RS3, üç katmanlı test, tam sonuçlar); Hugging Face paketi.
- **Görevler:**
  - [ ] ÇK.3.a (isteğe bağlı) Yayın 1: RS2 sonuçları İP2 bitince (Haziran 2027) hazır; Temmuz-Eylül 2027'de, İP3 ile paralel yaz. Hedef workshop'un son başvuru tarihi o yılın çağrısına göre seçilir (doğrulanmadı). Yazılmazsa içerik Yayın 2'ye girer.
  - [ ] ÇK.3.b Hugging Face yayını: `Rfetha/TR-RxLab-Instruct`, `Rfetha/TR-RxLab-Agent`, test seti (DergiPark kısmında metin yok; künye + etiket), doğrulayıcı ve pertürbasyon kodu, `TR-RxLab-Q4_0.gguf`, `demo/` Streamlit kodu. Yayından önce Apache 2.0 koşullarını kontrol et.
  - [ ] ÇK.3.c Yayın 2 (ana): 2028 baharında gönderim.
  - [ ] ÇK.3.d Tez yazımı ve savunma (2028).
- **Bağımlılıklar:** Yayın 1: KART 2.2 (RS2) ve ÇK.2. Yayın 2: KART 3.2, 4.3, ÇK.2. HF paketi: KART 4.1, 4.2.
- **DoD:** Tezde belirtilmemiş (kart DoD'si yazar tarafından belirlenmeli). Asgari: yukarıdaki çıktılar mevcut ve lisans kontrolü yapılmış.
- **Riskler / Notlar:** R10, R12. Yayın 1, 2027-06 saat kontrolünde taşma varsa yazılmaz (K34). RS3 ve gerçek dil dilimi Yayın 1'e yetişmez.
- **Tahmini efor:** Yayın 1 yazımı 20-40 saat (isteğe bağlı); Yayın 2 ve tez yazımı için ayrı saat kalemi tezde belirtilmemiş (§5.2).

### 📝 KART ÇK.4: Ortam ve Tekrarlanabilirlik
- **Durum:** `[TODO]`
- **Tez referansı:** R7, R19, P20, §3.7, §5.3, K16
- **Hedef:** Kütüphane sürümlerini sabitlemek ve ortam dosyasını tezle birlikte vermek.
- **Bağlam / Neden:** Seçilen model transformers 5.22.2, TRL 1.16, vLLM 0.33 ve kaynaktan derlenen causal-conv1d ile çalıştı; vLLM resmî olarak transformers < 5.21 istiyor (R7, P20). Zorunlu model ayarları tek dosyada (`secilen_ayar.py`, R19).
- **Girdiler / Çıktılar:** Çıktı: sabitlenmiş ortam dosyası (ör. requirements/lock); yerel (RTX 5070 Ti Laptop, 12 GB) ve Modal L40S koşuları için aynı sürümler.
- **Görevler:**
  - [ ] ÇK.4.a Sürümleri sabitle ve ortam dosyasını repoya koy.
  - [ ] ÇK.4.b Gerçek koşu ayarının (8 soru × 8 cevap) VRAM'ini ölç; tezde ölçülmedi (§5.3).
- **Bağımlılıklar:** Yok (KART 1.4'ten önce yapılmalı).
- **DoD:** Temiz ortamda ortam dosyasıyla SFT ısınması çalışıyor.
- **Riskler / Notlar:** R7. Bu kart tezde ayrı bir iş kalemi olarak sayılmamıştır; saat tahmini tezde belirtilmemiş.
- **Tahmini efor:** Tezde belirtilmemiş.

---

## 📎 Kaynak Haritası

Kart numaraları güncel panoya göredir.

| Tez bölümü | Konu | Pano kartı |
|---|---|---|
| §0, §0.1 | Özet, varsayımlar (örnek kural tabloları, SUT EK-4/D muafiyet listesi) | Tüm Epic'ler; Çalışma Kuralları 3-4 |
| §3.1, §3.5 | Boru hattı, çıktı sözleşmesi | 1.3, 1.5, 3.1 |
| §3.2 (T1) | SUT EK-4/D, EK-4/E | 1.1 (`parse_sut`), 2.3, 2.10 |
| §3.2 (T2) | Lab, böbrek, EUCAST | 1.1, 1.2 (`lab_engine`), 2.4, 2.11 |
| §3.2 (T3) | Etkileşim, gebelik, ATC, risk skorları | 1.2 (`skor_engine`), 2.5, 2.12 |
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

## Pano ile tez arasındaki tutarsızlıklar (EPIC 2)
- Pano 2.2 "batch içindeki tüm rewardlar aynıysa batch'i düşür" diyor; tez grup düzeyinde (tek istemin 8 cevabı) çalışıyor ve yerine yeni soru çekiyor (§3.4).
- Pano 2.1 yalnız ceza değerlerini sayıyor; tezde ödül ayrıca `R_doğru=+1`, `R_haklı_sor=+0,8`, `R_haklı_devret=+0,6`, `R_gereksiz_sor/devret=-0,5`, `R_gerekçe=+0,3`, `R_uzunluk` (250 token), `R_format` içerir. Pano bunları listelemiyordu.
- Pano `reward_format.py` içine `R_tehlikeli` koyuyor; tezde `R_tehlikeli` klinik ağırlıkla tanımlı bir klinik terimdir (HHR ile aynı), format terimi değil. Dosya adı `reward_core.py` olarak değiştirildi.
- Pano okuma ödülünü hiç içermiyordu; tezde K27 gereği her öğretmende okuma istemleri ve ortak okuma ödülü var.
- Pano 2.2, T1/T2/T3 eğitimini tek görev sayıyordu; tezde T2′ ablasyonu (RS2) da İP2'dedir.
- Pano 2.1 bağımlılığı "KART 1.2 ve 1.3"; ayrıca KART 1.1 (T1 ve T2 kural tabanları) ve KART 1.4 (ckpt1) gereklidir.
- Tez ödül değerleri "başlangıç değerleri; İP2'de ayarlanır" der; panodaki `-3 / -1` ile uyuşuyor (kontrol edildi).
