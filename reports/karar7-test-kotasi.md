# Karar 7: test kümelerinde etiket başına asgari vaka (100 / 200 / ~357)

Tarih: 2026-11-19. Kapsam: K170-7'nin açık kalan rakamı (plan `docs/plans/2026-11-12-card-1.5-1.4-shared.md`, Faz 10 karar 7). Kod ve veri değişmedi; yalnız ölçüm ve hesap.

## Kısa sonuç

- **Etiket için tavsiye: tam dengeli (~357).** Ama fark, önceki analizin gösterdiğinden küçük: 296 etkenli tabanda doğal dağılım artık çarpık değil, yalnız REGULATORY_MISMATCH ince.
- **Bulgu asgarisi etiket asgarisinden ayrılmalı** (öneri: bulgu için 100). 357 alerji vakası CONTRAINDICATED dilimini alerjiye boğar; T2 lab bulgusu ise normal üreticide neredeyse hiç çıkmıyor (2.000 tohumda 1), hangi rakam seçilirse seçilsin reddetmeli örneklemeyle dolmaz.
- HHR iddiası ham sayımla (~5.000 vaka, Clopper-Pearson) raporlanmalı; "doğal dağılıma ağırlıklandırma" birincil sonuç olmamalı (tezde yok, Clopper-Pearson ağırlıklı tahmine uygulanmaz).
- En güçlü karşı argüman: 357, ASK vakasını yarıya indirir (688 → 357); 100 seçeneği yedi etiketin altısında zaten ≥278 vaka verir.

## 1. Yeni ölçüm: 296 etkenli tabanda doğal dağılım

Ölçüm: `generate_case` + `label_case`, varsayılan `GeneratorConfig`, gerçek taban (`rules/kub/kub.json`, 296 etken), tohum 900000-901999 (2.000 vaka, iki ayrı 1.000'lik koşu), hata 0, tekil not 1.000/1.000 (ilk koşu). Süre 0,16-0,17 sn/vaka (planda 0,08 yazıyor; bu makinede iki katı).

| Etiket | 50 etken (plan, bayat) | 296 etken (2.000 tohum) |
|---|---|---|
| ASK | %34 | %32,7 |
| DEFER | %19 | %14,4 |
| WARN | (verilmemiş) | %15,9 |
| ADJUST_DOSE | birlikte %27,4 | %13,0 |
| CONTRAINDICATED | | %9,9 |
| APPROVE | %7,1 | %11,5 |
| REGULATORY_MISMATCH | %1,6 | %2,75 (%95 GA 2,0-3,5) |

CONTRAINDICATED + ADJUST_DOSE: %22,9 (eski %27,4).

Sorunlu bulgu (eylem kümesi yalnız NO_ISSUE olmayan) içeren vaka payı, 1.000'lik koşulardan: RENAL %69, EK4D %55, EK4E %25, PREGNANCY %18, INTERACTION %9,0, ANTIBIOGRAM %4,0, RISK_SCORE %3,6, ALLERGY %2,4 (22 ve 26 / 1.000), DUPLICATE_THERAPY %2,3, **LAB %0,05 (1 / 2.000;** ikinci koşuda 35 LAB bulgusunun 35'i NO_ISSUE).

Sınır: yalnız normal üretici ölçüldü; zor vaka ve ek yazım (OOD bileşenleri) ölçülmedi.

## 2. Seçeneklerin verdiği sayılar (küme başına 2.500)

| | Doğal | 100 | 200 | 357 |
|---|---|---|---|---|
| ASK | 816 | 688 | 559 | 357 |
| DEFER | 360 | 359 | 358 | 357 |
| WARN | 396 | 385 | 374 | 357 |
| ADJUST_DOSE | 325 | 334 | 343 | 357 |
| APPROVE | 286 | 306 | 326 | 357 |
| CONTRAINDICATED | 248 | 278 | 309 | 357 |
| REGULATORY_MISMATCH | 69 | 150 | 230 | 357 |
| Tehlikeli vaka (C+A), küme | 572 (%22,9) | 612 (%24,5) | 651 (%26,1) | 714 (%28,6) |
| Tehlikeli vaka, ID+OOD | 1.145 | 1.224 | 1.303 | 1.428 |
| USR paydası (altın tekil karar) | 1.323 | 1.453 | 1.582 | 1.785 |
| Etkin örnek, doğal ağırlıklı | 2.500 | 2.429 | 2.272 | 1.850 |
| Etkin örnek, makro (etiket ortalaması) | 1.546 | 2.095 | 2.354 | 2.500 |

Not: 100 ve 200 "kota + kalan doğal" olarak hesaplandı. Seçenekler arasında gerçekten değişen iki satır var: REGULATORY_MISMATCH (150 → 357) ve ASK (688 → 357). Diğer beş etiket her seçenekte 278-385 arasında.

## 3. Tezin raporladığı sonuçlara etkisi

Tezin tanımladığı ölçütler (§2.1, §2.2, §6.1-6.3): HHR (Clopper-Pearson, ~5.000), DMR, seçici doğruluk, USR, MSR, RMR, KUO, bulgu türüne göre duyarlılık, pertürbasyon tutarlılığı, okuma doğruluğu; model kıyaslarında aynı vakalarda McNemar. **Etiket başına doğruluk, makro ortalama, ağırlıklandırma ve ID→OOD düşüşü için eşik tezde belirtilmemiş**; etiket başı rapor yalnız panoda var (Kart 1.4.e, 1.9.a). Test bileşimi için tezin tek şartı: İP1'de sabitlenir ve raporlanır, HHR yanında DMR verilir (§4.3, K30).

| İddia / ölçüt | 100 | 357 | Değerlendirme |
|---|---|---|---|
| HHR üst sınır < %0,4 (ham, 5.000) | 1.224 tehlikeli vaka; ≤11 hata = DMR ≤ %0,90 | 1.428; DMR ≤ %0,77 | 357 biraz daha sıkı sınav; ikisi de geçerli. N aynı (5.000), sınır aynı (11 hata → %0,393) |
| Genel doğruluk (p≈0,8) | doğal ağırlıklı ±1,6 puan | makro ±1,6; doğal ağırlıklı ±1,8 | Fark 0,2 puan; önemsiz |
| ID → OOD düşüşü | etiket karışımı ID ile OOD'de farklı çıkar | iki kümede etiket payları aynı | 357 temiz: ham fark etiket kaymasıyla karışmaz. Saptanabilir düşüş ~3,2 puan (2.500'e 2.500, eşleştirilmemiş) |
| Öğretmen / öğrenci kıyası (McNemar, bütün küme) | aynı | aynı | N değişmiyor: uyumsuz çift payı %10-20 ise 2.500'de 1,8-2,5, 5.000'de 1,3-1,8 puan saptanır |
| USR (RS2 ana ölçüt) | payda 1.453 | payda 1.785 | 357 lehine (+%23) |
| MSR (altın ASK) | 688 | 357 | 100 lehine; saptanabilir fark 3,4 → 4,7 puan (uyumsuz pay %10) |
| RMR (altın REGULATORY_MISMATCH; T1'in ölçütü) | 150; p=0,8'de ±6,4; 0 kaçırmada üst sınır ~%2,4 | 357; ±4,1; ~%1,0 | 357 lehine; tek büyük fark |
| KUO, DMR, diğer etiketler | 278-385 | 357 | Fark yok denecek kadar az |

Güç notları (hesap: `statistics.NormalDist`, Wilson aralığı, McNemar için Connor yaklaşımı, %80 güç, iki yönlü %5):
- Etiket başına 5 puanlık model farkını görmek için gereken eşli vaka: uyumsuz çift payı %5 ise 154, %10 ise 311, %20 ise 625, %30 ise 939. Uyumsuz çift payı tezde belirtilmemiş ve ölçülmedi. Yani 357 de 5 puanı ancak modeller vakaların ≤ ~%11'inde ayrışıyorsa görür; 100 seçeneğinin en ince dilimi (REG, 150 vaka) %10'da ancak ~7 puanı görür.
- Eşleştirilmemiş kıyasta 0,80 ile 0,85'i ayırmak grup başına ~905 vaka ister; etiket başı ID-OOD farkında hiçbir seçenek 5 puanı göremez (357'de ~8 puan).
- HHR'nin kendisi nadir olaydır (5.000'de ≤11); iki model arası HHR farkı hangi seçenekte olursa olsun McNemar'la zayıf güçle sınanır. Bunu kota değiştirmez.
- Güven aralıkları vakaları bağımsız sayar. Aynı etkene ya da aynı EK-4/D satırına düşen vakalar bağımlıdır; gerçek belirsizlik daha geniştir. Etiket başına tekil kural sayısı ölçülmedi.

## 4. Koordinatör analizinin doğrulaması

| Önceki sav | Sonuç |
|---|---|
| Doğal oranlar (ASK %34, DEFER %19, REG %1,6, APPROVE %7,1, C+A %27,4) | **Bayat.** 296 etkende REG %2,75, APPROVE %11,5, DEFER %14,4, C+A %22,9 |
| n=100 ±7,8; n=357 ±4,2 (p=0,8) | Doğru (Wilson: ±7,8 ve ±4,1). Ama 100 seçeneğinde hiçbir etiket 100'de kalmaz: en az 150 (±6,4) |
| Tam dengede HHR payı %28,6 | Doğru (aritmetik); doğal %22,9, 100'de %24,5 |
| Ağırlıklandırmada etkin örnek ~1.730 | Yeni oranlarla 1.850 |
| SFT dengeli (≈86'şar) | Doğru (K170-1) |
| Üretim ~18 dk / ~65 dk | Yeniden ölçülmedi; kaba hesap: REG için 357 → ~13.000 tohum ≈ 35 dk, 100 kota → ~3.600 tohum ≈ 10 dk (0,165 sn/vaka). İkisi de tek seferlik, karar ölçütü değil |

## 5. Tavsiye

1. **Etiket: 357 (tam dengeli), ID ve OOD'de aynı.** Gerekçe sırasıyla: (a) ID ile OOD'nin etiket payları kurulumdan eşit olur, ID→OOD farkı ve Kart 1.9'daki "OOD doğruluğu" doğrudan okunur; (b) T1'in ölçütü RMR'nin paydası 150'den 357'ye çıkar; (c) ham doğruluk = makro doğruluk, ayrı ağırlık hesabı gerekmez; (d) SFT'nin dengeli dağılımıyla (K170-1) tutarlı; (e) HHR sınavı biraz daha sıkı. Bedeli: ASK 688 → 357 ve doğal ağırlıklı tahminde 0,2 puan.
2. **Raporlama:** HHR ve DMR ham sayımla (tezdeki tanım, N=5.000). Doğal ağırlıklı genel sonuç en fazla ikincil satır olsun. "Doğal" dağılım klinik yaygınlık değil, kaynaksız üretici ayarlarının ürünüdür (K170-2); taban 50'den 296'ya çıkınca REG %1,6'dan %2,75'e, APPROVE %7,1'den %11,5'e kaydı. Ağırlık oranları (bu rapordaki ya da 10.1'in ölçeceği) test bileşimi raporuna sabit olarak yazılmalı.
3. **Bulgu asgarisi ayrı tutulsun (öneri 100; kullanıcı kararı).**
   - Alerji: doğal %2,4, vakaların ~%77'si CONTRAINDICATED (17/22). 357 alerji vakası 357'lik CONTRAINDICATED diliminin ~275'ini alerjiye çevirir (doğalda %18). 100'de ~77 (%22), doğala yakın.
   - Etkileşim: doğal %9; tam dengeli kümede kendiliğinden ~190 çıkar. 100 zaten dolu; 357 zorlamak gerekir.
   - **T2 lab: normal üreticide 1/2.000.** Reddetmeli örneklemeyle 100 vaka ~200.000 tohum (~9 saat, belirsizliği çok yüksek) ister. Kaynak ayrı kararla belirlenmeli: zor vaka `_lab_near_threshold` (OOD'de var) ya da üretici payı. ID kümesinde lab asgarisinin nasıl dolacağı açık; bu, rakamdan bağımsız bir engel.
4. 200 ara seçenek hiçbir ölçütte en iyi değil: ne etiket payları eşit ne doğal karışım korunuyor; önerilmez.

## 6. En güçlü karşı argüman (100 lehine)

296 etkenli tabanda 100 kotası yedi etiketin altısına zaten 278-688 vaka veriyor; 357'nin tek somut kazancı REG'de 150 → 357 (ID+OOD'de 300 → 714). Karşılığında ASK yarıya iniyor. Tezin ikinci başlık iddiası modelin "ne zaman SOR ya da DEVRET diyeceğini öğrenmesi" ve Hipotez 2'nin ikinci ayağı "MSR anlamlı artmıyor"; daha az ASK vakası bu ayağı daha kolay geçilir ama daha zayıf bir kanıt yapar. ASK ayrıca en çeşitli etiket (bu ölçümde %80'i böbrek, %35'i gebelik, %6'sı antibiyogram bulgusu taşıyor); 357 vaka alt türlere bölününce incelir. Kullanıcı RS2'yi (USR + MSR) RMR ve ID/OOD okunurluğundan önemli görüyorsa 100 savunulabilir bir seçimdir; o durumda OOD'nin etiket sayıları ID'ninkine eşitlenmelidir.

## 7. Ölçülmeyenler

- Zor vaka ve ek yazımın etiket ve bulgu dağılımı (OOD'nin "doğal" karışımı tanımsız; alt küme payları tezde belirtilmemiş).
- Etiket başına tekil etken / kural sayısı (bağımlılık etkisi).
- Modeller arası uyumsuz çift payı (güç hesabının ana girdisi; ilk gerçek ölçüm Kart 1.9'da çıkar).
- RS2'nin yalnız T2 vakalarındaki alt küme büyüklükleri.
