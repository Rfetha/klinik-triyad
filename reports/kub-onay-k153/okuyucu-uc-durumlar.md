# opus-1 (6/6 validate 0; dapa 80, levof 95, verap 137, metfo 96, kolek 85, tamsu 45 sn)
1 dapa bands GFR<25 başlanması önerilmez → başlangıç eşiği (bant yok) | alt [null,26) WARN
2 dapa pregnancy "gebelik saptandığında durdurulmalı" → WARN | alt CI
3 dapa insülin/sülfonilüre "daha düşük doz gerekebilir" → DOSE_LIMIT | alt WARN
4 levof 3 bant WARN (günlük mg hesap) | alt DOSE_LIMIT 500/250/125
5 levof probenesid/simetidin "dikkatli" + "klinik anlamlılık ihtimali yok" → WARN | alt yazma (K142-14)
6 levof kortikosteroid "kaçınılmalı" → WARN | alt CI
7 verap PK tablosu sınıf başlıkları yazılmadı | alt ekle
8 verap IV beta-bloker CI + oral WARN (yol ayrımı riski)
9 verap max 480 ("uzun dönemde aşmamalı") | alt null
10 verap alkol, antiadrenerjik (IV) yazılmadı | alt WARN
11 metfo [60,90) DOSE_LIMIT 3000 "düşünülebilir" | alt NO_ISSUE/yok
12 metfo gebelik null | alt WARN
13 metfo iyotlu kontrast "kesilmelidir" (Önerilmeyen) → WARN | alt CI
14 metfo OKT 14 partner WARN | alt DOSE_LIMIT
15 metfo alkol yazılmadı | alt WARN
16 kolek measure GFR (sözel)
17 kolek hypersens "kalsiyum" yazılmadı | alt ekle
18 tamsu diklofenak/varfarin in vitro yazılmadı | alt WARN
19 tamsu [null,10) WARN yalnız | alt [10,null) NO_ISSUE
20 tamsu max 0.4 (tuz) | alt null
Genel kural önerisi: "gerekebilir/ayarlanmalı" DOSE_LIMIT, "düşünülebilir" WARN.
# opus-6 (5/5; olanz 108, pemet 101, diklo 169, levet 50, deksk 125 sn)
1 olanz CYP1A2 inh/fluvoksamin/sipro "doz azaltılması düşünülmeli" DOSE_LIMIT | WARN
2 olanz karbamazepin "doz artışı düşünülebilir" WARN | DOSE_LIMIT
3 olanz "santral etkili ilaçlar" + "SSS depresyonu yapan ilaçlar" iki partner | D18 tek
4 olanz nötropeni/hepatotoksik ilaç cümleleri yazılmadı | WARN
5 pemet uzun t½ NSAİİ/piroksikam/rofekoksib "kesilmelidir" (zaman penceresi) WARN | CI
6 pemet radyosensitif ajanlar WARN | sil
7 diklo böbrek [30,90) WARN, [null,30) WARN (derecesiz CI var) | CI
8 diklo max 150 | 75
9 diklo hypersens ibuprofen, ASA, NSAİİ (astım tetikleme) | yalnız diklofenak
10 diklo mifepriston "8-12 gün kullanılmamalı" CI | WARN
11 diklo aspirin=ASA tek partner | ayrı
12 levet bantlar WARN (günde iki kez) | DOSE_LIMIT 1000/1500/2000
13 levet [80,null) NO_ISSUE (normal satır) | yazma
14 levet probenesid yazılmadı | WARN
15 deksk hypersens ketoprofen, fibratlar (fotoallerji) | çıkar
16 deksk mifepriston CI | WARN
17 deksk kinolon (hayvan verisi) WARN | yazma
18 deksk COX-2 seçici + NSAİİ'ler iki partner; "yüksek doz silikatlar" aynen
# opus-4 (5/5; aripi 159, sipro 125, pregab 58, paras 73, spiro 132)
1 spiro SCr [4,null) CI measure SCr | GFR [null,30) CI (sözel "ciddi")
2 spiro K >5 mEq/L lab yazılmadı | K [5,null) CI (1 mEq=1 mmol)
3 spiro §4.3 "şiddetli hiperkalemiye neden olabilir" 8 partner WARN | CI
4 spiro ACE "düzenli kullanılmamalı" WARN | CI
5 spiro lityum "genellikle verilmemeli" WARN | CI
6 spiro oral K takviyesi → potasyum sağlayıcılara katıldı WARN | ayrı CI
7 sipro <30 DOSE_LIMIT 500 (24 saatte tek doz) | WARN
8 sipro [61,null) NO_ISSUE "Bkz. Genel doz" | yazma
9 sipro metoklopramid yazılmadı | WARN
10 pregab [60,null) DOSE_LIMIT 600 | NO_ISSUE
11 pregab anti-spastik WARN | hasta durumu
12 pregab "opioidler" (eylem cümlesi) | ilk yazım "opioid analjezikler"
13 paras max 4000 | null (kilo)
14 paras CrCl ≤30 → [null,31) WARN | upper 30
15 paras probenesid/antikoagülan DOSE_LIMIT; salisilat DOSE_LIMIT | WARN
16 aripi serotonin sendromu 4 partner WARN | yazma
17 aripi zayıf CYP3A4/2D6: yalnız diltiazem, essitalopram | sınıf
18 aripi karbamazepin/CYP3A4 indükleyici "doz iki katına" DOSE_LIMIT | WARN (DOSE_LIMIT üst sınır anlamı)
# opus-2 (6/6; asetil 64, memant 68, metop 150, seftr 78, metot 206, ketia 123)
1 asetil 6 antibiyotik sınıfı "eş zamanlı kullanılmamalı, gerekirse 2 saat ara" WARN | CI
2 memant [30,50) DOSE_LIMIT 10 (titre 20) | 20
3 memant antispazmodik/dantrolen/baklofen "doz ayarlaması gerektirebilir" DOSE_LIMIT | WARN
4 memant fenitoin vaka raporu yazılmadı | WARN
5 metop [null,30) WARN (ileri; §4.2 derecesiz ayar gerekmez) | bant yok
6 metop verapamil IV "yapılmamalı" CI | WARN (oral)
7 metop "doz ayarlanması gerekebilir" başlığı altı 11 madde DOSE_LIMIT | WARN
8 metop antiaritmik sınıf I/disopiramid koşullu CI | DOSE_LIMIT
9 metop beta2 stimulan "doz arttırılması gerekebilir" DOSE_LIMIT | WARN/yazma
10 metop dijital preparatları (WARN) + dijital glikozidler (DOSE_LIMIT) iki partner | tek
11 seftr yalnız <10 DOSE_LIMIT 2000 | +[10,null) NO_ISSUE
12 seftr max null (endikasyon) | 4000
13 seftr IV kalsiyum CI | WARN
14 seftr Ringer/Hartmann CI | yazma (çözücü)
15 seftr geçimsizlik (amsakrin, vankomisin...) yazılmadı | WARN
16 metot [60,null) NO_ISSUE "%100" | yok
17 metot lab TBil 85.5 µmol/L CI | (birim)
18 metot vitamin/folik/folinik WARN | tartışmalı
19 metot merkaptopurin DOSE_LIMIT | WARN
20 ketia enzim indükleyici "yarar riskten fazlaysa" WARN | CI
21 ketia lityum/valproat WARN | yazma
22 ketia QT/elektrolit ifadesi kırpıldı
23 ketia antidepresan intihar yazılmadı | WARN
Sapma: metot "immün modüle edici" (ilk yazım değil), ketia "Valproat" (ilk yazım değil); çekim ekleri düşürüldü (K147-3'e aykırı olabilir).
# opus-5 (5/5; risper 231, monte 42, varfa 190, klari 223, ibu 150)
1 risper CYP2D6/3A4 inh "doz tekrar değerlendirilmeli" DOSE_LIMIT | WARN
2 risper fenotiyazin/beta bloker PK, aktif fraksiyon etkilenmez WARN | yazma
3 risper antihipertansif hipotansiyon WARN | yazma; nicelik sözcükleri ("bazı", "diğer") atıldı
4 risper max null | 16
5 varfa max 10 (idame üst uç) | null
6 varfa 288 partner; ilk yazım hatalı ("tradozon"...); parantezli eş adlar ayrı
7 klari CrCl<30 WARN | DOSE_LIMIT 500/250
8 klari "doz ayarlaması gerekli olabilir / düşünülmeli" DOSE_LIMIT (CYP3A listesi) | WARN
9 klari oral midazolam CI + midazolam DOSE_LIMIT; CYP3A statinler CI, statinler WARN
10 ibu "doz ayarı gerekebilir" başlığı belge sonuna dek → 18 DOSE_LIMIT | her madde kendi cümlesi
11 ibu tiklopidin CI | WARN
12 ibu max 2400 (pediatrik şurup) | null
13 ibu mifepriston yazılmadı | WARN
# opus-3 (6/6; atorva 385, rosuva 244, gaba 80, amoks 82, sefdi 57, kolsi 106)
atorva: transaminaz→ALT+AST [3,null) CI; CK [10,null) CI (alt 5); güçlü CYP3A4 16 partner "maks doz düşürülmesi önerilir" DOSE_LIMIT; orta CYP3A4 DOSE_LIMIT; gemfibrozil/fenofibrat/boseprevir "daha düşük başlama dozu" DOSE_LIMIT; nelfinavir DOSE_LIMIT; telaprevir WARN; "Özel öneri yoktur" satırları yazılmadı
rosuva: CrCl [30,60) WARN ("40 mg kontrendike") conflicts; fibrat "40 mg ile kontrendike" DOSE_LIMIT | CI; gebelik WARN | CI; Tablo 2× artış "dozları ayarlanmalı" DOSE_LIMIT; CK [5,null) CI; max 40
gaba: bant üst uçları 1800/900/600/300; ≥80 yazılmadı; dipnot conflicts
amoks: GFR 10-30 "günde iki kez maks 500" WARN | DOSE_LIMIT 1000; hypersens beta-laktam+sefalosporin+karbapenem+monobaktam; antikoagülan "ayarlanması gerekebilir" DOSE_LIMIT; OKS yazılmadı
sefdi: [30,null) NO_ISSUE (≥ kayıp); probenesid+demir WARN
kolsi: [10,51) DOSE_LIMIT 3 (akut) | 0,5; gebelik CI (conflicts §4.6); orta CYP3A4 yalnız §4.2 yazılmadı
REVIEW İŞARETİ: metoprolol klonidin 'günler önce son verilmelidir' kendi eylem fiili var → K155-2 başlıktan DOSE_LIMIT almamalı. opus-2 K155: metot ≥60 silindi, metop 3 madde DOSE_LIMIT.
K155 opus-1: dapa bantlar silindi (normal satır), measure null; metfo OKT 14 DOSE_LIMIT, 60-89 silindi. opus-6: olanz karbamazepin DOSE_LIMIT, diklo antidiyabetik DOSE_LIMIT, levet ≥80 silindi. ONAY TURUNDA ÖNE ÇIKAR: dapa böbrek bandı yok (GFR<25 başlanmaz).
K155 opus-4: sipro >60 NO_ISSUE silindi; pregab 600 bandı silindi + YENİ 'hipoglisemik ilaçlar' DOSE_LIMIT (REVIEW: hasta durumu/kilo, K140-4?); spiro digoksin DOSE_LIMIT.
K155 opus-5: ibu 6 satır DOSE_LIMIT→WARN (kendi fiil), klari değişmedi; diğerleri 0.
K155 opus-3: atorva 2 satır DOSE_LIMIT; rosuva tikagrelor WARN, 6 tablo satırı + OKS DOSE_LIMIT (REVIEW: 'yükseltilirse dikkatli' rosuva kendi dozu; OKS 'dikkate alınmalı' doz fiili mi? geniş yorum).
