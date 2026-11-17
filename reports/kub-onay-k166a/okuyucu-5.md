# K166a okuyucu 5 uç durumları

Dilim: `_packets.json` indeks 34-41 (granisetron, nebivolol, seleksipag, vankomisin, diltiazem, telmisartan, temozolomid, amikasin).

## UÇ 1 · nebivolol_6d52f1ad25bed777 · `measure`
- a) `GFR` (uygulandı): KDIGO sözel bandı [null,30) GFR üzerinden tanımlı.
- b) `SCr`: sözel derecenin geçtiği cümledeki tek ölçü adı.
- Alıntı (§4.2 s.2-3): "Şiddetli böbrek yetmezliği olan hastalarda, bu ilacın kullanımına dair herhangi bir deneyim mevcut değildir (serum kreatinin ≥ 250 µmol/L). Bu nedenle, bu hastalarda nebivolol kullanımı önerilmemektedir."
- Neden çözülmüyor: K146 D20 ölçüyü derecenin geçtiği bölümden ister, ama oradaki ölçü µmol/L (dönüştürme yasak); SCr seçilirse [null,30) bandı mg/dL'de anlamsız olur.

## UÇ 2 · nebivolol_6d52f1ad25bed777 · `bands[1]` (hafif-orta)
- a) [30,90) `WARN` (uygulandı): iki endikasyon aynı derecede farklı hüküm veriyor (K164 "aynı bantta iki endikasyon/iki doz → WARN" benzeri).
- b) [30,90) `NO_ISSUE`: yalnız KKY cümlesinin derecesi var.
- c) bant yok.
- Alıntı (§4.2 s.2): "Böbrek yetmezliği olan hipertansif hastalarda önerilen başlangıç dozu günde 2.5 mg'dır. Gerektiğinde, günlük doz 5 mg'a artırılabilir. Kronik kalp yetmezliğine sahip hafif-orta şiddetteki böbrek yetmezliği olan hastalarda maksimum tolere edilebilir doz düzenlemesi yapıldığında doz ayarlamasına gerek yoktur."
- Neden çözülmüyor: hipertansiyon cümlesi derecesiz (tek başına bant olmaz), KKY cümlesi NO_ISSUE; K164 yalnız iki dozlu DOSE_LIMIT'i kapsıyor, NO_ISSUE ile derecesiz doz sınırının birleşimini değil.

## UÇ 3 · nebivolol_6d52f1ad25bed777 · `interactions` (CYP2D6 sınıfı)
- a) Sınıf satırı yazılmaz, yalnız üyeler (uygulandı).
- b) Sınıf satırı "bu enzimi inhibe edici maddeler" (belgedeki ifade, göndermeli).
- Alıntı (§4.5 s.6): "Nebivololün metabolizmasında CYP2D6 izoenzimi rol oynadığı için, bu enzimi inhibe edici maddelerle, özellikle de paroksetin, fluoksetin, tioridazin ve kinidin ile eşzamanlı kullanım, ... yükselmesine yol açabilir."
- Neden çözülmüyor: K142-16 belgede aynen geçmeyen ad kurmayı yasaklıyor; belgedeki ifade adı göndermeyle veriyor.

## UÇ 4 · vankomisin_274e90282aa7c8eb · `interactions` (proton pompa inhibitörleri)
- a) Yazılmaz (uygulandı): CDI hastalık yönetimi, K164 "kolitte peristaltik ilaç yasağı yazılmaz" ile aynı cümle ve gerekçe.
- b) "proton pompa inhibitörleri" `WARN` (§4.4 s.10 açık fiil "tekrar değerlendirilmelidir").
- Alıntı (§4.4 s.10): "Antimotilite ajanlarından kaçınılmalı ve proton pompa inhibitörlerinin kullanımı tekrar değerlendirilmelidir." ve (§4.5 s.11) "Oral uygulama: Clostridium difficile enfeksiyonları için lokal kılavuzlara uygun olarak proton pompa inhibitörlerinin ve anti-motilite ajanlarının kullanımının durdurulması göz önünde bulundurulmalıdır."
- Neden çözülmüyor: K164 yalnız peristaltik (antimotilite) ilaçları adlandırıyor; PPI'nin CDI'daki gözden geçirilmesi etkileşim mi hastalık yönetimi mi, K'lar söylemiyor.

## UÇ 5 · temozolomid_011d9588e8cf8df0 · `bands`
- a) Bant yok, `measure` null (uygulandı): "herhangi derece" belirli bir KDIGO derecesi değil, derecesiz ifade sayıldı.
- b) [null,90) `WARN`: "herhangi derece" bütün dereceleri kapsayan birleşik aralık; aynı pasajda "veriler mevcut değildir" + "doz azaltımına gerek duyulmamaktadır" + "dikkatli olunmalıdır", K37 en ağırı WARN.
- Alıntı (§4.2 s.4): "Temozolomidin farmakokinetik özelliklerine dayanarak ağır karaciğer bozukluğu veya herhangi derece böbrek fonksiyon bozukluğu olan hastalarda doz azaltımına gerek duyulmamaktadır. Ancak, MİDİZOL bu hastalara verilirken dikkatli olunmalıdır."
- Neden çözülmüyor: K143 §5 derece adı olan ifadeyi banda çevirir, derecesizi dışlar; "herhangi derece" ikisinin arasında kalıyor.
