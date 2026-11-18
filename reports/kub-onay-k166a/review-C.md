# Review C (K166a, paket 34..49; 16 belge)

Biçim: `- [Important|Minor] alan · taslaktaki değer → olması gereken · KÜB alıntısı (sayfa) · ilgili K kuralı`. Ölçüt: `kub_extract.md` (D1-D21), K140-K143, K146, K149-2, K155-K158, K164. Okuyucu uç notları: `okuyucu-5.md` (34-41), `okuyucu-6.md` (42-49). Uçlarda yazılanlar ajan görüşüdür, karar koordinatöründür.

Yöntem ve sınır (dürüst not): 16 belgenin tamamında §4.1-§4.6 metni taslak ve notlarla karşılaştırıldı; tüm `field_sources` alıntıları belirtilen sayfada birebir doğrulandı (16/16 geçti). Bu oturumda bağlam sıkıştırması oldu: granisetron … lakozamid (34-44) için ilk okuma bulgu listesi kayboldu; bu on bir belge taslak + notlar + ilgili kaynak cümleleri (etkileşim, böbrek, gebelik, normal doz bölümleri) yeniden doğrulanarak değerlendirildi, §4.1-§4.6 sürekli metni bu ikinci geçişte yalnız seleksipag, temozolomid, klindamisin (kısmen) ve telmisartan §4.2 için baştan sona yeniden okundu. Propofol, risedronat, sefprozil, sertralin, tenofovir-disoproksil §4.1-§4.6 baştan sona okundu. Okunamayan belge yok. §4.7-§4.8 yalnız propofol, risedronat, sefprozil, sertralin için (etkileşim/kontrendikasyon ayrıntısı için) göz atıldı.

## granisetron_3c404bb1d92b18c1

- bulgu yok.
- Doğrulama: measure null / bands [] (§4.2 "Böbrek yetmezliği olan hastalarda özel bir önlem alınması gerekmez" derecesiz, K143 §5 kapsam dışı); normal_max 9 (§4.2 s.2 "9 mg'ı aşmamalıdır", K156-8); gebelik WARN ("faydalar ... karşıladığı takdirde kullanılmalıdır", K133); 5 etkileşim (fenobarbital PK, QT sınıfı, serotonerjik ilaçlar / SSRI / SNRI eş adları tek partner, K156-6) doğru; lorazepam, haloperidol, simetidin, §4.4 kardiyak komorbidite (K156-2) yazılmamış, doğru.

## nebivolol_6d52f1ad25bed777

- [Minor] interactions · "diltiazem" ayrı partner yok (yalnız "Verapamil ve diltiazem tipi kalsiyum kanal antagonistleri" sınıf satırı ve "verapamil" var) → "diltiazem" WARN, aynı §4.5 s.5 alıntısı · "Verapamil ve diltiazem tipi kalsiyum kanal antagonistleri: Kontraktilite ve atriyoventriküler iletim üzerinde olumsuz etki." (s.5) · K140-3 / K142-13 (belgede adı geçen örnek ayrı partner); verapamil yazılıp diltiazem yazılmaması tutarsız, diltiazem belgesi (indeks 38) bu ilacın sınıf satırıyla eşleşmeyebilir. Güven orta; "tipi" ifadesi ad olarak sayılmazsa bulgu düşer.
- Diğer alanlar doğru: bands[0] [null,30) WARN ("deneyim mevcut değildir ... önerilmemektedir", K149-2, K143); pregnancy CONTRAINDICATED + conflicts (§4.6 "sonlandırılmalıdır", K156-11); normal_max 40; baklofen/amifostin DOSE_LIMIT (K155-1; ayarlanan antihipertansif ilaç); CYP2D6 sınıf satırı yazılmamış (K142-16); dijitalis/NSAİİ/simetidin yazılmamış (K142-14).
- UÇ 1 (measure GFR / SCr): (a) GFR'ye katılıyorum. Belgede tek ölçü SCr µmol/L ve dönüştürme yasak; SCr seçilse [null,30) bandı anlamsız olur. Kaynak alıntı s.2'deki "Şiddetli böbrek yetmezliği" cümlesi, SCr rakamı s.3'te; alan alıntısı sınırlı ama doğru.
- UÇ 2 (bands[1] [30,90)): (a) WARN'a katılıyorum. Hipertansiyon cümlesi derecesiz ama doz sınırlı (2,5-5 mg, normal 40), KKY cümlesi NO_ISSUE; iki endikasyon çelişkisinde en ağırı (K37). NO_ISSUE bantta hipertansif hastada 40 mg'a izin veriyormuş gibi görünürdü.
- UÇ 3 (CYP2D6 sınıfı): (a) sınıf satırı yazılmaz; katılıyorum (K142-16), üyeler zaten yazılı.

## seleksipag_6b5cc78aa0608e38

- [Minor] interactions[14-15] · "ERA" ve "PDE-5 inhibitörü" WARN → rule-uyumlu ama yazılmaması önerilir (koordinatör kararı) · "hem ERA hem de PDE-5 inhibitörü ile birlikte seleksipag kullanımı, aktif metabolite %30 daha düşük bir maruziyetle sonuçlanmıştır." (§4.5 s.5) · K140-6 (eylemsiz PK → WARN, kural gereği yazılır) ama §4.1 bu ikiliyi endike kombinasyon sayıyor; her PAH kombinasyonunu WARN'lamak gürültü üretir. Okuyucu notu "onayda düşürülebilir" ile aynı fikirdeyim; taslak kurala uygun.
- Diğer alanlar doğru: bands[0] [null,30) WARN ("doz titrasyonu sırasında dikkat edilmelidir"; diyaliz "kullanılmamalıdır" ayrı koşul, [null,30) içinde kaldı), bands[1] [30,90) NO_ISSUE (K143); normal_max null (2×1600 mcg hesap gerektirir, K140-2); güçlü CYP2C8 inhibitörleri ve gemfibrozil CI (§4.3), orta CYP2C8 inhibitörleri ve üyeler DOSE_LIMIT (K155-1), UGT inhibitörleri WARN; lopinavir/ritonavir, CYP3A4 indükleyicileri yazılmamış (K142-14).

## vankomisin_274e90282aa7c8eb

- bulgu yok.
- Doğrulama: bands [null,20) ve [20,50) WARN (mg/kg ve aralık, günlük mg yok; "başlangıç dozu azaltılmamalıdır" NO_ISSUE yazılmamış); normal_max 2000 (§4.2 "2 g'ı aşmamalıdır", K156-8); gebelik WARN; "ototoksik/nefrotoksik" sınıf eş adları (K156-6), §4.5 liste üyeleri; antimotilite ve "anti-diyareik ilaçlar" yazılmamış (K164).
- UÇ 4 (proton pompa inhibitörleri): (a) yazılmaz; katılıyorum. "tekrar değerlendirilmelidir" CDI hastalık yönetimi cümlesi; K164'ün kolitte peristaltik ilaç gerekçesi aynen geçerli, PPI'nin ilaç-ilaç çifti sayılması K165'e kadar tanımlı değil.

## di-lti-azem-hi-droklor-r_5ceef70172c0ed6f

- bulgu yok.
- Doğrulama: measure null / bands [] (derecesiz "böbrek ve karaciğer yetmezliği ... dikkatli", K143 §5); normal_max null (i.v. mg/kg); pregnancy CONTRAINDICATED + conflicts (§4.3 "Gebelikte" kontrendike, §4.6 WARN, K156-11); i.v. beta-blokörler CI (yol partneri + zaman penceresi, K157-1); benzodiazepin/midazolam/triazolam, lovastatin eylemsiz PK WARN (K140-6); anestezikler, buspiron, simetidin, kinidin DOSE_LIMIT (K155-1); pravastatin yazılmamış (K142-14).

## telmisartan_c2ee08f979b5809a

- bulgu yok.
- Doğrulama: bands[0] [null,30) DOSE_LIMIT 20 ("başlangıç dozu olarak daha düşük bir doz (20 mg) önerilir", §4.2 s.2); başlangıç/titrasyon belirsizliği (kub_extract UÇ 7) K156-8 "Bantlarda titrasyon öncesi sınır alınır" ile çözülü, notta alternatif (WARN) yazılı; bands[1] [30,90) NO_ISSUE; normal_max 80; pregnancy CI; aliskiren WARN (hasta koşullu CI, K156-4); "Spirinolakton" yazımı belgede doğru yazım geçmediği için aynen kalmış (K158); insülin/antidiyabetikler DOSE_LIMIT (K155-1); hiperkalemi risk listesi çift sayılmamış (K141-10).

## temozolomid_011d9588e8cf8df0

- [Minor] bands / measure · bant yok, measure null → [null,90) WARN, measure CrCl (ya da GFR; metinde ölçü adı yok) · "Temozolomidin farmakokinetik özelliklerine dayanarak ağır karaciğer bozukluğu veya herhangi derece böbrek fonksiyon bozukluğu olan hastalarda doz azaltımına gerek duyulmamaktadır. Ancak, MİDİZOL bu hastalara verilirken dikkatli olunmalıdır." (§4.2 s.4) · K143 / K149-2 / K37. Bu bulgu okuyucu UÇ 5'in (b) seçeneğidir; kesin değil (bkz. UÇ).
- Diğer alanlar doğru: normal_max null (mg/m²); lab yazılmadı (nötrofil/trombosit Özarda kodu değil, K142-15); pregnancy CONTRAINDICATED ("gebe kadınlara verilmemelidir", koşulsuz); hypersensitivity temozolomid + dakarbazin; valproik asit WARN, "diğer miyelosupresif ajanlar" WARN; yemek (K35), steroid/PCP hasta grubu (K141-10, K156-2) yazılmamış.
- UÇ 5 (bands): (b) [null,90) WARN yönünde eğilimliyim. Gerekçe: "herhangi derece" derecesiz değil, tüm dereceleri kapsayan birleşik ifade; "veri mevcut değil + doz ayarı gerekmez + dikkatli olunmalıdır" K37 ile WARN; (a) bırakılırsa araç temozolomid için böbrek çıktısı üretmez. Zayıf: ifadede ne CrCl ne GFR adı geçer. Karar koordinatörün.

## amikasin_dae0e9440aefba80

- bulgu yok.
- Doğrulama: üç bant da WARN (mg/kg, aralık ve çukur düzeyine bağlı, günlük mg yok, DOSE_LIMIT yazılmamış); [null,20) "günde bir kez veya uzun aralıklı dozlamadan kaçınılmalıdır"; normal_max 1500 (§4.2 s.4 "1,5 g ... aşılmamalıdır", K156-8); hypersensitivity "aminoglikozit" (çekinceli "olabilir" kontrendikasyonu); eş ad birleştirmeleri (K156-6) ve tiamin / indometazin / penisilin tipi WARN (eylemsiz, K140-6); oral kontraseptifler, transfüzyon yazılmamış.
- Not (taslak doğru kabul edildi): "Penisilin tipi ilaçlar" satırı §4.2'de önerilen kombinasyonla (endokardit/nötropeni) çelişir görünür, ama §4.5 cümlesi eylemsiz aktivite azalması bildiriyor (K140-6), yazılması kurala uygun.

## irinotekan_7c0a91517a8f1ff3

- [Minor] interactions[14] · "loperamid" WARN → yazılmaz (ajan görüşü, uç) · "Hasta daha önceki kürlerde geç diyare geçirmiş olsa dahi, loperamid profilaktik olarak verilmemelidir." (§4.4 s.5) · K156-4 (koşullu yasak WARN) ile K164 (hastalık yönetimi / peristaltik ilaç) arasında. Gerekçe: loperamid aynı belgede geç diyarede önerilen tedavidir, araç ilaç adından profilaktik/terapötik ayıramaz, WARN her loperamid reçetesini işaretler; yasak ilaç-ilaç etkileşimi değil kullanım zamanlaması.
- Diğer alanlar doğru: lab TBil [1,5,3) WARN ve [3,null) CI (uln_multiple; K141-11; mg/dL bilirubin eşiği Özarda µmol/L olmadığı için yazılmamış); bands [] (derecesiz böbrek); pregnancy CI; bevasizumab DOSE_LIMIT (K155-1, K156-3); CYP3A inhibitör/indükleyici örnekleri ayrı partner (K140-3); kantaron bitkisel (K35); canlı aşı WARN.
- UÇ 1 (loperamid): (b) yazılmaz yönünde eğilimliyim; yazılırsa K156-4'e uygun olduğu doğru.

## klindamisin_6993b8bb263f7321

- bulgu yok.
- Doğrulama: bands [] (derecesiz böbrek/karaciğer, benzil alkol); normal_max 2700 (§4.2 s.2 "günde 1,2-2,7 g"); gebelik WARN ("sadece kesinlikle gerekli ise"); vitamin K antagonistleri, varfarin, asenokumarol, fluindion; CYP3A4/5 inhibitörleri eylemsiz PK WARN; güçlü CYP3A4 indükleyicileri / rifampisin WARN; "peristaltizmi inhibe eden ilaçlar" yazılmamış (K164).
- UÇ 2 (normal_max_mg_per_day): (a) 2700 yazılmasına katılıyorum. "günde 4,8 g'a kadar varan dozlar ... uygulanmıştır" öneri fiili değil, bildirilen uygulama; K157-3 seftriakson emsali ("4 g'a çıkabilir") öneri fiili taşıyordu, burada taşımıyor. (c) null da savunulabilir, ama K140-2 aralıkta üst uç diyor.

## lakozamid_0edd659b058f8825

- bulgu yok.
- Doğrulama: bands[0] [null,31) DOSE_LIMIT 250 ("≤ 30 ... 250 mg/gün maksimum idame"); bands[1] [31,null) NO_ISSUE (K140-7); normal_max 600 (K156-8, monoterapi 600/ek 400 nota); pregnancy WARN; PR uzaması / sodyum kanal blokörü / antiaritmik WARN; CYP2C9 ve CYP3A4 güçlü inhibitörleri "in vitro + açık fiil" WARN (K164); St John's wort K35; karbamazepin çelişkili cümle, ağır satır kaldı (K140-6); midazolam, omeprazol, oral kontraseptifler yazılmamış (K142-14).

## propofol_0ce2c1843571a691

- [Minor] interactions[20] · "intravenöz lipid" DOSE_LIMIT → yazılmaz ya da koordinatör kararı · "Eğer hasta aynı zamanda başka bir intravenöz lipid alıyorsa miktarı, propofol formülündeki infüze edilen lipid miktarı hesaba alınarak, azaltılmalıdır." (§4.4 s.11; taslak kaynağı §4.2 s.4) · K155-1 / K140-6. Azaltılan ilaç propofol değil, öbür lipid; partner bir ilaç adı değil besleyici ürün sınıfı ("intravenöz lipid"), ilaç adı çözümlemede eşleşme düşük; DOSE_LIMIT'in kime uygulanacağı belirsiz. Düşük etkili, uç.
- Diğer alanlar doğru: bands [] (derecesiz böbrek/karaciğer "dikkatli", K143 §5); normal_max null (mg/kg/saat); pregnancy WARN; MSS depresanları / opioidler / benzodiazepinler / inhalasyon anestezikleri eş adları (K156-6, K158 "analjezik ajanla" → "analjezik ajanlar"); valproat, midazolam, deksmedetomidin DOSE_LIMIT (K155-1); rifampisin, siklosporin, suksametonyum, neostigmin, fentanil WARN; PİS risk faktörleri yazılmamış (K141-10); lidokain yazılmamış.
- UÇ 3 (alkol): (a) WARN'a katılıyorum. §4.4 ana fiil "bilgilendirilmelidir" (hasta danışmanlığı), CI için koşulsuz yasak fiili yok; alkol §4.5'te SSS depresanı örneği olarak eylemsiz WARN (K156-1). 8 saat penceresi K157-1'i tetiklemez çünkü yasak cümlesi değil bilgilendirme cümlesi.

## risedronat_b7f9de478a64eefe

- bulgu yok.
- Doğrulama: bands[0] [null,30) CONTRAINDICATED ("kreatinin klerensi 30 ml/dak.'dan düşük ... kontrendikedir", §4.2 s.2 ve §4.3), bands[1] [30,90) NO_ISSUE (hafif-orta sözel, K143); normal_max 5; pregnancy CI (§4.3 "Gebelik ve laktasyon", §4.6 "gebelik döneminde kullanılmamalıdır"); hypersensitivity "risedronat sodyum" (belgenin kendi ifadesi, kub_extract hypersensitivity kuralı; soya/fıstık yardımcı madde yazılmamış); polivalan katyonlar + kalsiyum/magnezyum/demir/alüminyum WARN ("aynı zamanda alınmamalıdır", zamanla nitelenmiş, K156-4); kemoterapi/kortikosteroid risk faktörü (K141-10), maden suları ve yiyecek (K35), ASA/NSAİİ yazılmamış doğru.

## sefprozil_ad0d189570d5cbee

- [Minor] normal_max_mg_per_day · 1000, alıntı §4.6 s.5 hayvan çalışması cümlesi → 1000 doğru olabilir, alıntı kaynağı zayıf; alternatif null (K140-2 hesap) · "Fare, sıçan ve tavşanlarda yapılan üreme çalışmalarında, en yüksek günlük insan dozunun (1000 mg) sırasıyla 0.8, 8.5 ve 18.5 katı dozlarda ..." (§4.6 s.5) · K156-8 / K140-2. §4.2 doz tablosu en yüksek günlük erişkin dozu verir ama günlük toplamı yazmaz (12 saatte bir 500 mg = 1000 mg, çarpma gerekir). Değer belgede "en yüksek günlük insan dozu" diye açık geçtiği için 1000'i savunulabilir buluyorum; fakat alıntı doz bölümünde olmadığından koordinatör teyit etsin.
- Diğer alanlar doğru: measure CrCl; bands[0] [null,31) WARN ("≤ 30 ... sonraki dozlar %50'si", mg yok, DOSE_LIMIT yazılmamış), bands[1] [31,null) NO_ISSUE (K140-7); pregnancy WARN; hypersensitivity sefprozil + sefalosporin grubu; aminoglikozitler, probenesid, güçlü diüretikler WARN (§4.4 s.4 açık fiil "dikkatli uygulanmalıdır"); hemolitik anemi öyküsü ve penisilin duyarlılığı hasta koşulu yazılmamış; ilaç/lab test etkileşimleri yazılmamış.

## sertralin_4c36e5b917d1b1dc

- [Minor] interactions[28] · "antibiyotikler" WARN → yazılmaz (ajan görüşü, uç) · "QTc aralığını uzatan ilaçlar (bazı antipsikotikler ve antibiyotikler gibi) ile eş zamanlı kullanımı, QTc uzaması ve/veya ventriküler aritmilerin (TdP vb.) görülme riskini arttırabilir" (§4.5 s.10) · K140-3 / K142-13 (örnek sınıf ayrı partner) ile "bazı" niteleyicisi arasında. Gerekçe: "bazı ... gibi" alt kümeyi gösterir; sınıf satırı tüm antibiyotikleri WARN'lar (QT etkisi olmayanları da). Kural açısından taslak savunulabilir; tutulacaksa "antipsikotikler" ile aynı muameleyi görmeli.
- Diğer alanlar doğru: bands [10,30) ve [30,61) NO_ISSUE (§4.4 s.8 "30-60" ve "10-29", K140-7 değil a-b → [a,b+1)); <10 için bant yok (metinde ifade yok); normal_max 200; pregnancy WARN; MAO inhibitörleri CI (§4.3, 14 gün penceresi K157-1; geri dönüşsüz/dönüşlü, linezolid, metilen mavisi, pimozid); alkol WARN ("tavsiye edilmemektedir", K156-1); serotonerjik ilaç listesi §4.4/§4.5 eş adları tek partner (K156-6); fenitoin WARN (K156-3); varfarin, simetidin, trombosit fonksiyonlu ilaçlar; sarı kantaron (K35), greyfurt suyu (K35), diyabet insülin/oral hipoglisemik (hasta koşulu, K156-2) yazılmamış.
- UÇ 4 (antibiyotikler): yukarıdaki bulgu; (b) yazılmaz yönünde eğilimliyim, kesin değil.

## tenofovir-disoproksil_9eb3bd35dcd33873

- bulgu yok (kural bulgusu yok; yalnız uç notu). interactions · lamivudin ve abakavir yazılmamış, yazılmaması doğru bulundu; "didanozin" satırı yeterli · "Tenofovir disoproksil fumarat, günde tek doz rejimi halinde lamivudin ve abakavirin yanı sıra lamivudin ve didanozinle de kombine edildiğinde, HIV hastalarında yüksek oranda virolojik yetmezlik ve erken evrede direnç geliştiği rapor edilmiştir." (§4.4 s.5) · K140-6 / K156-5. Bu bir kural ihlali değil; uç notu olarak sayıldı (bkz. UÇ 6).
- Diğer alanlar doğru: bands[0] [null,30) WARN ("kullanımı önerilmez", doz aralığı günlük mg değil), bands[1] [30,50) WARN, bands[2] [50,81) WARN; normal_max 245 (§4.2 s.2 tek önerilen doz, K140-2); pregnancy null (yalnız izin veren cümle, K140-8); tenofovir alafenamid ve adefovir dipivoksil CI ("uygulanmamalıdır"); didanozin WARN ("önerilmemektedir"); nefrotoksik ilaç örnekleri (aminoglikozidler, amfoterisin B, foskarnet, gansiklovir, pentamidin, vankomisin, sidofovir, interlökin 2) ayrı partner (K140-3); NSAİİ, ritonavir/kobisistat, takviyeli PI, hOAT/MRP4 sınıfı WARN; HCV antiviralleri (3 kombinasyon) ve atazanavir/darunavir WARN; lopinavir ve takrolimus WARN; "ara ver" eşikleri ve pediyatrik fosfat eşiği yazılmamış (K142-15).
- UÇ 5 (bands[2] [50,81)): (a) WARN'a katılıyorum. §4.2 genel cümlesi ("böbrek yetmezliği olan yetişkin hastalarda ... yalnızca ... ağır bastığı düşünülüyorsa kullanılmalıdır") hafif derece cümlesinden sonra gelir ve tüm dereceleri kapsar, K149-2 sınırlı veri gerekçesi; hafif alt başlıktaki "245 mg günde bir desteklenir" cümlesi doz açıklaması, kısıt kaldırmaz. §4.4 s.6 yalnız <50 için aynı cümleyi verdiği için belge içi tutarsızlık gerçek ama (a) en temkinli okuma.
- UÇ 6 (lamivudin, abakavir): (a) yazılmaz; katılıyorum. Etkililik kaybı (virolojik yetmezlik) cümlesi, ikili çift olarak yazılırsa standart eş ilaç lamivudin her reçetede WARN olur (§4.5 s.20: lamivudin ile klinik olarak anlamlı etkileşim yok); gerekçe ayrıca üçlü rejime bağlı.

Toplam: 16 belge; Important 0; Minor 7 (nebivolol 1, seleksipag 1, temozolomid 1, irinotekan 1, propofol 1, sefprozil 1, sertralin 1). Bulgu yok: granisetron, vankomisin, diltiazem, telmisartan, amikasin, klindamisin, lakozamid, risedronat, tenofovir-disoproksil. Okunamayan belge yok. Uç değerlendirmeleri: okuyucu-5 UÇ 1-5 ve okuyucu-6 UÇ 1-6 yukarıda belge altlarında; katılmadığım ya da eğimli olduğum: temozolomid UÇ 5 ((b) [null,90) WARN), irinotekan UÇ 1 ((b) yazılmaz), sertralin UÇ 4 ((b) yazılmaz); diğerlerinde taslak seçeneğine katılıyorum.
