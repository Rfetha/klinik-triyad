# K166 d partisi · okuyucu 2 · UÇ durumları

Dilim: paket dizini 9-17 (rokuronyum, seftibuten, teriflunomid, tigesiklin, tirzepatid, adenozin, adrenalin, alfa lipoik asit, baklofen). Bütün belgelerde `validate` çıkışı 0. Mükerrer yok: ATC ile `rules/kub/onayli/` (249 etken) karşılaştırıldı, hiçbir ATC çakışmadı. Teriflunomid (L04AK02) tabandaki leflunomidin (L04AK01) aktif metabolitidir; ATC farklı olduğu için mükerrer sayılmadı.

Her UÇ'ta uygulanan seçenek, güvenli taraftaki seçenektir; ayrıntısı belgenin `.notes.json` dosyasında yazılı.

## UÇ 1 · rokuronyum_53d8ab8238a65afd · interactions (antikolinesteraz inhibitörleri)

- Alıntı (§4.5 s.6, halojenize uçucu anestetik maddesinin içinde): "Antikolinesteraz inhibitörleri ile bloğun geri dönmesi engellenebilir."
- a: `Antikolinesteraz inhibitörleri` WARN ("etkisi değişebilir", eylemsiz etki cümlesi).
- b: yazma (uygulanan). §4.4 asetilkolinesteraz inhibitörlerini geri döndürücü ajan olarak öneriyor (K169-3'e benzer). Cümle de rokuronyum ile antikolinesteraz arasındaki bir etkileşimi değil, uçucu anestetik varlığında geri döndürmenin zayıflamasını anlatıyor.
- Neden çözülmüyor: K169-3 yalnız "yasak yerine önerilen ilaç" için konuşuyor. Burada yasak yok, öneri §4.4'te geçiyor, etki cümlesi ise §4.5'te. K140-6 (eylemsiz etki → WARN) ile K169-3 aynı yere düşüyor.

## UÇ 2 · teriflunomid_731ec2087b26af0c · bands (diyaliz koşullu kontrendikasyon)

- Alıntı (§4.2 s.2): "Hafif, orta veya şiddetli böbrek yetmezliğine sahip olup diyalize girmeyen hastalar için doz ayarlaması gerekli değildir."
- Alıntı (§4.3 s.2): "− Bu hasta grubundaki klinik deneyim yetersiz olduğundan şiddetli böbrek yetmezliği olup diyalize giren hastalarda"
- a: [null,30) CONTRAINDICATED + [30,90) NO_ISSUE (uygulanan). Aynı sözel dereceye iki hüküm düşüyor; §5 öncelik kuralıyla (K37) ağır olan alındı.
- b: [null,90) NO_ISSUE; diyaliz kontrendikasyonu yalnız notta kalır.
- c: [30,90) NO_ISSUE; [null,30) yazılmaz.
- Neden çözülmüyor: hükmü ayıran tek şey diyaliz koşulu, kural kodu bu koşulu ifade edemiyor. P18 kural 10 (koşullu kontrendikasyon) karara bağlanmadı. a seçeneği, diyalize girmeyen şiddetli böbrek yetmezliğinde belgenin "doz ayarı gerekmez" hükmünü bastırıyor.

## UÇ 3 · teriflunomid_731ec2087b26af0c · lab (karaciğer enzimleri > 3 × NÜL)

- Alıntı (§4.4 s.3): "Artan karaciğer enzimleri (NÜL’nin 3 katından fazla) doğrulandığı takdirde teriflunomid tedavisinin kesilmesi düşünülmelidir."
- a: ALT [3,null) `uln_multiple` CONTRAINDICATED (D5 "kes" + eşik; leflunomid onaylı emsali ALT [3,null) CI).
- b: ALT [3,null) WARN ("kesilmesi düşünülmelidir" koşullu).
- c: yazma (uygulanan).
- Neden çözülmüyor: ölçü "karaciğer enzimleri" olarak geçiyor. ALT'ye çevirmek aynı bölümde izlenen ALT/SGPT'den yapılan bir çıkarım, alıntı ALT adını taşımıyor. Eylem de koşullu ("düşünülmelidir"); K155-1 yalnız etkileşim dozu için, D5 ise kesin "durdurulmalı" için.

## UÇ 4 · teriflunomid_731ec2087b26af0c · interactions (hepatotoksik ilaçlar ve alkol risk listesi)

- Alıntı (§4.4 s.3): "Teriflunomid ile karaciğer enzim artışı ve DILI riski, önceden karaciğer bozukluğu olan hastalarda, diğer hepatotoksik ilaçlarla eş zamanlı tedavide ve/veya önemli miktarlarda alkol tüketiminde daha yüksek olabilir. Dolayısıyla hastalar karaciğer hasarının belirtileri ve semptomları açısından yakından izlenmelidir."
- a: `diğer hepatotoksik ilaçlar` WARN + `alkol` WARN (K156-1: alkol eylemle geçiyor; leflunomid onaylı emsalinde de iki satır var).
- b: yazma (uygulanan; K141-10 / K156-2: hasta koşuluyla aynı risk faktörü listesi).
- Neden çözülmüyor: K156-1 (alkol eylemle geçerse partner olur) ile K156-2 (hasta koşulu listesi içindeki madde satır olmaz) aynı cümlede çakışıyor.

## UÇ 5 · adrenalin_57ceaf7058757e04 · interactions[2] (fenotiyazinler)

- Alıntı (§4.3 s.4): "... fenotiyazinlerin neden olduğu dolaşım kollapsı veya hipertansiyonu önlemek amacıyla kullanımda kontrendikedir."
- Alıntı (§4.5 s.7): "Adrenalin, fenotiyazinlerin neden olduğu dolaşım kollapsı veya hipotansiyonu önlemek için kullanılmamalıdır"
- a: CONTRAINDICATED ("kontrendikedir" koşulsuz fiil).
- b: WARN (uygulanan). Yasak fenotiyazin alan her hastaya değil, fenotiyazine bağlı hipotansiyonun adrenalinle tedavisine yönelik; bu da amaç/hasta koşuluyla nitelenmiş bir yasak (K156-4).
- Neden çözülmüyor: K156-4 ve K157-1 koşulu hasta durumu, doz, yol ve zaman olarak sayıyor; "kullanım amacı" koşulu açıkça sayılmıyor.
