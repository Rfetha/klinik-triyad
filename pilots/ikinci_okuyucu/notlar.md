# İkinci okuyucu notları

52 belge okundu: Grup A'dan 15, Grup B'den 37. 2.000 bayttan küçük 5 taranmış belge atlandı. Yalnız `kub\txt` ve `kub_genis\txt` açıldı. Yardımcı betikler `_araclar\` altında: `kes.py` 4.2–4.4'ten anahtar kelimeli satırları kesiyor, `yaz.py` JSON'u üretiyor.

## Zor belgeler
- **gentamisin**: Tabloda CrCl, kan üresi ve doz sütunları düzleşmiş. Sütunları elle eşleştirdim. 5-10 bandındaki "80 mg/48 saat" kaydını günlük 40 mg saydım.
- **sefodizim**: Böbrek tablosu çıkarımda 4.3'ün altına kaymış. CrCl ve SCr eşikleri birlikte veriliyor.
- **dabigatran (2 belge)**: Birden çok endikasyon tablosu var ve 30-50 bandındaki azaltım koşullu ("düşünülmeli"). 110 mg belgesinde ortopedi (normal 220) ile SPAF (normal 300) ayrı.
- **pirazinamid**: OCR metni, Türkçe karakterler bozuk ("Btibrek"). **levokloperastin**: kodlama bozuk (÷, Õ).
- **gefitinib**: "≤" karakteri kaybolmuş ("klirensi  20").
- **tavşan ATG**: Böbrek paragrafı IVIG'den kopyalanmış gibi duruyor.
- **pembrolizumab**: 6.900 satır. Böbrek içeriği iki farklı türden: BY doz kuralı ve immün nefrit yönetimi.

## Kılavuzda belirsiz kalan kurallar
1. **Öncelik kuralı "ayar gerekmez + veri sınırlı" birleşiminde**: Kural ii-U'yu iii'nin üstüne koyuyor. Bu yüzden etanersept, risdiplam ve emicizumab ii-U oldu, oysa asıl mesajları "ayar gerekmez". Bu birleşim iii mü, ii-U mu?
2. **Eşik + "durdur/kes"**: Spironolaktonda SCr >4 mg/dL'de "tedavi durdurulmalı" yazıyor. Bunu "önerilmez"den güçlü sayıp i-E dedim. Ancak `kontr` ve `azalt` alanlarına sığmıyor.
3. **İlaca bağlı böbrek toksisitesi eşikleri**: Pembrolizumabın nefrit derecelendirmesinde kreatinin eşikleri var (>1,5-3×ÜNL ara ver, >3×ÜNL bırak). Bunları BY kuralı saymadım ve belgeyi ii-U yaptım. Sayılırsa i-E olur.
4. **"Önerilmez" ile "sınırlı veri" aynı cümlede**: Alendronatta "<35 sınırlı deneyim olduğundan önerilmez" yazıyor. Bunu i-E saydım; i-B tanımındaki "veri sınırlı" ile çakışıyor.
5. **`azalt` için bant sınırı**: Kılavuz örneklerinde "50-79 → 80" de var, "30-50 → 50" de. "45-59" ya da "30-59" bantlarında 60'ı seçtim (normal bandın alt sınırı).
6. **"Düşünülebilir/düşünülmeli" azaltımlar**: Metforminde 60-89 bandında maksimum değişmiyor ve yalnız azaltım düşünülebileceği yazıyor; bunu saymadım (azalt=60). Dabigatranda 30-50 bandında sayısal bir öneri (220 mg) olduğu için saydım (azalt=50).
7. **Titrasyonlu azaltılmış dozda `azalt_maks`**: Krizotinibde başlangıç 250 mg, sonra 400 mg'a çıkılabiliyor. Silodosinde başlangıç 4 mg, sonra 8 mg'a çıkılabiliyor. Başlangıç dozunu yazdım.
8. **Günlük olmayan dozlarda `normal`**: Alendronat haftada bir 70 mg. Gentamisin mg/kg ama İYE için ayrıca 160 mg verilmiş. İbuprofende 2400 mg sınır, gerekirse 3200. İlk ikisinde null, ibuprofende 2400 yazdım.
9. **Birden çok endikasyonda `normal`**: Dabigatran 110 mg ve venlafaksin belgelerinde en yüksek endikasyon dozunu aldım.
10. **Koşullu kontrendikasyon**: Bivalirudinde "GFR<30 ve diyalize bağımlı" geçiyor. Kılavuz gereği kontr=30 yazdım, koşulu `not`'a koydum.
11. **"Kullanılmamalıdır" ama gerekçe etkililik**: Venorutonda "böbrek hastalığına bağlı ödemde kullanılmamalı" yazıyor. Bunu ii-E saydım; BY doz kuralı olmadığı düşünülürse iv olur.
12. **"En düşük doz/hız" ifadesi**: ATG'de geçen bu ifade ii-E mi, ii-U mu? Ben ii-U dedim.
13. **"Başlık var, altı yalnız karaciğer"**: Demir proteinsüksinilatta "Böbrek/Karaciğer yetmezliği" başlığının altında yalnız karaciğer var. "Başlık olup altı boş" kuralına göre iv dedim.
