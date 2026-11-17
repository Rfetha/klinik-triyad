# K166a ön-dolum, okuyucu 6: uç durumlar

Dilim: `rules/kub/on_dolum_k166a/_packets.json` indeks 42-49 (irinotekan, klindamisin, lakozamid, propofol, risedronat, sefprozil, sertralin, tenofovir disoproksil). Taslakta seçilen seçenek her UÇ'ta (a)'dır.

## UÇ 1 · irinotekan_7c0a91517a8f1ff3 · interactions[14] (loperamid)

- (a) WARN (yazıldı): profilaktik kullanım yasağı, koşulla nitelenmiş yasak (K156-4).
- (b) Yazılmaz: loperamid geç diyarede önerilen tedavidir; yasak yalnız profilaksiyi kapsar, ilaç-ilaç etkileşimi değil, hastalık yönetimi (K164'teki "kolitte peristaltik ilaç yasağı yazılmaz" emsaline yakın).
- Alıntı (§4.4, s.5): "Hasta daha önceki kürlerde geç diyare geçirmiş olsa dahi, loperamid profilaktik olarak verilmemelidir."
- Neden çözülmüyor: K164 kolit/CDİD bağlamındaki peristaltik ilaç yasağını dışlıyor; burada bağlam kemoterapi diyaresi ve önerilen tedavinin zamanlaması. K156-4 fiili WARN'a çeviriyor ama bunun etkileşim çifti sayılıp sayılmayacağını söylemiyor.

## UÇ 2 · klindamisin_6993b8bb263f7321 · normal_max_mg_per_day

- (a) 2700 (yazıldı): en yüksek önerilen aralığın üst ucu (K140-2).
- (b) 4800: hayatı tehdit eden durumdaki erişkin üst değeri (K157-3 seftriakson "4 g'a çıkabilir" emsali).
- (c) null: açık maksimum yok, iki şiddet kademesi var (P18 kural 9).
- Alıntılar (§4.2, s.2): "Daha ciddi enfeksiyonlar: 2, 3 ya da 4 eşit doz halinde verilmek üzere günde 1,2-2,7 g" / "Hayatı tehdit eden durumlarda yetişkinlerde günde 4,8 g’a kadar varan dozlar intravenöz olarak uygulanmıştır."
- Neden çözülmüyor: K156-8 "maksimum / aşmamalı" ifadesi istiyor, belgede yok. 4,8 g öneri olarak değil "uygulanmıştır" diye bildirilmiş. K157-3'teki "çıkabilir" ise öneri fiiliydi.

## UÇ 3 · propofol_0ce2c1843571a691 · interactions[8] (alkol)

- (a) WARN (yazıldı): §4.5'te SSS depresanı örneği, eylemsiz risk; §4.4'ün fiili "bilgilendirilmelidir" (hasta danışmanlığı).
- (b) CONTRAINDICATED: uygulamadan önce ve sonra en az 8 saat alkol yasağı. Zaman penceresi yasağı uzatıyor (K157-1).
- Alıntı (§4.4, s.9): "Diğer anestezik ve sedatif ajanlarda olduğu gibi, PROPOFOL VEM’in uygulanmasından önce ve uygulandıktan sonra en az 8 saat boyunca hastalar alkol alınmaması konusunda bilgilendirilmelidir."
- Neden çözülmüyor: K157-1 zaman pencereli yasağı CI tutuyor. Ancak buradaki ana fiil yasak değil, bilgilendirme. K156-1 alkol için "cümlenin eylemi" diyor, eylemin ne olduğu ise belirsiz.

## UÇ 4 · sertralin_4c36e5b917d1b1dc · interactions[28] (antibiyotikler)

- (a) WARN (yazıldı): QT sınıfının örneği, ayrı partner olarak (K140-3).
- (b) Yazılmaz: "bazı ... antibiyotikler gibi" nitelemesi var. Sınıf → etken tablosu bütün antibiyotiklere açılır ve QT etkisi olmayanları da yakalar.
- Alıntı (§4.5, s.10): "QTc aralığını uzatan ilaçlar (bazı antipsikotikler ve antibiyotikler gibi) ile eş zamanlı kullanımı, QTc uzaması ve/veya ventriküler aritmilerin (TdP vb.) görülme riskini arttırabilir"
- Neden çözülmüyor: K140-3 / K142-13 örnek adı ayrı partner yapıyor. "bazı" niteleyicisinin sınıfı daraltıp daraltmadığı (K157-1'in partner tanımı ayrımı etkileşim eylemi için) kararlarda yok.

## UÇ 5 · tenofovir-disoproksil_9eb3bd35dcd33873 · bands[2] (CrCl [50,81))

- (a) WARN (yazıldı): §4.2'nin genel cümlesi "yalnızca ... faydalarının ... ağır bastığı düşünülüyorsa kullanılmalıdır" hafif böbrek yetmezliği cümlesinden sonra geliyor ve "böbrek yetmezliği olan yetişkin hastalar"ın tamamını kapsıyor. Sınırlı veri burada gerekçe (K149-2).
- (b) LIMITED_DATA: "uzun süreli güvenlilik verisi değerlendirilmemiştir" / "sınırlı veriler"; eylem cümlesi bu dereceye özgü değil.
- (c) Yazılmaz: hafif alt başlıkta olağan doz (245 mg günde bir) destekleniyor; normal satır bant yazılmaz (K155-3).
- Alıntılar (§4.2, s.3): "... hafif böbrekyetmezliği (kreatinin klerensi 50-80 mL/dak) için uzun süreli güvenlilik verisi değerlendirilmemiştir. Bu nedenle, böbrek yetmezliği olan yetişkin hastalarda, tenofovir disoproksil fumarat yalnızca tedavinin olası faydalarının olası risklerden daha ağır bastığı düşünülüyorsa kullanılmalıdır." / "Klinik çalışmalardan elde edilen sınırlı veriler, hafif böbrek yetmezliği olan hastalarda 245 mg tenofovir disoproksilin (fumarat olarak) günde bir kez verilmesini desteklemektedir."
- Neden çözülmüyor: §4.4 s.6'da aynı koşullu cümle yalnız "<50" başlığı altında duruyor; §4.2'de ise iki dereceyi de izliyor. Cümlenin kapsamı belgenin içinde tutarsız.

## UÇ 6 · tenofovir-disoproksil_9eb3bd35dcd33873 · interactions (lamivudin, abakavir)

- (a) Yazılmaz (seçildi): yalnız günde tek doz üçlü rejime bağlı etkililik sorunu (virolojik yetmezlik), eylem fiili yok. Lamivudin tenofovirin standart eş ilacıdır (§4.5 s.20 "lamivudin ... klinik olarak anlamlı farmakokinetik etkileşimler gözlenmemiştir").
- (b) WARN: lamivudin ve abakavir (didanozin zaten WARN). Eylemsiz advers sonuç bildirimi (K140-6, K156-5).
- Alıntı (§4.4, s.5): "Tenofovir disoproksil fumarat, günde tek doz rejimi halinde lamivudin ve abakavirin yanı sıra lamivudin ve didanozinle de kombine edildiğinde, HIV hastalarında yüksek oranda virolojik yetmezlik ve erken evrede direnç geliştiği rapor edilmiştir."
- Neden çözülmüyor: K156-5 advers olay artışını WARN sayıyor. Ancak gerekçe etkililik kaybı (P18 kural 11) ve çift değil üçlü kombinasyon; ikili çift olarak yazmak her lamivudin reçetesini işaretler.
