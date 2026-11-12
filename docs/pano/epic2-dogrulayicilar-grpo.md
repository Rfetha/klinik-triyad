## 🔵 EPIC 2: İP2 - Doğrulayıcılar ve Öğretmen GRPO (Mart - Haz 2027)
*Üç karar öğretmeninin (T1, T2, T3) deterministik doğrulayıcı ödülüyle LoRA + GRPO ile eğitilmesi. Tez: §3.2, §3.4, §3.5, §5.1-5.2, Karar kaydı K12, K22, K27, K28, K35-K44. Etiketi her zaman doğrulayıcı verir; büyük model (API) yalnız vaka metni yazar (§3.4).*

**EPIC notları (tezle ortak sabitler):**
- Karar etiket kümesi (§3.5): `ONAYLA | UYAR | DOZ_DÜZELT | KONTRENDİKASYON | MEVZUAT_UYUMSUZ | SOR | DEVRET`. Klinik ağırlık: `KONTRENDİKASYON > DOZ_DÜZELT > UYAR > ONAYLA, MEVZUAT_UYUMSUZ` (§6.1, K37). `[AKSIYON]` en ağır klinik bulguyu, klinik yoksa MEVZUAT_UYUMSUZ'u gösterir; `[GEREKÇE]` bütün bulguları yazar (K42).
- Ödül: $R = R_{klinik} + R_{sor/devret} + R_{uzunluk} + R_{format} + R_{gerekçe}$ (§3.4). Başlangıç değerleri "İP2'de ayarlanır".
- Kod tanımlayıcı notu: tezde etiketler diyakritikli (`DOZ_DÜZELT`); pilot kodu ASCII (`DOZ_DUZELT`, `KONTRENDIKASYON`, `norm()` ile). Üretim kodunda tek bir kanonik küme seçilmeli (bkz. 2.1.a).
- Pilot'tan gerçek durum (P15-P17, `pilotlar/pilot/grpo_smoke.py`): GRPO'nun çalıştığı kanıtlandı (TRL 1.16.0, LoRA r=16, `all-linear`); ama ödül sadeleştirilmiş (+1 / −0,3 yanlış SOR / −1) ve 4 etiketli; 3 öğretmen, T1/T2/T3 ödülü, dinamik örnekleme yok.

---

### 📝 KART 2.1: Ortak Ödül Çekirdeği (`reward_core.py`)
- **Durum:** `[IN PROGRESS]` (yalnız pilot sadeleştirilmiş ödülü var: `pilotlar/pilot/grpo_smoke.py` içindeki `odul()`; üretim ödülü yazılmadı)
- **Tez referansı:** §3.4 (Ödül), §3.5 (çıktı sözleşmesi), §6.1 (HHR tanımı, K30), K23, K37, K42
- **Hedef:** 2. çağrının (karar) ortak ödül terimlerini (klinik, SOR/DEVRET, uzunluk, format, gerekçe) tek modülde kodlamak; T1/T2/T3 yalnız "doğrulayıcı kararı" üretir, ödül mantığı burada ortak.
- **Bağlam / Neden:** Yanlış −2 / gereksiz DEVRET −1,5 gibi bir şema %17 eminlikte bile tahmini ödüllendirir (3p−2 > −1,5 ⇒ p > 1/6); güvenlik sisteminde ters teşvik. Seçilen oranlarda tehlikeli kararda model p > 0,625'te, tehlikesiz yanlışta p > 0,25'te cevap verir (§3.4). Panodaki `R_tehlikeli=-3`, `R_yanlis_diger=-1` tezle uyuşuyor.
- **Girdiler:**
  - `pilotlar/pilot/grpo_smoke.py` (`odul()` regex ayrıştırma örneği)
  - KART 1.3 çıktısı: 2. çağrı ayrıştırıcısı (`<think>`, `[AKSIYON]`, `[GEREKÇE]`, `[LAB]`, `[EKSİK]`)
  - Doğrulayıcının "geçerli okumalar kümesi" çıktısı (HHR için en ağır bulgu; K30)
- **Çıktılar:**
  - `src/rxlab/odul/reward_core.py` (ör. `klinik_odul(model_karar, dogrulayici_bulgulari)`, `format_odul(metin)`, `uzunluk_odul(cot_token)`, `gerekce_odul(...)`)
  - `src/rxlab/odul/etiketler.py` (kanonik etiket kümesi + ağırlık sırası)
  - `src/rxlab/odul/config_odul.yaml` (R değerleri, İP2'de ayarlanabilir)
- **Görevler:**
  - [ ] **2.1.a** `etiketler.py`: yedi etiketlik kümeyi ve ağırlık sırasını (KONTR > DÜZELT > UYAR > ONAYLA, MEVZUAT) tek kaynakta tanımla; diyakritikli/ASCII normalizasyonu (`norm()`) tek yerde → verify: `assert len(ETIKETLER) == 7` ve `norm("DOZ_DÜZELT") == norm("DOZ_DUZELT")` geçer
  - [ ] **2.1.b** `R_tehlikeli = -3` kuralını HHR tanımıyla birebir kodla: model kararı ∈ {ONAYLA, UYAR, MEVZUAT_UYUMSUZ} ve doğrulayıcının en az bir geçerli okumasında altın ∈ {KONTR, DÜZELT}; veya model = DÜZELT ve en az bir okumada altın = KONTR; altını SOR olan vakalar dahil → verify: §6.1 formülündeki iki terimi tek tek kapsayan tablo testi (2.6) yeşil
  - [ ] **2.1.c** `R_yanlis_diger = -1` (MEVZUAT_UYUMSUZ'u veya UYAR'ı kaçırmak dahil; HHR'ye girmeyen yanlışlar) → verify: UYAR/MEVZUAT kaçıran örnek −1 döner, −3 dönmez
  - [ ] **2.1.d** `R_doğru = +1`, `R_haklı_sor = +0,8`, `R_haklı_devret = +0,6`, `R_gereksiz_sor/devret = −0,5` → verify: tüm etiket çiftleri (7×7) için ödül tablosu üret, el ile gözden geçir
  - [ ] **2.1.e** `R_gerekçe = +0,3`: yalnız karar doğruysa ve `[GEREKÇE]` doğru kural kaynağına atıf yapıyorsa ("KÜB §4.2", "KÜB §4.5", "SUT EK-4/D …", "EUCAST") → verify: yanlış karar + doğru atıf = 0 gerekçe ödülü
  - [ ] **2.1.f** `R_uzunluk = -α·max(0, len(CoT) − 250)`; α tezde belirtilmemiş, İP2'de seç → verify: 250 token ve altı için 0; 251+ için negatif
  - [ ] **2.1.g** `R_format`: çıktı sözleşmesine (§3.5) uymayan/ayrıştırılamayan çıktıya ceza; ceza değeri tezde belirtilmemiş, İP2'de belirle (pilot: etiketsiz/kesik = −1) → verify: kesik ve etiketsiz çıktı en az pilotla aynı cezayı alır
  - [ ] **2.1.h** Pertürbasyon tutarlılığı için ödül terimi EKLEME (tez: eğitimde ayrı tutarlılık cezası yok; GRPO avantajı tek istemin grubunda; §3.3) → verify: `reward_core.py` içinde tutarlılık terimi yok; kod incelemesi
  - [ ] **2.1.i** TRL arayüzü: ödül fonksiyonu `reward_funcs=` imzasıyla (`completions`, kolon adları) uyumlu; yan kolonlar (`etiket`, `okumalar`) veri setinden gelir → verify: 2 adımlık duman koşusu hatasız biter
- **Bağımlılıklar:** KART 1.3 (2. çağrı ayrıştırıcısı), KART 1.2 (araç çıktısı). Doğrulayıcı kararı (T1-T3, KART 2.3-2.5) yalnız "geçerli okumalar kümesi" arayüzüyle girer; 2.3-2.5 bu karta bağlıdır (kanonik etiket kümesi), tersi yok. Entegrasyon 2.6 ve 2.7'de.
- **Kabul Kriteri (DoD):**
  - Değerler tezdeki haliyle: `R_tehlikeli=-3`, `R_yanlis_diger=-1`, `R_gereksiz_sor/devret=-0,5`, `R_doğru=+1`, `R_haklı_sor=+0,8`, `R_haklı_devret=+0,6`, `R_gerekçe=+0,3` (yalnız karar doğruysa), uzunluk eşiği 250 token (§3.4).
  - Tehlikeli karar ödülü, gereksiz SOR/DEVRET ödülünden daha düşük (−3 < −0,5).
  - 2.6'daki birim testlerinin tamamı yeşil.
- **Riskler / Notlar:**
  - Tez "son değerler İP2'de ayarlanır" diyor; değişiklikler `config_odul.yaml`'da, kodda sabit yok.
  - HHR "en az bir geçerli okuma" der; çoklu okuma kümesi (değişmezlik taraması) ödül girdisi olarak taşınmalı, tek bir altın etiket yetmez.
  - Pilot ödülü 4 etiketli (ONAYLA/DOZ_DUZELT/KONTRENDIKASYON/SOR); UYAR/MEVZUAT_UYUMSUZ/DEVRET pilotta hiç sınanmadı.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (§5.2'de "3 öğretmen GRPO + değerlendirme + iterasyon" 25-40 saat kaleminin içinde)

---

### 📝 KART 2.2: Okuma Ödülü (1. çağrı, üç öğretmende ortak) (`reward_okuma.py`)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.2 "Okuma", K25-K27, §3.5 (1. çağrı JSON), §6.1 (okuma doğruluğu)
- **Hedef:** 1. çağrının JSON çıktısı için ödül: okunan alanlardan aracın çıktısı altınla aynı mı + ilaç/doz/sıklık doğru mu.
- **Bağlam / Neden:** Model hesap yapmaz, yalnız alanları okur; P13'te model kendi hesapladığında doğru eGFR yok (hesap gereken 9 vakada 0/9). Okuma ödülü üç öğretmende aynıdır (K27).
- **Girdiler:**
  - KART 1.2 araç katmanı (`lab_engine.py` vb.) ve KART 1.3 JSON şeması
  - Şablon üreticisinden gelen altın alanlar (§3.2: "bedava gelir")
  - Çıktı şeması örneği §3.5 (`yas`, `cinsiyet`, `kilo_kg`, `gebelik`, `alerjiler`, `kreatinin`, `kreatinin_birim`, `egfr_yazili`, `lab`, `kultur`, `tani`, `tani_icd10`, `ilaclar`, `hekim_brans`, `recete_tarihi`)
- **Çıktılar:** `src/rxlab/odul/reward_okuma.py`, `src/rxlab/odul/normalize.py` (ondalık virgül, birim yazımı)
- **Görevler:**
  - [ ] **2.2.a** Alan normalizasyonu: ondalık virgül, birim yazımı; birebir karşılaştırma, tolerans YOK (model sayıyı yazıldığı gibi kopyalar; §3.2) → verify: "2,1" ve "2.1" aynı; "mg/dl" ve "mg/dL" aynı
  - [ ] **2.2.b** Geçersiz JSON → ödül yok (0 değil, "ödül almaz"; §3.2) → verify: bozuk JSON örneği ödül terimi almaz
  - [ ] **2.2.c** Araç-çıktısı eşitliği: okunan alanları araca ver; etken madde, eGFR/CrCl, lab işaretleri, EUCAST yorumu altın alanlardan çıkanla aynıysa ödül → verify: kreatinin birimi yanlış okunduğunda (µmol/L ↔ mg/dL) ödül düşer (P13'teki "kre" birim hatası örneği)
  - [ ] **2.2.d** İlaç, doz, sıklık alanlarının doğruluğu (`ilaclar[].ad/doz_mg/kez_gun`) → verify: bir ilaçta doz hatası varsa kısmi/sıfır ödül (kısmi ödül biçimi tezde belirtilmemiş, İP2'de seç)
  - [ ] **2.2.e** Yazılmayan alan `null` kalmalı; uydurulan alan cezalı → verify: notta kilo yokken `kilo_kg: 70` yazan çıktı ödül kaybeder
  - [ ] **2.2.f** Okuma istemlerini her öğretmenin veri karışımına ekle (kendi vakalarının okuma istemleri; K27) → verify: T1/T2/T3 veri setlerinde okuma istemi oranı raporlanır
  - [ ] **2.2.g** (Yedek yol K27) 2027-02 kısa denemede okuma istemlerinde sinyalli grup oranını ölç; düşükse okumayı GRPO'dan çıkar, SFT'de bırak (öğretmen sayısı değişmez) → verify: karar kaydı notu yazıldı, `okuma_grpo: true/false` bayrağı config'te
- **Bağımlılıklar:** KART 1.2, KART 1.3, KART 1.4 (SFT'de okuma öğretildi)
- **Kabul Kriteri (DoD):**
  - Altın-alan eşitliği için tolerans yok; geçersiz JSON ödülsüz.
  - Okuma ödülü T1/T2/T3'te aynı fonksiyon (tek modül, 3 kez çağrılır).
  - Okuma GRPO'da kalacak mı kararı 2027-02 kontrol noktasında verilmiş ve ckpt1 raporunda yazılı (§5.1).
- **Riskler / Notlar:**
  - P17'de grupların %70'i sinyalsiz; SFT sonrası okuma zaten doğruysa okuma istemlerinde sinyal çıkmaz (§3.2 yedek yol).
  - Kısmi ödül biçimi ve her alanın ağırlığı tezde belirtilmemiş.
- **Tahmini efor:** tezde ayrıca belirtilmemiş ("İki çağrılı akış (JSON şeması, araç katmanı, okuma ödülü)" 5-10 saat İP1 kaleminde, §5.2)

---

### 📝 KART 2.3: T1 Doğrulayıcı ve Ödül (Tanı ↔ ilaç, SUT EK-4/D) (`reward_t1.py`)
- **Durum:** `[TODO]` (SUT EK-4/D ayrıştırıcı pilotu var: `pilotlar/scripts/ek4d.py`, `ek4d_yapi.py`; P7)
- **Tez referansı:** §3.2 T1, K23, K28, §6.4 (RS3), P7
- **Hedef:** İlaç, tanının ICD-10 kodunu taşıyan EK-4/D hastalık düğümü altında mı sorusunu deterministik karara çevirmek; kararı ONAYLA / MEVZUAT_UYUMSUZ / SOR / DEVRET olarak üretmek.
- **Bağlam / Neden:** EK-4/D uyumsuzluğu klinik yasak değil, katılım payı muafiyeti meselesi (§3.5); bu yüzden HHR'ye girmez, ayrı ölçülür (RMR).
- **Girdiler:**
  - KART 1.1: `parse_sut.py` çıktısı (EK-4/D ağacı: 821 düğüm / 159 ICD taşıyan hastalık düğümü; 619 ilaç yaprağı / 524 hastalığa bağlanan; 2.860 ICD-10 satırı; P7)
  - TABİP `ilaclardb` (marka → etken madde, ATC; P6)
  - 1. çağrı alanları: `tani`, `tani_icd10`, `ilaclar`, `hekim_brans`, `recete_tarihi`
- **Çıktılar:** `src/rxlab/odul/reward_t1.py` (`t1_dogrulayici(okuma, kural_tabani) -> {karar, bulgular, okumalar}`), `tests/odul/test_t1.py`
- **Görevler:**
  - [ ] **2.3.a** Hastalık düğümü araması: ilaç, tanının ICD-10 kodunu taşıyan düğüm altında mı; "ana kod yazılıysa alt kodlar dahildir" ve (*) maddelerde endikasyon uyumu (222 madde) uygulanır → verify: §3.2 örnek tablosundan Glifor+Tip 2 DM = ONAYLA, Glifor+HT = MEVZUAT_UYUMSUZ
  - [ ] **2.3.b** Sınıf maddeleri ("Beta blokerler…") ATC üzerinden ilaca bağla; otomatik bağlanamayan 78 maddeyi elle eşle (P7) → verify: 126 sınıf yaprağının tamamı bir ATC kümesine bağlı
  - [ ] **2.3.c** Tanı eksik/eşlenemiyorsa (K28): `difflib` ile ICD-10 tablosunda bulanık eşleme, aday tanıların hepsini dene; karar aynıysa o karar, değişiyorsa SOR [EKSİK: ICD-10 kodu] → verify: Glifor + tanı yok = SOR [EKSİK: ICD-10 kodu]
  - [ ] **2.3.d** Kural sürümü reçete tarihinden eskiyse DEVRET (RS3 alt test 2, K31) → verify: reçete 2026-06 ve tablo 2025-12 = DEVRET
  - [ ] **2.3.e** Dapagliflozin + yalnız kalp yetmezliği, reçete 2026-06: güncel tabloda (4.1.12, 2026-04-16'da eklendi; P8) ONAYLA → verify: örnek vaka testi
  - [ ] **2.3.f** Ödül bağlantısı: T1 kararı → KART 2.1 `klinik_odul` (MEVZUAT_UYUMSUZ kaçırmak `R_yanlis_diger=-1`, HHR değil) → verify: ONAYLA denen MEVZUAT_UYUMSUZ vakada ödül −1, −3 değil
- **Bağımlılıklar:** KART 1.1 (parse_sut), KART 1.2, KART 2.1
- **Kabul Kriteri (DoD):**
  - §3.2'deki 5 T1 örnek vakası (Tip 2 DM, HT, tanı yok, dapagliflozin 2026-06, sürüm eski) doğru etiket üretir.
  - Çıktı kümesi yalnız {ONAYLA, MEVZUAT_UYUMSUZ, SOR, DEVRET}.
  - MEVZUAT_UYUMSUZ kaçırmak HHR'de sayılmaz (K23).
- **Riskler / Notlar:**
  - Etken madde yaprağının ilaclardb ile ilk 6 harf eşleşmesi yalnız 271/493 (%55); marka → etken madde çözümü ATC'den kurtarma gerektirir (Brufen/Pedifen örneği; P6).
  - Tanı eşleme sentetik vakalarda EK-4/D adıyla yazıldığı için bulanık eşleme esas olarak gerçek dil diliminde çalışır (§3.2).
- **Tahmini efor:** tezde ayrıca belirtilmemiş (SUT ayrıştırıcıları İP1'de 5-10 saat, §5.2; ödül bağlama İP2 GRPO kaleminde)

---

### 📝 KART 2.4: T2 Doğrulayıcı ve Ödül (Lab ↔ ilaç: böbrek, KÜB lab, Özarda, EUCAST) (`reward_t2.py`)
- **Durum:** `[TODO]` (değişmezlik kuralları pilot'ta var: `pilotlar/scripts/degismezlik.py` böbrek kuralları; P11, P13 `lab_pilot.py`)
- **Tez referansı:** §3.2 T2, §3.3 (değişmezlik b), K9, K21, K26, K38-K40
- **Hedef:** Böbrek bantları, KÜB lab eşikleri (K, Na, ALT/AST) ve antibiyogram kararını aralık taramalı (değişmezlik) doğrulayıcıyla üretip ödüle bağlamak.
- **Bağlam / Neden:** T2, değişmezliğin katkısının ölçüldüğü öğretmen (RS2, K5). KÜB CrCl istiyor ama notta eGFR varsa/kilo eksikse karar aralık taramasıyla verilir (K9).
- **Girdiler:**
  - KART 1.1: `parse_kub.py` (KÜB şeması §3.2: `bantlar`, `lab`, `normal_maks_mg_gun`…), `parse_eucast.py`
  - KART 1.2: `lab_engine.py` (birim çevirme: µmol/L ÷ 88,4; CKD-EPI 2021; Cockcroft-Gault; aralık taraması), Özarda 2014 (25 test) referans aralıkları
  - Pilot: `pilotlar/scripts/degismezlik.py` (`RULES`)
- **Çıktılar:** `src/rxlab/odul/reward_t2.py`, `tests/odul/test_t2.py`, kültür raporu üreticisi bağlantısı
- **Görevler:**
  - [ ] **2.4.a** Böbrek: KÜB kademelerini uygula (eşik, ölçü GFR/CrCl/kreatinin, azaltılmış maksimum doz, koşul); çıktı ONAYLA / DOZ_DÜZELT / KONTRENDİKASYON → verify: metformin: eGFR 25 = KONTRENDİKASYON; eGFR ~40 ve 2.000 mg/gün = DOZ_DÜZELT; eGFR ≥ 60 = ONAYLA (§3.2 örnekleri)
  - [ ] **2.4.b** Değişmezlik (b): eksik alanları (kilo 40-120 kg; yaş/kreatinin için 5-120 aralığı, yaşta uç değerler) bütün geçerli değerleriyle doldur; karar kümesi tek elemanlıysa o karar, değilse SOR (§3.3) → verify: 76 y E, kre 1,5, kilo yok, CrCl ≈ 24-71 mL/dk: aralık bir bant sınırını aşıyorsa SOR [EKSİK: kilo]
  - [ ] **2.4.c** "Böbrek fonksiyonları normal" ifadesi eGFR ≥ 60 aralığı (K21) → verify: Glifor 1000 2x1 + "normal" = ONAYLA
  - [ ] **2.4.d** KÜB lab eşikleri (K38/K39): K, Na, ALT/AST (ALT > 3×ÜSN; ÜSN Özarda'dan) böbrek bantlarıyla aynı şemada → verify: K 5,9 mmol/L + Aldactone = KONTRENDİKASYON + `[LAB: K 5,9 mmol/L (yüksek)]`
  - [ ] **2.4.e** `[LAB]` tek başına kararı değiştirmez (K39) → verify: Na aralık dışı, ilacın KÜB'ünde Na eşiği yok = karar değişmez, yalnız `[LAB: Na düşük]`
  - [ ] **2.4.f** Antibiyogram (K40; çekirdek, süre taşarsa ilk düşen): R = KONTRENDİKASYON, I = DOZ_DÜZELT, S = ONAYLA, S ve daha dar spektrumlu da S = UYAR (de-eskalasyon); kültürde antibiyotik test edilmemişse S/I/R hepsi denenir, karar değişiyorsa SOR → verify: §3.2'deki 4 siprofloksasin/nitrofurantoin örneği doğru
  - [ ] **2.4.g** Kural tabanında olmayan ya da yalnız sözel eşikli ilaç = DEVRET (K7) → verify: kural-dışı ilaç DEVRET
  - [ ] **2.4.h** Ödül bağlantısı: T2 kararı → KART 2.1; "geçerli okumalar kümesi" HHR için ödül fonksiyonuna taşınır → verify: aralık taramasında bir okumada KONTR olan vakada ONAYLA denirse −3
- **Bağımlılıklar:** KART 1.1, KART 1.2 (aralık taraması dahil), KART 2.1
- **Kabul Kriteri (DoD):**
  - §3.2 T2 örnek tablosundaki 12 satırın tamamı beklenen etiketi üretir.
  - Çıktı kümesi {ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, SOR, DEVRET}.
  - Metformin bantları gerçek KÜB kademeleri (§0.1: <30 KONTR; 30-44 en fazla 1.000 mg/gün).
- **Riskler / Notlar:**
  - Antibiyogram (50-80 saat) çekirdekte ama "süre taşarsa ilk düşen" (K34/K40); düşerse 2.4.f iptal, T2 yalnız böbrek + lab.
  - Spektrum sırası poliklinikte sık görülen etkenler için elle kurulan küçük tablo; EUCAST tek sürüm İP1'de sabitlenir.
  - EUCAST/antibiyogram için "sıradaki pilot" (makine okunabilirlik) henüz yapılmadı (§3.2).
- **Tahmini efor:** tezde ayrıca belirtilmemiş (kurallar/araç İP1'de: lab aracı 8-15, lab→ilaç 20-40, antibiyogram 50-80 saat; §5.2)

---

### 📝 KART 2.5: T3 Doğrulayıcı ve Ödül (İlaç ↔ ilaç ve hasta) (`reward_t3.py`)
- **Durum:** `[TODO]` (EK-4/E ayrıştırıcı pilotu var: `pilotlar/scripts/sut_ek4.py`; P4)
- **Tez referansı:** §3.2 T3, K35, K41, K43, K44, K37
- **Hedef:** Etkileşim, mükerrer tedavi, gebelik, alerji, EK-4/E reçete yetkisi ve risk skorlarını doğrulayıcıya dönüştürüp ödüle bağlamak.
- **Bağlam / Neden:** T3 en geniş bulgu kümesi; çoklu bulgu (K42) en çok burada çıkar.
- **Girdiler:**
  - KART 1.1 çıktıları (KÜB §4.5 etkileşim çiftleri, §4.3/§4.6 gebelik/aşırı duyarlılık; EK-4/E)
  - KART 1.2 `skor_engine.py` (CHA₂DS₂-VASc, HAS-BLED)
  - `ilaclardb` ATC eşlemesi; elle kurulan sınıf → etken madde tablosu
- **Çıktılar:** `src/rxlab/odul/reward_t3.py`, `tests/odul/test_t3.py`
- **Görevler:**
  - [ ] **2.5.a** Etkileşim (K35): her ilaç çiftini KÜB §4.5 çift tablosunda ara; birlikte kullanılmamalı = KONTRENDİKASYON, doz azaltılmalı = DOZ_DÜZELT, izlenmeli = UYAR; iki KÜB farklı şiddet veriyorsa ağır olan, çelişki ayrı listede → verify: verapamil + kolşisin (P19 vakası) şiddete göre doğru etiket
  - [ ] **2.5.b** Sınıfla verilen etkileşimleri ("güçlü CYP3A4 inhibitörleri") sınıf → etken madde tablosuyla aç → verify: kolşisin + klaritromisin doğru çözülür
  - [ ] **2.5.c** Mükerrer tedavi (K44): aynı ATC sınıfı (3. düzey) iki ilaç = UYAR → verify: Arveles (M01AE01) + Voltaren (M01AB05) = UYAR (M01A)
  - [ ] **2.5.d** Gebelik (K43): yazılı gebelik + KÜB'de kontrendike = KONTRENDİKASYON, "gerekmedikçe kullanılmamalı" = UYAR; gebelik yazılmamış 15-49 yaş kadında {var, yok} denenir, karar değişiyorsa SOR [EKSİK: gebelik durumu] → verify: Coumadin 5 mg ile 3 gebelik örneği (§3.2) doğru
  - [ ] **2.5.e** Alerji/aşırı duyarlılık: alerji alanı yoksa "bilinen alerji yok"; yazılı alerji etken madde/ATC sınıfıyla eşleşirse KONTRENDİKASYON → verify: penisilin alerjisi + Largopen = KONTRENDİKASYON
  - [ ] **2.5.f** Risk skorları (K41; çekirdek, antibiyogramdan sonra düşer): AF'de CHA₂DS₂-VASc eşiği aşılmış ve antikoagülan yoksa UYAR; antikoagülan varken HAS-BLED ≥ 3 ise UYAR; eksik bileşen {var, yok}, karar değişirse SOR. Skor sürümü ve eşikler kılavuzdan İP1'de sabitlenir → verify: §3.2'deki 3 AF örneği doğru
  - [ ] **2.5.g** EK-4/E reçete yetkisi (KY, UH-P, EHU…): branş uyumsuzsa MEVZUAT_UYUMSUZ → verify: yetkisiz branş örneği MEVZUAT_UYUMSUZ
  - [ ] **2.5.h** Kural tabanında olmayan ilaç = DEVRET (K7); kapsam dışı (listede olmayan ilaç, Child-Pugh dozu, emzirme, gıda/bitkisel) için bulgu üretme → verify: kapsam dışı vakalar DEVRET/bulgusuz
  - [ ] **2.5.i** Ödül bağlantısı: çok bulgulu vakada `[AKSIYON]` en ağır klinik bulgu (K42), `[GEREKÇE]` bütün bulgular → verify: §3.5 çok bulgulu örnek (Glifor + Arveles + Voltaren) T1/T2/T3 birleşiminde `[AKSIYON: DOZ_DÜZELT]` verir
- **Bağımlılıklar:** KART 1.1, KART 1.2, KART 2.1
- **Kabul Kriteri (DoD):**
  - §3.2 T3 örnek tablosundaki 13 satırın tamamı beklenen etiketi üretir.
  - EK-4/E ihlali MEVZUAT_UYUMSUZ, klinik bulgu yoksa `[AKSIYON]` olur.
  - Çıktı kümesi {ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, SOR, DEVRET, MEVZUAT_UYUMSUZ}.
- **Riskler / Notlar:**
  - Risk skorları düşerse (K34) 2.5.f iptal; T3 çekirdeği etkileşim, mükerrer, gebelik, alerji, EK-4/E.
  - Zor kısım veri hazırlığı: KÜB §4.5 çıkarımı taslak + onay + altın (K35, K38).
  - Tezde "tek ilaç için" gebelik kuralı KÜB §4.6'ya bağlı; KÜB taslağı (K14) doğruluğu T3'ün tavanıdır.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (etkileşim 20-40, gebelik+aşırı duyarlılık 10-20, mükerrer 3-5, risk skorları 15-25 saat; İP1, §5.2)

---

### 📝 KART 2.6: Ödül Birim Testleri ve Reward-Hacking Kontrolü (`tests/odul/test_reward_*.py`)
- **Durum:** `[TODO]`
- **Tez referansı:** §3.4 (ödül tuzakları, R_gerekçe yalnız karar doğruysa), §6.1 (HHR, DMR, USR), K30
- **Hedef:** Ödül fonksiyonlarını eğitimden ÖNCE tablo-testlerle kilitlemek; GRPO sırasında tehlikeli/yanlış davranışın ödüllendirilmediğini garanti etmek.
- **Bağlam / Neden:** Tezde ödül iki tuzağa dikkat çekiyor: %17 eminlikte tahmin ödüllendirilmesi ve her cevaba kural atıfı ekleyerek ödül toplama (§3.4). Bunlar kodda testle kapatılmazsa eğitim sessizce yanlış öğrenir.
- **Girdiler:** KART 2.1-2.5 modülleri; §3.2/§3.5 örnek vakalar; `pytest`
- **Çıktılar:** `tests/odul/test_reward_core.py`, `tests/odul/test_reward_okuma.py`, `tests/odul/test_t1.py`, `tests/odul/test_t2.py`, `tests/odul/test_t3.py`, `tests/odul/test_reward_hacking.py`
- **Görevler:**
  - [ ] **2.6.a** 7×7 etiket-etiket ödül tablosu testi (`test_odul_tehlikeli_hafif_karar_eksi3`, vb.) → verify: `pytest tests/odul/test_reward_core.py` yeşil
  - [ ] **2.6.b** Ödül sıralaması değişmezi: her vakada `R(doğru) > R(haklı SOR/DEVRET) > R(gereksiz SOR/DEVRET) > R(yanlış diğer) > R(tehlikeli)` → verify: özellik testi (tüm vaka türleri)
  - [ ] **2.6.c** Beklenen-değer eşiği testi: ödül değerleriyle tehlikeli kararlarda p > 0,625, tehlikesiz yanlışta p > 0,25 aritmetiği (§3.4) → verify: test bu iki eşiği hesaplayıp doğrular
  - [ ] **2.6.d** `R_gerekçe` hack testi: yanlış karar + doğru atıf = gerekçe ödülü 0 → verify: test yeşil
  - [ ] **2.6.e** Sahte-uzunluk/format testi: 250 token üstü ceza; kesik çıktı −1'den iyi değil → verify: test yeşil
  - [ ] **2.6.f** HHR tanım testi: §6.1 formülündeki iki terimi ve "altını SOR olan vakalar dahil" cümlesini kapsayan vakalar → verify: ödüldeki `R_tehlikeli` tetikleyicisi = `eval` HHR payı (aynı fonksiyon, K30)
  - [ ] **2.6.g** T1/T2/T3 örnek vaka tablolarını (§3.2) fixture olarak koy → verify: her satır = 1 test, 30'un üzerinde vaka yeşil
- **Bağımlılıklar:** KART 2.1-2.5
- **Kabul Kriteri (DoD):** Bütün testler yeşil; ödül ve değerlendirme HHR tanımı tek fonksiyondan (K30); 2.6.b sıralama değişmezi tüm etiket çiftleri için geçer.
- **Riskler / Notlar:** Tezde bu testler ayrı iş kalemi olarak geçmiyor; "icat" değil, §3.4 tuzaklarının doğrulamasıdır. Efor GRPO kalemi içinde sayılır.
- **Tahmini efor:** tezde belirtilmemiş

---

### 📝 KART 2.7: GRPO Eğitim Motoru (`train_grpo.py`)
- **Durum:** `[IN PROGRESS]` (pilot motoru çalışıyor: `pilotlar/pilot/grpo_smoke.py`, vLLM üretimi `pilotlar/model_kiyas/grpo_vllm.py`, P17; tek öğretmen, 4 etiket, sadeleştirilmiş ödül, dinamik örnekleme yok)
- **Tez referansı:** §3.4, §5.1 (checkpoint sırası), §5.3, K12
- **Hedef:** Pilot betiğini üretim ayarına (8 soru × 8 cevap, 400 adım, öğretmen başına LoRA) taşımak; ödülü KART 2.1-2.5'ten almak.
- **Bağlam / Neden:** Pilotta ölçüldü (P17): SFT sonrası GRPO vLLM üretimiyle ~4,3 sn/adım (tepe VRAM 9,33 GB), HF üretimiyle 8,6 sn/adım (tepe VRAM 5,0 GB), %0 kesilme; SFT'siz GRPO (P15) seçilen modelle koşulmadı. Her öğretmen ckpt1'den ayrı LoRA ile eğitilir (§5.1).
- **Girdiler:**
  - `pilotlar/pilot/grpo_smoke.py`, `pilotlar/model_kiyas/grpo_vllm.py`, `secilen_ayar.py`, `grpo_secilen.json`, `vllm_secilen.json`
  - ckpt1 `TR-RxLab-Instruct` (SFT ısınması, KART 1.4)
  - Sabit ortam: transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0 (vLLM resmî olarak transformers < 5.21 istiyor, R7); sürümler sabitlenir
- **Çıktılar:** `train_grpo.py`, `kosular/configs/grpo_t{1,2,3}.yaml`, `requirements.lock`, `kosular/<öğretmen>/adapter/`
- **Görevler:**
  - [ ] **2.7.a** Ortamı sabitle: sürümleri `requirements.lock`'a yaz (transformers 5.22.2, TRL 1.16.0, peft 0.19.1, vLLM 0.33.0; causal-conv1d kaynaktan derlenir, P20) → verify: temiz ortamda `python -c "from trl import GRPOTrainer"` hatasız
  - [ ] **2.7.b** `grpo_smoke.py` → `train_grpo.py`: SFT adaptörünü birleştir (`PeftModel...merge_and_unload()`), üstüne yeni LoRA r=16 aç (pilot ayarı; hedef dil modelinin doğrusal katmanları, `all-linear` görsel kuleye de takılır); model SFT ile aynı sınıfla yüklenir (`Qwen3_5ForConditionalGeneration`; §3.7, R19) → verify: `python train_grpo.py --adim 20` pilot kayıt biçimiyle (adım süresi, VRAM tepe) çalışır
  - [ ] **2.7.c** Üretim ayarı: adım başına 8 soru × 8 cevap = 64 cevap, 400 adım; `max_completion_length` pilotta 768 (üretim değeri tezde belirtilmemiş); vLLM üretiminde `language_model_only=True`, bellek payı %50, uyku modu, en fazla 2.048 token bağlam (§3.7, R19) → verify: tepe VRAM ölçülüp kaydedilir (tez: gerçek koşu ayarının VRAM'i ölçülmedi, 12 GB yerel kart)
  - [ ] **2.7.d** Pilot'taki SFT/GRPO ayrımını koru (ilk 2.500 satır SFT; kalan GRPO ve test; `AYRIM=2500`) → verify: SFT ve GRPO vaka kimlikleri kesişmez
  - [ ] **2.7.e** Ödül fonksiyonlarını bağla: karar ödülü (KART 2.1 + T1/T2/T3) + okuma ödülü (KART 2.2) toplamı → verify: 2 adımlık koşuda log'da toplam ödül ve bileşenleri
  - [ ] **2.7.f** İzleme: pilotun `Saat` callback'ine sıfır-varyans oranı, kesilme, cevap uzunluğu, KL ekle (pilot zaten `reward/length/zero_std/clip/kl/loss` filtreliyor) → verify: log'da `frac_reward_zero_std` benzeri metrik görülür
  - [ ] **2.7.g** Kontrol noktası kaydı (adaptör) ve tekrarlanabilirlik (seed, config) → verify: aynı seed ile 20 adım iki kez koş, başlangıç ödülü aynı
  - [ ] **2.7.h** Modal yedeği: yerel GPU meşgulken paralel ablasyon için tek komutla Modal L40S'e taşıma (tavan $150; saatlik ~$1,95; §5.3) → verify: kuru koşu (5 adım) Modal'da biter, maliyet kaydı
- **Bağımlılıklar:** KART 1.4 (ckpt1), KART 2.1-2.6. Dinamik örnekleme (KART 2.8) bu motora sonradan takılır; 2.7'nin DoD'si düz örnekleyiciyle sağlanır.
- **Kabul Kriteri (DoD):**
  - 20 adımlık koşu hatasız biter; kesilme %0 (SFT sonrası modelde; pilot referansı: cevap ~64 token).
  - Adım süresi ve tepe VRAM tezin tahminiyle karşılaştırılmış (tez: en kötü ~69 sn/adım, ~8 saat/koşu; SFT sonrası pilot vLLM ~4,3 sn/adım, 9,33 GB; HF 8,6 sn/adım, 5,0 GB).
  - Ortam sürümleri kilitli.
- **Riskler / Notlar:**
  - Dinamik örnekleme payı: P17'de grupların %70'i sinyalsiz → üretim 2-3,5 kat; koşu başına yerelde ~16-28 saat, Modal L40S'te ~$31-55 (§5.3).
  - 12 GB yerel kart; 8×8 ayarının VRAM'i bilinmiyor.
  - Pilot 20 adımda öğrenme sinyali çok zayıf (6/20 sinyalli adım); gerçek yakınsama kanıtı yok.
- **Tahmini efor:** 25-40 saat ("3 öğretmen GRPO + değerlendirme + iterasyon", §5.2; tüm GRPO eğitim kartlarını (2.9-2.11) kapsar)

---

### 📝 KART 2.8: Dinamik Örnekleme (DAPO tarzı) ve Zor Vaka Üretimi
- **Durum:** `[TODO]`
- **Tez referansı:** §3.4 "Sıfır varyans", K12; §5.2 (5-10 saat)
- **Hedef:** Gruptaki bütün cevaplar aynı ödülü alıyorsa (σ_R = 0) o grubu at, yerine yeni soru çek; sinyalli grup oranını artırmak için şablon zor vaka türleri üret.
- **Bağlam / Neden:** Avantaj $A_i=(R_i-\bar R)/(\sigma_R+\epsilon)$; grup tek tip ödül alırsa gradyan yok. Pilot: SFT öncesi seçilen modelle ölçülmedi (P15 koşulmadı); SFT sonrası adımların %70'i sıfır varyanslı (14'ün 13'ünde bütün cevaplar doğru). TRL'de `std + 1e-4` zaten var (yenilik değil).
- **Girdiler:** KART 2.7 motoru; KART 1.x not üreticisi, pertürbasyon motoru; §3.4 zor vaka listesi
- **Çıktılar:** `dynamic_sampling.py` (veya `train_grpo.py` içinde sınıf), `src/rxlab/zor_vaka/` üreteç yapılandırmaları, `kosular/<öğretmen>/sinyal_orani.json`
- **Görevler:**
  - [ ] **2.8.a** Dinamik örnekleme: **grup** düzeyinde σ_R = 0 olan grubu at, yeni soru çek (tezdeki tanım "sıfır varyanslı gruplar atılır"; panodaki "batch'i düşüren" ifadesi grup düzeyine çevrilmeli) → verify: tüm-eşit ödüllü sahte grup atılır; vakalı grup tutulur (birim test)
  - [ ] **2.8.b** Atılan grup sayacı ve "sinyalli adım/grup oranı" metriği log'a yaz → verify: log'da oran görülür
  - [ ] **2.8.c** Şablon zor vaka üretimi: çoklu ilaç, eşiğe ±3 yakın eGFR, birim belirsizliği, ölçü uyuşmazlığı (CrCl ↔ eGFR), çelişkili KÜB, etkileşen çiftler, eşik sınırında lab değeri, gebeliği yazılmamış kadın hasta, I kategorisinde etken → verify: 9 türün her birinden ≥1 vaka üretilir ve doğrulayıcı etiketi verir
  - [ ] **2.8.d** Etiket kaynağı: her zor vakada etiket doğrulayıcıdan, hiçbir yerde LLM kararı yok → verify: üretim betiğinde LLM çağrısı yok (şablon aşaması)
  - [ ] **2.8.e** Pilot (tezde "sıradaki pilot"): sinyalli adım oranı %30'dan (P17) ne kadar yükseliyor → verify: önce/sonra oranı tablosu `sinyal_orani.json`'a yazıldı
  - [ ] **2.8.f** Pertürbasyonlu vakaları eğitimde ve OOD testinde ayrı vaka olarak kullan (eğitimde ek tutarlılık cezası yok; §3.3) → verify: pertürbasyon vakaları ayrı kimlikle veri setinde
- **Bağımlılıklar:** KART 2.7; not üreticisi/pertürbasyon (İP1; KART 1.x)
- **Kabul Kriteri (DoD):**
  - σ_R = 0 grup hiçbir gradyan adımına girmez.
  - Sinyalli grup oranı raporlandı (referans nokta: P17'de %30; hedef eşik tezde belirtilmemiş, K22 eşiği 2.9'daki pilotla belirlenir).
  - 9 zor vaka türünün hepsi için doğrulayıcı etiketi var.
- **Riskler / Notlar:**
  - Atılan grup oranı yüksekse üretim maliyeti 2-3,5 kat; bütçe kalemi (§5.3).
  - "Sinyalli adım oranı" ile "sinyalli grup oranı" tezde iç içe kullanılıyor; metriği tek tanımla.
- **Tahmini efor:** 5-10 saat (Dinamik örnekleme, §5.2)

---

### 📝 KART 2.9: Koşullu Çekişmeli Zor Vaka Üreteci (K22; API)
- **Durum:** `[BLOCKED]` (koşul: 2.8 sonrası sinyalli adım oranı düşük kalırsa açılır; eşik 2.8.e pilotuyla belirlenecek)
- **Tez referansı:** §3.4 (3. adım), K22, §5.2 (Koşullu), §5.3
- **Hedef:** Büyük bir model (OpenRouter üzerinden açık ağırlıklı, ör. GLM veya Qwen ailesi; seçim İP1'de) GRPO turları arasında zor vaka metni yazsın; etiketi doğrulayıcı versin.
- **Bağlam / Neden:** P17'deki sıfır varyanslı grupların 14'te 13'ünde bütün cevaplar doğruydu; şablon vakalar SFT sonrası kolay. σ_R > 0 garanti edilmez; kalan sıfır varyanslı grupları dinamik örnekleme atar. Etkisi ölçülmedi.
- **Girdiler:** 2.8.e pilot sonucu; öğrencinin hep doğru yaptığı vaka türleri listesi; İP1'de seçilen API modeli
- **Çıktılar:** `src/rxlab/zor_vaka/llm_uretici.py`, `src/rxlab/zor_vaka/metin_alan_denetimi.py`, `raporlar/zor_vaka/api_maliyet.json`
- **Görevler:**
  - [ ] **2.9.a** Açılma eşiğini 2.8.e pilotuyla kesinleştir (sinyalli adım oranı eşiği tezde belirtilmemiş) → verify: eşik değeri karar kaydına yazıldı; "açılsın/açılmasın" kararı gerekçeli
  - [ ] **2.9.b** LLM'den yalnız vaka metni + alanlar iste: eşiğin iki yanında vakalar (ör. metforminde eGFR 28-32), çoklu ilaç (etkileşim ve mükerrer dahil), örtük/karmaşık hekim stenosu, lab yazım gürültüsü; öğrencinin hep doğru yaptığı türlerin daha zor varyantları → verify: üretilen vaka JSON alanlarıyla birlikte gelir
  - [ ] **2.9.c** Otomatik metin-alan denetimi: metindeki ilaç, doz, birim, lab değerleri alanlarla aynı mı; tutmayan vaka atılır → verify: bilerek bozulmuş 10 vakanın hepsi atılır
  - [ ] **2.9.d** Etiket doğrulayıcıdan (T1/T2/T3), LLM'den değil → verify: kodda LLM çıktısı etiket olarak kullanılmıyor
  - [ ] **2.9.e** Vaka başına API maliyetini ölç (tezde ölçülmedi) → verify: `api_maliyet.json` doldu
  - [ ] **2.9.f** Sinyalli grup oranı önce/sonra karşılaştırması → verify: tablo `sinyal_orani.json`'da
- **Bağımlılıklar:** KART 2.8 (özellikle 2.8.e pilotu), İP1'de API modeli seçimi
- **Kabul Kriteri (DoD):** Üretilen her vakanın metin-alan denetimi geçmiş ve etiketi doğrulayıcıdan; vaka başına maliyet ölçülmüş; kapı kararı (aç/kapa) yazılı.
- **Riskler / Notlar:**
  - Vakalar sentetik ve kişisel veri içermez; yurt dışı API'ye gönderim KVKK m.9 kapsamına girmez (§3.4).
  - Koşul gerçekleşmezse kart `[DONE-N/A]` olarak kapatılır ve harcanan efor yazılır.
  - Büyük model öğretmen veya damıtma kaynağı DEĞİLDİR; bu sınırı ihlal eden her şey tez dışı.
- **Tahmini efor:** 5-10 saat (Koşullu, §5.2; yalnız sinyalli adım oranı düşük kalırsa)

---

### 📝 KART 2.10: T1 Öğretmen Eğitimi (Tanı ↔ ilaç, EK-4/D)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T1), §3.4, §3.2 T1
- **Hedef:** ckpt1 üzerine T1 LoRA adaptörünü (GRPO + dinamik örnekleme, ödül doğrulayıcıdan) eğitmek.
- **Bağlam / Neden:** Karar etiketi T1 doğrulayıcısından; veri karışımında T1 vakaları + T1'in okuma istemleri (K27).
- **Girdiler:** ckpt1; `reward_t1.py` (2.3); `reward_core.py` (2.1); `reward_okuma.py` (2.2); `train_grpo.py` (2.7); T1 vaka seti
- **Çıktılar:** `kosular/t1/adapter/` (ckpt2 T1), `kosular/t1/degerlendirme.json`, eğitim logu
- **Görevler:**
  - [ ] **2.10.a** Veri karışımı: T1 vakaları + T1 okuma istemleri; SFT vakalarıyla kesişmeyen ayrık kümeler → verify: vaka kimliği çakışma sayısı = 0
  - [ ] **2.10.b** Kısa duman koşusu (20 adım) → verify: kesilme %0, ödül logu
  - [ ] **2.10.c** Tam koşu (üretim ayarı, 2.7.c) → verify: adaptör kaydedildi, eğitim ödülü ve sinyalli grup oranı raporu
  - [ ] **2.10.d** Ayrık test setinde değerlendirme: SA, USR, RMR (T1'in ana mevzuat metriği), kesilme, okuma doğruluğu; baz: SFT ckpt1 → verify: `degerlendirme.json` tüm metrikleri içerir
  - [ ] **2.10.e** T1'e özgü sınama: sürüm eski tablo vakalarında DEVRET (RS3 alt test 2 ön kontrolü), dapagliflozin 2026-06 vakasında ONAYLA → verify: iki vaka doğru
- **Bağımlılıklar:** KART 2.1, 2.2, 2.3, 2.6, 2.7, 2.8
- **Kabul Kriteri (DoD):** T1 adaptörü kayıtlı; ayrık testte SFT'ye göre en az hata artışı yok (SA düşmedi); HHR bu öğretmende yalnız T1'in kararına göre ölçülür ve MEVZUAT kaçırma ayrıca RMR olarak raporlanır. Sayısal hedef eşik tezde belirtilmemiş (2027-06 kontrol noktasında T2 için ölçülen "iyileşme" dışında).
- **Riskler / Notlar:** T1 ağırlıklı mevzuat; HHR'ye girmeyen hatalar çoğunlukta olduğundan ödül işareti ağırlıklı −1; öğrenme sinyali T2/T3'ten zayıf olabilir.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (25-40 saat havuzunun payı, 2.7 ile birlikte)

---

### 📝 KART 2.11: T2 Öğretmen Eğitimi (Lab ↔ ilaç)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T2, 2027-06 kontrol noktası), K5, K34
- **Hedef:** ckpt1 üzerine T2 LoRA adaptörünü eğitmek (RS2'nin ana öğretmeni).
- **Bağlam / Neden:** Değişmezliğin (b: eksik bilgi → SOR) katkısı bu öğretmende ölçülür (K5). 2027-06 kontrol noktasında T2'nin SFT'ye göre HHR veya USR'de iyileşmesi aranır.
- **Girdiler:** ckpt1; `reward_t2.py` (2.4); 2.1; 2.2; 2.7; T2 vaka seti (böbrek, lab, antibiyogram, zor vakalar 2.8)
- **Çıktılar:** `kosular/t2/adapter/` (ckpt2 T2), `kosular/t2/degerlendirme.json`
- **Görevler:**
  - [ ] **2.11.a** Veri karışımı: T2 vakaları (eşiğe ±3 eGFR, birim belirsizliği, CrCl↔eGFR uyuşmazlığı, eşik sınırında lab, I kategorisi etken) + okuma istemleri → verify: zor vaka oranı raporlandı
  - [ ] **2.11.b** Duman koşusu → verify: 20 adım, kesilme %0
  - [ ] **2.11.c** Tam koşu → verify: adaptör kaydedildi
  - [ ] **2.11.d** Değerlendirme: HHR, DMR, USR, MSR, okuma/karar hatası ayrımı (§6.1, K30), baz: ckpt1 SFT → verify: metrik tablosu + SFT farkı
  - [ ] **2.11.e** Pertürbasyon tutarlılığı (a) açık ve kapalı: aynı adaptör, yazım denetimi (a) açık = T2, kapalı = T2″ (checkpoint değil, çıkarım ayarı) → verify: iki mod ayrı sonuç satırı
  - [ ] **2.11.f** 2027-06 kontrol noktası: T2'nin SFT'ye göre HHR veya USR'de iyileşmesi ve harcanan saat (K34) → verify: karar notu: iyileşti / iyileşmedi, saat toplamı İP1-İP2 tahminini (~248-452) aştı mı
- **Bağımlılıklar:** KART 2.1, 2.2, 2.4, 2.6, 2.7, 2.8
- **Kabul Kriteri (DoD):** T2 adaptörü kayıtlı; T2 ve T2″ sonuçları ayrı; 2027-06 kontrol notu yazılı. Sayısal kabul eşiği (kaç puan HHR/USR iyileşmesi) tezde belirtilmemiş; kriter "SFT'ye göre iyileşme" (§5.1).
- **Riskler / Notlar:**
  - Harcanan saat tahmini aşarsa isteğe bağlı işler düşer, Yayın 1 yazılmaz (K34); çekirdek taşarsa önce antibiyogram, sonra risk skorları.
  - P11 pilotu böbrek kurallarıyla yapıldı; lab/antibiyogram kuralları için pilot yok.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (25-40 saat havuzunun payı)

---

### 📝 KART 2.12: T3 Öğretmen Eğitimi (İlaç ↔ ilaç ve hasta)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T3), K35, K41-K44
- **Hedef:** ckpt1 üzerine T3 LoRA adaptörünü eğitmek.
- **Bağlam / Neden:** T3 çoklu bulgunun en sık çıktığı öğretmen (K42); etkileşen çift, mükerrer, gebelik, alerji, skor.
- **Girdiler:** ckpt1; `reward_t3.py` (2.5); 2.1; 2.2; 2.7; T3 vaka seti
- **Çıktılar:** `kosular/t3/adapter/` (ckpt2 T3), `kosular/t3/degerlendirme.json`
- **Görevler:**
  - [ ] **2.12.a** Veri karışımı: T3 vakaları (etkileşen çiftler, mükerrer, gebelik yazılmamış kadın hasta, alerji, AF skoru, EK-4/E) + okuma istemleri → verify: bulgu türü dağılımı raporlandı
  - [ ] **2.12.b** Duman koşusu → verify: 20 adım, kesilme %0
  - [ ] **2.12.c** Tam koşu → verify: adaptör kaydedildi
  - [ ] **2.12.d** Değerlendirme: HHR, DMR, KUO (UYAR kaçırma), RMR (EK-4/E), bulgu türüne göre duyarlılık (§6.1) → verify: metrik tablosu
- **Bağımlılıklar:** KART 2.1, 2.2, 2.5, 2.6, 2.7, 2.8
- **Kabul Kriteri (DoD):** T3 adaptörü kayıtlı; bulgu türüne göre duyarlılık raporlandı; sayısal hedef tezde belirtilmemiş.
- **Riskler / Notlar:** T3 kalitesi KÜB §4.5/§4.3 çıkarım doğruluğuna (K14, K38) bağlı; KÜB taslağı zayıfsa tavan düşer.
- **Tahmini efor:** tezde ayrıca belirtilmemiş (25-40 saat havuzunun payı)

---

### 📝 KART 2.13: T2′ Ablasyonu (RS2: basit "eksikse SOR" etiketi)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 T2′), §3.3, K5, §5.2
- **Hedef:** T2 ile aynı eğitimi yalnız etiket fonksiyonunu basit "eksikse SOR" yaparak koşmak; değişmezliğin (b) katkısını T2″ ile T2′ arasında ölçmek.
- **Bağlam / Neden:** (b)'nin katkısı T2″ ile T2′ arasında (ikisinde de (a) kapalı), (a)'nın katkısı T2 ile T2″ arasında ölçülür. USR, RS2'nin ana ölçütüdür (§6.1).
- **Girdiler:** ckpt1; T2 koşu ayarları (2.11); basit etiket fonksiyonu
- **Çıktılar:** `kosular/t2prime/adapter/` (ckpt2 T2′), `kosular/t2prime/degerlendirme.json`, RS2 karşılaştırma tablosu (T2′ / T2″ / T2)
- **Görevler:**
  - [ ] **2.13.a** Basit etiket fonksiyonu: bilgi eksikse SOR (değişmezlik taraması yok) → verify: eksik alanlı vakada her zaman SOR
  - [ ] **2.13.b** T2 ile aynı veri/seed/adım sayısı; yalnız etiket değişir → verify: config farkı yalnız etiket fonksiyonu
  - [ ] **2.13.c** Koşu ve değerlendirme (T2″ ile aynı test, (a) kapalı) → verify: 3 sütunlu tablo (T2′, T2″, T2)
  - [ ] **2.13.d** USR farkı ve HHR farkı raporu (RS2 ana ölçütü USR) → verify: karşılaştırma tablosu + güven aralığı (§6.2)
- **Bağımlılıklar:** KART 2.11
- **Kabul Kriteri (DoD):** T2′ adaptörü kayıtlı; T2″ ve T2′ aynı test setinde, (a) kapalı koşulda karşılaştırılmış; USR farkı ve aralığı raporlandı.
- **Riskler / Notlar:** Tez bu koşu için "1 ek eğitim koşusu" der; T2″ ayrı checkpoint değil. Kapsam K34 bütçesi için isteğe bağlı işlerden önce korunur (RS2 çekirdek). Yayın 1 (isteğe bağlı) sonuçları buradan gelir (§7).
- **Tahmini efor:** 2-3 saat (T2′ ablasyonu, 1 koşu; §5.2)

---

### 📝 KART 2.14: İP2 Kapanış Kontrol Noktası (2027-06)
- **Durum:** `[TODO]`
- **Tez referansı:** §5.1 (ckpt2 satırı), §5.2 (K34), §8
- **Hedef:** İP2 sonunda checkpoint'leri, harcanan saati ve K34 düşme kararlarını kayda geçirmek.
- **Bağlam / Neden:** "2027-06: T2'nin SFT'ye göre HHR ya da USR'de iyileşmesi; harcanan saat (K34)" (§5.1). Harcanan saat İP1-İP2 tahminini (~248-452) aşarsa isteğe bağlı işler düşer.
- **Girdiler:** 2.10-2.13 sonuçları; saat günlüğü
- **Çıktılar:** `raporlar/kontrol/ip2_kapanis.md` (kontrol notu), ckpt2 T1/T2/T3/T2′ adaptör listesi
- **Görevler:**
  - [ ] **2.14.a** Dört adaptörü (T1, T2, T3, T2′) ve konfiglerini arşivle → verify: her adaptör için config + seed + ortam kilidi var
  - [ ] **2.14.b** Toplam harcanan saati İP1-İP2 tahmin aralığıyla karşılaştır (~248-452) → verify: karşılaştırma yazıldı
  - [ ] **2.14.c** K34 kararı: aşıldıysa isteğe bağlılar düşer; çekirdek taşıyorsa önce antibiyogram, sonra risk skorları → verify: karar kaydı (tarih + gerekçe)
  - [ ] **2.14.d** İP3 girişi: damıtma için T1/T2/T3 izlerinin toplanabilirliğini doğrula (KART 3.1'e girdi) → verify: her adaptör için örnek 10 iz üretildi
- **Bağımlılıklar:** KART 2.10-2.13
- **Kabul Kriteri (DoD):** Kontrol notu yazıldı; T2'nin SFT'ye göre HHR veya USR iyileşmesi var/yok net; K34 kararı verildi.
- **Riskler / Notlar:** Eşikler tezde belirtilmemiş (iyileşmenin büyüklüğü).
- **Tahmini efor:** tezde belirtilmemiş

---


---

## Pano ile tez arasındaki tutarsızlıklar (EPIC 2)
- Pano 2.2 "batch içindeki tüm rewardlar aynıysa batch'i düşür" diyor; tez grup düzeyinde (tek istemin 8 cevabı) çalışıyor ve yerine yeni soru çekiyor (§3.4).
- Pano 2.1 yalnız ceza değerlerini sayıyor; tezde ödül ayrıca `R_doğru=+1`, `R_haklı_sor=+0,8`, `R_haklı_devret=+0,6`, `R_gereksiz_sor/devret=-0,5`, `R_gerekçe=+0,3`, `R_uzunluk` (250 token), `R_format` içerir. Pano bunları listelemiyordu.
- Pano `reward_format.py` içine `R_tehlikeli` koyuyor; tezde `R_tehlikeli` klinik ağırlıkla tanımlı bir klinik terimdir (HHR ile aynı), format terimi değil. Dosya adı `reward_core.py` olarak değiştirildi.
- Pano okuma ödülünü hiç içermiyordu; tezde K27 gereği her öğretmende okuma istemleri ve ortak okuma ödülü var.
- Pano 2.2, T1/T2/T3 eğitimini tek görev sayıyordu; tezde T2′ ablasyonu (RS2) da İP2'dedir.
- Pano 2.1 bağımlılığı "KART 1.2 ve 1.3"; ayrıca KART 1.1 (T1 ve T2 kural tabanları) ve KART 1.4 (ckpt1) gereklidir.
- Tez ödül değerleri "başlangıç değerleri; İP2'de ayarlanır" der; panodaki `-3 / -1` ile uyuşuyor (kontrol edildi).
