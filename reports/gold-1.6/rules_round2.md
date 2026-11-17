# Düzeltme turu 2 — yazar kararları (2026-11-17, kullanıcı). Kılavuzun (kub_extract.md) üstündedir; çelişirse bu geçerli.

D1 hypersensitivity: §4.3 etken adını vermeyip "etkin madde(ye)/etken madde" diyorsa belgenin etken adı yazılır (ör. "emicizumab"); alıntı o §4.3 cümlesi.
D2 normal_max_mg_per_day: "maksimum/geçmemelidir" yoksa, tek değer olarak verilen ÖNERİLEN GÜNLÜK doz (mg/gün olarak okunabiliyorsa) yazılır. Aralıkta ("20-40 mg") üst uç. Hesap gerektiren (3×5 mg, 1-2 tablet 3-4 kez) null kalır. "Günde bir kapsül" + kapsül gücü tek değer ise yazılır (ör. tamsulosin 0,4); alıntı doz cümlesi, gücü başka yerdeyse not düş.
D3 interactions sınıf örnekleri: KÜB sınıfın yanında "ör./gibi/parantez" ile etken adı veriyorsa sınıf satırı + her adı geçen etken ayrı partner (aynı eylem, aynı alıntı ya da etkenin geçtiği alıntı).
D4 §4.3/§4.4 çiftleri: ilaç-ilaç çifti §4.3 ya da §4.4'te geçiyorsa (§4.5'te olmasa da) interactions'a alınır; source ve field_sources.section gerçek bölüm ("KÜB §4.3, s.N"). Hasta durumu cümleleri (ör. "kanamaya eğilimli hastada dikkat", "antikolinerjik tedavi alan hastada dikkat" gibi çift olmayanlar) alınmaz.
D5 "tedavi durdurulmalı/kesilmeli/kalıcı olarak bırakılmalı" + sayısal eşik → CONTRAINDICATED bant ya da lab (Özarda kodu varsa). "Ara ver/geçici kes" eşikleri yazılmaz, not.
D6 §4.5'te eylem cümlesi yok, yalnız PK değişikliği (EAA/Cmaks artış ya da düşüş) bildiriliyorsa → WARN. İstisna: metin "doz ayarı gerekmez / klinik önem taşımaz / etkileşim yok" diyorsa yazılmaz.
D7 "a'dan yüksek / >a" → lower = a+1 (tamsayı emsali); komşu "<a" bandı [null, a+1) olur. Eşit eylemli bantların ortak ucu K133: düşük böbrek işlevli banda.
D8 Gebelik bölümü yalnız izin veriyorsa ("endike ise kullanılabilir"), sınırlayıcı değilse → pregnancy null + not.

Genel: her değişiklik sonrası validate_gold.py <id> "OK" olmalı. Alıntı tek başına değeri desteklemeli (eylem içeren cümle parçası). Notları güncelle (artık geçersiz notları sil, yeni kararla verilen değer için "D<n> uygulandı" notu yazma — not yalnız kalan belirsizlik için). Körlük ve "başka dosyaya dokunma" kuralları aynen geçerli.

# Tur 3 ekleri — yazar kararları (2026-11-17, kullanıcı)
D9 D7 yalnız tamsayı ölçülere (GFR, CrCl mL/dk) uygulanır. Ondalık ölçülerde (SCr mg/dL, lab mmol/L, ÜSN katı) ">a" → lower = a; not düşülür.
D10 §4.4'teki "risk faktörü" listelerinde geçen ilaçlar ("X kullanan hastada risk artar", eylemsiz hasta durumu) interactions'a girmez; silinir, not kalır.
D11 Aynı ölçüde (aynı lab measure ya da böbrek bandı) aralıklar örtüşmez: [3,5) WARN + [5,null) CONTRAINDICATED biçiminde bölünür.
D12 Aynı belgede aynı partner adı bir kez yazılır; eylemi ağır olan satır kalır, diğer alıntı nota düşer. Sınıf ile üyesi farklı partnerdir, ikisi de kalır.

# Tur 3 ekleri 2 — yazar kararları (2026-11-17, kullanıcı; review 2 sonrası)
D13 D3 genişletmesi: örnek listesinde geçen ALT SINIF adları (SSRI, SNRI, TCA, triptan, barbitürat, proteaz inhibitörü, opioid, atropin benzeri bileşikler vb.) da ayrı partner olarak yazılır (aynı eylem, aynı alıntı).
D14 D6 istisnası genişletmesi: PK değişikliğini bildiren pasaj aynı yerde "QT etkisi yok", "istenmeyen olay artışı yok", "klinik olarak önemli değişiklik beklenmez" diyorsa çift yazılmaz. PK değişikliği bildirmeyen cümle ("etkileşim değerlendirilmemiştir") D6 kapsamında değildir, yazılmaz.
D15 D5 sınırı: başlangıç / kür öncesi eşikleri (sağlanmazsa tedavi ertelenir, başlanmaz) lab ya da bant olmaz; yalnız not.
D16 Partner adı belgenin kendi ifadesiyle yazılır (çeviri/kanonikleştirme yok); yalnız aynı belgedeki yinelemeler D12 ile tek satıra iner. KÜB'de aynen geçmeyen, ajanın kurduğu partner adı belgenin ifadesine çevrilir.

# 1.6.b — yazar kararı (2026-11-17, kullanıcı; K143)
D17 Sözel böbrek derecesi → KDIGO bandı: hafif [60,90), orta [30,60), şiddetli/ağır [null,30), birleşik ifade birleşik aralık. Eylem: "ayar gerekmez" NO_ISSUE, "veri sınırlı/çalışılmamış" LIMITED_DATA, diğerleri K131 (kontrendike CONTRAINDICATED, önerilmez/dikkatli WARN; günlük mg varsa DOSE_LIMIT). Sayısal bant varsa esas; aynı derecede iki sözel ifade → K37 ağır olan + not. measure: belgedeki ölçü adı (CrCl), yoksa GFR. Derecesiz ifade bant olmaz (not). Tüm 25 belgeye uygulanır. Ayrıntı: kub_extract.md §5.

## Onay okuması kuralları (2026-11-17, kullanıcı; K146)
- **D18:** Aynı sınıfın belge içi yazım varyantları tek partner (D12); belgede ilk geçen ifade yazılır, diğer yazımlar nota. (D16 yalnız adın biçimini korur, varyantları çoğaltmaz.)
- **D19:** Yalnız in vitro / "in vivo test edilmemiştir" / "değerlendirilmemiştir" PK cümlesi partner olmaz (D14 genişler). Aynı genel cümleye dayanan kardeş sınıflar da yazılmaz.
- **D20:** Sözel bandın ölçüsü yalnız derecenin geçtiği bölümden alınır; orada ölçü adı yoksa GFR.
- **D21:** "ciddi" ve "ileri" böbrek yetmezliği = şiddetli/ağır [null,30).
