# klinik-triyad sözlüğü

Türkçe poliklinik reçetesini üç açıdan (tanı ↔ ilaç, lab ↔ ilaç, ilaç ↔ ilaç ve hasta) denetleyen ajanın alan dili. Kod, belge ve sohbet bu terimleri aynı anlamda kullanır.

## Akış

**Okuma (1. çağrı)**:
Modelin serbest metin notu, yazıldığı gibi alanlara döktüğü JSON. Hesap ve birim çevirme içermez; yazılmayan alan boş kalır.
_Avoid_: çıkarım, özetleme

**Araç**:
Okunan alanlardan değerleri hesaplayan ve kural tablolarını uygulayan deterministik katman. Bulgu döner, karar vermez.
_Avoid_: fonksiyon çağrısı, tool seçimi

**Karar (2. çağrı)**:
Modelin okumayı ve araç çıktısını görüp kısa düşünme ile karar etiketi, gerekçe, lab ve eksik bilgi satırlarını yazdığı çağrı.

**Yazım denetimi**:
Aynı vakanın ek yazımlarla yeniden çalıştırılması; kararlar çelişirse sonuç DEVRET. Değişmezlik (a)'nın çıkarımdaki uygulamasıdır.

**Ek yazım**:
Aynı vakanın eşdeğer ilaç adı, format, kısaltma ya da yazım hatasıyla yazılmış hali. Doğrulayıcının kararı ek yazımlarda değişmez.

## Kurallar ve bulgular

**Kural tablosu**:
Tek bir resmî kaynaktan (SUT EK-4/D, EK-4/E, EK-4/A, KÜB, Özarda, EUCAST, ilaclardb, kılavuz) üretilen ve geçerlilik aralığı taşıyan kural kümesi.

**Kural tabanı**:
Aracın kullandığı bütün kural tablolarının toplamı.

**Geçerlilik aralığı**:
Bir kural tablosunun yürürlükte olduğu tarih aralığı. Başlangıcı kural sürüm tarihidir; güncel tablonun sonu boştur. Reçete tarihi aralığın sonundan sonraysa DEVRET.
_Avoid_: tek başına "sürüm tarihi" (aralığın yalnız başlangıcıdır)

**Eylem**:
Bir kuralın kendi sözcüğüyle söylediği sonuç (ör. KONTRENDIKASYON, DOZ_SINIRI, UYAR). Karar etiketiyle aynı şey değildir; eylemden karar etiketine eşleme tek yerde tanımlıdır.
Eylem değerleri: KONTRENDIKASYON, DOZ_SINIRI (bulguda: sınır aşıldı), UYAR, UYGUN (kural uygulandı, sorun yok; KÜB'de "ayar gerekmez"), VERI_SINIRLI (KÜB "veri sınırlı" diyor), MEVZUAT_UYUMSUZ, KURAL_EKSIK, KAPSAM_DISI (çocuk hasta, geçerlilik dışı tablo).
_Avoid_: karar, aksiyon

**Bulgu**:
Aracın tek bir kontrol için döndürdüğü sonuç: kontrol türü, ilgili ilaçlar, değer ya da aralık, uygulanan kural ve kaynağı, eylem kümesi.
_Avoid_: uyarı, sonuç

**Eylem kümesi**:
Bir bulgunun, eksik bilginin bütün geçerli değerlerinde aldığı eylemlerin kümesi. Tek elemanlıysa bulgu belirlidir; değilse eksik alan da bulguya yazılır.

**Kural eksik**:
Bir ilaç ya da durum için kural tabanında kural ya da gereken veri (ör. (\*) maddede endikasyon) bulunmaması. DEVRET'e götürür.

**Kimlik çözümü**:
Okunan ilaç adının etken maddeye ve ATC koduna çevrilmesi. Yalnız normalize tam eşleşme kabul edilir; çözülemeyen ilaç DEVRET'e gider.
_Avoid_: bulanık ilaç eşleme

**Klinik bulgu**:
Hastaya doğrudan risk taşıyan bulgu (böbrek ya da lab eşiği, etkileşim, gebelik, alerji, direnç, mükerrer tedavi, risk skoru).

**Mevzuat bulgusu**:
SGK koşulunun sağlanmadığını gösteren bulgu (EK-4/D katılım payı muafiyeti, EK-4/E reçete yetkisi). Klinik yasak değildir.

## Karar

**Karar etiketi**:
Kararın `[AKSIYON]` satırındaki yedi değerden biri: ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET.
_Avoid_: eylem

**Doğrulayıcı**:
Bulguları tek bir karar etiketine çeviren kural: en ağır klinik bulgu seçilir, klinik bulgu yoksa mevzuat bulgusu; eylem kümesi belirsizse SOR, kural eksikse DEVRET. Tehlikeli hata (HHR) tanımı da buradadır.

**Etiketleyici**:
Doğrulayıcıyı not üreticisinin vakalarına uygulayıp altın karar etiketini üreten bileşen.

## Değişmezlik

**Değişmezlik (b)**:
Eksik bilginin bütün geçerli değerleriyle denenmesi. Eylem kümesi tek elemanlı değilse karar SOR olur ve istenen bilgi yazılır.
_Avoid_: eksik veri tahmini, varsayılan değer atama

**Değişmezlik (a)**:
Aynı vakanın ek yazımlarında modelin kararının aynı kalması. Değişirse DEVRET.

## Veri

**Not üreticisi**:
Şablonla sentetik Türkçe poliklinik notu ve o notun altın okumasını birlikte üreten bileşen.

**Altın okuma**:
Not üreticisinin bildiği, notun doğru okuma JSON'u.

**KÜB fikstürü**:
Testler için elle kurulan, KÜB şemasına uyan küçük kural seti. Kural tabanının parçası değildir.
_Avoid_: mini taban

**Doğrulama kümesi**:
SFT'yi ölçmek için eğitimden ayrık tohumlarla üretilen küçük vaka kümesi. Test seti değildir.
_Avoid_: test seti
