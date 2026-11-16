# Gerçek dil katmanı (3. test katmanı): havuz ve kurallar

Kart 1.8.i. Tezdeki adı `data/gercek_dil_kural.md` (K101: yeni dosya adı İngilizce). Bu dosya yalnız kural notudur; vaka çıkarımı bu kartın kapsamı dışındadır ve İP4'te yapılır (tez §5.2: 12-24 saat).

## Kurallar (tez §4.3, K19-K21)

- **Hedef ve havuz (K19):** ~15-20 vaka; P19'daki 45 makalelik DergiPark havuzundan kurulur, arama genişletilmez. Katman yalnız betimsel raporlanır, genelleme iddiası kurulmaz (tez R13 önlemi).
- **Zamanlama (K20):** böbrek değeri ilaçtan sonra (olay sırasında) ölçülmüş vaka alınmaz. P19'da etiketlenebilir 10 vakanın 3'ü bu yüzden düşer (tez §4.3 P19 kutusu).
- **Niteleyici böbrek ifadesi (K21, K63):** yalnız "böbrek fonksiyonları normal" yazan vaka K21'e göre etiketlenir (kreatinin yoksa eGFR ≥ 60 kabul; CrCl bilinmiyor).
- **Paylaşım:** makale metni yayımlanmaz; yalnız DOI/URL ve etiket paylaşılır (tez §4.1). Etiketlenebilir 13 vakanın hiçbiri CC BY ya da CC BY-SA değildir (P19).
- **Etiket:** doğrulayıcı verir (Kart 1.2); elle çıkarılan alanlar Okuma şemasına (`schemas/reading.schema.json`) uyar.

## Kaynak

- Pilot: `pilots/dergipark/sonuc.md`, `pilots/dergipark/ornekler.json` (salt-okunur).
- Üreticideki yazım gürültüsü (Kart 1.8.b) yalnız `sonuc.md`'deki kalıpları kullanır ("kreatin", "GFR 50ml/sn", "3X2,25 gr"); makale metni repoya kopyalanmaz.
