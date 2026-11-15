# DergiPark olgu sunumu pilotu: sonuç

Tarih: 2026-10-29 · Soru: DergiPark'taki Türkçe olgu sunumlarından 50-100 vakalık "gerçek dil" test seti kurulabilir mi?
Ayrıntılı alanlar: `ornekler.json` · Kodlama betiği: `scripts/build_outputs.py`

## Kısa cevap

- **Örneklemde etiketlenebilir vaka oranı 10/30 (%33).** Bunlarda ilaç + doz + kullanılabilir böbrek değeri var. 3 vaka daha "kısmen" etiketlenebilir. Türkçe metinli makalelerde oran 9/24 (%38).
- **201 makalelik DergiPark havuzu 50 vakaya yetmiyor.** Tahminen 15-20 etiketlenebilir vaka çıkar. 50 vaka için yaklaşık 670, 100 vaka için yaklaşık 1.340 DergiPark adayını başlık düzeyinde taramak gerekir (kaba tahmin, aşağıda).
- **Lisans en büyük engel.** Etiketlenebilir 13 vakanın hiçbiri CC BY ya da CC BY-SA değil: 8'i NC, 4'ü lisans belirtmemiş, 1'inde telif saklı. Metni Hugging Face'te açık lisansla yayınlamak bu örneklemde hiçbir vaka için mümkün görünmüyor.

## 1. Aday sayıları

OpenAlex'te `language:tr` filtresi ve 16 konu sorgusuyla (`scripts/openalex_fetch.py`) olgu benzeri **413 aday** bulundu (`scripts/candidates.py`). Bunların **201'i DergiPark'ta**. 36 aday birden fazla konuya düştüğü için konu toplamları 413'ü aşıyor.

| Konu | Aday | DergiPark |
|---|---|---|
| nsaii | 78 | 43 |
| aminoglikozit | 79 | 29 |
| lityum | 49 | 25 |
| kolsisin | 31 | 18 |
| metformin | 22 | 16 |
| vankomisin | 53 | 16 |
| asiklovir | 32 | 14 |
| genel_bby_toksisite | 18 | 14 |
| genis_kreatinin_ilac | 16 | 12 |
| gabapentin | 27 | 9 |
| pregabalin | 20 | 8 |
| enoksaparin | 11 | 7 |
| digoksin | 8 | 4 |
| allopurinol | 5 | 3 |
| rivaroksaban | 4 | 2 |
| dabigatran | 2 | 1 |

201 DergiPark kaydı, başlığa bakılarak elle etiketlendi: **45 ilgili** (ilaç advers olayı ya da toksisite olgusu), 7 sınırda, 147 ilgisiz, 2 kopya (aynı makalenin İngilizce kaydı).

**Örneklem nasıl seçildi:** `select_sample.py`, başlıktan "ilgili" etiketlenen 45 kayıttan sabit tohumla (20261029) basit rastgele 30 makale seçti.
**Bu seçimin yanlılıkları:**
- Etiket yalnız başlığa bakılarak, tek kişi tarafından verildi ve doğrulanmadı.
- 147 ilgisiz ve 7 sınırda kayıt hiç okunmadı. 02 bu açıdan önemli: suçlu ilaç metoklopramid dozsuz, ama etiketlenebilir ilaç başlıkta geçmeyen asiklovir. Yani yatışlı her olgu sunumu aday olabilir ve başlık filtresi bunları kaçırıyor olabilir. Bu ölçülmedi.
- Konu dağılımını sorgudaki ilaç listesi belirliyor. Örneklemde lityum 8, metformin 4 makale. İlgili havuzda da durum benzer: 45'in 12'si lityum, 8'i metformin.
- Örneklem, 45'lik havuzun üçte ikisi. Bu yüzden bulgular o 45 için sağlam, ama 201'e ya da DergiPark'ın geneline doğrudan genellenemez.
- Advers olay olgusu seçmek, böbrek değerinin olaydan sonra ölçülmüş olma olasılığını artırıyor (bkz. §3).

## 2. Örneklemde ölçülenler (n=30)

Nasıl ölçüldü: makalelerin 25'inde olgu bölümü PDF metninden okundu (`scripts/case_window.py`, `scripts/field_snips.py`). Metin katmanı olmayan ya da eksik olan 4 makale sayfa görüntüsünden okundu: 03, 17, 28 ve 14. 07'nin DergiPark'ta tam metin dosyası yok; yalnız özeti okundu.

| Ölçüt | Tümü (30) | Türkçe (24) | İngilizce (6) |
|---|---|---|---|
| (a) Metin dili | — | 24 | 6 (01, 13, 15, 19, 23, 25) |
| (b) İlaç + doz: evet / kısmen / hayır | 22 / 3 / 5 | 18 / 3 / 3 | 4 / 0 / 2 |
| (c) Böbrek değeri: evet / hayır / ölçülemedi | 17 / 12 / 1 | 15 / 8 / 1 | 2 / 4 / 0 |
| **(b)+(c) birlikte** (b=evet) | **13 (%43)** | **12 (%50)** | 1 |
| (b)+(c), b=kısmen dahil | 15 | 14 | 1 |
| (d) Yaş + cinsiyet | 26 | 20 | 6 |
| (d) Kilo | 1 (yalnız 06: 80 kg) | 1 | 0 |
| **(f) Etiketlenebilir: evet / kısmen** | **10 (%33) / 3** | **9 (%38) / 3** | 1 / 0 |

Kodlama kuralları:
- **(b) kısmen:** yalnız intoksikasyon miktarı var, idame dozu yok (03, 29), ya da doz mg değil tablet sayısıyla verilmiş (28).
- **(c):** sayısal kreatinin, eGFR, CrCl ya da diyaliz durumu olmalı. "Böbrek fonksiyonları normaldi" gibi niteleyici ifadeler "hayır" sayıldı.
- **(f) evet:** dozu yazılmış ve böbrek doz kuralı olan bir ilaç, artı kullanılabilir bir böbrek değeri. Kullanılabilir değer şunlardan biri: CKD-EPI için kreatinin + yaş + cinsiyet; doğrudan eGFR ya da CrCl; ya da diyaliz durumu.
- **(f) kısmen:**
  - 21 ve 26'da cinsiyet yazmıyor. 26'da kreatinin 2,32 olduğu için hesaplanan eGFR, cinsiyete göre metformin eşiğinin iki farklı yanına düşebilir.
  - 22'de dozu yazılan ilaçların (moksifloksasin, metilprednizolon) böbrek kuralı yok; suçlu ilaç allopurinolün dozu yok.

Ayrıca etiketlemeyi etkileyen bulgular:
- **Böbrek değerinin zamanlaması:** etiketlenebilir 10 vakanın 7'sinde değer ilaçla eşzamanlı. 3'ünde (17, 27, 30) değer olaydan sonra ölçülmüş; reçete anındaki değer bilinmiyor. 27 bunun en açık örneği: lityum 900'den 1200 mg/gün'e çıkarılmış; 2 hafta önceki testler sayı verilmeden "normal" diye geçiyor, başvurudaki kreatinin 5,26. Hangi değerin "doğru cevabı" belirleyeceği bir tasarım kararı.
- **"SOR" sınıfı için aday vakalar:** dozu var ama böbrek değeri olmayan 8 vaka var (01, 04, 08, 15, 16, 18, 20, 25; bunların 5'i Türkçe). Doğrulayıcı bunlara doğal olarak SOR verir. Ancak bunlardan bazıları "böbrek fonksiyonları normal" diyor. Bu ifadeye SOR mu ONAYLA mı denmesi gerektiği de bir tasarım kararı.
- **Kilo neredeyse hiç yok (1/30).** Cockcroft-Gault ile CrCl hesaplanamıyor. KÜB'ün eşiği CrCl ile verdiği ilaçlarda CKD-EPI eGFR'yi vekil olarak kullanmak gerekecek.
- **Doğrulayıcının kapsamı:** 24'te asıl risk verapamil-kolşisin etkileşimi. Yalnız böbreğe bakan bir doğrulayıcı bunu göremez.
- **Metin kalitesi:** 29 PDF'in 5'i OCR ya da elle okuma gerektirdi:
  - 03, 17 ve 28'de metin katmanı yok.
  - 14'te olgu gövdesi metin katmanında yok.
  - 09'da Türkçe harfler bozuk kodlanmış (ı yerine ›, ş yerine ﬂ).
- **Gerçek dil gürültüsü (test seti için değerli):**
  - Kreatinin yerine "kreatin" yazılmış (02, 12).
  - Birim hataları var: 22'de "GFR 50ml/sn", 29'da "kreatin:0.91 mL/dk".
  - Doz yazımları serbest biçimde: "2x1", "3X2,25 gr", "4*2,25 gr/gün", "110 mg 1x1".
- **Dil metadatası güvenilmez:** sayfadaki `citation_language` 4 makalede gövdenin diliyle uyuşmuyor (13, 15, 17, 28), 3 makalede boş. 6 makalenin başlığı ya da özeti Türkçe, gövdesi İngilizce; OpenAlex'in `language:tr` filtresi bunları da Türkçe sayıyor.

## 3. Lisans (e)

Lisans beyanı çoğunlukla **dergi düzeyinde** (makale sayfasındaki dergi kartında), makaleye özgü değil. 1973 ve 1996 gibi eski makalelere geriye dönük uygulanıp uygulanmadığı belirsiz.

| Lisans | Makale | Etiketlenebilir (f evet+kısmen) |
|---|---|---|
| CC BY 4.0 | 3 (16, 19, 25) | 0 |
| CC BY-SA | 0 | 0 |
| CC BY-NC 4.0 | 6 (01, 05, 14, 18, 21, 26) | 4 (05, 14, 21, 26) |
| CC BY-NC-ND 4.0 | 3 (02, 04, 17) | 2 (02, 17) |
| CC BY-NC-SA 4.0 (sayfada CC BY linkiyle çelişkili) | 1 (24) | 1 |
| NC, ama türü çelişkili (metinde BY-NC, linkte BY-NC-ND) | 1 (10) | 1 |
| Belirtilmemiş | 14 | 4 (06, 22, 27, 30) |
| Telif saklı ("Her hakkı saklıdır" / ©) | 2 (08, 23) | 1 (23) |

- **Metni HF'de açık lisansla yayınlanabilecek (CC BY / CC BY-SA) vaka:** tüm örneklemde 3/30 (%10). Etiketlenebilir vakalarda **0/13**.
- **NC lisanslı etiketlenebilir vaka:** 8/13. Ticari olmayan bir veri setinde NC lisansı belirtilerek paylaşılabilir *olabilir*. Ancak ND'de metni kırpmak türev sayılabilir. Bu bir hukuki görüş değil, doğrulanmadı.
- Lisans dışında kalan bir seçenek (ölçülmedi): yalnız çıkarılan alanları (ilaç, doz, kreatinin, yaş, cinsiyet) ve DOI/URL'yi yayınlamak; metni yerelde tutmak.
- 25: dergi sayfası CC BY-NC diyor, ama bu yalnız 2026-09-12 sonrası yayınlanan makaleler için. Makalenin PDF'i CC BY 4.0 yazıyor ve buna göre kodlandı.

## 4. 50-100 vakaya ulaşmak (kaba tahmin, ölçüm değil)

Bu bölümdeki tüm sayılar tahmindir.

- **45 ilgili makalelik havuzdan ne çıkar:** 30'u okundu: 10 evet, 3 kısmen. Okunmayan 15 makalede aynı oranla yaklaşık 5 evet daha beklenir. Havuzun toplamı **≈15 etiketlenebilir vaka** (kesin sınırlar 10–25), kısmenlerle birlikte ≈20.
- **Belirsizlik:** 10/30 oranının %95 Wilson aralığı %19–51.
- **Sınırda (7) ve ilgisiz (147) kayıtlar** ölçülmedi.
- **Sonuç: 201'lik havuz 50'ye yetmiyor.**
- **50 vaka için:** yaklaşık 150 ilgili makale gerekir (aralığa göre 100–260). Başlık düzeyinde ilgili oranı 45/201 ≈ %22 olduğundan bu, yaklaşık **670 DergiPark adayını başlıktan taramak ve ~150 tam metni okumak** demek.
- **100 vaka için:** yaklaşık 300 ilgili makale, yani **≈1.340 aday**.
- **Yalnız Türkçe metinli 50 vaka için:** yaklaşık 170 ilgili makale, ≈740 aday.
- Mevcut OpenAlex sorgusu 201 DergiPark adayı verdi. Bu hedefler için kapsamın 3–7 kat genişlemesi gerekir: daha fazla ilaç, başlık filtresi yerine tüm yatışlı olgu sunumları.
- **Sayıyı artırabilecek ama ölçülmemiş yollar:**
  - Test birimini (vaka, ilaç) çifti yapmak; 02, 06, 16 ve 21'de birden fazla dozlu ilaç var.
  - SOR sınıfı için böbrek değeri olmayan dozlu vakaları da almak.
  - "İlgisiz" etiketli olgu sunumlarını da taramak.
- Lisans kısıtı bu sayıları HF yayını açısından değiştirmiyor: açık lisanslı etiketlenebilir vaka örneklemde yok.

## 5. Makale tablosu

Sütun açıklamaları:
- Kanıt sütununda en fazla iki kısa alıntı var. İngilizce makalelerde alıntı orijinal dilde bırakıldı.
- Cinsiyet: E = erkek, K = kadın, – = yazmıyor.
- (f) sütunu kodlayıcı kararıdır; doğrulayıcı çalıştırılmadı, etiket (ONAYLA/DOZ_DÜZELT/…) üretilmedi.

| No | Başlık (kısa) | Yıl | Dil | (b) ilaç+doz | (c) böbrek | Yaş/Cins | Kilo | (e) Lisans | (f) | Kanıt (kısa alıntı) | Not |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | [SEİZURE TRİGGERED BY SUDDEN DİSCONTİNUATİON OF P…](https://dergipark.org.tr/tr/pub/nigdetip/article/1813909) | 2026 | EN | evet | hayır | 24/E | – | CC BY-NC 4.0 | **hayır** | 14 pregabalin tablets per day (4200 mg/day) · laboratory tests were within normal limits | Türkçe yalnız başlık |
| 02 | [Metoklopramid Kullanımı Sonrası Gelişen Malign N…](https://dergipark.org.tr/tr/pub/igusabder/issue/53551/635008) | 2020 | TR | evet | evet | 38/E | – | CC BY-NC-ND 4.0 | **evet** | asiklovir 3x750 mg IV · kreatin: 0,6 mg/dL | suçlu ilaç metoklopramid dozsuz; 'kreatin' yazım hatası |
| 03 | [HEMODİYALİZE CEVAP VERMEYEN LİTYUM ZEHİRLENMESİ:…](https://dergipark.org.tr/tr/pub/bozoktip/article/50533) | 2013 | TR | kısmen | evet | 43/E | – | belirtilmemiş | **hayır** | 16 adet 300 mg Lithuril · Cr:0,99mg/dl | yalnız intoksikasyon miktarı; idame dozu yok |
| 04 | [Vankomisin tedavisine bağlı olarak red neck send…](https://dergipark.org.tr/tr/pub/jhsm/issue/42770/471102) | 2019 | TR | evet | hayır | 54/K | – | CC BY-NC-ND 4.0 | **hayır** | vankomisin tedavisi 2x1 gr dozda i.v. · Biyokimyasal testleri normaldi |  |
| 05 | [Lityum ve Kontrolsüz Takviyeler: Nefrojenik Diab…](https://dergipark.org.tr/tr/pub/nigdetip/article/1831184) | 2026 | TR | evet | evet | 46/K | – | CC BY-NC 4.0 | **evet** | günde 1200 mg lityum · kreatinin 0.68 mg/dL ve GFR 105 mL/dk/1.73 m² | makale tipi: editöre mektup |
| 06 | [Non-Steroid Anti-İnflmatuvar ilaç kullanımına ba…](https://dergipark.org.tr/tr/pub/maltepetipderg/issue/79720/1278531) | 2023 | TR | evet | evet | 32/E | 80 | belirtilmemiş | **evet** | eGFR düzeyine göre uygun dozda piperasilin+tazobaktam 2x2.25 · eGFR:17 | metinde gerçek böbrek doz ayarı var; kreatinin sayısı yok, eGFR var |
| 07 | [KRONİK BÖBREK YETMEZLİĞİ OLAN HASTADA STATİN VE …](https://dergipark.org.tr/tr/pub/marumj/issue/419/3153) | 2015 | TR | evet | ölçülemedi | –/– | – | belirtilmemiş | **hayır** | günde 600 mg gemfibrozil ... kronik böbrek yetmezliği hastası | özet tek kaynak; yaş/cinsiyet özetten okunamadı |
| 08 | [Diklofenak ve parasetamolun intihar amaçlı kulla…](https://dergipark.org.tr/tr/pub/dicletip/issue/4703/64209) | 2011 | TR | evet | hayır | 40/E | – | tüm hakları saklı | **hayır** | 10000 mg parasetamol, 1000 mg diklofenak · böbrek fonksiyon testlerinde bozulma görülmedi | 2 olgu (40 E, 23 E) |
| 09 | [Uzun süreli lityum tedavisine bağlı bilateral pa…](https://dergipark.org.tr/tr/pub/maltepetipderg/issue/52276/683987) | 2010 | TR | hayır | hayır | 55/E | – | belirtilmemiş | **hayır** | 20 yıldan uzun süredir lityum almaktaydı · laboratuar tetkiklerinde anormallik saptanmayan | ı/ş/ğ harfleri bozuk (›, ﬂ, ¤) |
| 10 | [Metformin İlişkili Laktik Asidoz; Bir Olgu Neden…](https://dergipark.org.tr/tr/pub/atk/issue/54138/731313) | 2020 | TR | evet | evet | 44/K | – | NC (BY-NC metin / BY-NC-ND link, çelişkili) | **evet** | metformin 1000 mg 2x1 kullandığı · kreatinin: 0.84 mg/dL |  |
| 11 | [Anticoagulant Therapy and Rectus Sheath Hematoma](https://dergipark.org.tr/tr/pub/ktd/issue/52800/460383) | 2020 | TR | hayır | hayır | –/– | – | belirtilmemiş | **hayır** | Olguların ortalama kreatinin değerleri 1,27± 0.87 mg/dL | olgu sunumu değil; yalnız grup ortalamaları |
| 12 | [KARIN AĞRISI İLE ACİL SERVİSE BAŞVURAN DİGOKSİN …](https://dergipark.org.tr/tr/pub/gopctd/article/95628) | 2011 | TR | hayır | evet | 82/K | – | belirtilmemiş | **hayır** | digoksin tablet kullanmakta olduğu · kreatin;1.7mg/dl | hiçbir ilaçta doz yok |
| 13 | [HİPONATREMİNİN EŞLİK ETTİĞİ LİTYUM İNTOKSİKASYON…](https://dergipark.org.tr/tr/pub/tjr/article/1850207) | 2025 | EN | hayır | hayır | 41/K | – | belirtilmemiş | **hayır** | lithium level 1.1 mmol/L (kreatinin yok) | Türkçe yalnız başlık |
| 14 | [Dabigatran Kullanımına Sekonder Nadir Görülen Ci…](https://dergipark.org.tr/tr/pub/hititmedj/issue/70808/974085) | 2022 | TR | evet | evet | 83/K | – | CC BY-NC 4.0 | **evet** | dabigatran 110 mg 1x1 peroral · Kreatinin: 8,67 mg/dl | rutin hemodiyaliz programında |
| 15 | [Geç Dönemde Warfarine Bağlı Gelişen Cilt Nekrozu…](https://dergipark.org.tr/tr/pub/totm/issue/13080/157479) | 2014 | EN | evet | hayır | 68/E | – | belirtilmemiş | **hayır** | ibuprofen 600 mg/day for two days | varfarin dozsuz; Türkçe yalnız özet |
| 16 | [TEN case due to allopurinol in chronic kidney di…](https://dergipark.org.tr/tr/pub/ortadogutipdergisi/issue/37875/312753) | 2017 | TR | evet | hayır | 71/K | – | CC BY 4.0 | **hayır** | piperasilin/tazobactam 4*2,25 gr/gün ve daptomisin 1*350 mg/gün | yalnız 'kronik böbrek hastası' tanısı, değer yok; allopurinol dozsuz |
| 17 | [Streptomisinin Tedavisine bağlı Ototoksisite ve …](https://dergipark.org.tr/tr/pub/sdutfd/issue/20943/225209) | 1996 | TR | evet | evet | 37/E | – | CC BY-NC-ND 4.0 | **evet** | streptomisin 1gr + rifampisin 600 mgr · Kreatinin klirensi 28 ml/dk | 1996 makalesi; kreatinin 6,5 mg/dl |
| 18 | [Lityum kullanımına bağlı gelişen akne: bir olgu …](https://dergipark.org.tr/tr/pub/patd/issue/60284/783011) | 2020 | TR | evet | hayır | 27/K | – | CC BY-NC 4.0 | **hayır** | lityum 900 mg/gün, ketiapin 900 mg/gün · biyokimyasal değerler normal | BKİ 31,8 var, kilo yok |
| 19 | [Böbrek nakil hastasında metforminle ilişkili lak…](https://dergipark.org.tr/tr/pub/cumj/issue/25665/323063) | 2017 | EN | hayır | evet | 55/K | – | CC BY 4.0 | **hayır** | metformin and glimepiride for the last 7 years · Creatinine admission 7.95 | hiçbir ilaçta doz yok |
| 20 | [PEDAL ÖDEM: LİTYUMUN NADİR BİR YAN ETKİSİ](https://dergipark.org.tr/tr/pub/mkutfd/issue/19580/209425) | 2014 | TR | evet | hayır | 24/E | – | belirtilmemiş | **hayır** | lityum 900 mg/gün · böbrek ... fonksiyon testleri ... normal idi |  |
| 21 | [Antibiyotik Alerjisine Bağlı Çoklu Organ Yetmezl…](https://dergipark.org.tr/tr/pub/sauhsd/issue/74579/1192344) | 2022 | TR | evet | evet | 63/– | – | CC BY-NC 4.0 | **kısmen** | Tazobaktam sodyum flk 3X2,25 gr · Kreatinin 4,02 mg/dL | cinsiyet yok (diyaliz hastası olduğu için eşik kararı muhtemelen değişmez); suçlu aminoglikozit adsız |
| 22 | [DRESS SYNDROME AFTER ALLOPURINOL TREATMENT; A CA…](https://dergipark.org.tr/tr/pub/izeahtd/article/643106) | – | TR | evet | evet | 72/K | – | belirtilmemiş | **kısmen** | 400mg/gün dozunda intravenöz moksifloksasin · Kreatinin 1,6 mg/dl | dozlu ilaçlarda böbrek kuralı yok; suçlu allopurinol dozsuz; 'GFR 50ml/sn' birim hatası |
| 23 | [Tek Doz Metformin Kullanımına Bağlı Görülen Deri…](https://dergipark.org.tr/tr/pub/jemcr/issue/93117/1628492) | 2025 | EN | evet | evet | 29/K | – | telif saklı (©) | **evet** | a single 1000 mg metformin tablet · Cr 1,0 (Tablo 1) | Türkçe yalnız başlık |
| 24 | [Terapötik Dozlardaki Verapamil ve Kolşisin Etkil…](https://dergipark.org.tr/tr/pub/akd/article/1596101) | 2026 | TR | evet | evet | 21/K | – | CC BY-NC-SA 4.0 (sayfada CC BY linkiyle çelişkili) | **evet** | günde üç kez 0,5 mg kolşisin · kreatinin: 0,97 mg/dl | asıl sorun verapamil etkileşimi; böbrek doğrulayıcısı bunu yakalamaz |
| 25 | [Anestezi indüksiyonu sonrası gabapentine bağlı a…](https://dergipark.org.tr/tr/pub/jocass/issue/69155/1098464) | 2022 | EN | evet | hayır | 72/K | – | CC BY 4.0 | **hayır** | the use of 800 mg gabapentin · laboratory tests were normal | gabapentin sıklığı yok |
| 26 | [Metformin intoksikasyonuna sekonder gelişen akut…](https://dergipark.org.tr/tr/pub/patd/issue/65532/900939) | 2021 | TR | evet | evet | 51/– | – | CC BY-NC 4.0 | **kısmen** | metformin 2x850 mg tablet kullandığı · kreatinin 2,32 mg/dL | cinsiyet yok: Cr 2,32'de eGFR metformin eşiğinin iki yanına düşebilir |
| 27 | [Akut Böbrek Yetmezliği ile Prezente Olan Lityuma…](https://dergipark.org.tr/tr/pub/gutfd/issue/34277/378823) | 2013 | TR | evet | evet | 39/K | – | belirtilmemiş | **evet** | lityum dozu 900 mg/gün den 1200 mg/güne çıkılmış · kreatinin 5.26 mg/dl | 2 hafta önceki böbrek testleri 'normal' (değer yok) |
| 28 | [Digitalis Toksisitesine Bağlı Sol Atriumdan Kayn…](https://dergipark.org.tr/tr/pub/autfm/article/1742200) | 1973 | TR | kısmen | hayır | 56/E | – | belirtilmemiş | **hayır** | günde 3 tablet kullanmış · kan üresi ... normaldi | 1973 makalesi; Digimerck mg'si yazılmamış |
| 29 | [LİTYUM İNTOKSİKASYONU: TEK İLAÇ-ÜÇ KOMPLİKASYON](https://dergipark.org.tr/tr/pub/kutfd/issue/47767/502972) | 2019 | TR | kısmen | evet | 46/K | – | belirtilmemiş | **hayır** | Lithuril 300 mg tablet 50 tane (15000 mg) · kreatin:0.91 mL/dk | idame dozu yok; kreatinin birimi hatalı |
| 30 | [Atorvastatin ve Fenofibratın Birlikte Kullanımın…](https://dergipark.org.tr/tr/pub/mkutfd/issue/24547/260015) | 2015 | TR | evet | evet | 50/E | – | belirtilmemiş | **evet** | atorvastatin 20 mg, fenofibrat 250 mg · Kreatinin (mg/dl) 1.79 | kreatinin rabdomiyoliz sonrası |
