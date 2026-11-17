# K166a okuyucu 4 · uç durumlar

Dilim: `_packets.json` indeks 26-33 (nateglinid, teikoplanin, vorikonazol, etofenamat, ornidazol, perindopril, salbutamol, erlotinib).

## UÇ 1 · vorikonazol_70b1e13b16eebc80 · interactions ("bazı antihistaminikler")
- a: `bazı antihistaminikler` → CONTRAINDICATED (sınıf satırı, K140-3)
- b: yazma (taslaktaki seçim; adı geçen terfenadin ve astemizol zaten CI)
- Alıntı (§4.5 s.11-12): "Vorikonazolün CYP3A4 izoenzimleri tarafından metabolize edilen maddelerin (bazı antihistaminikler, kinidin, sisaprid, pimozid ve ivabradin) plazma konsantrasyonlarını yükseltme potansiyelinin de olduğu durumlarda, vorikonazolün bu maddelerle birlikte kullanılması kontrendikedir"
- Neden çözülmüyor: "bazı" belirsiz bir alt küme. Sınıf olarak yazılırsa sınıf → etken tablosu bunu bütün antihistaminiklere açabilir, bu da yanlış CI üretir. K140-3 alt küme belirteci içeren sınıf adını ele almıyor.

## UÇ 2 · salbutamol_8079d0d6f3b2782c · pregnancy
- a: CONTRAINDICATED (K156-11: §4.3 ve §4.6'daki en ağır hüküm)
- b: WARN (taslaktaki seçim; §4.6 "gerekli olmadıkça gebelik döneminde kullanılmamalıdır")
- Alıntı (§4.3 s.2): "İntravenöz olmayan salbutamol formülasyonları komplike olmayan erken doğum tehdidini veya düşük tehdini gidermek için kullanılmamalıdır."; §4.4 s.3: "oral kısa etkili beta2 agonistler hiçbir obstetrik endikasyonda kullanılmamalıdır"
- Neden çözülmüyor: §4.3'teki hüküm gebelikte kullanımı değil obstetrik bir endikasyonu (tokoliz) yasaklıyor. K156-11, bir endikasyon yasağının gebelik hükmü sayılıp sayılmayacağını söylemiyor.

## UÇ 3 · erlotinib_01b6de8be238c23c · normal_max_mg_per_day
- a: 300 (taslaktaki seçim; K156-8 literal: "maksimum" ile verilen en yüksek erişkin değer, koşul nota)
- b: 150 (K140-2: tek değerli önerilen günlük doz; "tolere edilebilen maksimum doz" doz tavanı değil)
- Alıntı (§4.2 s.2): "Halihazırda sigara içen küçük hücreli dışı akciğer kanseri (KHDAK) hastalarında tolere edilebilen maksimum ETİNİB dozu 300 mg’dır."; "Önerilen günlük ETİNİB dozu yemeklerden en az bir saat önce veya en az iki saat sonra alınmak üzere 150 mg’dır."
- Neden çözülmüyor: 300 mg bir maksimum tolere edilen doz (MTD) ve yalnız sigara içenlere ait. Belge 300 mg'ın etkililiği artırmadığını da söylüyor. K156-8'in MTD'yi kapsayıp kapsamadığı belli değil.

## UÇ 4 · erlotinib_01b6de8be238c23c · measure
- a: GFR (taslaktaki seçim; sözel KDIGO bandı, ölçü adı sözel cümlede geçmiyor)
- b: SCr (D20 literal: ölçü, sözel derecenin geçtiği bölümden alınır; aynı paragrafta "serum kreatinin" geçiyor)
- Alıntı (§4.2 s.2): "ETİNİB’e güvenlilik ve etkililiği böbrek yetmezliği bulunan hastalarda (serum kreatinin konsantrasyonu> 1.5 x normal üst sınır) araştırılmamıştır. ... İleri derece böbrek yetmezliği hastalarında ETİNİB kullanımı önerilmemektedir."
- Neden çözülmüyor: SCr sözel dereceye bağlı değil, ÜSN katı olarak geçiyor. SCr ölçüsüyle [null,30)/[30,90) bantları anlamsız (mg/dL). D20 bu durumu ayırmıyor.

## UÇ 5 · erlotinib_01b6de8be238c23c · interactions ("CYP3A4 substratları ve düzenleyicileri")
- a: `CYP3A4 substratları ve düzenleyicileri` → DOSE_LIMIT (K155-1 "doz ayarlaması gerekebilir")
- b: yazma (taslaktaki seçim; inhibitörler DOSE_LIMIT, indükleyiciler DOSE_LIMIT ayrı yazıldı)
- Alıntı (§4.2 s.2): "CYP3A4 substratları ve düzenleyicileri ile eş zamanlı kullanımında doz ayarlaması gerekebilir (Bkz. Bölüm 4.5)."; çelişen §4.5 s.6: "Bu nedenle diğer CYP3A4 substratlarının klerensi ile anlamlı etkileşimlerin olması pek mümkün değildir."
- Neden çözülmüyor: §4.2'deki atıf cümlesi substratlar için DOSE_LIMIT veriyor, §4.5 ise anlamlı substrat etkileşimini reddediyor. Belge içi çelişkiyi K'lar çözmüyor. Sınıf olarak yazılırsa bütün CYP3A4 substratlarına açılır.
