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

