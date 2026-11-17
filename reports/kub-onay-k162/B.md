# K162 ön-dolum onay kararları: B grubu (paket 17..33, 17 belge)

Karar ajanı: opus-karar-B (K148 yolu; K153, K162). Kurallar: `src/rxlab/parsers/prompts/kub_extract.md`, `docs/decisions.md` K140-K143, K146, K149-2, K155-K158, K163; emsal `reports/kub-onay-k153/A.md`.
Girdiler: `review-B.md` (sonnet inceleme; ajan bağlam kaybetti, Minor listesi eksik olabilir), okuyucu UÇ kayıtları opus-k162-2 (UÇ-10 budesonid), opus-k162-3 (paket 18..25, UÇ1-9), opus-k162-4 (paket 26..33, UÇ-1..6).
Karar türleri: **ONAY** (taslak kalır, bulgu reddedildi) · **DÜZELT** (taslak kuralla değiştirildi) · **UÇ** (kurallar çözmüyor, yazara gider; taslakta güvenli seçenek bırakıldı).
Her madde için KÜB metni (`text_path`) okundu. Review'un tam incelemediği 17-20, 23, 25 ve 28. paketler §4.2-4.6 üzerinden ikinci kez tarandı (K156 hasta koşulu maddeleri, koşullu yasak WARN, eş ad, `normal_max`, gebelikte en ağır hüküm). Tarama 30-33. paketlere de uygulandı.

## budesonid_907a2c0fdffc460f

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-2 UÇ-10 | interactions[4] ketokonazol | CONTRAINDICATED → **ONAY** | — | s.6 "tavsiyeleri için yeterli veri olmadığı için kombinasyon yapılmamalıdır." Koşulsuz "yapılmamalıdır" (K131); veri yokluğu gerekçedir, koşul değildir (K149-2). Alıntı tek sayfa kuralıyla s.6 kısmı; partner adı s.5'te. §4.4 "kaçınılmalıdır" WARN, K141-12 ile ağır olan kalır. |

İkinci tarama: bulgu yok. Canlı aşılar WARN doğru: §4.4 "Kronik glukokortikosteroid kullanan bireylere canlı aşılar yapılmamalıdır" yasağı kronik kullanım koşuluyla daraltıyor (K156-4, K157-1).

## flurbiprofen_840c73b07b7960b9

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Minor | interactions[7] antikoagülanlar / [2] oral antikoagülanlar | iki partner → **ONAY** | — | "Oral antikoagülanlar" sınıfın alt kümesidir, eş adı değildir. K141-12 "Sınıf ile üyesi ayrı partnerdir"; K156-6 aynı sınıfın eş adlarını birleştirir, sınıf ile alt sınıfı birleştirmez. |
| 2 | okuyucu opus-k162-3 UÇ1 | simetidin, ranitidin | yazılmadı → **ONAY** | — | Pasajın ana fiili "etkilememişlerdir"; "küçük fakat istatistiksel açıdan önemli" artış PK bildirimi aynı pasajda klinik etkisizlikle kapanıyor (K142-14, K156-5). |
| 3 | okuyucu opus-k162-3 UÇ2 | digoksin / glikozidler | digoksin yazılmadı, glikozidler WARN → **ONAY** | — | "digoksinin birlikte kullanılması her iki ilacın da kararlı durum serum konsantrasyonlarını değiştirmemiştir" etken için etkileşim yok (K142-14). Ardından gelen genel "NSAİİ'ler ... glikozidlerin plazma düzeyini artırabilirler" sınıf PK cümlesi WARN (K140-6). Sınıf ile üyesi ayrı partner (K141-12). |

İkinci tarama: bulgu yok.

## paklitaksel_115865206ef995a9

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | interactions[13] antihistaminler | WARN → **DÜZELT** | satır silindi; not `interactions` | §4.4 s.6 Pediyatrik Kullanım "Antihistaminlerin eşzamanlı kullanımı bu etkiyi yoğunlaştırabilir." Madde pediyatrik yüksek doz çalışmasının hasta grubuna bağlı (K156-2). Antihistaminler ayrıca zorunlu ön tedavi ilacıdır. Son indeks olduğu için kaydırma gerekmedi. |
| 2 | okuyucu opus-k162-3 UÇ3 | interactions[1] CYP2C8/CYP3A4 sınıfları | yalnız örnek etkenler → **ONAY** | — | Sınıf ifadesi bozuk ("CYP2C8 veya CYP3A4 substratları,nın inhibitörleri ... ya da indükleyicileri"); düz bir sınıf adı belgede geçmiyor. K147-3 "KÜB'de aynen geçmeyen ad kurulmaz" (K153 ketiapin emsali). Not güncellendi. |
| 3 | ikinci tarama | lab | 3 satır → **DÜZELT** | +4 WARN satırı: ALT [2,10), AST [2,10) (s.3 "2 - < 10 x NÜS ve ≤ 1.5 mg/dL 100 mg/m2"); TBil [1.26,2.01) (s.4 "< 10 x NÜS ve 1.26- 2 x NÜS 135 mg/m2"); TBil [2.01,5) (s.4 "< 10 x NÜS ve 2.01- 5 x NÜS 90 mg/ m2"); hepsi ÜSN katı | Karaciğer tablosunun ara satırları doz azaltımı veriyor ama mg/m2 cinsinden, günlük mg yok. Lab için max_mg_per_day kuralı bantlarla aynı: DOSE_LIMIT yerine WARN (karboplatin ve zoledronik asit bantlarıyla aynı uygulama). Okuyucu ara satırları tümden atlamıştı. Ondalık ölçüde lower = a (K141-9); aralıklar örtüşmez (K141-11). "≤ 1.25 x NÜS 175 mg/m2" normal satırdır (K155-3); 24 saatlik "1.6- 7.5 mg/dL" mg/dL birimli olduğu için yazılmadı. |

## sefotaksim_c01d0381e4b14a53

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-3 UÇ4 | bands | [null,11) WARN; sözel [11,30) yazılmadı → **ONAY** | — | §4.4 s.5 "Ciddi renal yetmezliği olanlarda doz, kreatinin klirensine göre ayarlanmalıdır" aynı tabloya (Tablo 2 "≤10 mL/dk → Yarım doz") gönderme yapıyor. K143 "Aynı aralık için sayısal bant varsa sayısal bant esastır." |
| 2 | okuyucu opus-k162-3 UÇ5 | interactions[1] kıvrım diüretikleri | WARN → **ONAY** | — | Açık eylem cümlesi "dikkatli olunmalıdır" var. K142-14 istisnası eylemsiz PK bildirimini dışlar; pasaj sonundaki "önerilen dozlarda ... nefrotoksisitede artış beklenmez" eylem cümlesini silmez. |

İkinci tarama: bulgu yok.

## valsartan_5273f5fc3ddfb711

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-3 UÇ6 | üçlü kombinasyonlar | yazılmadı → **ONAY** | — | "bir ADE inhibitörü, bir beta blokörü ve VALCOR'un üçlü kombinasyonu ... önerilmemektedir" ikili çift değildir. Çift tabanı iki ilaçlıdır; ADE-i, ARB ve aliskiren ikili satırları zaten var. |

## ondansetron_7b9c6515971f1d18

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-3 UÇ7 | normal_max_mg_per_day | null → **ONAY** | — | Enjeksiyon KÜB'ünde yalnız tek doz sınırı var ("tek doz IV ondansetron dozu 16 mg'ı aşmamalıdır"). "önerilen maksimum 24 mg/gün insan oral dozu" §4.6 hayvan verisi cümlesinde ve oral form için. K156-8 erişkin pozolojisindeki maksimumu ister. |

## etodolak_cbc6a09aa5671fbf

İkinci tarama (§4.2-4.6): bulgu yok.

## mesalazin_250368e4d150beb0

Review ve okuyucu bulgusu yok; kontrol edildi, ONAY.

## esomeprazol_e87fc562b8b19ea9

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-3 UÇ8 | normal_max_mg_per_day | null → **ONAY** | — | Açık erişkin maksimumu yok. Endikasyona göre değer değişiyor (20 / 40 mg; kanamalı ülserde 80 mg bolus + 8 mg/saat, hesap gerektirir). Bu durumda K140-2 null bırakır. |
| 2 | okuyucu opus-k162-3 UÇ9 | interactions[1] atazanavir | WARN → **ONAY** | — | Ana hüküm "birlikte uygulanması önerilmez" (§4.4 s.6, §4.5 s.7). "zorunlu olduğu durumlarda ... 20 mg esomeprazol dozu aşılmamalıdır" yasağın kaçış koşulundaki doz cümlesidir; K156-3 eylemi değiştirmez. |

İkinci tarama: bulgu yok.

## levotiroksin_012799901fc17853

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important, okuyucu opus-k162-4 UÇ-1 | pregnancy | WARN → **ONAY** (review reddedildi) | — | s.8 §4.6: hipertiroidide antitiroid kombinasyonu "gebelikte verilmez", ayrıca tanı amaçlı "süpresyon testleri ... yapılmamalıdır". K140-8 null'u yalnız izin veren cümleye verir; burada sınırlayıcı hüküm var. K156-11 en ağır hükmü ister; K157-1'e göre hasta koşuluyla daraltılmış yasak WARN olur, CONTRAINDICATED olmaz. |

## moksifloksasin_afdbaacc2da42422

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | review Important | interactions[39] peristaltizmi inhibe eden ilaçlar | WARN → **DÜZELT** | satır silindi; FS ve not indeksleri [40..47] → [39..46] | §4.4 s.8 "Ciddi diyare gelişen hastalarda peristaltizmi inhibe eden ilaçların kullanımı kontrendikedir." Hasta koşuluna bağlı madde (K156-2). K153 levofloksasin emsalinde "bağırsak hareketlerini engelleyen ilaçlar" aynı gerekçeyle yazılmamıştı. |
| 2 | okuyucu opus-k162-4 UÇ-2 | bands[0] | [null,31) NO_ISSUE → **ONAY** | — | s.4 "Böbrek bozukluğu olan hastalarda (kreatinin klerensi ≤ 30 mL/dakika/1,73m2 dahil) ... doz ayarlaması gerekmemektedir." Açık "doz ayarı gerekmez" NO_ISSUE verir (K155-3). Sayı yalnız ≤30 için var; 30 üstüne sayı ya da derece yok, [null,90) bandı kurulamaz. |

## sultamisilin_a754c6ac410ab96a

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-4 UÇ-3 | normal_max_mg_per_day | null → **ONAY** | — | s.1 "tavsiye edilen toplam günlük doz her 12 saatte bir alınan 375 - 750 mg'dır"; s.2 çocukta "(her 12 saatte 375-750 mg)" doz başına okumayı gösteriyor. Günlük değer hesapla çıkar (2 x 750); K140-2 hesap gerektiren değeri null bırakır. 750 yazılsaydı olağan 1500 mg/gün rejimi aşım sayılırdı. |
| 2 | okuyucu opus-k162-4 UÇ-4 | interactions[8] Metotreksat | DOSE_LIMIT → **DÜZELT** | WARN | s.4 "Hastalar yakından izlenmelidir. Kalsiyum folinat dozunun artırılması veya daha uzun dönem boyunca uygulanması gerekebilir." Ana yönerge izlemdir. Doz fiili çiftin iki ilacına değil, üçüncü ilaca (kalsiyum folinat kurtarma) ait. K156-3: K155-1 yalnız doz ayarı ana yönerge olduğunda uygulanır. |
| 3 | ikinci tarama | measure, bands | null, [] → **DÜZELT** | CrCl; [null,31) WARN | §4.2 s.2 "Böbrek yetmezliği:" paragrafı nüfusu "Ciddi renal fonksiyon bozukluğu olan hastalarda (kreatinin klerensi ≤ 30 ml/ dak.)" diye tanımlıyor; aynı paragrafta eylem "Böbrek yetmezliğinde doz aralığı ... uzatılır." Yalnız doz aralığı veriyor, günlük mg yok; bu yüzden WARN (onaylı parasetamol emsali: "≤30 ... en az 6 saatlik ara" [null,31) WARN). Tamsayı "≤30" upper 31 olur. Okuyucu birinci cümleyi eylemsiz PK sayıp bant yazmamıştı. Alıntı paragrafın tamamı, tek sayfa. |

## desloratadi-n_3f012f52d74efc93

Review ve okuyucu bulgusu yok; §4.2-4.6 tarandı, bulgu yok. Bant WARN ("Doz ayarlaması düşünülmelidir" mg vermiyor), measure GFR (K146 D20), alkol WARN (K156-1).

## i-matinib-mesilat_42054e3db5e905bd

Review ve okuyucu bulgusu yok; §4.2-4.6 tarandı, bulgu yok. `normal_max` 800 ("maksimum 800 mg'a", K156-8). Kuvvetli CYP3A4 indükleyicileri eş adlarıyla tek partner (K156-6, K157-2). Gebelikte "kesinlikle gerekli olmadıkça ... kullanılmamalıdır" WARN; belgede "durdurulmalı" hükmü yok.

## karboplatin_36f0ec2b383ef001

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | ikinci tarama | interactions[0] miyelosüpresif maddeler | DOSE_LIMIT (§4.2 s.2) → **DÜZELT** | `miyelosüpresif tedavi şekilleri` WARN, KÜB §4.4, s.3 | Kılavuz §4 interactions etkileşim kaynağı olarak §4.3-4.5'i sayar, §4.2'yi saymaz (K153 B rosuvastatin/tikagrelor emsali). Çift §4.4 s.3'te var: "Enjeksiyonluk karboplatinin diğer miyelosüpresif tedavi şekilleri ile kombinasyon tedavisi, artırıcı etkileri en aza indirmek üzere dozajlar ve zamanlama bakımından çok dikkatli biçimde planlanmalıdır." Ana fiil "planlanmalıdır"; "dozajlar ... bakımından" niteleyicidir (K156-3), sonuç WARN. Partner adı eylem cümlesindeki yazım (K157-2); §4.2 cümlesi nota alındı. |

İkinci tarama, kalan alanlar: bantlar (§4.3 <30 CI, tablo [30,41) ve [41,60) WARN), gebelik CI (K156-11) ve aşılar doğru.

## olmesartan-medoksomil_6ed37d9861e10e07

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-4 UÇ-5 | interactions[0] aliskiren | WARN → **ONAY** | — | §4.3 s.3 "aliskiren içeren ilaçların birlikte kullanımı, diyabetes mellitus veya böbrek yetmezliği (GFR<60 mL/dak/1,73 m2) olan hastalarda kontrendikedir." Hasta koşulu yasağı daraltıyor; K156-4 ve K157-1'e göre WARN. Aynı turdaki valsartan, irbesartan, kandesartan ve ramipril de WARN. |

## zoledroni-k-asi-t-monohi-drat_1d08d3d77876e327

| no | kaynak | alan | mevcut → karar | yeni değer | gerekçe |
|---|---|---|---|---|---|
| 1 | okuyucu opus-k162-4 UÇ-6 | measure | CrCl (SCr bantları yazılmadı) → **ONAY** | — | İki endikasyonun iki ayrı ölçüsü var: kemik metastazında CrCl tablosu, hiperkalsemide SCr ("< 4,5 mg/dL ... doz ayarlaması gerekli değildir"). Kayıt tek ölçü taşıyor. CrCl kuralı ağır eylemli olandır (WARN bantları), SCr kuralı ayar gerekmez diyor; ağır eylem kalır (K141-12 ilkesi). Not güncellendi. |

## UÇ listesi (yazara)

Yok. Bütün okuyucu UÇ'ları ve review bulguları K140-K158 ile K153 emsalleriyle kapandı.

## Sayılar

| belge | ONAY | DÜZELT | UÇ |
|---|---|---|---|
| budesonid | 1 | 0 | 0 |
| flurbiprofen | 3 | 0 | 0 |
| paklitaksel | 1 | 2 | 0 |
| sefotaksim | 2 | 0 | 0 |
| valsartan | 1 | 0 | 0 |
| ondansetron | 1 | 0 | 0 |
| etodolak | 0 | 0 | 0 |
| mesalazin | 0 | 0 | 0 |
| esomeprazol | 2 | 0 | 0 |
| levotiroksin | 1 | 0 | 0 |
| moksifloksasin | 1 | 1 | 0 |
| sultamisilin | 1 | 2 | 0 |
| desloratadin | 0 | 0 | 0 |
| imatinib | 0 | 0 | 0 |
| karboplatin | 0 | 1 | 0 |
| olmesartan | 1 | 0 | 0 |
| zoledronik asit | 1 | 0 | 0 |
| **toplam (22 madde)** | **16** | **6** | **0** |

Değişen dosyalar (`rules/kub/on_dolum_k162/`):
- Değer değişti (`.json` ve `.notes.json`): paklitaksel, moksifloksasin, sultamisilin, karboplatin.
- Yalnız not dosyası (UÇ işaretleri onay gerekçesiyle değiştirildi): sefotaksim, valsartan, ondansetron, esomeprazol, levotiroksin, olmesartan, zoledronik asit.

Doğrulama: 17 belgenin her birinde `uv run python -m rxlab.parsers.kub_extract validate --document <id> --packets rules/kub/on_dolum_k162/_packets.json` çıkış 0 verdi (şemadan geçen 1/1, alıntısı eksik/yanlış alan 0, metinde bulunmayan alıntı 0).

Yazara bilgi (karar dışı): sultamisilin bandı (no 3) yorum içeriyor: eşik PK cümlesinden, eylem aynı paragrafın izleyen cümlesinden alındı. Seçilen WARN güvenli yönde. Bant yazılmazsa CrCl ≤30'da ilaç uyarısız geçer.
