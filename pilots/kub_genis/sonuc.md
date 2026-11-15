# KÜB böbrek eşiği: rastgele örneklemli pilot (2026-10-29)

**Soru.** Elle seçilmiş 5 ilaçta (metformin, dabigatran, gabapentin, ibuprofen, spironolakton) kontrendikasyon eşiği
15/15, alanlar %89 çıkmıştı. Rastgele seçilen ilaçlarda iş ne kadar otomatikleşir ve bütün katalog ne kadar büyük?

**Kısa cevap.**
- Rastgele 40 sistemik etken maddenin yalnız **15'inde (%37,5)** sayısal böbrek eşiği var. Bunlardan eşiğe bağlı somut
  bir eylem (doz azalt / kontrendike / önerilmez) içeren yalnız **9 belge (%22,5)**.
- §4.3'te böbrek kontrendikasyonu yalnız **1/40** belgede var.
- Önceki `cikar.py` hiç değiştirilmeden çalıştırıldı. Dolu alanların yalnız **9/36'sını (%25)** doğru buldu; önceki
  pilotta bu oran %85'ti. Regex ilk 5 ilaca aşırı uymuş, rastgele ilaçlara genellemiyor.
- Bütün katalog, etken madde başına bir KÜB alınırsa **~1.700 sistemik PDF** eder. İndirmesi ~50 dk, diski ~1,2 GB,
  korpusu **~8,2 M kelime (~13 M token)**.

## Yöntem

1. **Evren.**
   - Kaynak: HF `batuhanilgarr/turkiye-ilac-katalogu` → `documents.parquet`.
   - Etken madde dizgesi normalize edildi: büyük harf, Türkçe aksan atıldı, boşluk sadeleştirildi.
   - Kombinasyonlar ayıklandı (`, + / ; & VE İLE -`).
   - Tuz ve hidrat kelimeleri atılarak molekül kökü çıkarıldı (HCl, sodyum, monohidrat… → `kok()`).
   - Ürünün yolu ürün adındaki farmasötik formdan çıkarıldı (`yol()`), çünkü katalogda ayrı bir yol alanı yok.
     - IV/IM/SC içeren ad sistemik sayıldı.
     - Göz, deri/topikal, kulak/burun/ağız, inhaler/sprey, vajinal/rektal ve diğer yerel formlar hariç tutuldu.
     - Geri kalan oral ve parenteral formlar dahil edildi.
   - Bir kök, en az bir sistemik ürünü varsa sistemik sayıldı.
2. **Örneklem.**
   - `random.Random(42).sample(sorted(sistemik_kökler), 40)` ile 40 kök seçildi.
   - Her kök için sistemik ürünler arasından en güncel `kub_date` taşıyan ürünün KÜB'ü alındı.
   - Yol kuralları örneklem çekilmeden önce donduruldu; örnek görüldükten sonra değiştirilmedi.
3. **İndirme.** `curl --ssl-no-revoke`, sıralı, bekleme yok. Süre ve boyut curl `time_total` ve `size_download`
   değerlerinden alındı.
4. **Metin.**
   - Önceki `kub/scripts/metin.py` değiştirilmeden kullanıldı (PyMuPDF; boş sayfa yoksa "metin").
   - Taranmış 3 belgenin ilgili sayfaları görüntüye çevrilip gözle okundu.
5. **Elle okuma.**
   - `bobrek_cumle.py`, §4.2/4.3/4.4 içindeki böbrek anahtar kelimeli cümleleri döktü. Anahtarlar: böbrek, renal,
     kreatinin, klirens, GFR, CrCl, diyaliz, ml/dk.
   - Bu cümleler okundu. Belirsiz olanlarda bölüm metni ayrıca açıldı.
   - Sayısal 15 belgede §4.2'nin doz kısmı da okundu (`normal` alanı için).
   - Değerler `data/altin_sayisal.json` dosyasında.
6. **Regex.**
   - Önceki `cikar.py`, `kub_genis/scripts/cikar.py`'ye kopyalandı (SHA1 aynı: `1369661b…`) ve CLI'dan değiştirilmeden
     çalıştırıldı.
   - Alanlar önceki pilotla aynı: `kontr`, `azalt`, `azalt_maks`, `normal`, `birim`.

**Eşik türü tanımları** (birbirini dışlar, üstten alta öncelik):

| Kod | Tanım |
|---|---|
| i-E | Sayısal böbrek eşiği (CrCl / eGFR / GFR / serum kreatinin) **ve** eşiğe bağlı eylem: doz değişir, kontrendike ya da önerilmez |
| i-B | Sayısal eşik var ama yalnız sınır çiziyor: üstünde "doz ayarı gerekmez", altında "veri sınırlı / dikkat" |
| ii-E | Yalnız sözel eylem: "böbrek yetmezliğinde önerilmez", "doz 25 mg/m²'ye azaltılmalı" |
| ii-U | Yalnız sözel uyarı: "dikkatli kullanılmalı", "veri yok / sınırlı" |
| iii | "Doz ayarı gerekmez", sayı yok |
| iv | §4.2–4.4'te böbrekle ilgili içerik yok (başlık olup altı boş olanlar dahil) |

## (a) 40 KÜB tablosu

Bölüm sütunu, böbrekle ilgili ifadenin geçtiği bölümleri gösterir. Regex sütunu doğru alan / toplam alan
sayısıdır ve yalnız sayısal belgeler için doldurulmuştur.

| # | Etken madde (ürün) | KÜB tarihi | Katman | Bölüm | Tür | Elle okunan eşik (belgeden) | Regex |
|---|---|---|---|---|---|---|---|
| 1 | RSV glikoprotein F aşısı (Arexvy) | 2025-09-08 | metin | 4.2 | ii-U | "Bu hasta popülasyonuna ilişkin veri mevcut değildir" | — |
| 2 | bromokriptin (Parlodel) | 2021-06-15 | metin | 4.2, 4.4 | ii-U | Veri yok. §4.4: fibrozis için böbrek fonksiyonu / serum kreatinin izlemi | — |
| 3 | alendronik asit (Fosamax) | 2025-11-14 | metin | 4.2, 4.4 | i-E | CrCl >35 doz ayarı gerekmez; <35 "önerilmez" | 4/5 |
| 4 | tavşan anti-timosit globulin (Thymoglobuline) | 2025-07-04 | metin | 4.2 | ii-U | Böbrek yetmezliği riskinde "en düşük infüzyon hızında ve dozda" (metin IVIG'den bahsediyor) | — |
| 5 | gefitinib (Iressa) | 2024-09-30 | metin | 4.2 | i-B | CrCl >20 gerekmez; ≤20 sınırlı veri, dikkat | 4/5 |
| 6 | filgrastim (Leukoplus) | 2014-11-10 | metin | 4.2 | iii | Ağır bozuklukta PK benzer, doz ayarı gerekli değil | — |
| 7 | etomidat (Etomidate-Lipuro) | 2013-07-02 | **tarama** | — | iv | "Böbrek / Karaciğer yetmezliği" başlığının altında yalnız karaciğer var | — |
| 8 | deferoksamin (Desferal) | 2023-04-15 | metin | 4.2, 4.4 | ii-U | "Dikkatli kullanılmalıdır", serum kreatinin izlemi. Diyaliz rejimleri endikasyon (alüminyum yükü) | — |
| 9 | tafamidis (Vyndaqel) | 2026-08-28 | metin | 4.2 | i-B | Doz ayarı gerekmez; CrCl ≤30 sınırlı veri | 4/5 |
| 10 | bivalirudin (Bivacard) | 2023-07-18 | metin | 4.2, **4.3** | i-E | GFR <30 **ve** diyalize bağımlıysa kontrendike; GFR 30-59'da (PKG) 1,4 mg/kg/saat | 4/5 |
| 11 | sefodizim (Modivid) | 2011-12-28 | metin | 4.2, 4.4 | i-E | CrCl 10-30 (SCr 2,5-5,2): 1-2 g/gün; <10 (SCr >5,2): 0,5-1 g/gün; maks 4 g/gün | 1/5 |
| 12 | tamsulosin (Tamidra) | 2026-09-12 | metin | 4.2, 4.4 | i-B | §4.2: doz ayarına gerek yok. §4.4: CrCl <10'da "dikkatle" | 4/5 |
| 13 | oksérutin (Venoruton) | 2023-04-09 | metin | 4.2 | ii-E | Böbrek hastalığına bağlı ödemde "kullanılmamalıdır" (endikasyon kısıtı) | — |
| 14 | bempedoik asit (Nilemdo) | 2023-03-09 | metin | 4.2, 4.4 | i-B | Hafif-orta gerekmez; eGFR <30 sınırlı veri | 4/5 |
| 15 | pemetrekset (Prexet) | 2024-10-14 | metin | 4.2, 4.4 | i-E | CrCl <45 önerilmez; kür öncesi CrCl ≥45 olmalı | 5/5 |
| 16 | krizotinib (Xalkori) | 2022-08-05 | metin | 4.2, 4.4 | i-E | CLcr <30 (diyaliz yok): 250 mg günde 1 (normal 2×250) | 2/5 |
| 17 | alprazolam (Xanax) | 2026-06-23 | metin | 4.2, 4.4 | ii-U | "Dikkatli olunması önerilmektedir" | — |
| 18 | tretinoin (Vesanoid) | 2013-11-11 | **tarama** | 4.2 | ii-E | Böbrek/karaciğer yetmezliğinde doz "25 mg/m²'e azaltılmalıdır" | — |
| 19 | beraktant (Survanta) ⚠ | 2024-08-29 | metin | — | iv | Belgede böbrek/renal hiç geçmiyor. ⚠ İntratrakeal; yol filtresinin hatası | — |
| 20 | estramustin (Estracyt) | 2022-09-07 | metin | 4.2, 4.4 | ii-U | "Dikkatli olunmalıdır" | — |
| 21 | feksofenadin (Fexofen) | 2025-11-28 | metin | 4.2, 4.4 | ii-U | "Çok sınırlı veri" | — |
| 22 | mifamurtid (Mepact) | 2026-02-17 | metin | 4.2 | i-B | CrCl ≥30 gerekmez; şiddetlide "temkinli" | 5/5 |
| 23 | pirazinamid (Pirazinid) | 2014-06-02 | metin (OCR katmanı) | 4.2, 4.4 | i-E | CrCl <30: 20-30 mg/kg haftada 3 kez; günlük doz 3 g'ı geçmemeli | 1/5 |
| 24 | alfa lipoik asit (Newoxa) | 2026-05-23 | metin | 4.2 | ii-U | "Özel çalışma yürütülmemiştir" | — |
| 25 | ondansetron (Zophralen) | 2021-02-04 | metin | 4.2 | iii | "Değişiklik yapmaya gerek yoktur" | — |
| 26 | emicizumab (Hemlibra) | 2025-08-12 | metin | 4.2 | iii | Hafifte doz ayarı yok; orta-şiddetlide veri sınırlı / çalışılmamış | — |
| 27 | butilskopolamin (Butopan) | 2025-04-26 | metin | 4.2 | ii-U | "Doktor kontrolü altında dikkatle" | — |
| 28 | risdiplam (Evrysdi) | 2026-05-15 | metin | 4.2 | iii | "Doz ayarlaması yapmaya gerek yoktur" | — |
| 29 | silodosin (Silodopin) | 2017-08-03 | metin | 4.2, 4.4 | i-E | CLCR 50-80 gerekmez; 30-50 başlangıç 4 mg (8 mg'a çıkılabilir); <30 önerilmez | 1/5 |
| 30 | konestat alfa (Ruconest) | 2023-07-28 | metin | 4.2 | iii | Böbrekle atılmıyor, doz ayarı gerekli değil | — |
| 31 | etanersept (Enbrel) | 2026-05-14 | metin | 4.2, 4.4 | iii | "Doz ayarlaması yapılmasına gerek yoktur" | — |
| 32 | levokloperastin (Fentus) | 2018-12-20 | metin (**bozuk kodlama**) | 4.2, 4.4 | ii-U | "Dikkatli kullanılmalıdır". Metin katmanı "yetmezli÷i", "kullanÕlmalÕGÕr" diye çıkıyor | — |
| 33 | pembrolizumab (Keytruda) | 2026-05-06 | metin | 4.2, 4.4 | iii | Hafif-orta doz ayarı gerekmez. Ayrıca nefrit tablosu var (kreatinin >1,5-≤3×ÜNL ara ver, >3× bırak) ¹ | — |
| 34 | gentamisin (Gentasilin) | 2026-05-06 | metin | 4.2, 4.4 | i-E | CrCl >70: 80 mg/8 sa; 30-70: /12 sa; 10-30: 80 mg/gün; 5-10: /48 sa; <5 HD: diyaliz sonrası | 2/5 |
| 35 | vilazodon (Ziladone) | 2024-08-27 | metin | 4.2 | iii | "Hafif, orta veya şiddetli… doz ayarlaması önerilmez" | — |
| 36 | irinotekan (İritec) | 2013-12-02 | **tarama** | 4.2 | ii-E | Böbrek fonksiyonu bozuklarda "kullanımı önerilmemektedir" | — |
| 37 | tiklopidin (Ticlocard) | 2024-03-25 | metin | 4.2 | i-B | Clcr 50-80 sorun yok; 20-50 deneyim yok; kanamada azalt/kes (eşiksiz) | 3/5 |
| 38 | venlafaksin (Venegis XR) | 2014-07-25 | metin | 4.2, 4.4 | i-E | GFR 10-70: günlük doz %25-50 azalt; HD: %50 azalt | 2/5 |
| 39 | demir proteinsüksinilat (Ferplex) | 2022-10-28 | metin | — | iv | Başlık var, altında yalnız karaciğer | — |
| 40 | siklobenzaprin (Spazben) | 2026-07-04 | metin | 4.2 | ii-U | "Güvenlilik ve etkililiği incelenmemiştir" | — |

¹ Pembrolizumab iii sayıldı, çünkü kreatinin×ÜNL tablosu böbrek yetmezliğinde dozlama değil, nefrit toksisitesinin
yönetimi. i sayılırsa sayısal oran 16/40 olur.

İritec'te §4.3 ve §4.4'ün yalnız ilk sayfası (s.4) görüntüden okundu.

## (b) Özet oranlar (n=40, Wilson %95 GA)

| Ölçüt | Değer | %95 GA |
|---|---|---|
| **(i) Sayısal eşik** | 15/40 = %37,5 | %24,2 – %53,0 |
| · i-E: sayısal + eylem | 9/40 = %22,5 | %12,3 – %37,5 |
| · i-B: sayısal, yalnız sınır | 6/40 = %15,0 | %7,1 – %29,1 |
| **(ii) Yalnız sözel** | 14/40 = %35,0 | %22,1 – %50,5 |
| · ii-E: sözel eylem | 3/40 = %7,5 | %2,6 – %19,9 |
| · ii-U: dikkat / veri yok | 11/40 = %27,5 | %16,1 – %42,8 |
| **(iii) "Doz ayarı gerekmez"** | 8/40 = %20,0 | %10,5 – %34,8 |
| **(iv) Hiç bahis yok** | 3/40 = %7,5 | %2,6 – %19,9 |
| Eylem içeren (i-E + ii-E) | 12/40 = %30,0 | %18,1 – %45,4 |
| §4.3'te böbrek kontrendikasyonu | 1/40 = %2,5 | %0,4 – %12,9 |
| Küçük moleküllerde sayısal eşik (8 biyolojik / aşı hariç) | 15/32 = %46,9 | %30,9 – %63,6 |
| **Tarama (metin katmanı yok)** | 3/40 = %7,5 | %2,6 – %19,9 |
| Güvenilmez metin (tarama + OCR katmanı + bozuk kodlama) | 5/40 = %12,5 | %5,5 – %26,1 |
| **Regex, sayısal 15 belge, bütün alanlar** | 46/75 = %61,3 | %50,0 – %71,5 |
| **Regex, yalnız dolu alanlar** | 9/36 = %25,0 | %13,8 – %41,1 |
| Regex, dolu böbrek alanları (`normal` hariç) | 9/27 = %33,3 | %18,6 – %52,2 |
| Regex, bütün alanı doğru belge | 2/15 = %13,3 | %3,7 – %37,9 |
| Regex, boş alanda yanlış pozitif | 2/39 = %5,1 | %1,4 – %16,9 |
| Regex, sayısal olmayan 22 metinli belgede uydurulan eşik | 0/22 | %0 – %14,9 |

Alan güven aralıkları yaklaşıktır: aynı belgenin alanları bağımsız değil.

**Regex alan bazında, dolu alanlarda.**

| Alan | Doğru / dolu |
|---|---|
| kontr | 1/1 |
| azalt | 0/7 |
| azalt_maks | 0/4 |
| normal | 0/9 |
| birim | 8/15 |

Bütün alanı doğru 2 belgede (Prexet, Mepact) zaten yalnız `birim` doluydu.

**Önceki pilotla karşılaştırma.**

| Ölçüt | Önceki pilot (5 elle seçilmiş ilaç) | Bu pilot (rastgele) |
|---|---|---|
| Dolu alan doğruluğu | 47/55 = %85 | 9/36 = %25 |
| Kontrendikasyon eşiği | 15/15 belgede kontrendikasyon vardı | Kontrendikasyon yalnız 1/40 belgede var |

**Regex neden kaçırdı (belgeden gözlenen).**
- **`birim` (7 hata).**
  - Desenler büyük/küçük harfe duyarlı. Cümle başındaki "Kreatinin klirensi" ve "Glomerüler filtrasyon" kaçıyor.
  - `CLCR`, `Clcr`, `CLcr` yazımları desende yok.
  - Gentamisin tablo başlığı "Kreatinin klirensi (GFR)" GFR sayıldı.
- **`azalt` (7 hata).** Azaltım farklı fiil ve kalıplarla yazılmış:
  - "başlangıç dozu … 4 mg olarak önerilmektedir"
  - "dozu % 25-50 oranında azaltılmalıdır"
  - "250 mg olarak ayarlanmalıdır"

  Gentamisin tablosu dört sütun (üre, mg/100 ml, CrCl, doz) birbirine karışarak düzleşti.
- **`normal` (9 hata).**
  - "maksimum" kelimesi çoğunlukla yok ("önerilen günlük doz 250 mg", "günde en fazla 375 mg").
  - Pirazinamidde değer "3 g'ı geçmemelidir" (desen mg bekliyor) ve OCR katmanı "geymemelidir" yazıyor.
  - Tiklopidinde regex **aspirinin** "maksimum doz 300-325 mg" değerini aldı.
- **Yanlış pozitif `kontr` (2).**
  - Sefodizimde tablo, metin katmanında §4.3 başlığının arkasına düştü; "<10 ml/dk" kontrendikasyon sanıldı.
  - Pirazinamidde OCR "4.4. Ozel" başlığını tanımadı, §4.3 aralığı uzadı ve "<30 … doz ayarı" kontrendikasyon sanıldı.
- **Şemada yeri olmayan ifadeler.**
  - "Önerilmez" eşikleri: alendronat <35, pemetrekset <45, silodosin <30.
  - Koşullu kontrendikasyon: bivalirudin "GFR <30 **ve** diyalize bağımlı".
  - Yüzdeyle azaltım: venlafaksin.
  - Doz aralığı değişimi: gentamisin.
  - mg/kg ve mg/m² dozlar: 5 belge.

## (c) Katalog büyüklüğü, indirme, korpus

**Katalog** (`data/katalog_sayim.json`):

| Ölçü | Sayı |
|---|---|
| Ürün kaydı | 15.723 |
| KÜB linki dolu | 15.655 (hepsi tekil URL: her ürünün kendi PDF'i var) |
| Etken madde dizgesi, ham | 5.170 |
| Etken madde dizgesi, normalize | 3.748 |
| Kombinasyon dizgesi (KÜB'lü) | 1.475 (sistemik: 1.073) |
| Tekil etken madde, normalize dizge | 2.263 |
| Tekil etken madde, tuz atılmış kök | **1.927** |
| Sistemik kök (örneklem evreni) | **1.699** |
| Hariç tutulan kök | **228**: deri/topikal 103, göz 45, inhaler/sprey 40, kulak/burun/ağız 12, vajinal/rektal 12, diğer yerel 7, belirsiz 9 |
| Ürün düzeyinde sistemik dışı | 2.226 ürün |
| Karşılaştırma: TABİP ilaclardb (piyasadaki / SGK ürünleri) | 1.065 tekil etken madde |

1.927 bir **üst sınırdır**: dizgelerde yazım hatası ve gürültü var ("ARIPIRRAZOL", "PARASETAMAOL", etken madde
yerine barkod "8699525710048", "KUB'E BAKINIZ.", "40 MG IRINOTEKAN HIDROCLORUR").

**Etken madde başına en güncel KÜB** seçilirse:

| Kapsam | PDF sayısı |
|---|---|
| Sistemik | ~1.699 |
| Tüm tekil etken maddeler | ~1.927 |
| Kombinasyonlar dahil | ~3.400 |
| Ürün başına (bütün katalog) | 15.655 |

**İndirme ölçümü** (40 PDF, sıralı, bekleme yok; hata ya da yeniden deneme olmadı, hepsi ilk denemede HTTP 200):

| Ölçü | Değer |
|---|---|
| Toplam süre | 70,7 sn (duvar saati 72,2 sn) |
| PDF başına süre | ortalama 1,77 sn, medyan 1,25 sn, en uzun 11,0 sn (7,8 MB'lık tarama) |
| Toplam boyut | 27,3 MB |
| PDF başına boyut | ortalama 0,68 MB, medyan 0,32 MB, en büyük 7,81 MB |
| Sayfa | ortalama 17,3, medyan 12 (Keytruda 120 sayfa) |

**İndirme tahmini.** Hesap: PDF sayısı × 1,77 sn ve PDF sayısı × 0,68 MB.

| Kapsam | PDF | Süre | Disk |
|---|---|---|---|
| Sistemik kök | 1.699 | ~50 dk | ~1,2 GB |
| Tüm tekil kök | 1.927 | ~57 dk | ~1,3 GB |
| Kombinasyonlar dahil | ~3.400 | ~1,7 sa | ~2,3 GB |
| Ürün başına (bütün katalog) | 15.655 | ~7,7 sa | ~10,7 GB |

İstek başına 1 sn nazik bekleme eklenirse süreler ~1,6 katına çıkar (1.699 PDF ≈ 78 dk).

**Korpus.**
- 37 metinli KÜB'de toplam 178.743 kelime ve 1.465.422 karakter var. Taramalarda metin yok, bu yüzden dışarıda
  kaldılar.
- Belge başına ortalama 4.831 kelime (%95 GA 3.146–6.516), medyan 3.475, en az 779 (Fentus), en çok 31.199 (Keytruda).
  Keytruda hariç ortalama 4.098 kelime.
- Belge başına ortalama 39.606 karakter. HF verisinin kendi ölçümü (4.713 indirilmiş KÜB) 41.209 karakter
  ortalama veriyor; ikisi tutarlı.
- Token sayımı için **kelime × 1,6 kaba katsayısı kullanıldı** (gerçek tokenizer ile ölçülmedi).

| Kapsam | Kelime (ortalama × sayı; GA) | Token (×1,6) |
|---|---|---|
| Sistemik kök (1.699) | ~8,2 M (5,3–11,1 M) | ~13 M (8,5–17,7 M) |
| Tüm tekil kök (1.927) | ~9,3 M | ~15 M |
| Kombinasyonlar dahil (~3.400) | ~16,4 M | ~26 M |
| TABİP piyasa listesi (1.065) | ~5,1 M | ~8 M |
| Ürün başına (15.655) | ~76 M | ~121 M |

Yalnız §4.2–4.4 alınırsa hacim çok küçülür. Bu örneklemde §4.2+4.3+4.4 tipik olarak 2–25 bin karakterdi; bu oran
ayrıca ölçülmedi.

## (d) Bütün kataloğu kurala dökmenin emek tahmini

Hesap evreni 1.699 sistemik kök. Bu pilottaki oranlar uygulanınca beklenen dağılım:

| Grup | Beklenen belge |
|---|---|
| Sayısal (i) | ~640 (GA ~410–900) |
| Bunun eylemli kısmı (i-E) | ~380 |
| Sözel eylem (ii-E) | ~130 |
| Tarama | ~130 |
| Güvenilmez metin (tarama dahil) | ~210 |

Birim süreler varsayımdır: basit KÜB 4–6 dk, çok endikasyonlu KÜB 15–20 dk (önceki pilottan). Sınıflama süresi
anahtar kelime dökümüyle belge başına ~1–2 dk alındı.

| İş | Saat |
|---|---|
| Katalog temizliği: kök eşleme, yazım hataları, yol, kombinasyon, "hangi KÜB" kararı | 15–25 |
| İndirme + metin çıkarma (makine ~1 sa) + OCR kurulumu ve ~130 tarama | 6–12 |
| 4 türe sınıflama, 1.699 belge × 1–2 dk | 28–57 |
| Sayısal eşiklerin kodlanması, ~640 belge × 5–15 dk | 53–160 |
| Sözel eylemlerin ("şiddetli" = ?) eşiğe çevrim kuralı + ~130 belge | 15–30 |
| İkinci okuyucu (%20 alt örnek) + uyum ölçümü | 25–45 |
| Otomatik çıkarıcıyı (regex ya da LLM) genelleştirme + hata analizi | 30–60 |
| **Toplam** | **~170–390 saat (tam zamanlı ~4–10 hafta)** |

Kapsamı daraltma seçenekleri (tahmin, ölçülmedi):
- TABİP piyasa listesi (1.065 kök) iş yükünü ~%40 azaltır.
- Biyolojikleri dışarıda bırakmak da yük azaltır: bu örneklemde 8 biyolojik ya da aşının hiçbirinde sayısal eşik yoktu.
- LLM destekli çıkarım + insan doğrulaması kodlama kalemini kısaltabilir; bu pilotta ölçülmedi.

### En büyük 3 engel

1. **Rastgele ilaçta kurallaştırılacak sayı az, ifade biçimi çok çeşitli.**
   - Yalnız %22,5'te eyleme bağlı sayısal eşik var.
   - Gerisi "dikkat / veri yok / gerekmez" (%55) ya da sözel.
   - Var olan eşikler beş alanlı şemaya sığmıyor: "önerilmez", koşullu kontrendikasyon, yüzde azaltım, doz aralığı
     değişimi, mg/kg ve mg/m² dozlar, endikasyon kısıtı (Venoruton).
   - 5 ilaçla yazılan regex dolu alanların %25'ini buldu. Şema ve çıkarıcı yeniden tasarlanmalı.
2. **Katalog kimliği ve "hangi KÜB" sorunu.**
   - Etken madde alanı kirli: 5.170 ham dizge 1.927 köke iniyor; içinde yazım hatası, barkod ve dozlu ad var.
   - Yol yalnız ürün adından çıkarılabiliyor. Filtre intratrakeal Survanta'yı sistemik saydı (1/40).
   - "En güncel KÜB" bile eski olabiliyor: 7/40 belge 2015 öncesi (2011–2014), 3 taramanın üçü de bu grupta.
   - Ürünün piyasada olup olmadığı katalogdan anlaşılmıyor.
3. **Metin kalitesi.**
   - %7,5 tarama (GA %2,6–19,9) OCR ister.
   - 1 belgenin metin katmanı OCR çıktısı ve Türkçe hatalı: Pirazinid'de "ye" (ve), "giin", "Ozel". Bu hata bölüm
     başlığı tanımayı da bozdu.
   - 1 belgede font kodlaması bozuk (Fentus: "yetmezli÷i").
   - Tablolar düzleşince sütunlar karışıyor (gentamisin) ya da bölüm başlığının arkasına kayıyor (sefodizim).
   - Toplam %12,5 belgede metin regex için güvenilmez.

## Uyarılar

- **Örneklem birimi etken madde köküdür, kullanım sıklığı değil.** 40 kökün 21'inin katalogda tek ürünü var.
  Seçim nadir, hastane ve yetim ilaçlara (RSV aşısı, emicizumab, mifamurtid, konestat alfa) ürün sayısıyla orantısız
  ağırlık veriyor. Reçete sıklığıyla ağırlıklı bir örneklemde sayısal eşik oranı büyük olasılıkla daha yüksek çıkar;
  küçük moleküllerde oran %47'ydi. Bu, ölçülmedi.
- **Tek okuyucu var.** Tür sınırı (i-B ile iii, ii-U ile iv) yoruma açık; ikinci okuyucu yok. Sınıflama böbrek anahtar
  kelimeli cümle dökümüne dayanıyor: anahtar kelime içermeyen böbrek ifadesi kaçmış olabilir.
- **Altın verideki yorum kararları.**
  - "Önerilmez" kontrendikasyon sayılmadı.
  - Ağırlığa ya da vücut yüzeyine göre dozlarda `normal` boş bırakıldı.
  - Gentamisinin `azalt_maks` değerleri doz aralığından türetildi.
  - Silodosinde 4 mg bir başlangıç dozu.

  Her kararın gerekçesi `data/altin_sayisal.json` içindeki `not` alanında.
- Taramalarda regex çalıştırılmadı.

## Dosyalar

Hepsi `kub_genis/` altında:
- `pdf/`: 40 KÜB
- `txt/`: metin katmanı
- `img/`: taramaların sayfa görüntüleri
- `data/`
  - `secim.json`: örneklem
  - `manifest.json`: indirme süre/boyut, katman, kelime/karakter
  - `katalog_sayim.json`: katalog sayıları
  - `bobrek_cumleler.txt`: elle okunan cümle dökümü
  - `altin_sayisal.json`, `manifest_sayisal.json`
  - `regex_sonuc_sayisal.json`
- `scripts/`
  - `orneklem.py`: katalog sayımı + seed=42
  - `indir.py`: zamanlı indirme
  - `bobrek_cumle.py`: §4.2–4.4 böbrek cümleleri + kelime sayımı
  - `cikar.py`: önceki betiğin bayt bayt kopyası

`metin.py` önceki klasörden değiştirilmeden çalıştırıldı.

Yeniden üretmek için (`kub_genis/` içinden; `<SP>` = çalışma dizini):
```
python -I -X utf8 scripts/orneklem.py <SP>/kub/data/documents.parquet data/secim.json data/katalog_sayim.json
python -I -X utf8 scripts/indir.py data/secim.json <SP>/kub_genis/pdf data/manifest.json
python -I -X utf8 <SP>/kub/scripts/metin.py data/manifest.json <SP>/kub_genis/txt
python -I -X utf8 scripts/bobrek_cumle.py data/manifest.json data/bobrek_cumleler.txt
python -I -X utf8 scripts/cikar.py data/manifest_sayisal.json data/altin_sayisal.json data/regex_sonuc_sayisal.json
```
