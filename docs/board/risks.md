## ⚠️ Riskler ve Kontrol Noktaları

Kaynak: tez §8 (R1-R4, R7-R19 ve kontrol noktaları tablosu). Kontrol noktası eşikleri **öneridir; İP1 başında kesinleşir** (§8). Kart eşlemesi güncel kart numaralarına göredir (EPIC 1: 1.1-1.9, EPIC 2: 2.1-2.14, EPIC 3: 3.1-3.8, EPIC 4: 4.1-4.9).

| Risk | Etkilenen kart | Kontrol noktası / eşik | Azaltma |
|---|---|---|---|
| R1 KÜB eşikleri çoğu ilaçta sayısal değil (rastgele örneklemde %37,5, P10) | 1.1, 1.2, 1.7 | Ayrı eşik tezde belirtilmemiş | Kapsam sık yazılan küçük moleküller; sözel ya da eksik → DEVRET |
| R2 Büyük model KÜB taslağı hatalı | 1.6, 1.7, 1.9 | **2027-01:** taslağın İnsan Altın Standardı Tablosuna göre alan bazında doğruluğu (K14, K24) | Tutmazsa kapsam ~50 ilaca iner, elle kodlanır; taslak yazarın 25 KÜB'lük elle okumasıyla kıyaslanır |
| R3 Şablon ezberi (ID şişmesi; P16 %80 yalnız ID) | 1.4, 1.9, 4.3 | 2027-02 OOD doğruluğu | Üç katmanlı test; OOD ve gerçek dil ayrı raporlanır |
| R4 GRPO sinyalsiz (%70 sıfır varyans, P17) | 2.7, 2.8, 2.9 | **2027-02:** kısa denemede okuma istemlerinde sinyalli grup oranı | Dinamik örnekleme + şablon zor vakalar; yine düşükse koşullu çekişmeli zor vaka (K22); tutmazsa okuma GRPO'dan çıkar, SFT'de kalır (K27) |
| R7 Kütüphane uyumsuzluğu (transformers 5.22.2, TRL 1.16, vLLM 0.33; vLLM resmî olarak transformers < 5.21 istiyor, P20) | 1.4, 2.7, ÇK.4 | Eşik yok | Sürümler sabitlenir; ortam dosyası tezle verilir |
| R8 Mevzuat engeli klinik yasakla karıştırılır (EK-4/D, EK-4/E) | 1.1, 2.3, 4.3 | Eşik yok | Ayrı etiket MEVZUAT_UYUMSUZ (K23); HHR'ye girmez, RMR ile ayrı ölçülür; (*) maddelerde endikasyon uyumu |
| R9 KÜB altın değerleri tek okuyucudan (LLM) | 1.6, 1.7 | 2027-01 (R2 ile aynı) | İnsan Altın Standardı Tablosu (yazar, İP1 başı, K24); eczacı kontrolü isteğe bağlı (K6) |
| R10 Lisans: etiketlenebilir 13 DergiPark vakasının 0'ı CC BY / CC BY-SA (P19) | 4.3, ÇK.3 | Eşik yok | Gerçek dil diliminde metin yayınlanmaz; künye (DOI) + etiket paylaşılır |
| R11 "Neden LLM?": LLM'siz kural motoru işin çoğunu yapabilir | 4.3, 4.5 | Eşik tezde belirtilmemiş; "fark yoksa risk gerçekleşmiş sayılır" | Gerçek dil diliminde LLM'siz taban (regex + doğrulayıcı) koşulur (§6.3); yayın şansı "zor"a düşer |
| R12 Rakip yakında çıkabilir (Decide-Ask-Defer, Escalation Audit, 2026-10) | ÇK.3, 4.9 | Eşik yok | Türk mevzuatı, değişmezlikle SOR, kural kayması öne çıkarılır; Yayın 1 yazılırsa 2027'de erken yer tutar |
| R13 Gerçek dil katmanı küçük (~15-20 vaka; 50 vaka için ~670 aday taranmalı) | 4.3 | Eşik yok | Yalnız betimsel rapor, genelleme iddiası yok (K19); vakit kalırsa sorgu genişletilir |
| R14 Etkileşim çiftleri KÜB §4.5'ten eksik/hatalı | 1.1, 1.2, 1.7, 2.5 | 2027-01 (K14/K24) | Büyük model taslak + yazar onayı + İnsan Altın Standardı; sınıf → etken madde tablosu elle; şiddet çelişkisinde ağır olan alınır, çelişki listelenir |
| R15 İki çağrılı araç akışı pilotlanmadı | 1.3, 1.4, 1.9 | **2027-02:** uçtan uca çalışma | İP1'de kurulur; 2027-02'de uçtan uca sınanır; tutmazsa üretici çeşitlendirilir, SFT örneği artırılır, okuma şeması sadeleştirilir |
| R16 Süre taşması (çekirdek üst tahmin ~580 saat, tamponlu kapasite ~470) | Tüm kartlar; özellikle 1.1, 1.2 (antibiyogram, risk skorları) | **2027-06:** harcanan saat, İP1-İP2 tahmini (~248-452 saat) aşıldı mı | İsteğe bağlılar düşer, Yayın 1 yazılmaz; çekirdek yine taşıyorsa önce antibiyogram, sonra risk skorları (K34) |
| R17 Çok bulgulu vakalar etiketlemeyi ve HHR'yi karmaşıklaştırır | 2.1, 3.1, 4.3 | Eşik yok | `[DECISION]` en ağır, `[RATIONALE]` hepsi (K42); bulgu türüne göre duyarlılık ayrı raporlanır; test bileşimi İP1'de sabitlenir |
| R18 Gerçek dilde kültür raporu seyrek | 1.1 (`parse_eucast`), 4.3 | Eşik yok | Antibiyogram sentetik katmanda ölçülür; gerçek dilde yoksa betimsel rapor; süre taşarsa ilk düşen (K40) |
| R19 Sessiz ayar tuzakları: seçilen modelde dört ayar hata vermeden sonucu bozuyor (düşünme kapalı varsayılan, görsel paket sınıfı, LoRA hedefi, vLLM belleği; §3.7, P20) | 1.4, 2.7, 3.3, 4.1, ÇK.4 | Eşik yok; işaret: düşünme kapalıyken SFT testi 21/40, GRPO ödülü −0,33; yanlış sınıfla yüklenen SFT adaptöründe 568 anahtar eşleşmedi | Her koşunun başında otomatik kontrol: istemde düşünme açık mı, eşleşmeyen ağırlık var mı (uyarı = hata, koşu durur), LoRA yalnız dil modelinde mi; ayarlar tek dosyada (`selected_config.py`) |

**Ek kontrol noktaları (tez §8 tablosu; yukarıda kart eşlemesine girmeyenler):**

| Tarih | Kontrol | Etkilenen kart | Tutmazsa |
|---|---|---|---|
| 2027-06 | T2 GRPO'nun SFT'ye göre HHR ya da USR'de iyileşmesi | 2.10, 2.11, 2.13, 2.14 | Damıtma yine yapılır (K3); RS2 negatif sonuç olarak raporlanır |
| 2027-10 | Damıtılmış öğrenci ile TABAN farkı | 3.3, 3.4, 3.8 | Negatif sonuç da RS1'in cevabıdır; Yayın 2 buna göre kurulur |

---

**Güncel (2026-11-17):** 2027-01 kontrol noktasının girdisi hazır: İnsan Altın Standardı Tablosu `data/gold/human_gold_25.json` (Kart 1.6 `[DONE]`; ajan ön-dolumu + yazar onayı, K139, K148). R9 notu: değerler LLM ön-dolumudur, yazar kural düzeyinde onayladı (K146-K149) ve kalan maddeler ajan kararıyla kapandı; K14 raporu bunu sınır olarak yazar. Ölçüm (9.7) taslak/kılavuz kararından sonra.
