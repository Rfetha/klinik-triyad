# KÜB böbrek eşiği çıkarımı: fizibilite pilotu (2026-10-29)

**Soru.** Türk KÜB'lerinin §4.2–4.4 bölümlerinden böbrek yetmezliği doz eşikleri basit regex ile
otomatik çıkarılabilir mi? Aynı ilacın jenerikleri arasında eşik farkı var mı?

**Kapsam.** 5 etken madde, 17 KÜB, 14 firma. Bunun 10'u geliştirme seti (regex bu belgeler okunduktan
sonra yazıldı), 7'si ayrık test seti (regex değiştirilmeden çalıştırıldı).

## Yöntem (kısa)

1. **Bulma.** HF `batuhanilgarr/turkiye-ilac-katalogu` → `documents.parquet` (15.723 TİTCK kaydı,
   `kub_url` dolu). Hedef ürünler buradan seçildi. Dabigatran için TİTCK'nın canlı arama ucu
   (`/getkubktviewdatatable`) da sorgulandı.
2. **İndirme.** TİTCK `storage/...` linklerinden `curl --ssl-no-revoke` ile alındı.
   Not: "zaman aşımı" aslında Windows schannel'ın CRL hatasıydı (`CRYPT_E_REVOCATION_OFFLINE`).
3. **Metin.** PyMuPDF 1.28 (sistemde kuruluydu, ek kurulum yapılmadı). Boş sayfa yoksa "metin" sayıldı.
4. **Elle okuma.** §4.2–§4.4 okundu, değerler `data/altin*.json`'a yazıldı. Taranmış 2 belge görüntüye
   çevrilip gözle okundu.
5. **Regex.** `scripts/cikar.py` ile çıkarıldı (~60 satır). Kullanılan desenler:
   - §4.3 içinde `<N ml/dk` → kontrendikasyon eşiği
   - §4.2 tablo satırı `aa-bb  maks` → bantlar
   - "(CrCl aa-bb ml/dk) … doz azalt / … mg'a düşürül" → düzyazıdaki azaltım
   - "maksimum … N mg|g" ve "N mg'ı geçmemeli" → normal maksimum doz
   - GFR ile CrCl ifadelerinin sayısı → birim

   Çıkan değerler alan bazında altın veriyle karşılaştırıldı.

**Alanlar.**
- `kontr`: eGFR/CrCl < N ise kontrendike
- `azalt`: < N ise doz azaltılır
- `azalt_maks`: azaltılmış günlük maksimum doz(lar), mg
- `normal`: genel günlük maksimum doz, mg
- `birim`: GFR mL/dak · CrCl ml/dk · SCr (serum kreatinin mg/dL)

## (a) İlaç × firma tablosu

D = geliştirme seti, T = ayrık test seti. Bütün KÜB'ler HF katalog → TİTCK linki yoluyla **ilk
denemede** indi (TLS düzeltmesinden sonra).

| İlaç | Ürün (firma, KÜB tarihi) | Set | Katman | Elle: kontr / azalt / azalt_maks / normal / birim | Regex doğru mu | URL |
|---|---|---|---|---|---|---|
| metformin | Diaformin 850 (Ali Raif, 2026-08-25) | D | metin | <30 / <60 / 2000, 1000 / 3000 / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2026/kubKtAttachments/uygunkbdiaformin_25_08_2026.pdf) |
| metformin | Glukofen 850 (Sandoz, 2025-12-09) | D | metin | <30 / <60 / 2000, 1000 / 3000 / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/GLUKOFEN850KB_29_12_2025.pdf) |
| metformin | Glucotard 850 (Koçak, 2025-03-11) | T | metin | <30 / <60 / 2000, 1000 / 3000 / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/kub850_26_03_2025.pdf) |
| metformin | **Metstar 850 (Sanofi, 2014-07-03)** | T | **tarama** | **<60 (CrCl)** / — / — / 3000 / CrCl + SCr | uygulanamadı (OCR yok) | [pdf](https://titck.gov.tr/storage/kubKtAttachments/083b5e6411664.pdf) |
| dabigatran | Pradaxa 110 (Boehringer, 2022-06-23) | D | metin | <30 / ≤50 / 150 (VTE), 220 (SPAF, koşullu) / 300 / CrCl | ✗ 3/5 (azalt_maks, normal kaçtı) | [pdf](https://titck.gov.tr/storage/Archive/2022/kubKtAttachments/Pradaxa110KB_2fae9670-de83-48e6-bb7c-4a8862662d31.pdf) |
| dabigatran | Pradaxa 150 (Boehringer, 2022-06-23) | D | metin | <30 / ≤50 (koşullu) / 220 / 300 / CrCl | ✗ 2/5 (azalt, azalt_maks, normal kaçtı) | [pdf](https://titck.gov.tr/storage/Archive/2022/kubKtAttachments/Pradaxa150KB_4a7fa532-b93f-4fc4-a3bb-f04a4895650c.pdf) |
| dabigatran | 2. firma | — | — | **bulunamadı** | — | Denenenler: HF katalog, TİTCK canlı arama ("dabigatran", "eteksilat"), web araması. Hepsinde yalnız Pradaxa çıktı |
| gabapentin | Gabateva 300 (Teva, 2026-08-11) | D | metin | yok / <80 / 1800, 900, 600, 300 / 3600 / CrCl | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2026/kubKtAttachments/TTCKOnaylKBGABATEVA300MG_12_08_2026.pdf) |
| gabapentin | Neurontin 300 (Viatris, 2026-01-10) | D | metin | yok / <80 / 1800, 900, 600, 300 / 3600 / CrCl | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2026/kubKtAttachments/neurontin300kub_06_02_2026.pdf) |
| gabapentin | Gabaset 300 (Biofarma, 2025-11-04) | T | metin | yok / <80 / 1800, 900, 600, 300 / 3600 / CrCl | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/300KB_06_11_2025.pdf) |
| gabapentin | Gabenyl 600 (Bilim, 2012-02-23) | T | **tarama** | yok / <80 / 1800, 900, 600, 300 / 3600 / CrCl | uygulanamadı (OCR yok) | [pdf](https://titck.gov.tr/storage/kubKtAttachments/8100bf2226953.pdf) |
| ibuprofen | Brufen 400 (Abbott, 2025-04-22) | D | metin | <30 / yok (eşiksiz "azaltılmalı") / — / 2400 / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/400kub_05_05_2025.pdf) |
| ibuprofen | Dufen 400 (Abdi İbrahim, 2020-02-06) | D | metin | <30 / yok / — / 2400 (+"gerektiğinde 3200") / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/kubKtAttachments/dT62xmgV37oFl.pdf) |
| ibuprofen | Dolven 600 (Opella, 2021-11-24) | T | metin | <30 / yok / — / 2400 / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/Archive/2021/kubKtAttachments/yaynlanacakkbdolven600_8b5b2e21-a66c-4d44-a7c3-c2e6b4cb049f.pdf) |
| ibuprofen | Artril 600 (Sanofi, 2018-06-30) | T | metin | <30 / yok / — / 2400 (+"gerektiğinde 3200") / GFR | ✓ 5/5 | [pdf](https://titck.gov.tr/storage/kubKtAttachments/s4ZTLsxZabCyZ.pdf) |
| spironolakton | Aldactone-A 25 (Ali Raif, 2022-05-13) | D | metin | sayısal yok (nitel) / yok / — / 400* / SCr | ✗ 4/5 (normal kaçtı) | [pdf](https://titck.gov.tr/storage/Archive/2022/kubKtAttachments/25kb_1099b408-328c-4e66-ab7d-cec329bcd699.pdf) |
| spironolakton | Spylacton 25 (World Medicine, 2025-08-27) | D | metin | sayısal yok (nitel) / yok / — / 400* / SCr | ✗ 4/5 (normal kaçtı) | [pdf](https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/SPYLACTON25mgfilmkapltabletkub_28_08_2025.pdf) |
| spironolakton | Ridakton 25 (Gen, 2024-12-25) | T | metin | sayısal yok (nitel) / yok / — / 400* / SCr | ✗ 4/5 (normal kaçtı) | [pdf](https://titck.gov.tr/storage/Archive/2025/kubKtAttachments/imzalkb25_28_03_2025.pdf) |

\* 400 mg = endikasyona bağlı en yüksek günlük doz (ödem, hiperaldosteronizm). Kalp yetmezliğinde
üst sınır 50 mg/gün.

### Kaynak cümleler (kısa alıntı)

- **Metformin (güncel 3 KÜB).** §4.2 tablosu: "GFR (mL/dak) | Toplam maksimum günlük doz":
  60-89 → 3.000 mg ("doz azaltımı düşünülebilir"), 45-59 → 2.000 mg, 30-44 → 1.000 mg,
  <30 → "Metformin kontrendikedir." §4.3: "Şiddetli böbrek yetmezliği (GFR <30mL/dak)".
- **Metformin (Metstar 2014).** §4.2: "serum kreatinin düzeyi 1.5 mg/dL'nin üzerinde olduğu erkek
  hastalarda ve 1.4 mg/dL'nin üzerinde olduğu kadın hastalarda kullanılmamalıdır". §4.3: "Böbrek
  yetmezliği veya böbrek fonksiyon bozukluğunda (Kl_kr <60 mL/dak.)".
- **Dabigatran.**
  - "Şiddetli böbrek yetmezliği (CrCL <30 ml/dk) olan hastalarda PRADAXA tedavisi kontrendikedir."
  - VTE profilaksisinde "Orta derecede renal yetmezliği olan hastalar (CrCL 30-50 ml/dk)" için
    "Günde bir kez 2 kapsül PRADAXA 75 mg şeklinde alınan 150 mg".
  - SPAF'ta "(CrCL 30-50 ml/dk) … önerilen PRADAXA dozu … 300 mg'dır. … kanama riskinin yüksek
    olduğu hastalarda … 220 mg'a düşürülmesi düşünülmelidir".
  - "Hafif böbrek yetmezliği olan hastalarda (CrCL 50-≤ 80 ml/dk) doz ayarlaması gerekmez."
  - "Cockgroft-Gault yöntemi kullanılır."
- **Gabapentin (4 KÜB'de de aynı).** Tablo 2, "kreatinin klirensi (mL/dakika) | toplam günlük doz
  sınırları (mg/gün)": ≥80 → 900-3.600; 50-79 → 600-1.800; 30-49 → 300-900; 15-29 → 150-600;
  <15 → 150-300. Dipnot: "Böbrek yetmezliği olan hastalarda (kreatinin klirensi < 79 mL/dak) doz
  azaltılmalıdır." §4.3'te böbrekle ilgili kontrendikasyon yok.
- **İbuprofen.** §4.3: "şiddetli böbrek yetmezliğinde (glomerular filtrasyon < 30 mL/dak)".
  §4.2: "2400 mg'ı geçmemelidir". Dufen ve Artril'de ek olarak "Ancak gerektiğinde, doz 3200 mg'a
  yükseltilebilir". Yalnız Brufen'de "Renal yetmezlikte doz azaltılmalıdır" cümlesi var, eşik
  verilmeden.
- **Spironolakton.**
  - §4.3: "Akut renal yetmezliği, anüri, böbrek fonksiyonlarının gerilemesi veya ciddi böbrek
    fonksiyon bozukluğunda" kontrendike.
  - Kalp yetmezliğinde: "serum potasyumu ≤ 5,0 mEq/L ve serum kreatinini ≤ 2,5 mg/dL olan
    hastalarda … başlangıç dozu günde bir kez 25 mg".
  - §4.4: "serum kreatinini > 4 mg/dl olan hastalarda tedavi durdurulmalı".

## (b) Özet sayılar

| Ölçüt | Değer |
|---|---|
| Hedef KÜB (5 ilaç × 2 firma) | 10 hedeften 9'u bulundu. Dabigatran'da 2. firma yok (TİTCK listesinde yalnız Pradaxa) |
| Toplam indirilen KÜB | 17 (14 farklı firma). Her biri ilk denemede indi |
| Metin katmanı | 15/17 (%88) metin. 2/17 tarama (Metstar 2014, Gabenyl 2012); taramaların ikisi de 2015 öncesi |
| Regex, geliştirme seti (iyimser) | Alan bazında 43/50 (%86). Yalnız dolu alanlarda 31/38 (%82). Tamamen doğru belge 6/10 |
| Regex, ayrık test seti (5 metinli KÜB) | Alan bazında 24/25 (%96). Dolu alanlarda 16/17 (%94). Tamamen doğru belge 4/5 |
| Regex, toplam (15 metinli KÜB) | 67/75 (%89). Dolu alanlarda 47/55 (%85). Boş alanlarda yanlış pozitif 0/20 |
| Alan bazında (toplam) | kontr 15/15 · birim 15/15 · azalt 14/15 · azalt_maks 13/15 · normal 10/15 |
| Jenerikler arası fark (karşılaştırılabilen 4 ilaç) | **Böbrek eşiğinde 1/4:** metformin, sürüm farkı (2014 KÜB'de CrCl<60, güncellerde GFR<30). **Maks dozda 1/4:** ibuprofen (2400 kesin / "gerektiğinde 3200"). Gabapentin ve spironolakton birebir aynı. Dabigatran karşılaştırılamadı |

**Regex hataları (8 alan, hepsi atlanan değer; yanlış değer üretilmedi).**
- **Dabigatran (5 alan).** Dozlar endikasyona göre değişiyor ve tablo ile düzyazıya dağılmış
  ("… şeklinde alınan 150 mg"). "maksimum" kelimesi hiç geçmiyor. "220 mg'a düşürülmesi" cümlesi
  CrCl aralığından 260 karakterden daha uzakta.
- **Spironolakton (3 alan).** Belgede "maksimum doz" ifadesi yok. 400 mg endikasyon bazında
  ("günlük 400 mg'a arttırılabilir") geçiyor.

**Uyarılar.**
1. Ayrık test setindeki yüksek başarı "aynı ilacın yeni firması"na genelleme demektir. Jenerik
   KÜB'ler orijinal metni neredeyse kelimesi kelimesine kopyalıyor (Gabaset = Neurontin). **Yeni
   bir etken maddeye** genelleme ölçülmedi.
2. "İkisi de boş" sonucu doğru sayıldı. Spironolaktonda bu, kontrendikasyonun sayısal değil nitel
   olduğunu gizliyor. Deterministik bir kurala dönüşmesi için bu durumun elle kodlanması gerekir.

## (c) 30-50 ilaca genişletme tahmini

Varsayım: 40 ilaç, ilaç başına ~2,5 KÜB (~100 KÜB).

| İş | Saat |
|---|---|
| Ürün seçimi ve indirme otomasyonu (combo/form filtreleri, en güncel KÜB seçimi) | 2-3 |
| OCR kurulumu (Tesseract + `tur`) ve ~%10-15 taramanın elle doğrulanması | 3-5 |
| Altın veri, tek okuyucu: basit KÜB 4-6 dk, çok endikasyonlu KÜB 15-20 dk | 10-18 |
| İkinci okuyucu/eczacı örneklemi (%25) + uyum ölçümü | 3-5 |
| Şema tasarımı: bant, endikasyon, koşul, sınır kapsayıcılığı, birim | 4-6 |
| Regex genişletme + hata analizi (yeni ilaç ailesi başına ~20-40 dk) | 12-25 |
| Raporlama | 3-4 |
| **Toplam** | **~37-66 saat** |

### En büyük engeller

1. **Şema, regex'ten zor.**
   - Eşikler tek sayı değil. Metformin ve gabapentin çok basamaklı bantlar kullanıyor; dabigatranda
     eşik endikasyona bağlı (VTE / SPAF).
   - Öneriler koşullu olabiliyor ("düşünülmelidir", "düşünülebilir").
   - Bant sınırları çelişebiliyor. Dabigatranda "30-50" ile "50-≤80" sınıfları 50'de çakışıyor.
     Gabapentinde tablo ≥80 derken dipnot "<79" diyor.
   - Kontrendikasyon bazen nitel ("ciddi böbrek fonksiyon bozukluğu").
   - Önerilen düz şema (`kontrendike_egfr_alti`, `doz_azalt_egfr_alti`, …) bunları taşıyamaz;
     bant listesi + endikasyon + koşul alanı gerekir.
2. **Sürüm gecikmesi.** TİTCK listesinde 2012-2014 onaylı KÜB'ler hâlâ duruyor. Metstar'daki
   metformin kontrendikasyonu (CrCl <60) güncel KÜB'lerden (GFR <30) iki kat daha sıkı. Kural
   tablosunun **hangi KÜB'ü** esas alacağı (orijinal ilaç / en güncel / ürünün kendi KÜB'ü) bir
   tez kararıdır. Ürünün piyasada olup olmadığı da ayrıca doğrulanmalı; HF depo kataloğu bunu
   veremiyor, çünkü Pradaxa bile içinde yok.
3. **Ölçü birliği yok.** GFR mL/dak (MDRD/CKD-EPI belirtilmiyor), CrCl Cockcroft-Gault ml/dk,
   serum kreatinin mg/dL (eski metforminde cinsiyete göre 1,5 / 1,4). Doğrulayıcının hastadan hangi
   değeri alacağı belli olmalı.
4. **Tablo düzleştirme.** PyMuPDF hücreleri satır satır veriyor. Sıra korunuyor ama:
   - dipnot harfleri sayıya yapışıyor ("150b-600", "<15c"),
   - binlik ayıracı tutarsız ("3.000" / "3000"),
   - Artril'de §4.3 kelime kelime ayrı satırlarda.

   Bu örneklemde regex dayandı; farklı yerleşimlerde kırılabilir.
5. **Taranmış eski KÜB'ler (%12).** OCR gerekir. Türkçe karakter ve tablo OCR hataları sayısal
   eşiği bozabileceği için her taramaya elle kontrol şart.
6. **Erişim kırılganlığı.**
   - TİTCK'de Windows CRL hatası var (`--ssl-no-revoke` gerekiyor).
   - Canlı arama ucu CSRF token ve tam DataTables parametresi istiyor.
   - Türkçe karakterli aramalar ("DABİGATRAN") HTTP 500 dönüyor.
   - Tek ruhsat sahipli ilaçlarda (dabigatran) jenerik karşılaştırması yapılamıyor.

## Kaynak denemeleri

- `https://www.titck.gov.tr/kubkt` curl:
  - 1. deneme: 90 sn zaman aşımı.
  - 2. deneme: schannel `CRYPT_E_REVOCATION_OFFLINE`.
  - 3. deneme (`--ssl-no-revoke`): 200.
- Arama ucu `getkubktviewdatatable`:
  - Eksik parametreyle 500.
  - DataTables kolon parametreleriyle 200 (kayıt toplamı 15.838).
  - Non-ASCII terimle 500.
- **HF `turkiye-ilac-katalogu`:** çalıştı ve ana kaynak oldu. `documents.parquet` içindeki
  `kub_url` alanı TİTCK PDF'ine gidiyor.
- **TABİP `ilaclardb`:** repo erişilebilir. Barkod, ATC, firma ve SGK alanları var, KÜB metni ya da
  linki yok, bu yüzden kullanılmadı. GitHub API anonim istekte 403 döndü.
- **Firma siteleri ve prospektüs aynaları:** TİTCK çalıştığı için gerek kalmadı, denenmedi.

## Dosyalar

Hepsi `kub/` altında:
- `pdf/`: 17 KÜB
- `txt/`: çıkarılan metin
- `img/`: taramaların sayfa görüntüleri
- `data/manifest*.json`: URL, deneme, katman bilgisi
- `data/altin*.json`: elle okunan değerler + notlar
- `data/regex_sonuc*.json`: regex sonuçları
- `scripts/katalog.py`, `scripts/titck_ara.sh`, `scripts/indir.py`, `scripts/metin.py`,
  `scripts/bolum.py`, `scripts/cikar.py`

Yeniden üretmek için:
```
python -I -X utf8 scripts/cikar.py data/manifest.json data/altin.json data/regex_sonuc.json
python -I -X utf8 scripts/cikar.py data/manifest_holdout.json data/altin_holdout.json data/regex_sonuc_holdout.json
```
