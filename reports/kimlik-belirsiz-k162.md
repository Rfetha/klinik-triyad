# K162 sonrası "ilaç adı belirsiz" 7 etken incelemesi

Yalnız inceleme; kod, test, veri ve karar dosyası değişmedi. Karar kullanıcıya aittir. Yöntem `reports/cipro-kimlik-inceleme.md` ile aynı: `uv run python -I` ile salt okuma, gerçek taban (`rules/kub/kub.json`, 100 etken) + `data/drug_identity.json`; her KÜB etkeni adıyla `IdentityResolver.resolve` edildi; tarih 2026-11-17. Geçici betikler `/tmp` altında, repoya eklenmedi.

## 1. Ölçüm: 100 etkenden 7'si belirsiz

K163 elemesi (`S`, `D`, `M02`) sonrası kalan adaylar ve ürün sayıları (K60/K64 süzgeci sonrası ürün sayısı aynı):

| Etken | Kalan ATC (ürün) | Neden belirsiz |
|---|---|---|
| ampisilin | J01CA01 (3) tekli, J01CR01 (11) | J01CR01 ürünleri ampisilin-sulbaktam kombinasyonu; ham etken "Ampisilin- Sulbaktam" ayırıcıya (`ve`, `+`, `/`) uymaz, `_root` ön ek eşleşmesiyle tek köke "ampisilin" çöker (K75 sızıntısı) |
| kandesartan | C09CA06 (17) tekli, C09DX06 (6) | C09DX06 kandesartan+amlodipin+HCT; ham etken satır sonuyla ("_x000D_\n") ayrılmış, ayırıcıya uymaz, tek köke çöker |
| verapamil | C08DA01 (4) tekli, C09BB10 (4) | C09BB10 verapamil+trandolapril; ham etken "Verapamil hidroklorür Trandolapril" (boşlukla), tek köke çöker |
| budesonid | R03AK07 (17), R03BA02 (9), A07EA06 (2) | R03AK07 budesonid+formoterol (aynı çökme, ayırıcı "-"); R03BA02 inhalasyon/nebül (düzeltmeli, etken alanı boş); A07EA06 oral (Budenofalk, Cortiment; KÜB'ün konusu bu) |
| flurbiprofen | M01AE09 (10) oral, A01AD (14) | A01AD ağız boşluğu gargara/sprey (ağız-boğaz, tek etkenli); `A01` K163 önekleri dışında |
| terbinafin | D01BA02 (7) oral tablet, D01AE15 (10) krem/sprey | İkisi de `D` ile başlar; K163 `D`'nin tamamını topikal sayar, hepsi topikal olunca "eleme yapılmaz" (K67/K72) dalı aday kümesini bozmadan bırakır. D01BA02 sistemik antifungaldir (`D01B`) |
| metotreksat | L04AX03 (25), L01BA01 (4) | İkisi de sistemik (L04 romatoloji 2,5-22,5 mg; L01 onkoloji 50-500 mg enjeksiyon); L01BA01 ürünleri düzeltmeli |

Topikal önek dışı neden kümeleri: (i) kombinasyon ATC'si tek köke çökme: ampisilin, kandesartan, verapamil, budesonid (R03AK07); (ii) önek listesinde olmayan lokal kullanım: budesonid R03, flurbiprofen A01A; (iii) önek yanlış sınıflar: terbinafin D01B (sistemik ama `D`); (iv) iki sistemik ATC: metotreksat, (verapamil kombinasyon çökmeyi çözünce biter).

## 2. Seçenekler

**(a) Önek listesini genişlet.** Eklenecek: `R03` (inhaler), `A01A` (ağız lokal) ve `D` için `D01B` istisnası (terbinafin oral sistemik kalır).
- Çözülen: budesonid (R03AK07 ve R03BA02 elenir, A07EA06 kalır), flurbiprofen (A01AD elenir), terbinafin (D01BA02 sistemik sayılır): 3 etken. Kalan 4.
- K163 kuralına aykırı mı: K163 "önek listesi veriye göre genişletilirse yeni karar gerekir" der; K163 yalnız göz/kulak, deri, topikal kas-iskelet saymıştı. `R03` ve `A01A` "topikal" değil "lokal" (R03 inhalasyon akciğere, gerekçesi farklı); `D01B` istisnası K163'ün `D`'sini daraltır. Yani yeni K kararı gerekir.
- Klinik risk: orta-düşük. Yalnız inhaler budesonid ya da yalnız gargara flurbiprofen yazılmış ama generik adla yazılmışsa oral KÜB kuralı (budesonidin KÜB'ünde `bands` boş; flurbiprofen GFR<30 KONTRENDİKASYON) yanlış ürüne bağlanır: yanlış sistemik çözümleme. Flurbiprofen gargaranın sistemik emilimi düşüktür, ama kural sert durak verir. Budesonid KÜB'ü zaten yalnız oral olduğu için inhaler yanlış bağlansa bile bands boş, etki küçük. `D01B` istisnası riskli değil, K163'ü düzeltir.

**(b) Ürünle ayır (doz / ürün adı).** `DrugReading`'de form yok, yalnız `dose_mg`. Etkiler: metotreksat (2,5-22,5 mg ↔ 50-500 mg ayrılabilir), flurbiprofen (2,5 mg ↔ 100-200 mg), terbinafin (güç boş ↔ 250 mg), budesonid (R03BA02 0,25-0,5 mg ↔ A07EA06 3-9 mg ↔ R03AK07 güç boş). Doz yazılıysa 4 etken çözülür (metotreksat dahil), doz yoksa DEVRET.
- Risk: dolaylı çıkarım; metotreksatta düşük doz yanlış sınıflanırsa tehlikeli (haftalık ↔ günlük doz); `strength_mg` boşluğunu "topikal" saymak güvenilmez (cipro incelemesindeki gerekçe geçerli). Yeni karar gerekir. Kombinasyon çökmesine (ampisilin, kandesartan, verapamil) etkisiz.
- İş: orta.

**(c) Bırak.** Kod değişmez, 7/100 etken (%7) generik adla DEVRET. Risk yok; maliyet kapsam kaybı. Antibiyotik/antihipertansif ampisilin, kandesartan, verapamil dahil.

**(d) (ek, sorulanın dışında) Kombinasyon ayırıcısını düzelt (K75).** Ham etken alanında "-", satır sonu ("_x000D_\n") ve boşluk ayırıcılı kombinasyonlar `_COMPONENT_SEPARATOR` kapsamına alınır ya da `_roots`'ta çok kök çıkacak şekilde ayrılır; kombinasyon ürünler tek etkenli aday kümesinden düşer. Bu bir "önek" değil, kombinasyonun tek köke çökmesi hatasıdır (K75 ile çelişir: bileşenler ayrı kök olmalı).
- Çözülen: ampisilin, kandesartan, verapamil: 3 etken (budesonid kalan: R03BA02 + A07EA06, a ile çözülür). (a)+(d) birlikte 6/7; metotreksat kalır (b ya da bırak).
- Risk: düşük; tersine yanlış bağlanma riskini azaltır, çünkü ampisilin-sulbaktam ürünleri ampisilin KÜB kuralına (CrCl) bağlı kalmıyor. Dikkat: `atc_set`, `_candidates` aynı `_roots`'u kullanır; kombinasyon ürünlerin etken kümesi değiştiği için alerji / mükerrer tedavi tarafı (T3) etkilenir (kombinasyon artık iki bileşenle sayılır, doğru yöne). Yan etkisi ölçülmedi.
- Karar: yeni K gerekmez ihtimali yüksek (K75'in uygulaması), ama emin değilim; kullanıcıya sorulmalı. Bu yapısal (davranış değiştiren) değişiklik, ayrı commit kuralı.

## 3. Çözülen etken özeti

| Seçenek | Çözülür | Kalır |
|---|---|---|
| (c) bırak | 0 | 7 |
| (a) R03, A01A, D01B istisnası | budesonid, flurbiprofen, terbinafin (3) | ampisilin, kandesartan, verapamil, metotreksat |
| (b) doz ile ayır (doz doluysa) | metotreksat, flurbiprofen, terbinafin, budesonid (4) | 3 kombinasyon etkeni |
| (d) kombinasyon ayırıcısı | ampisilin, kandesartan, verapamil (3) | budesonid, flurbiprofen, terbinafin, metotreksat |
| (a)+(d) | 6 | metotreksat |

## Öneri

(d) ve (a) birlikte: (d) kombinasyon çökmesi gerçek bir hata (3 etken, bu yüzden en güvenli kazanç); (a) için `R03`/`A01A` yerine daha dar bir yol, yalnız `D01B` istisnası ile terbinafini çözmek ve budesonid/flurbiprofen için ayrı karar beklemek, K163 anlamını (topikal) korur. Metotreksat DEVRET kalır (iki sistemik ATC, klinik doz riski yüksek, (b) önerilmez). Karar kullanıcıdadır; (a)'nın `R03`, `A01A` kısmı ve (d)'nin kapsamı yeni K ister.

## Ölçülmeyenler

- (a), (b), (d) kodlanmadı, çözülen sayılar ürün/ATC dağılımı ve `_root`/`_candidates` kod okumasından çıkarıldı; (d)'nin `atc_set`, T3 ve mevcut testlere etkisi çalıştırılmadı.
- Gerçek reçetede bu 7 etkenin generik ad sıklığı.
- `D` önekli başka sistemik KÜB etkeni var mı (K163 `D` kuralının D01B dışındaki yanlış sınıfları: D05BB, D10BA, D11AH) taranmadı.
