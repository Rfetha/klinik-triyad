# Review B (K166a, paket 17..33; 17 belge)

Ölçüt: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21) ve `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K164. Her belgenin §4.1-§4.6 metni baştan sona okundu (§4.7-§4.8 gerekmedi); taslak JSON ve notlarla karşılaştırıldı. Okunamayan ya da atlanan bölüm yok.

Betikle doğrulananlar (17 belgenin hepsi): `field_sources` alıntılarının tamamı belirtilen sayfada geçiyor (0 uyumsuzluk); `interactions[].source` dizeleri `field_sources` bölümü ve sayfasıyla uyuşuyor; dolu hiçbir alanın `field_sources` kaydı eksik değil; `kub_date` yalnız salbutamolde dolu (2022-03-20, "KÜB'ÜN YENİLENME TARİHİ", doğru), diğerlerinde boş ya da yalnız ruhsat yenileme tarihi var, null doğru (K133).

Satır biçimi: `- [Important|Minor] alan · taslaktaki değer → olması gereken · KÜB alıntısı (sayfa) · K kuralı`. Okuyucunun UÇ maddeleri ajan görüşü olarak yazıldı; karar koordinatörün.

Toplam: 2 Important, 16 Minor. Önemli not: ornidazol ve perindoprildeki iki Important aynı yoruma bağlı (K140-2 "aralıkta üst uç" / K156-8 "endikasyon koşulu nota"); koordinatör tersine karar verirse ikisi de Minor'a iner.

## famotidin_92ebd091be89b525

- bulgu yok. CrCl [null,30) WARN ve [30,60) WARN; PK satırları K140-6 gereği WARN; §4.5 girişindeki genel "klinik önemi olan ... saptanmamıştır" cümlesi özel PK satırlarını silmez; itrakonazol yazımı K158'e uygun; gebelik WARN; hypersensitivity "H2 reseptör antagonistleri".
- UÇ-2 görüşü: (a), PK satırları kalsın.
- Not (bulgu değil): `normal_max` null (endikasyona göre 40/20 mg, GÖRH ve ZES hesap gerektiriyor). Ornidazol/perindoprildeki politika sorusuyla aynı (aşağıda).

## lidokain_e1cbec4b815b4f6e

- [Minor] interactions "antipsikotikler" · tüm antipsikotikleri kapsayan WARN → nitelik korunmalı ("QT aralığını uzatan ... antipsikotikler"); nitelik parantezle bölünmüş, partner adı bağlamsız genişliyor · §4.5 · K142-16 (adı belgedeki gibi bırak).
- bulgu yok (diğer): gebelik WARN ("tedbirli"); simetidin ve propranolol DOSE_LIMIT (K155-1); beta-bloker WARN (K156-3); sulpirid WARN (K156-4); eş adlar K156-6'ya uygun. "Lidokain dozunun ayarlanmasında ... klinik takip" cümlesindeki WARN kararı K156-3 ile savunulabilir.

## sefuroksim-aksetil_8f29688bf07a209b

- bulgu yok. CrCl [null,10) WARN, [10,30) WARN, [30,null) NO_ISSUE ("Doz ayarlaması gerekli değildir", K155-3 değil, açık ifade); mg/gün sayısı yok, bu yüzden DOSE_LIMIT yerine WARN. Gebelik WARN. Mide asiditesi, oral kontraseptifler, probenesid, oral antikoagülan WARN. Peristaltizm ilaçları yasağı yazılmadı (K164, eylemsiz PK). `normal_max` null doğru (500 mg x2 hesap).

## sitalopram_6d04a9322c9a90b0

- [Minor] interactions[56] · "başlıca bu enzim tarafından başlıca metabolize edilen tıbbi ürünler" → yazılmamalı ya da yalnız nota · bağlamsız, hiçbir ilaçla eşleşemeyen inert partner · K142-16 / D19.
- UÇ 1 (selejilin) ve UÇ 2 (linezolid) görüşü: ikisi de (a) WARN kalsın. Gerekçe: doz koşulu ve izlem kaçışı (K156-4, K157-1); maddenin kendi eylemi geçerli (K155-2); essitalopram emsalinde selejilin WARN. Linezolid emsalden ayrılıyor: burada §4.3 cümlesi koşullu, essitalopramda koşulsuzdu.
- doğrulanan: moklobemid CI (başlık + koşulsuz MAOİ sınıfı); bantlar [null,20) WARN ve [30,90) NO_ISSUE, [20,30) boşluğu notta açıklanmış; `normal_max` 40.

## ursodeoksikolik-asit_2783a5a59706376f

- bulgu yok. Kolestiramin, kolestipol, antiasitler WARN (kaçış, K157-1); siklosporin ve nitrendipin DOSE_LIMIT; rosuvastatin WARN (PK); hormonal kontraseptif WARN; `normal_max` null (mg/kg); gebelik WARN.

## empagli-flozi-n_c206545b42c0eeb8

- [Minor] interactions[6] · "Renal fonksiyonlar üzerinde negatif etkisi olabilecek ilaçlar" WARN → yazılmamalı · etkiyle tanımlı belirsiz grup, §4.4 izlem maddesi · K140-4, K156-2.
- UÇ 3 görüşü: (a), [null,60) DOSE_LIMIT 10 doğru (K37, K133-3); (b) eGFR<20'yi 20-60'tan hafif gösterirdi. `normal_max` 25 ve gebelik WARN doğrulandı.

## fentanil_1eac2f856311bd8e

- [Minor] interactions[3] SSRI, [5] SNRI · ayrı partner → [2] ve [4]'ün eş adı olarak tek partnerde birleşmeli · aynı sınıfın ikinci yazımı · K156-6, K142-16.
- [Minor] interactions[8]-[15] (opioid premedikasyon, barbitüratlar, nöroleptikler, genel anestetikler, gabapentinoidler, gabapentin, pregabalin, alkol) · taslak aksiyon → DOSE_LIMIT'e eğilimli (belirsiz ajan görüşü) · liste "diğer non-selektif MSS depresanları" altında (K140-3), hemen ardındaki "TALİNAT dozu normalden az olacaktır" cümlesi doz azaltımını taşıyor · K155-1, K156-7. UÇ 5 için görüşüm (b); karar koordinatörün.
- doğrulanan: gebelik WARN (doğumda "önerilmez", zaman nitelikli, K156-4/K156-11); MAOİ CI; `normal_max` null (mcg/kg).

## karvedilol_a9def1acc5e4874c

- [Minor] interactions "antihipertansif etkili" · baş ismi olmayan partner (OCR "1 reseptör antagonistleri" korunmuş) → tam ad ya da kaldır · K142-16.
- UÇ 6 görüşü: diüretik/ADE/dijital yazılmaması doğru (KY titrasyon ve semptom koşulu, K156-2/K156-3 benzeri). [null,60) NO_ISSUE ("doz şemasında değişiklik önerilmez") kabul; `normal_max` 100 tutarlı (K156-8).

## lurasidon_216c41fbd30f35d7

- [Minor] interactions[39] · kaynak §4.4 s.6 → §4.5 s.21 daha uygun · §4.4 cümlesi hasta grubu listesi içinde · K156-2, K156-6.
- UÇ 4 görüşü: (a), [null,50) DOSE_LIMIT 80 K37 ile tutarlı (empagliflozinle aynı mantık); [60,90) NO_ISSUE hafif için doğru; `normal_max` 160 (K156-8) doğru; dabigatran ve BCRP satırları WARN ("göz ardı edilmemelidir", K164).

## nateglinid_8e3c072791454c74

- [Minor] interactions[0] alkol · CONTRAINDICATED/WARN kaynağı → §4.4 risk faktörü cümlesi ("Zorlu fiziksel egzersiz veya alkol alınması ... risk artıran faktörlerdir") · K141-10 listeyi dışlar, K156-1 alkolü partner sayıp eylemsizde WARN verir; koordinatör kararı.
- [Minor] interactions[8] "Glukoz metabolizmasını etkileyen çok sayıda ilaç" · yazılmış → yazılmamalı · belirsiz, etkiyle tanımlı partner · K142-16.
- doğrulanan: gebelik CONTRAINDICATED (§4.3 "Gebeler ve bebeğini emziren anneler", K156-11) ve çelişki kayıtlı; bant [30,90) NO_ISSUE; `normal_max` null (180 mg x3 hesap).

## teikoplanin_32133eade93314ad

- bulgu yok. Bantlar [null,30) ve [30,81) WARN (mg/gün yok); nefrotoksik ilaç listesi WARN (K156-7, K164); gebelik WARN; `normal_max` null (mg/kg).

## vorikonazol_70b1e13b16eebc80

§4.2-§4.6 tamamı okundu (§4.5 tablosu sayfa 11-25 dahil).

- [Minor] interactions · "bazı antihistaminikler" yazılmamış → CONTRAINDICATED partner olarak yazılmalı (UÇ 1 görüşüm (a)) · "CYP3A4 izoenzimleri tarafından metabolize edilen maddelerin (bazı antihistaminikler, kinidin, sisaprid, pimozid ve ivabradin) ... kontrendikedir" (§4.5 s.11-12) · K142-16, K162 emsali (essitalopram ve bu pakette sitalopram "bazı antihistaminikler" yazıyor). Aşırı engelleme riski var (terfenadin/astemizol zaten CI); yazılmazsa tutarsızlık notta açıklanmalı.
- [Minor] interactions[25] rifabutin DOSE_LIMIT, [28] flukloksasilin DOSE_LIMIT, [24] fenitoin WARN · tutarsız · üçünde de doz artışı vorikonazolün kendi dozuna ait ("Vorikonazolün idame dozu ... çıkarılabilir"); fenitoin koşul cümlesi sayılıp WARN (K156-3), rifabutin düz cümle sayılıp DOSE_LIMIT (K155-1). Üçü aynı sınıfa çekilmeli (kanımca WARN, çünkü doz değişimi partnerin değil vorikonazolün) · §4.5 s.13, 14, 16.
- [Minor] interactions[90] "Fotosensitize edici ajanlar" WARN · etkiyle tanımlı belirsiz grup; örnek metotreksat zaten [91] · "Fotosensitize edici ajanların (örn. metotreksat, vb.) birlikte kullanımı ile ... risk" (§4.4 s.7) · K140-3 (sınıf+örnek ayrı yazılır) uygulanmış; sınıf adı bağlamsız, kaldırılabilir.
- doğrulanan: §4.3 CI listesi (terfenadin ... voklosporin) eksiksiz; rifampisin, karbamazepin, uzun etkili barbitüratlar, fenobarbital CI; St John's Wort yazılmadı (bitkisel, K35); venetoklaks, efavirenz, ritonavir doz/zaman nitelikli CI'lar WARN sınıfına indirilip daha ağır DOSE_LIMIT/WARN korunmuş (K156-4); `bands` [null,50) WARN (IV kreatinin klerensi <50, oral öneri kaçışı); lab boş (eylemsiz "sınırlı veri"); gebelik WARN ("gerekli olmadıkça ... kullanılmamalıdır"); `normal_max` null (mg/kg ve hesap); eş adlar K156-6'ya uygun; "oksidon" yazım hatası yerine "Oksikodon" (K158).

## etofenamat_096415b14d6771fb

- [Minor] interactions[16] "Kortikoidler" · ayrı partner → [7] "Oral kortikosteroidler" ile eş ad birleştirilmeli, ad belgedeki ilk geçişle · "Kortikoidler veya diğer non-steroid anti-inflamatuvar ajanlar: Artmış gastrointestinal kanama riski." (§4.5 s.8) · K156-6, K141-12.
- bulgu yok (diğer): gebelik CONTRAINDICATED (üçüncü trimester, §4.3 ve §4.6, K156-11); [null,30) WARN ("ilerlemiş böbrek hastalığı ... önerilmez", K143, K149-2); §4.2/§4.3'teki derecesiz "böbrek fonksiyonu bozukluğu" kontrendikasyonu bant olmadığı için yazılmamış (kılavuz §5); antikoagülan/trombosit inhibitörü CI; SSRI WARN; `normal_max` null (48 saatte 3 ampul).

## ornidazol_2be69512ed4f6a14

- [Important] normal_max_mg_per_day · null → 1500 · "Yetişkinler: Günde 1 ila 1,5 g" (amebiasis), "1 g/gün ila 1,5 g/gün" (anaerobik), trikomoniasis tek doz 1,5 g (§4.2 s.1-2); tüm erişkin endikasyonlarında en yüksek günlük değer 1,5 g, hesap gerekmiyor · K140-2 (aralıkta üst uç alınır), K156-8 (endikasyon koşulu nota). Taslak "endikasyona göre farklı" diye null yazmış; kural farklılığı notta tutmayı söylüyor, değeri silmeyi değil.
- doğrulanan: alkol CONTRAINDICATED (koşulsuz, "en az 3 gün boyunca alkol alınmamalıdır", zaman penceresi yasağı uzatıyor, K157-1, K156-1); florourasil/tegafur/kapesitabin WARN; kumarin tipi antikoagülan DOSE_LIMIT; simetidin, antiepileptikler, lityum WARN; vekuronyum WARN; bant yok (hemodiyaliz sayısız ve derecesiz); gebelik WARN (ilk trimester).

## perindopril_2606d2dc403cfb1b

- [Important] normal_max_mg_per_day · null → 8 · "Başlangıç tedavisinin ilk ayından sonra doz, günde tek seferde 8 mg'a yükseltilebilir"; stabil KAH "günde bir defa 8 mg'a çıkarılmalıdır" (§4.2 s.2); en yüksek erişkin günlük değer 8 mg, hesap gerekmiyor · K140-2, K156-8. Aynı yorum sorusu ornidazolde.
- [Minor] bands[0], bands[1] · upper 16 ve 31 → upper 15 ve 30 (boşluk notta) · "30 < ClCR < 60", "15 < ClCR < 30", "ClCR < 15" (§4.2 s.3); metindeki "<" üst uç a'dır, "+1" yalnız ">a" alt ucu için tanımlı. Taslak 15 ve 30'u ayrı banda yedirip tablodaki boşluğu kapatmış (notta belirtilmiş); koordinatör hangisini isterse. · K140-7, K141-11.
- [Minor] interactions[35] "potasyum tutucu özelliği olmayan diüretikler" DOSE_LIMIT · WARN olabilir · cümle "Diüretik tedavisi uygulanan konjestif kalp yetmezliğinde ..." hasta durumu nitelikli, doz azaltma partnerin diüretiğine ait · "diüretiğin dozu azaltıldıktan sonra, çok düşük bir dozda başlatılmalıdır" (§4.5 s.10) · K156-4, K155-1.
- [Minor] interactions[3] "ADE inhibitörleri" · kendi sınıfı partner olarak yazılmış → kaldırılabilir · hiperkalemi listesinde geçiyor ama etkinin kaynağı perindoprilin kendisi; inert · K142-16.
- doğrulanan: gebelik CONTRAINDICATED (§4.3 ve §4.6, K156-11); sakubitril/valsartan CI (36 saat penceresi yasağı uzatıyor, K157-1); aliskiren WARN (diyabet/böbrek koşuluyla daraltılmış, K156-4); ARB WARN; baklofen DOSE_LIMIT; ekstrakorporeal tedaviler ilaç partneri olmadığı için yazılmamış (K140-4, notta); §4.4 risk faktörü listeleri yazılmamış (K141-10).

## salbutamol_8079d0d6f3b2782c

- bulgu yok. UÇ 2 (gebelik) görüşü: (b) WARN doğru. §4.3 ("İntravenöz olmayan salbutamol formülasyonları komplike olmayan erken doğum tehdidini ... gidermek için kullanılmamalıdır", s.2) ve §4.4 ("oral kısa etkili beta2 agonistler hiçbir obstetrik endikasyonda kullanılmamalıdır", s.3) tokoliz endikasyonu yasağıdır, gebelik durumu yasağı değil; gebelik hükmü §4.6 "gerekli olmadıkça gebelik döneminde kullanılmamalıdır" (s.4) = WARN.
- doğrulanan: selektif olmayan beta-bloker ve propranolol WARN ("genellikle ... reçete edilmemelidir", koşullu, K157-1); MAOİ "kontrendike değildir" yazılmamış; hipokalemi/diyabet risk listeleri yazılmamış (K141-10, K156-2); hypersensitivity boş (etken adı geçmiyor, K140-1); bant yok ("Veri yoktur"); `normal_max` null (tek doz 8 mg, günlük hesap); `kub_date` 2022-03-20 doğru.

## erlotinib_01b6de8be238c23c

- bulgu yok. UÇ görüşleri: (1) `normal_max` 300 kalsın: "tolere edilebilen maksimum ETİNİB dozu 300 mg'dır" (§4.2 s.2) açık "maksimum" ifadesi, K156-8 en yüksek açık erişkin değeri ister; 150 öneri dozudur, sigara koşulu nota. (2) `measure` GFR kalsın: tek ölçü "serum kreatinin ... > 1.5 x normal üst sınır" ÜSN katıdır ve eylemsizdir ("araştırılmamıştır"), sözel derece KDIGO'ya GFR ile bağlanır (K143). (3) §4.2'deki genel "CYP3A4 substratları ve düzenleyicileri ile ... doz ayarlaması gerekebilir" yazılmasın: §4.5 "anlamlı etkileşimlerin olması pek mümkün değildir" ile çelişiyor, inhibitör/indükleyici satırları ayrı yazıldı.
- doğrulanan: bantlar [null,30) WARN ("İleri derece ... önerilmemektedir", K143) ve [30,90) NO_ISSUE (hafif/orta "doz ayarlaması gerekmemektedir"); lab TBil ÜSN [3,null) CONTRAINDICATED (lower = a, K141-9), AST/ALT yalnız "çalışılmamıştır" yazılmamış; gebelik WARN; hypersensitivity "erlotinib"; CYP3A4 inhibitör/indükleyici DOSE_LIMIT (K155-1), "ketakonazol" yazım hatası yerine "ketokonazol" (K158); PPI, H2, antasit WARN (zaman ayrımı kaçışı); midazolam, paklitaksel, gemsitabin, platin yazılmamış (K142-14, eylemsiz).
