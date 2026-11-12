# Karar kaydı (K46+)

Tez önerisindeki K1-K45, `docs/tez/tez_klinik_triyad_v0.md` sonundaki "Karar kaydı" bölümündedir. Tez donmuş olduğu için sonraki kararlar burada, numara sırasıyla devam eder.

Biçim (tezdeki kayıtla aynı):

- **K46** (YYYY-AA-GG, kararı veren) Karar. Gerekçe. Etkilediği tez bölümü ya da kart (§…, Kart …).

## Kararlar

- **K46** (2026-11-12, yazar) EUCAST klinik sınır değer tabloları **v16.1** (İngilizce; geçerlilik 24.06.2026-31.12.2026) sabitlenir. K40'ın "tek sürüm" seçimidir; v16.0'ın Türkçe çevirisi bir sürüm eski. Kart 1.1.h-i, 1.2.i.
- **K47** (2026-11-12, yazar) 1. çağrı okuma şemasına tezdeki alanlara ek olarak şunlar girer: `bobrek_normal_yazili` (true/false/null; "böbrek fonksiyonları normal" ifadesi, araç bunu eGFR ≥ 60 aralığına çevirir, K21), `gebelik_hafta` (sayı/null; `gebelik` true/false/null kalır), `kultur` bir liste (`[{etken, numune, antibiyogram: [{antibiyotik, sonuc, mic}]}]`; birden çok etken olabilir). Model yine hesap yapmaz, yazılanı işaretler. §3.5, Kart 1.5.b.
- **K48** (2026-11-12, yazar) EK-4/D'de (\*) işaretli maddede endikasyon verisi yoksa araç "kural eksik" bulgusu döner → DEVRET (K7 mantığı; sessiz varsayım yok). Not üreticisi T1 eğitim vakalarında (\*) maddeyi yalnız endikasyon verisi varsa kullanır. KÜB §4.1'den endikasyon çıkarma 1.7'nin kapsamına eklenir (K38'de yoktu). Dayanak: EK-4/D dipnot 2. §0.1, §3.2 T1, Kart 1.2.h, 1.7, 1.8.
- **K49** (2026-11-12, yazar) Yaş yazılmamışsa değişmezlik (b) uç değerler olarak 18 ve 90'ı dener (P11 ile aynı; tez yalnız "uç değerler yeter" diyor). Yazılı yaş 18'den küçükse "çocuk hasta, kapsam dışı" bulgusu → DEVRET; CKD-EPI 2021 erişkin içindir ve tezde çocuk hasta kapsamı yok. §3.3, Kart 1.2.d.
- **K50** (2026-11-12, yazar) Mükerrer tedavi bütün sınıflarda ATC 3. düzeyde karşılaştırılır (K44'ün düzey seçimi; tezdeki NSAİİ örneği ancak bu düzeyde eşleşir). Kart 1.2.h.
- **K51** (2026-11-12, yazar) Risk skoru **CHA₂DS₂-VA** (ESC 2024 AF kılavuzu, cinsiyet puanı yok) ve HAS-BLED. Eşikler kılavuz metninden kaynağıyla `kural/skor_kilavuz.md`'ye yazılır (K41'in sürüm seçimi). Kart 1.1.k, 1.2.j.
- **K52** (2026-11-12, yazar) Her kural tablosu bir **geçerlilik aralığı** taşır: başlangıç (kural sürüm tarihi, K31) ve son (güncel tabloda boş). Reçete tarihi geçerlilik sonundan sonraysa DEVRET. Gerekçe: tezdeki "kural sürümü reçete tarihinden eskiyse DEVRET" ifadesi harfiyen uygulanırsa her vaka DEVRET olur, çünkü her tablo gelecekteki reçeteden eskidir. RS3 için eski tabloya sonraki değişikliğin tarihi geçerlilik sonu olarak yazılır (ör. 2025-12 tablosu → 2026-04-16). §3.2 T1, §6.4, Kart 1.1, 1.2, 3.6.
- **K53** (2026-11-12, yazar) Düşünme modu çağrıya göre ayarlanır: 1. çağrıda (okuma, JSON şemasıyla zorlanır) **kapalı**, 2. çağrıda (karar, `<think>` ≤ 250 token) **açık**. Gerekçe: düşünen model okumada birim çevirip yazabilir, araç bunu bir kez daha çevirir (P13'te modelin kendi hesabı 0/9); şema zorlamasıyla çatışma olmaz; CPU'da vaka başına ~15 sn kazanılır. Bayrak yalnız `secilen_ayar.py`'de durur; SFT ve çıkarım aynı yerden okur (R19). 2027-02'de (Kart 1.9.d) okuma istemlerinde sinyalli grup oranı düşükse iki yol değerlendirilir: K27'deki yedek (okuma GRPO'dan çıkar) ya da okumada düşünmeyi açıp yeniden ölçmek. §3.5, §3.7, Kart 1.3, 1.4, 1.9.
- **K54** (2026-11-12, yazar) Araç ve testler ATC kodunu ilaclardb'den alır. Tezin T3 tablosunda Arveles için yazılan M01AE01 ibuprofenin kodudur; Arveles'in etken maddesi deksketoprofen, kodu M01AE17. 3. düzey (M01A) aynı olduğu için mükerrer tedavi sonucu değişmez. §3.2 T3, Kart 1.2.h, 1.2.l.
