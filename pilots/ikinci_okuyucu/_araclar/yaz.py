import json, sys, pathlib


def r(tur, esik, kaynak, not_, emin, kontr=None, azalt=None, azalt_maks=None, normal=None, birim=None):
    if tur not in ('i-E', 'i-B'):
        assert kontr is None and azalt is None and not azalt_maks and normal is None and birim is None
    return {'tur': tur, 'kontr': kontr, 'azalt': azalt, 'azalt_maks': azalt_maks or [], 'normal': normal,
            'birim': birim, 'esik': esik, 'kaynak': kaynak, 'not': not_, 'emin': emin}


MET_NOT = ("Tablo: GFR 60-89 maks 3000 mg (= normal maks; yalnız 'azaltım düşünülebilir'), 45-59 2000 mg, 30-44 1000 mg. "
           "Sayısal azaltım 45-59'da başladığı için azalt=60 aldım; 60-89'daki 'düşünülebilir' sayılırsa 90 olur. "
           "Pediyatrik maks 2 g ayrı.")
GABA_NOT = ("Tablo sınırı ≥80; dipnot '<79' diyor, azalt=80 aldım. <15'te CrCl ile orantılı azaltım; HD sonrası 200-300 mg ek doz "
            "(azalt_maks'a alınmadı). 4800 mg/gün açık etiketli çalışmada tolere edildi, normal=3600.")
SPI_NOT = ("Sayısal eşik yalnız SCr: KY'de SCr ≤2,5 mg/dL hastalarda başlangıç 25 mg; 4.4'te SCr >4 mg/dL'de tedavi durdurulmalı. "
           "Durdurma 'önerilmez'den güçlü bir eylem sayıldı, bu yüzden i-E. 4.3'teki kontrendikasyon sayısız "
           "('ciddi böbrek fonksiyon bozukluğu'), o yüzden kontr=null. Pediyatride orta-şiddetli BY kontrendike (sayısız). "
           "normal=400 (siroz/malign assit/hiperaldosteronizm).")
IBU_NOT = "Kontrendikasyon 4.3'te GFR<30. 4.4: ileri BY'de önerilmez (sayısız). Eşikli doz azaltımı yok."

d = {}
for k, q in [('metformin_342ded9d0e221b1e', "45- 59 | 2.000 mg … 30- 44 | 1.000 mg | <30 | --- | Metformin kontrendikedir."),
             ('metformin_4001415818f0c5f1', "45-59 | 2000 mg … 30-44 | 1000 mg | <30 | -- | Metformin kontrendikedir."),
             ('metformin_aa5f9b404b5e6bdd', "45-59 | 2.000 mg … 30-44 | 1.000 mg | <30 | --- | Metformin kontrendikedir")]:
    d[k] = r('i-E', "GFR ≥90 normal (maks 3000); 60-89: 3000 mg (azaltım düşünülebilir); 45-59: 2000 mg; 30-44: 1000 mg; <30 kontrendike",
             q, MET_NOT, 'orta', kontr=30, azalt=60, azalt_maks=[2000, 1000], normal=3000, birim='GFR')

d['dabigatran_5bd83410dd4df479'] = r(
    'i-E',
    "CrCl 50-80: doz ayarı gerekmez; 30-50: 300 mg/gün, kanama riski yüksekse 220 mg/gün düşünülmeli; <30 kontrendike",
    "Şiddetli böbrek yetmezliği (CrCL<30 ml/dk) olan hastalarda PRADAXA tedavisi kontrendikedir",
    "150 mg kapsül, SPAF/DVT-PE. 30-50'de azaltım koşullu ('düşünülmeli'); önerilen doz yine 300 mg. "
    "Koşullu azaltımı saydım: azalt=50, azalt_maks=[220]. Saymazsa azalt=null.",
    'orta', kontr=30, azalt=50, azalt_maks=[220], normal=300, birim='CrCl')
d['dabigatran_d4c3140179acb4b9'] = r(
    'i-E',
    "Ortopedik VTE önlemi: CrCl 30-50'de 150 mg/gün (normal 220); SPAF/DVT: 30-50'de 300 veya 220 mg/gün; <30 kontrendike",
    "Orta derecede böbrek yetmezliği (CrCL 30-50 ml/dk) olan hastalarda doz azaltılması önerilir",
    "110 mg kapsül, iki endikasyon tablosu. normal=300 (SPAF/DVT); ortopedide normal 220. "
    "Orta BY + verapamil: 75 mg/gün dikkate alınmalı (ilaç koşullu, azalt_maks'a eklemedim).",
    'orta', kontr=30, azalt=50, azalt_maks=[220, 150], normal=300, birim='CrCl')
for k in ['gabapentin_5d29ff6457f67300', 'gabapentin_e0dfc731a44c6c7e', 'gabapentin_f66466dec0bdbb93']:
    d[k] = r('i-E', "CrCl ≥80: 900-3600; 50-79: 600-1800; 30-49: 300-900; 15-29: 150-600; <15: 150-300 mg/gün; HD sonrası +200-300 mg",
             "Böbrek yetmezliği olan hastalarda (kreatinin klirensi < 79 mL/dak) doz azaltılmalıdır.",
             GABA_NOT, 'yuksek', azalt=80, azalt_maks=[1800, 900, 600, 300], normal=3600, birim='CrCl')
d['ibuprofen_088d213219454fbd'] = r(
    'i-E', "GFR <30 kontrendike; diğer BY'de en düşük doz + izlem",
    "ARTRİL, şiddetli böbrek yetmezliğinde (glomerular filtrasyon<30mL/dak.) kontrendikedir.",
    IBU_NOT + " Gerekirse 3200 mg'a çıkılabilir (yakın izlemle); normal=2400 aldım.", 'yuksek', kontr=30, normal=2400, birim='GFR')
d['ibuprofen_466a1c985270dc16'] = r(
    'i-E', "GFR <30 kontrendike; diğer BY'de en düşük doz + izlem",
    "şiddetli böbrek yetmezliğinde (glomerular filtrasyon <30 mL/dak.)", IBU_NOT, 'yuksek', kontr=30, normal=2400, birim='GFR')
d['ibuprofen_a8468ca7d015bf59'] = r(
    'i-E', "GFR <30 kontrendike; 'renal yetmezlikte doz azaltılmalı' (eşiksiz)",
    "şiddetli böbrek yetmezliğinde (glomerular filtrasyon < 30 mL/dak),",
    "Kontrendikasyon 4.3'te GFR<30. Romatizmal hastalıklarda 'Renal yetmezlikte doz azaltılmalıdır', eşik yok, bu yüzden azalt=null.",
    'yuksek', kontr=30, normal=2400, birim='GFR')
d['ibuprofen_ed4eacc211abfcb2'] = r(
    'i-E', "GFR <30 kontrendike; diğer BY'de en düşük doz + izlem",
    "DUFEN, şiddetli böbrek yetmezliğinde (glomerular filtrasyon<30mL/dak.) kontrendikedir.",
    IBU_NOT + " Gerekirse 3200 mg'a çıkılabilir (yakın izlemle); normal=2400 aldım.", 'yuksek', kontr=30, normal=2400, birim='GFR')
for k, q in [('spironolakton_21c7af3d57526547', "serum kreatinini > 4 mg/dl olan hastalarda tedavi durdurulmalı ya da bırakılmalıdır"),
             ('spironolakton_46b323315df23e19', "serum kreatinini > 4 mg/dl olan hastalarda tedavi durdurulmalı ya da bırakılmalıdır."),
             ('spironolakton_7828cad9b8a8a870', "serum kreatinini > 4 mg/dL olan hastalarda tedavi durdurulmalı ya da bırakılmalıdır")]:
    d[k] = r('i-E', "KY: SCr ≤2,5 mg/dL'de başlangıç 25 mg; SCr >4 mg/dL'de durdur; ciddi BY/ABY/anüri kontrendike (sayısız)",
             q, SPI_NOT, 'orta', normal=400, birim='SCr')

# --- Grup B ---
d['alendronik-asit_761683161a003788'] = r(
    'i-E', "CrCl >35: doz ayarı gerekmez; <35: önerilmez",
    "Kreatinin klirensi 35 mL/dak'dan düşük olan hastalar için sınırlı deneyim olduğundan alendronat önerilmez.",
    "Altta 'sınırlı deneyim' ve 'önerilmez' birlikte geçiyor; 'önerilmez' bir eylem olduğu için i-B değil i-E. "
    "Doz haftada bir 70 mg, günlük doz değil, bu yüzden normal=null.",
    'orta', birim='CrCl')
d['alfa-lipoik-asit_c103b4ed3d3e2114'] = r(
    'ii-U', "Sayı yok; özel çalışma yok",
    "Böbrek/Karaciğer yetmezliği olan hastalar özel çalışma yürütülmemiştir.", "'Veri yok' türünde sözel uyarı.", 'yuksek')
d['alprazolam_299ed65f2f8753a5'] = r(
    'ii-U', "Sayı yok; dikkatli olunmalı",
    "Böbrek veya karaciğer fonksiyonu bozukluğu olan hastaların tedavisinde dikkatli olunması önerilmektedir.", "", 'yuksek')
d['bempedoik-asit_dd0defc80353997d'] = r(
    'i-B', "Hafif-orta BY: doz ayarı gerekmez; eGFR <30: sınırlı veri, ek izlem; ESRD/diyaliz çalışılmadı",
    "Şiddetli böbrek yetmezliği (tahmini glomerüler filtrasyon hızı [eGFR] < 30 mL/dk./1,73 m2 …) olan hastalarda sınırlı veri bulunmaktadır",
    "Eşik yalnız şiddetli grubu tanımlıyor, eylem yok (ek izlem gerekebilir).", 'yuksek', normal=180, birim='GFR')
d['beraktant_3d1514927033e281'] = r(
    'iv', "Böbrekle ilgili içerik yok", "",
    "Prematüre yenidoğan, intratrakeal sürfaktan; belgenin hiçbir yerinde böbrek/renal geçmiyor.", 'yuksek')
d['bivalirudin_4a22dc06980cac2c'] = r(
    'i-E',
    "GFR <30 + diyalize bağımlı: kontrendike; PKG'de GFR 30-59: infüzyon 1,4 mg/kg/saat (normal 1,75); AKS dozunda ayar yok",
    "BİVACARD, şiddetli böbrek yetmezliği olan (GFR < 30 ml/dk) ve aynı zamanda diyalize bağımlı olan hastalarda kontrendikedir",
    "Kontrendikasyon koşullu: GFR<30 VE diyalize bağımlı. Azaltım yalnız PKG infüzyonunda; 30-59 bandının üstü ≥60 olduğu için azalt=60. "
    "Dozlar mg/kg, bu yüzden azalt_maks=[] ve normal=null.",
    'orta', kontr=30, azalt=60, birim='GFR')
d['bromokriptin_0d24c0c55537b46f'] = r(
    'ii-U', "Sayı yok; veri yok",
    "Böbrek yetmezliği olan hastalarda kullanımına yönelik veri bulunmamaktadır.", "", 'yuksek')
d['deferoksamin_f9d13aecaca37b27'] = r(
    'ii-U', "Sayı yok; dikkatli kullanılmalı, SCr izlenmeli",
    "Metal kompleksleri böbrekler yoluyla atıldığı için böbrek yetmezliği olan hastalarda DESFERAL dikkatli kullanılmalıdır.",
    "SDBY'deki alüminyum birikimi için diyalizle birlikte 5 mg/kg/hafta rejimi ayrı bir endikasyon, BY doz ayarı değil; ii-E saymadım. "
    "Oligüri/anüride diyaliz gerekebilir (eliminasyon notu).",
    'orta')
d['demir-proteinsuksinilat_f23d788428da7048'] = r(
    'iv', "'Böbrek/Karaciğer yetmezliği' başlığı var, altında yalnız karaciğer",
    "Böbrek/Karaciğer yetmezliği: FERPLEX, ciddi karaciğer yetmezliğinde kullanılmamalıdır.",
    "Başlık var ama böbrekle ilgili cümle yok; 4.3 ve 4.4'te de böbrek geçmiyor.", 'orta')
d['emicizumab_830aed8ccb5963e4'] = r(
    'ii-U', "Hafif BY: ayar önerilmez; orta: veri sınırlı; şiddetli: çalışılmadı",
    "Şiddetli böbrek veya karaciğer yetmezliği olan hastalarda HEMLIBRA kullanımı çalışılmamıştır.",
    "'Ayar gerekmez' (iii) ile 'veri sınırlı' (ii-U) bir arada; öncelik kuralına göre ii-U. Doz mg/kg.", 'yuksek')
d['estramustin_fb69bd12c82fe19d'] = r(
    'ii-U', "Sayı yok; dikkatli olunmalı",
    "Böbrek veya karaciğer yetmezliği olan hastalarda kullanılırken dikkatli olunmalıdır.",
    "4.4'te sıvı retansiyonu ve Ca/P için de dikkat uyarısı var.", 'yuksek')
d['etanersept_f0b73df9eea482ff'] = r(
    'ii-U', "Doz ayarı gerekmez; klinik deneyim sınırlı",
    "Bu hastalardaki klinik deneyim sınırlıdır.",
    "4.2 yalnız 'doz ayarlaması yapılmasına gerek yoktur' diyor (iii). 4.4'teki 'klinik deneyim sınırlı' cümlesi öncelikle ii-U yaptı; "
    "bu öncelik kuralı tartışmaya açık.", 'orta')
d['feksofenadin_befb6fbe8994b978'] = r(
    'ii-U', "Sayı yok; çok sınırlı veri, dikkatle uygulanmalı",
    "Böbrek veya karaciğer yetmezliği olan hastalarda uygulanmasına ilişkin çok sınırlı veri bulunmaktadır.", "", 'yuksek')
d['filgrastim-rekombinant-insan-g_3ef0fa219ff6019a'] = r(
    'iii', "Ağır BY'de bile doz ayarı gerekmez",
    "Bu durumlarda doz ayarlaması gerekli değildir.",
    "4.4'te hematüri/proteinüri için idrar izlemi var; bu bir advers olay izlemi, BY doz kuralı değil.", 'yuksek')
d['gefitinib_de8a1e834a802984'] = r(
    'i-B', "CrCl >20: doz ayarı gerekmez; ≤20: sınırlı veri, dikkat",
    "Böbrek fonksiyonu bozulmuş olan hastalarda kreatinin klirensi >20 ml/dak olduğunda doz ayarlaması gerekli değildir.",
    "Metinde '≤' karakteri kaybolmuş ('Kreatinin klirensi  20 ml/dak'); bağlamdan ≤20 okudum.", 'yuksek', normal=250, birim='CrCl')
d['gentamisin_04e0fa2fed5fa8d2'] = r(
    'i-E',
    "CrCl >70: 80 mg/8 saat; 30-70: 80 mg/12 saat; 10-30: 80 mg/gün; 5-10: 80 mg/48 saat; <5 (HD): diyaliz sonrası 80 mg",
    "Böbrek yetmezliğinde toksisite riskini azaltmak için tavsiye edilen günlük doz azaltılmalı ve renal fonksiyona göre ayarlanmalıdır.",
    "Tablo başlığı 'Kreatinin klirensi (GFR)'; ölçü birimini CrCl aldım (kan üresi sütunu da var). >70 bandı 240 mg/gün. "
    "azalt_maks: 160, 80, 40 (80 mg/48 saat = ortalama 40 mg/gün). HD'de 80 mg diyaliz sonrası, günlük değil. "
    "Normal doz 3-5 mg/kg/gün, mg değil, bu yüzden normal=null (İYE'de 160 mg/gün özel durum).",
    'orta', azalt=70, azalt_maks=[160, 80, 40], birim='CrCl')
d['konestat-alfa-rhc1inh_6d8672f518bbbc45'] = r(
    'iii', "Doz ayarı gerekmez",
    "böbrek yetmezliği bulunan hastalarda herhangi bir doz ayarlaması gerekli değildir.", "", 'yuksek')
d['krizotinib_61dead7ecee64adf'] = r(
    'i-E',
    "CLcr 30-90: ayar gerekmez; <30 (diyaliz gerektirmeyen): 250 mg/gün başla, ≥4 hafta sonra 2×200 mg'a çıkılabilir",
    "Peritoneal diyaliz veya hemodiyaliz gerektirmeyen ileri seviye böbrek yetmezliği hastalarında, krizotinibin başlangıç dozu oral olarak günde bir kez 250 mg",
    "azalt_maks=[250] başlangıç dozu; tolere edilirse 400 mg/gün'e çıkılabildiği için 'maksimum' olarak 400 de savunulabilir. "
    "Diyalizdeki hastalar için kural yok. normal=500 (2×250).",
    'orta', azalt=30, azalt_maks=[250], normal=500, birim='CrCl')
d['levokloperastin-fendizoat_16b3fe37fd077a93'] = r(
    'ii-U', "Sayı yok; değerlendirilmediğinden dikkatli kullanılmalı",
    "Böbrek yetmezli÷i olan hastalarda de÷erlendirilmedi÷inden dikkatli kullanÕlmalÕGÕr.",
    "Türkçe karakter kodlaması bozuk (÷, Õ, ú); anlam açık.", 'yuksek')
d['mifamurtid_4ddd77f9187379ba'] = r(
    'i-B', "CrCl ≥30: doz ayarı gerekmez; şiddetli BY: incelenmedi, temkinli",
    "Hafif veya orta şiddette böbrek yetmezliği (kreatinin klerensi (CrCL) ≥30 ml/dakika) … doz ayarlaması gerekli değildir.",
    "Doz 2 mg/m², bu yüzden normal=null.", 'yuksek', birim='CrCl')
d['o-beta-hidroksietil-rutosid-ok_398cef5111c52f00'] = r(
    'ii-E', "Sayı yok; böbrek hastalığına bağlı ödemde kullanılmamalı",
    "VENORUTON FORTE’un kalp, böbrek veya karaciğer hastalıklarına bağlı olarak, alt kol ve bacaklarında ödem olan hastalarda … kullanılmamalıdır.",
    "Kısıtlamanın gerekçesi etkililik eksikliği (böbrek kaynaklı ödem), BY'de güvenlilik ya da PK değil. "
    "Sözel eylem olduğu için ii-E; konu dışı sayılırsa iv.", 'dusuk')
d['ondansetron-hcl-dihidrat_746d0ea21ee0522f'] = r(
    'iii', "Doz ayarı gerekmez",
    "Günlük dozaj, dozaj sıklığı ve uygulama yolunda değişiklik yapmaya gerek yoktur.", "", 'yuksek')
d['pembrolizumab_5575e1b5a8d1c258'] = r(
    'ii-U', "Hafif-orta BY: ayar gerekmez; şiddetli BY: çalışılmadı",
    "KEYTRUDA şiddetli böbrek yetmezliği olan hastalarda çalışılmamıştır",
    "4.2 tablosunda immün nefrit için kreatinin eşiği var (>1,5-3×ÜNL: ara ver; >3×ÜNL: kalıcı bırak). "
    "Bunu ilaca bağlı advers olay yönetimi saydım, BY doz kuralı saymadım; sayılırsa i-E/SCr olur.",
    'orta')
d['pemetrekset-hemipentahidrat_032c4b5e1b1079c3'] = r(
    'i-E', "CrCl ≥45: doz ayarı gerekmez; <45: önerilmez; 45-79: NSAİİ'den kaçın",
    "kreatinin klerensi 45 ml/dak’nın altında olan hastalarda pemetreksetin kullanımı önerilmemektedir",
    "'Önerilmez' kontrendikasyon değil, bu yüzden kontr=null. Doz 500 mg/m², bu yüzden normal=null. Her kür öncesi CrCl ≥45 olmalı.",
    'yuksek', birim='CrCl')
d['pirazinamid_91152a81ece3cfa8'] = r(
    'i-E', "CrCl <30: 20-30 mg/kg haftada 3 kez; HD'de diyaliz sonrası",
    "Kreatinin klirensi 30 mL/dk'nm altindaki hastalarda doz ayarlamasi gerekir.",
    "Metin OCR'dan geliyor, Türkçe karakterler bozuk. Azaltılmış doz mg/kg, bu yüzden azalt_maks=[]. "
    "normal=3000 ('Günlük doz 3 g'ı geçmemelidir').", 'yuksek', azalt=30, normal=3000, birim='CrCl')
d['rekombinant-rsv-glikoprotein-f_ed2993ed8b1a4e1f'] = r(
    'ii-U', "Sayı yok; veri yok",
    "Bu hasta popülasyonuna ilişkin veri mevcut değildir.", "Aşı.", 'yuksek')
d['risdiplam_98cba75cdc1f03a6'] = r(
    'ii-U', "Çalışma yapılmadı; doz ayarı gerekmez",
    "Bu popülasyon üzerinde risdiplam ile ilgili çalışma yapılmamıştır.",
    "'Veri yok' ile 'ayar gerekmez' aynı paragrafta; öncelik kuralına göre ii-U, ama anlam olarak iii'ye yakın.", 'orta')
d['sefodizim_5af0db1b40db6237'] = r(
    'i-E', "CrCl 10-30 (SCr 2,5-5,2): 1-2 g/gün; <10 (SCr >5,2): 0,5-1 g/gün; HD: diyaliz sonrası 0,5-1 g",
    "Ciddi renal yetmezliği olanlarda doz kreatinin klirensine göre ayarlanmalıdır.",
    "Tablo çıkarımda 4.3'ün altına kaymış. CrCl ve SCr birlikte veriliyor; asıl ölçü CrCl. normal=4000 (İYE'de maksimum 4,0 g/gün).",
    'yuksek', azalt=30, azalt_maks=[2000, 1000], normal=4000, birim='CrCl')
d['siklobenzaprin_4de92979c9dc62da'] = r(
    'ii-U', "Sayı yok; incelenmedi",
    "Böbrek yetmezliği olan hastalardaki güvenlilik ve etkililiği incelenmemiştir.", "", 'yuksek')
d['silodosin_a111599e0901358c'] = r(
    'i-E', "CLcr 50-80: ayar gerekmez; 30-50: başlangıç 4 mg/gün (1 hafta sonra 8 mg'a çıkılabilir); <30: önerilmez",
    "Orta derecede böbrek yetmezliği (CLCR 30 - 50 ml/dak) olan hastalar için başlangıç dozu günlük 4 mg olarak önerilmektedir",
    "azalt_maks=[4] başlangıç dozu; sonra 8 mg'a (= normal) çıkılabiliyor. <30'da 'önerilmez' kontrendikasyon değil, bu yüzden kontr=null.",
    'orta', azalt=50, azalt_maks=[4], normal=8, birim='CrCl')
d['skopolamin-n-butil_757d6e4f74677c53'] = r(
    'ii-U', "Sayı yok; dikkatle kullanılmalı",
    "Karaciğer ve böbrek fonksiyon bozukluğu olan hastalarda doktor kontrolü altında dikkatle kullanılmalıdır.", "", 'yuksek')
d['tafamidis_bb3e35926ddfe288'] = r(
    'i-B', "Doz ayarı gerekmez; CrCl ≤30: sınırlı veri",
    "Şiddetli böbrek yetmezliği olan hastalara dair sınırlı veri mevcuttur (kreatinin klerensi 30 ml/dk'ya eşit veya daha az)",
    "", 'yuksek', normal=20, birim='CrCl')
d['tamsulosin_d71eacfe08e5078b'] = r(
    'i-B', "Doz ayarı gerekmez; CrCl <10: çalışma yok, dikkat",
    "Şiddetli böbrek bozukluğu olan (kreatinin klerensi 10 mL/dk'nın altında) hastaların tedavisi … dikkatle ele alınmalıdır.",
    "4.2 sayısız 'ayar gerekmez' diyor; eşik 4.4'te.", 'yuksek', normal=0.4, birim='CrCl')
d['tavsan-kaynakli-anti-insan-tim_0a8e22c761554245'] = r(
    'ii-U', "Sayı yok; BY riskinde en düşük hız ve dozda",
    "Böbrek yetmezliği riski bulunan hastalarda, IVIG preparatları uygulanabilir en düşük infüzyon hızında ve dozda kullanılmalıdır",
    "Metin IVIG'den kopyalanmış gibi (ATG belgesinde IVIG geçiyor). 'En düşük doz/hız' somut bir doz değişikliği değil, ihtiyat; "
    "o yüzden ii-U. ii-E de savunulabilir.", 'dusuk')
d['tiklopidin_0978e15a7ef15b36'] = r(
    'i-B', "Clcr 50-80: sorun yok; 20-50: doz ayarı deneyimi yok; kanama olursa azalt/kes",
    "hafif böbrek yetmezliği (Clcr = 50-80 ml/dak) bir sorun olmamıştır; daha ileri derecedeki böbrek yetmezliklerinde (Clcr = 20-50 ml/dak) doz ayarlaması ile ilgili herhangi bir tecrübe yoktur.",
    "Doz azaltma/kesme eşiğe değil kanama ya da hematopoietik olaya bağlı, bu yüzden i-E değil i-B. normal=500 (2×250 mg).",
    'orta', normal=500, birim='CrCl')
d['venlafaksine_2af1ea7ca1e2472e'] = r(
    'i-E', "GFR 10-70: günlük doz %25-50 azaltılmalı; HD: %50 azaltılmalı",
    "Glomerüler filtrasyon hızı 10-70 ml/dakika olan hastalarda venlafaksinin toplam günlük dozu % 25-50 oranında azaltılmalıdır.",
    "Azaltım yüzde olarak verildiği için azalt_maks=[]. normal=375 (majör depresyon; YAB ve sosyal fobide 225).",
    'yuksek', azalt=70, normal=375, birim='GFR')
d['vilazodon_61f3bbdc40277c3b'] = r(
    'iii', "Hafif, orta, şiddetli BY: doz ayarı önerilmez",
    "Hafif, orta veya şiddetli böbrek yetmezliği olan hastalarda doz ayarlaması önerilmez",
    "Buradaki 'önerilmez' doz ayarı için, ilaç için değil; anlamı 'ayar gerekmez'.", 'yuksek')

out = pathlib.Path(sys.argv[1])
out.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print(len(d))
