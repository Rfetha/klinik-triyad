# K166 c partisi: yazar uç kararlarının uygulanması (K169-1, K169-2)

Tarih: 2026-11-18. Kapsam: yalnız `rules/kub/on_dolum_k166c/` taslakları ve `rules/kub/scope_k166c.json`. Onaylı taban (`rules/kub/onayli/`, `kub.json`) ve `kub_approved build` çalıştırılmadı.

## 1. Metilprednisolon (`metilprednisolon_4bf5fd971a1b8403`, K169-2)

- `interactions[24]` siklosporin, `[25]` KLARİTROMİSİN, `[26]` ERİTROMİSİN: WARN → **DOSE_LIMIT**.
- Gerekçe: Tablo 1'in s.14'teki "İmmünosüpresan - SİKLOSPORİN / Makrolid Antibakteriyel - KLARİTROMİSİN - ERİTROMİSİN" satırı, s.13'teki "CYP3A4 İNHİBİTÖRLERİ (ve SUBSTRATLARI)" hücresinin sayfa sonunda bölünmüş devamı. Eylem o hücrenin "Doz ayarlaması gerekebilir." cümlesinden geliyor (K155-1, K156-7).
- Alıntılar değişmedi. s.13'teki eylem cümlesi partner adını içermiyor. Alıntı tek sayfayla sınırlı olduğu için iki parça tek alıntıda birleşemiyor. Bu yüzden partner adının geçtiği s.14 alıntısı kaldı, s.13 bağlantısı nota yazıldı (`interactions[25]` notu; [24] ve [26] için de geçerli).

## 2. Trimetazidin: esas belge değişimi (K169-1)

- Eski: `trimetazidin_8da7c0f995a27b11` (Carmetadin, OCR bozuk). Taslak ve notlar silindi.
- Yeni: `trimetazidin-dihidroklorid_9317f9580824e6b8` (Servier VASTAREL MR 35 mg). Adı metin dosyasının adından geliyor; paketlerdeki `<metin dosyası adı>` düzeni korundu. `active_ingredient` yine "trimetazidin".
- `_packets.json`: trimetazidin girdisinde `document_id`, `text_path`, `output_path` ve `notes_path` yeni belgeye çevrildi.
- `scope_k166c.json`: TRIMETAZIDIN öğesinde `document_id` 9317f9580824e6b8 oldu, `text_path` da buna göre değişti. `etken` "TRIMETAZIDIN" olarak kaldı (13 ürünlü kök; ürünler kurala ad önekiyle eşlendiği için tuz adlı kök kapsamı daraltırdı).

### Trimetazidin kuralı (yeni taslak)

| Alan | Değer | Kaynak |
|---|---|---|
| measure | CrCl | §4.3 s.2 |
| bands[0] | [null,30) CONTRAINDICATED | §4.3 s.2 "Ciddi böbrek yetmezliği (kreatinin klerensi <30 mL/dk)." |
| bands[1] | [30,61) DOSE_LIMIT 35 mg/gün | §4.2 s.1 "kreatinin klerensi 30-60 mL/dk ... günde bir tablettir (1 x 35 mg)." |
| normal_max_mg_per_day | null | "Sabah ve akşam ... 1 tablet": toplam için 2×35 hesabı gerekir (K140-2) |
| indication | stabil anjina pektoris, ekleme tedavisi (1 öğe) | §4.1 s.1 |
| pregnancy | WARN | §4.6 s.3 "gerekli olmadıkça gebelik döneminde kullanılmamalıdır." |
| hypersensitivity | ["trimetazidin"] | §4.3 s.2 "Etkin maddeye ..." (K140-1) |
| interactions | [] | §4.5 s.3 "Herhangi bir ilaç etkileşimi tanımlanmamıştır." |
| lab, conflicts | [] | |
| kub_date | null | §10 KÜB yenilenme tarihi boş (K133) |
| source | KÜB §4.2, s.1 | |

Notlarda (8 öğe) şunlar duruyor: belge değişimi; kub_date; §4.4'teki orta böbrek "dikkatli" ifadesi (WARN), aynı aralıkta daha ağır olan DOSE_LIMIT kaldı (K37); normal_max hesabı; §4.4 "antihipertansif tedavi alan hastalarda ... düşmeler" cümlesi çift sayılmadı (K140-4, K141-10, K156-2); hypersensitivity adı; gebelik.

## 3. Denetim

- `validate --document metilprednisolon_4bf5fd971a1b8403`: 1/1, sorun yok, çıkış 0.
- `validate --document trimetazidin-dihidroklorid_9317f9580824e6b8`: 1/1, sorun yok, çıkış 0.
- `validate` (bütün paketler): 50/50, sorun yok, çıkış 0.
- Not: `--document 9317f9580824e6b8` (yalnız kimlik numarası) "bilinmeyen belge kimliği" verip 2 ile çıkar. Paketlerde kimlik tam adla yazılı.

## 4. Açık konu: onaylı tabana birleştirme (karar gerekli)

Salt okuma denetimi yapıldı (`kub_approved._collect`, build yok). Sonuç: `kaynak bulunamadı: TRIMETAZIDIN (doc_id=8da7c0f995a27b11)`. `kub_approved.select_sources` belgeyi kapsamdaki `document_id`'den değil, `primary.json`'daki `root → doc_id` eşlemesinden bulur. O eşleme TRIMETAZIDIN için hâlâ 8da7c0f995a27b11'i veriyor. k166c, `K166_PARTIES` listesinde henüz yok, bu yüzden bugün hiçbir şey kırılmıyor. Ama birleştirmeden önce şu seçeneklerden biri seçilmeli:

- (a) Kapsamda `etken` "TRIMETAZIDIN DIHIDROKLORID" olur. Kod değişmez. Ama onaylı kuralın adı tuz adı olur. "TRIMETAZIDIN" etkenli 13 ürün öneki tutmadığı için kurala eşlenmez, kapsam düşer.
- (b) `kub_approved`, K166 partilerinde kapsamdaki `document_id`'yi kullanır. Bu küçük bir kod değişikliği. Genel değişiklik olamaz, çünkü K153 kapsamındaki 5 etkende (tamsulosin, spironolakton, ibuprofen, pemetrekset, gabapentin) kapsamdaki belge kasıtlı olarak `primary.json`'dan farklı (altın belgeler).
- (c) `primary.json`'da TRIMETAZIDIN kökünün belgesi 9317 yapılır. Bu dosya `kub_primary` ile üretiliyor; elle düzeltme `kub_primary check`'i bozar. Üreticiye bir esas belge seçimi istisnası eklemek gerekir.

## 5. Yeni uç

Yok (0). Trimetazidin taslağı K169-1 gereği ayrıca incelenecek.
