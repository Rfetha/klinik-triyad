# klinik-triyad sözlüğü

Türkçe poliklinik reçetesini üç açıdan (tanı ↔ ilaç, lab ↔ ilaç, ilaç ↔ ilaç ve hasta) denetleyen ajanın alan dili. Kod, belge ve sohbet bu terimleri aynı anlamda kullanır. Başlıklar Türkçe terimdir; her terimin kod adı İngilizce yazılır (K97, K99). Tez v0'daki Türkçe karşılıklar `Tezde:` ya da "tezde" notuyla belirtilir; tam eşleme `docs/thesis/mapping.md`'dedir.

## Akış

**Okuma (1. çağrı)**:
Kod: `Reading`, `reading`. Tezde: `okuma`.
Modelin serbest metin notu, yazıldığı gibi alanlara döktüğü JSON. Hesap ve birim çevirme içermez; yazılmayan alan boş kalır.
_Avoid_: çıkarım, özetleme

**Araç**:
Kod: `tools` (`run_checks`). Tezde: `araç`, `calistir`.
Okunan alanlardan değerleri hesaplayan ve kural tablolarını uygulayan deterministik katman. Bulgu döner, karar vermez.
_Avoid_: fonksiyon çağrısı, tool seçimi

**Karar (2. çağrı)**:
Kod: `Decision`, `DecisionOutput`. Çıktı satırları `[DECISION]`, `[RATIONALE]`, `[LAB]`, `[MISSING: alan_adı]` (tezde `[AKSIYON]`, `[GEREKÇE]`, `[EKSİK]`).
Modelin okumayı ve araç çıktısını görüp kısa düşünme ile karar etiketi, gerekçe, lab ve eksik bilgi satırlarını yazdığı çağrı.

**Yazım denetimi**:
Aynı vakanın ek yazımlarla yeniden çalıştırılması; kararlar çelişirse sonuç DEFER (tezde DEVRET). Değişmezlik (a)'nın çıkarımdaki uygulamasıdır.

**Ek yazım**:
Aynı vakanın eşdeğer ilaç adı, format, kısaltma ya da yazım hatasıyla yazılmış hali. Doğrulayıcının kararı ek yazımlarda değişmez.

## Kurallar ve bulgular

**Kural tablosu**:
Kod: `TableMeta` (`rules/` altındaki tablolar). Tek bir resmî kaynaktan (SUT EK-4/D, EK-4/E, EK-4/A, KÜB, Özarda, EUCAST, ilaclardb, kılavuz) üretilen ve geçerlilik aralığı taşıyan kural kümesi.

**Kural tabanı**:
Kod: `RuleBase`. Aracın kullandığı bütün kural tablolarının toplamı.

**Geçerlilik aralığı**:
Bir kural tablosunun yürürlükte olduğu tarih aralığı. Başlangıcı kural sürüm tarihidir; güncel tablonun sonu boştur. Kod: `TableMeta.valid_until`; başlangıç `rule_version_date`. Reçete tarihi aralığın sonundan sonraysa DEFER (tezde DEVRET).
_Avoid_: tek başına "sürüm tarihi" (aralığın yalnız başlangıcıdır)

**Eylem**:
Kod: `FindingAction`. Bir kuralın kendi sözcüğüyle söylediği sonuç (ör. CONTRAINDICATED, DOSE_LIMIT, WARN). Karar etiketiyle aynı şey değildir; eylemden karar etiketine eşleme tek yerde tanımlıdır (`ACTION_TO_LABEL`).
Eylem değerleri: CONTRAINDICATED, DOSE_LIMIT (bulguda: sınır aşıldı; tezde DOZ_SINIRI), WARN, NO_ISSUE (kural uygulandı, sorun yok; KÜB'de "ayar gerekmez"; eski UYGUN), LIMITED_DATA (KÜB "veri sınırlı" diyor), REGULATORY_MISMATCH, RULE_MISSING, OUT_OF_SCOPE (çocuk hasta, geçerlilik dışı tablo).
_Avoid_: karar, aksiyon

**Bulgu**:
Kod: `Finding` (`findings`). Aracın tek bir kontrol için döndürdüğü sonuç: kontrol türü, ilgili ilaçlar, değer ya da aralık, uygulanan kural ve kaynağı, eylem kümesi.
_Avoid_: uyarı, sonuç

**Eylem kümesi**:
Kod: `Finding.action_set`. Bir bulgunun, eksik bilginin bütün geçerli değerlerinde aldığı eylemlerin kümesi. Tek elemanlıysa bulgu belirlidir; değilse eksik alan da bulguya yazılır.

**Kural eksik**:
Bir ilaç ya da durum için kural tabanında kural ya da gereken veri (ör. (\*) maddede endikasyon) bulunmaması. DEFER'e götürür (`RULE_MISSING`).

**Kimlik çözümü**:
Kod: `IdentityResolver`, `Resolution`. Okunan ilaç adının etken maddeye (`active_ingredient`) ve ATC koduna çevrilmesi. Yalnız normalize tam eşleşme kabul edilir; çözülemeyen ilaç DEFER'e gider.
_Avoid_: bulanık ilaç eşleme

**Klinik bulgu**:
Hastaya doğrudan risk taşıyan bulgu (böbrek ya da lab eşiği, etkileşim, gebelik, alerji, direnç, mükerrer tedavi, risk skoru).

**Mevzuat bulgusu**:
Kod: `is_regulatory_finding`, `REGULATORY_CHECKS`. SGK koşulunun sağlanmadığını gösteren bulgu (EK-4/D katılım payı muafiyeti, EK-4/E reçete yetkisi). Klinik yasak değildir.

## Karar

**Karar etiketi**:
Kod: `DecisionLabel`. Kararın `[DECISION]` satırındaki yedi değerden biri: APPROVE, WARN, ADJUST_DOSE, CONTRAINDICATED, REGULATORY_MISMATCH, ASK, DEFER (tezde ONAYLA, UYAR, DOZ_DÜZELT, KONTRENDİKASYON, MEVZUAT_UYUMSUZ, SOR, DEVRET).
_Avoid_: eylem

**Doğrulayıcı**:
Kod: `verifier` (`decide`). Tezde: `doğrulayıcı`, `karar_ver`. Bulguları tek bir karar etiketine çeviren kural: en ağır klinik bulgu seçilir, klinik bulgu yoksa mevzuat bulgusu; eylem kümesi belirsizse ASK, kural eksikse DEFER. Tehlikeli hata (HHR) tanımı da buradadır (`is_hazardous_error`).

**Etiketleyici**:
Kod: `generator` paketinde (henüz açılmadı). Doğrulayıcıyı not üreticisinin vakalarına uygulayıp altın karar etiketini üreten bileşen.

## Değişmezlik

**Değişmezlik (b)**:
Eksik bilginin bütün geçerli değerleriyle denenmesi. Eylem kümesi tek elemanlı değilse karar ASK olur ve istenen bilgi `[MISSING: alan_adı]` satırına (Okuma alan adıyla) yazılır.
_Avoid_: eksik veri tahmini, varsayılan değer atama

**Değişmezlik (a)**:
Aynı vakanın ek yazımlarında modelin kararının aynı kalması. Değişirse DEFER.

## Veri

**Not üreticisi**:
Kod: `generator` paketinde (henüz açılmadı). Şablonla sentetik Türkçe poliklinik notu ve o notun altın okumasını birlikte üreten bileşen.

**Altın okuma**:
Kod: `Reading` biçiminde. Not üreticisinin bildiği, notun doğru okuma JSON'u.

**KÜB fikstürü**:
Kod: `kub_fixture.json` (`tests/fixtures/kub/`). Testler için elle kurulan, KÜB şemasına uyan küçük kural seti. Kural tabanının parçası değildir.
_Avoid_: mini taban

**Doğrulama kümesi**:
SFT'yi ölçmek için eğitimden ayrık tohumlarla üretilen küçük vaka kümesi. Test seti değildir.
_Avoid_: test seti
