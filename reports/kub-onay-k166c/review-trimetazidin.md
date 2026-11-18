# Review trimetazidin (K166c, K169-1 yeniden kodlama; 1 belge)

Biçim: `- [Important|Minor] alan · taslaktaki değer → olması gereken · KÜB alıntısı (sayfa) · ilgili K kuralı`. Ölçüt: `kub_extract.md` (D1-D21), K140-K143, K146, K149-2, K155-K158, K164, K167, K168, K169. Belge: Servier VASTAREL MR 35 mg (`9317f9580824e6b8`, 9 sayfa, metin okunabilir).

Yöntem: §4.1-§4.6 (s.1-3) baştan sona okundu; §4.4 s.2-3 hasta durumu cümleleri, §5.2 s.7 PK ve §9-§10 (s.9) ayrıca tarandı. Taslak ve notlar bununla karşılaştırıldı.

## trimetazidin-dihidroklorid_9317f9580824e6b8

- [Minor] normal_max_mg_per_day (null) · null → null doğru; alternatif 70 (ajan görüşü, güven düşük; karar koordinatörün) · "Sabah ve akşam yemeklerle birlikte 1 tablet." (§4.2 s.1; tablet gücü 35 mg, §2 s.1); §5.2 s.7 "günde 2 tabletin 2 doz halinde" (pozoloji bölümü değil) · K140-2 ("hesap gerektiren null kalır"; günde 2 × 35 mg toplamı belgede yazmıyor), K156-8 (açık maksimum yok), kub_extract §4 `normal_max_mg_per_day`. Not (normal_max, rule_no 0) gerekçeyi yazıyor; değişiklik gerekmez.

- Diğer alanlar doğru:
  - kub_date null: §10 "KÜB’ÜN YENİLENME TARİHİ" başlığı s.9'da boş; yalnız ilk ruhsat 10.12.2009 ve yenileme 12.06.2015 var (ruhsat tarihi, K133); `primary.json`'daki 2025-01-27 metinde yok. Not var.
  - measure CrCl ("kreatinin klerensi", §4.2 s.1, §4.3 s.2).
  - bands[0] [null,30) CONTRAINDICATED: "− Ciddi böbrek yetmezliği (kreatinin klerensi <30 mL/dk)." §4.3 s.2, koşulsuz sayısal kontrendikasyon (K131; "<a" → upper=a).
  - bands[1] [30,61) DOSE_LIMIT 35: "Orta derecede böbrek yetmezliği olan hastalarda (kreatinin klerensi 30-60 mL/dk) ..., tavsiye edilen doz sabah kahvaltıyla günde bir tablettir (1 x 35 mg)." §4.2 s.1; "a-b → [a, b+1)"; günlük mg belgede açık ("günde bir tablet (1 x 35 mg)", normal rejim günde 2 tablet), bu yüzden DOSE_LIMIT. Aynı derece §4.2 s.2 Geriyatrik paragrafında aynı dozla tekrar (çelişki yok, aynı değer); §4.4 s.3 "dikkatli reçete edilmelidir: − Orta derecede böbrek yetmezliği" (WARN) aynı aralık, ağır eylem DOSE_LIMIT kaldı (K37; not var, rule_no 5). Normal satır bant yazılmamış (K155-3). `conflicts: []` doğru (iki yer aynı değeri veriyor).
  - Yazılmayan bant sınırları doğru: §4.4 "kesin olarak sonlandırılmalıdır" (Parkinson belirtileri, sayısal eşik yok, D5 uygulanmaz); §4.2 "Yaşlı hastalarda doz ayarlaması dikkatli yapılmalıdır" ve "75 yaşın üzerinde" (yaş, böbrek eşiği değil); §5.2 "3,1 kat" PK, bant kaynağı değil.
  - lab [] doğru (sayısal lab eşiği yok).
  - pregnancy WARN: "VASTAREL gerekli olmadıkça gebelik döneminde kullanılmamalıdır." (§4.6 s.3), "gerekmedikçe kullanılmamalıdır" = WARN (K131, §4.0, K133). Emzirme ("kullanılmamalıdır", "önerilmemektedir") kapsam dışı (K35/K41); Kategori C hüküm değil.
  - hypersensitivity ["trimetazidin"]: §4.3 s.2 yalnız "Etkin maddeye" diyor → belgenin etken adı (K140-1); §2 tuz adı "trimetazidin dihidroklorid", metnin geri kalanı ve paket etkeni "trimetazidin"; not var. Yardımcı madde yazılmamış, alıntı §4.3 cümlesi.
  - interactions [] doğru: §4.5 s.3 "Herhangi bir ilaç etkileşimi tanımlanmamıştır."; §4.4 s.2 "Özellikle antihipertansif tedavi alan hastalarda postural instabilite ve hipotansiyona bağlı düşmeler meydana gelebilir" hasta grubu/risk cümlesi, eylem fiili yok, ilaç çifti değil (K140-4, K141-10, K156-2, K168-2); not var.
  - indication tek öğe: §4.1 s.1 cümlesi, "olarak endikedir" kesilmiş, çeviri/ICD yok (K48); alıntı tek kayıt.
  - condition null (kılavuz). source "KÜB §4.2, s.1" (bant[1] bölümü; bands[0] §4.3 s.2: ikisi de savunulabilir, alan kanıt istemez).
  - Notlar: sayfa ve bölüm atıfları metinle uyuşuyor (§4.2 s.1-2, §4.4 s.3, §5.2 s.7 "3,1 kat"); eksik not yok.

## Doğrulama özeti

- Önemli: 0. Küçük: 1 (karar gerektirmez).
- Şema ve K122 kanıt denetimi: `validate_draft` ve `validate_notes` ile doğrudan çalıştırıldı (taslak dizini `on_dolum_k166c`; `kub_extract validate --document` bu kimliği `taslak` paketlerinde bulamadığı için kullanılamadı) → sorun satırı yok (`[]`, `[]`). Altı alıntı metinde birebir, sayfalar doğru (§4.3 s.2, §4.2 s.1, §4.1 s.1, §4.6 s.3).
- Mükerrer etken kontrolü (ATC): `data/drug_identity.json`'da `atc: C01EB15` taşıyan 7 ürünün hepsi tek etken ("Trimetazidin Dihidroklorür"). `rules/kub/onayli/` içinde 249 etken var; ad/ATC eşlemesiyle C01EB15'e yalnız `trimetazidin` düşer, başka etken yok. `_sources.json`'da `TRIMETAZIDIN` → `trimetazidin-dihidroklorid_9317f9580824e6b8`, tek kayıt. Mükerrer yok. Eski Carmetadin belgesi (`8da7c0f995a27b11`) `on_dolum_k166c/` ve `onayli/` içinde yok (K169-1 ile silinmiş).
- `rules/kub/onayli/trimetazidin.json` taslakla alan alan özdeş (sıralı JSON karşılaştırması); yeni, henüz izlenmeyen/değişmiş dosya olarak çalışma ağacında.
