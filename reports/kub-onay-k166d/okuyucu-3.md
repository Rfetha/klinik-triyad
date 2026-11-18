# K166 d partisi · okuyucu 3 · uç durumlar

Dilim: paket dizini 18-25. Belgeler: bikalutamid, bisoprolol, bupivakain, desmopressin, erdostein, hidrokortizon, propiverin, ropinirol. Taslaklar `rules/kub/on_dolum_k166d/` altında. Seçilen seçenek taslakta yazılı, ayrıntısı `.notes.json`'da. 8 belgenin hepsi validate'ten geçti. Mükerrer belge yok: `rules/kub/onayli/` (249 etken) ile ATC çakışması çıkmadı. Bisoprolol'ün tek ortak ATC'si C09BX02 (perindopril/bisoprolol kombinasyonu). Bu, tekli etkenin mükerrer olduğunu göstermez.

Aşağıdaki 2 durumu K155-K158, K164, K167-K169 çözmüyor. İkisinde de taslakta güvenli seçenek (WARN) duruyor.

## UÇ 1 · desmopressin-asetat_248adbb7bcdaf50c · lab[0] (Na)

- **a (taslak):** Na [null,130) WARN.
- **b:** Na [null,130) CONTRAINDICATED.
- **Alıntı (§4.4 s.3):** "Vücut ağırlığında kademeli bir artış varsa ve serum sodyum düzeyi 130 mmol/litre’nin altına veya plazma ozmalalitesi 270 mOsm/kg’nın altına düşerse sıvı alımı hemen azaltılmalı ve OCTOSTIM uygulaması derhal durdurulmalıdır."
- **Neden çözülmüyor:** D5/K140-5'e göre "durdur + sayısal eşik" CONTRAINDICATED'dir. Burada eşik ek bir hasta koşuluna (kilo artışı) bağlı. K156-4/K157-1 koşulla daraltılmış yasağı WARN yapar, ama o kurallar yasak cümleleri için yazıldı. Koşullu "durdur" eşiği için karar yok (P18 kural 10). Ozmolalite Özarda kodu değil, yazılmadı.

## UÇ 2 · propiverin_2f3fdaf26882ddbd · interactions[13-15] (potent CYP 3A4/5 inhibitörleri, FMO inhibitörleri, metimazol)

- **a (taslak):** üç partner WARN.
- **b:** üç partner DOSE_LIMIT.
- **Alıntı (§4.5 s.3; §4.2 s.2'de de aynı):** "Potent CYP 3A4/5 inhibitörleriyle metimazol gibi potent flavin-içeren monoksijenaz (FMO) inhibitörlerini kombine kullanan hastalarda, tedavi 15 mg/ gün dozu ile başlamalıdır. Doz daha sonra yükseltilebilir. Ancak dikkatli kullanılmalıdır ve doktorlar hastaları yan etkiler açısından dikkatlice izlemelidir"
- **Neden çözülmüyor:** Doz yönergesi K155-1'e göre DOSE_LIMIT olurdu. Ancak yönerge yalnız iki grubun BİRLİKTE kullanımına bağlı. Tek partnerli satır bu kombinasyon koşulunu taşıyamıyor: CYP3A4 inhibitörünü tek başına alan hastaya da doz sınırı yazılmış olur. Üstelik 15 mg bir başlangıç dozu ("sonra yükseltilebilir"). K156-8'in "titrasyon öncesi sınır" kuralı yalnız bantlar için yazıldı.
