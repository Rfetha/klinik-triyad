# K166a okuyucu 2 uç durumları

Dilim: `_packets.json` indeks 9-17 (azitromisin, butamirat, levodropropizin, gemsitabin, mirtazapin, okzaliplatin, oseltamivir, apiksaban, famotidin).

## UÇ 1 · levodropropizin_9cdb1cf581485b6e · `hypersensitivity[0]`
- a) `levodropropizin` (uygulandı): §4.3 etken adı vermeden ilacın kendisine aşırı duyarlılık diyor; K140-1 benzeşimi.
- b) `[]`: K140-1 yalnız "etkin madde(ye)" kalıbını sayıyor, "İlaca karşı" kalıbını saymıyor.
- Alıntı (§4.3 s.2): "İlaca karşı bilinen veya şüphelenilen aşırı duyarlılık vakalarında, gebelik ve emzirme dönemlerinde, ... kontrendikedir."
- Neden çözülmüyor: K140-1 "etkin madde" der, "ilaç/ürün" demez; benzeşimin geçip geçmediği karar ister.

## UÇ 2 · famotidin_92ebd091be89b525 · `interactions` (yalnız PK satırları)
- a) Somut emilim/PK cümleleri WARN yazılır (uygulandı): atazanavir, itrakonazol, Rilpivirin, Siyanokobalamin, Tirozin kinaz inhibitörleri, ulipristal, kalsiyum karbonat.
- b) §4.5'in açılış cümlesi bütün bölüm için "klinik önem yok" der; yalnız PK satırları düşer (K142-14), eylemli satırlar (Probenesid kaçınılmalı; Ketokonazol, Antasitler, Sukralfat zaman aralığı) kalır.
- Alıntı (§4.5 s.4): "Klinik önemi olan bir ilaç etkileşimi saptanmamıştır."
- Neden çözülmüyor: K142-14 "aynı pasajda" der; bölüm açılışındaki genel cümlenin aşağıdaki ayrı alt paragrafları kapsayıp kapsamadığı tanımlı değil.

## UÇ 3 · mirtazapin_b5495d44c24e45a9 · `interactions` fenitoin ve ketokonazol
- a) `WARN` (uygulandı): kendi cümleleri yalnız PK; doz cümleleri bu iki etkeni adıyla saymıyor, sınıf etkene açılmaz (K35).
- b) `DOSE_LIMIT`: belge fenitoini "CYP3A4 indükleyicileri olan karbamazepin ve fenitoin", ketokonazolü "Güçlü bir CYP3A4 inhibitörü olan ketokonazol" diye kendisi sınıflıyor; doz cümleleri "diğer hepatik metabolizma indükleyicileri" / "güçlü CYP3A4 inhibitörleri, ... azol antifungaller" sınıflarını DOSE_LIMIT veriyor; "Bu ilaçlar ile tedavi kesildiğinde, mirtazapin dozunun azaltılması gerekebilir."
- Alıntı (§4.5 s.6): "Karbamazepin ya da diğer hepatik metabolizma indükleyicileri (rifampisin gibi) mirtazapin tedavisine eklendiğinde, mirtazapin dozunun artırılması gerekebilir." / "Dikkatli olunmalı ve güçlü CYP3A4 inhibitörleri, HIV proteaz inhibitörleri, azol antifungaller, eritromisin, simetidin veya nefazodon ile mirtazapin eş zamanlı kullanıldığında doz azaltılmalıdır."
- Neden çözülmüyor: K156-7 yalnız eylem cümlesinden SONRA gelen fiilsiz listeyi kapsar; burada PK cümlesi doz cümlesinden önce ve etkeni belgenin kendisi sınıfa bağlıyor.

## UÇ 4 · azitromisin-dihidrat_f70d5232c08cc113 · `interactions[7]` Zidovudin
- a) `WARN` (uygulandı): fosforlanmış zidovudin artışı, eylemsiz PK (K140-6).
- b) Yazılmaz: etki "hastalar için faydalı olabilir" diye sunuluyor, klinik önemi açık değil.
- Alıntı (§4.5 s.5): "Ancak azitromisin kullanımı, periferik kandaki mononükleer eritrositlerde klinik olarak aktif metabolit olan fosforlanmış zidovudin konsantrasyonlarını arttırmıştır. Bu sonucun klinik önemi açık olmamakla beraber, hastalar için faydalı olabilir."
- Neden çözülmüyor: K142-14/K156-5 dışlamaları "klinik önem yok / beklenmez / ihtimali yok" der; "açık değil + faydalı olabilir" bu listede yok.

## UÇ 5 · okzaliplatin_10ab5a7fabaa6ff4 · `interactions[2]` nefrotoksik ilaçlar
- a) `WARN` (uygulandı): "klirensini azaltabilir" PK değişikliği bildiriyor (K140-6).
- b) Yazılmaz: değişiklik kuramsal ve "bu konuda yapılmış bir çalışma yoktur" (K146 D19 'değerlendirilmemiştir / in vivo test edilmemiştir').
- Alıntı (§4.5 s.7): "Platin bileşikleri esas itibariyle böbreklerden elimine edildiğinden, PLOXAL-S’in nefrotoksik ilaçlarla aynı anda kullanımı klirensini azaltabilir. Bununla birlikte, bu konuda yapılmış bir çalışma yoktur."
- Neden çözülmüyor: D19 "PK değişikliği bildirmeyen" cümleyi dışlar; bu cümle kuramsal bir değişiklik bildiriyor ama çalışma olmadığını da söylüyor.

## UÇ 6 · okzaliplatin_10ab5a7fabaa6ff4 · `interactions[3]` 5-fluorourasil
- a) `WARN` (uygulandı): 130 mg/m2'de 5-FU plazma konsantrasyonu ~%20 artış, eylemsiz PK (K140-6).
- b) Yazılmaz: 5-FU endikasyonun zorunlu kombinasyon eşi (§4.1 "5-fluorourasil (5-FU) ve folinik asit (FA) ile kombinasyon halinde ... endikedir"); 85 mg/m2'de değişim yok; her reçete WARN alır.
- Alıntı (§4.5 s.7): "3 haftada bir, 130 mg/m2’lik PLOXAL-S dozu verilen hastalarda, 5-FU plazma konsantrasyonları yaklaşık % 20 düzeyinde artmıştır."
- Neden çözülmüyor: K'lar endike kombinasyon eşinin etkileşim partneri olup olmayacağını söylemiyor.
