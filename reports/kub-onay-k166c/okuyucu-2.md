# K166 c partisi · okuyucu 2 · uç durumlar

Dilim: paket dizini 9-17 (abirateron, dapoksetin, enalapril, etoposid, feniramidol, ibandronik asit, ketoprofen, klopidogrel, kolistimetat). 9 belgenin hepsi validate'ten geçti. Aşağıdaki 5 durumu K156-K158, K164, K167 ve K168 çözmüyor; her birinde taslakta güvenli seçenek duruyor.

## UÇ-1 · dapoksetin_d57acfee0ed74346 · interactions (tadalafil, sildenafil)

- **a (taslak):** yazılmaz. PK cümleleri "Tadalafil, dapoksetinin farmakokinetiğini etkilememiştir" ve sildenafil için "klinik açıdan anlamlı etkileşimlere neden olması beklenmeyecek" diyor (K142-14).
- **b:** PDE5 inhibitörü sınıfının üyesi olarak CONTRAINDICATED yazılır (K168: belgenin kendi adlandırdığı sınıf üyesi sınıfın eylemini alır).
- **Alıntı (§4.5 s.11):** "ZAYON, ortostatik toleransta olası bir azalmaya yol açabileceğinden, PDE5 inhibitörü kullanan hastalarda kullanılmamalıdır (bkz. Bölüm 4.4). Dapoksetinin (60 mg) farmakokinetiği, tadalafil (20 mg) ve sildenafil (100 mg) ile kombine kullanıldığı tek doz çapraz bir çalışmada değerlendirilmiştir. Tadalafil, dapoksetinin farmakokinetiğini etkilememiştir."
- **Neden çözülmüyor:** Yasak farmakodinamik bir gerekçeye dayanıyor (ortostatik tolerans). "Etkileşim yok" cümlesi yalnız PK için. K168 ile K142-14 aynı adda çakışıyor. Ayrıca aynı paragraf hem "kullanılmamalıdır" hem "dikkatle reçete edilmelidir" diyor. Sınıf satırı "PDE5 inhibitörü" CONTRAINDICATED yazıldı ve `conflicts`'a kaydedildi.

## UÇ-2 · klopidogrel_7c8cc11e4d10b3fd · interactions (lansoprazol)

- **a (taslak):** yazılmaz.
- **b:** WARN. Eylemsiz bir PK azalması bildiriliyor (K140-6).
- **Alıntı (§4.5 s.8):** "Lansoprazol ve pantoprazolün omeprazol ya da esomeprazole göre PLANOR’un antitrombosit aktivitesi üzerindeki etkisi daha azdır." ve "Pantoprazol veya lansoprazol ile, metabolit maruziyetinde daha az düşüş gözlenmiştir."
- **Neden çözülmüyor:** Belge lansoprazolü, kaçınılması istenen omeprazol ve esomeprazolün yerine geçebilecek daha az etkili bir seçenek olarak sunuyor. "Birlikte kullanılabilir" hükmü yalnız pantoprazol için var ("klopidogrel ve pantoprazolün birlikte kullanılabileceğini göstermektedir"). Lansoprazol için ne açık izin ne açık uyarı var.

## UÇ-3 · kolistimetat_680143a8623d8472 · bands

- **a (taslak):** [null,70) WARN. Normal işlev "kreatinin klirensi ≥ 70 mL/dk" (§4.2 s.2) olarak tanımlanıyor ve "Böbrek yetmezliği olan hastalarda günlük dozun azaltılması gerekir" (§4.2 s.3) deniyor.
- **b:** Tablo nokta değerlerden bantlara açılır, maksimum günlük doz (kolistin bazı mg) DOSE_LIMIT olarak yazılır. Örnek: [60,70) 420, [50,60) 367,5, [40,50) 315, [30,40) 262,5, [20,30) 210, ≤10 → [null,11) 157,5. Bu açılımda 11-19 aralığı tanımsız kalıyor.
- **Alıntı (§4.2 s.3, tablo):** "60 9.000.000 IU (300 mg) 12.600.000 IU (420 mg) 12 saatte bir defa 50 7.875.000 IU (262,5 mg) 11.025.000 IU (367,5 mg) ..."
- **Neden çözülmüyor:** Tablo aralık değil, tek tek CrCl değerleri veriyor. Dozlar formülle hesaplanmış ("Toplam günlük doz = Hedeflenen kan konsantrasyonu (mg/L) x [(1,5 x CrCln) + 30]"). Bant sınırını seçmek yorum gerektiriyor; K140-7 ve K141-11 aralık varsayıyor.

## UÇ-4 · kolistimetat_680143a8623d8472 · normal_max_mg_per_day (birim)

- **a (taslak):** 475.
- **b:** null. Belgedeki mg değerleri kolistin baz aktivitesi; etken olan kolistimetat sodyumun mg'ı değil.
- **Alıntı (§4.2 s.2):** "Önerilen maksimum günlük doz 14.250.000 IU (475 mg)’dır." Bileşim (s.1): "4.500.000 IU (150 mg) kolistin bazına eşdeğer 360 mg kolistimetat sodyum".
- **Neden çözülmüyor:** Hangi maddenin mg'ının sayılacağı (baz mı tuz mu) için bir K kararı yok. Reçetede 150 mg / 4,5 MIU flakon yazılırsa a doğru; tuz mg'ı ile yazılırsa değer yaklaşık 2,4 kat şaşar. Aynı soru UÇ-3'teki bant dozları için de geçerli.

## UÇ-5 · kolistimetat_680143a8623d8472 · interactions (makrolidler, azitromisin, klaritromisin, florokinolonlar, norfloksasin, siprofloksasin)

- **a (taslak):** WARN. Hasta koşuluyla nitelenmiş uyarı (K156-4 kıyası).
- **b:** yazılmaz. Uyarı yalnız bir hasta grubuna ait (K156-2 ruhu; K164 naproksen kaydında §4.4 hasta durumu cümlesi satır üretmedi).
- **Alıntı (§4.5 s.6):** "Kolistimetat sodyum ile azitromisin ve klaritromisin gibi makrolidlerin veya norfloksasin ve siprofloksasin gibi florokinolonların birlikte uygulanması miyastenia gravisli hastalarda dikkatli yapılmalıdır"
- **Neden çözülmüyor:** K156-2 yalnız §4.4'teki "X kullanan hastalar" maddelerini kapsıyor. §4.5'teki, bir hastalığa bağlı dikkat cümlesi için karar yok. WARN yazılırsa miyastenisi olmayan hastada da uyarı çıkar.
