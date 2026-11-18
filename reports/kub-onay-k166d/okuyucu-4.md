# K166 d partisi · okuyucu 4 · UÇ kayıtları

Dilim: paket dizini 26-33 (8 belge): semaglutid, sitarabin, teofilin, tofasitinib, valproat, vortioksetin, brekspiprazol, doksazosin. Sekiz belgenin sekizi de validate'ten çıkış 0 ile geçti. MÜKERRER yok (ATC karşılaştırması `rules/kub/onayli/` 249 etkenle yapıldı; teofilin için not aşağıda).

## UÇ 1 · sitarabin_ad587126bdc3daea · `bands` (orta derece [30,60))
- a) Yazılmadı (uygulandı): bantlar yalnız [null,30) CI (§4.3 şiddetli) ve [60,90) WARN (§4.4 hafif). measure GFR.
- b) [30,60) WARN eklenir ve CrCl <60 sayısal eşik sayılır (measure CrCl olur, sözel bantlar da CrCl'ye geçer).
- Alıntı (§4.2 s.2): "Böbrek yetmezliği durumunda dozun azaltılması gerekebilir. Kreatinin klirensi 60ml/dak.’dan düşükse beraberinde nörotoksisite riskinde bir artış olur."
- Neden çözülmüyor: sayısal eşik cümlesinde eylem fiili yok (yalnız risk). Doz azaltımı cümlesi derecesiz ve mg vermiyor. Eylemsiz risk cümlesinin böbrek bandına dönüşüp dönüşmeyeceğini K131/K143 söylemiyor. Etkileşimdeki eylemsiz PK → WARN kuralı (K140-6) yalnız etkileşim içindir.

## UÇ 2 · vortioksetin_f84fab60879b40bf · `interactions[30..40]` (CYP2D6 zayıf metabolizörlerde güçlü CYP3A4 / CYP2C9 inhibitörleri)
- a) WARN (uygulandı): bu bir hasta (genotip) koşullu cümle (K156-4, K169-3 "§4.5'te hasta koşullu dikkat cümlesi WARN").
- b) DOSE_LIMIT: K155-1'deki koşullu doz azaltımı ("düşünülebilir").
- Alıntı (§4.5 s.6): "Güçlü CYP3A4 inhibitörleri (itrakonazol, vorikonazol, klaritromisin, telitromisin, nefazodon, konivaptan ve HIV proteaz inhibitörlerinin birçoğu) ve CYP2C9 inhibitörlerinin (flukonazol ve amiodaron gibi), CYP2D6 zayıf metabolize edicilere eş zamanlı verilmesi (bkz. Bölüm 5.2) spesifik olarak araştırılmamıştır." / "Bireysel hasta yanıtına bağlı olarak, CYP2D6 zayıf metabolize ediciler ile birlikte güçlü bir CYP3A4 veya CYP2C9 inhibitörü kullanılırsa daha düşük bir vortioksetin dozu düşünülebilir."
- Neden çözülmüyor: K155-1 (doz fiili, koşullu da olsa DOSE_LIMIT) ile K156-4/K169 (hasta koşulu → WARN) çatışıyor. Ayrıca flukonazol genel popülasyonda "Doz ayarlaması gerekmez" (s.6); satır yalnız PM cümlesinden geliyor.

## UÇ 3 · doksazosin_25c88c649098d2f2 · `interactions[0..3]` (PDE-5 inhibitörleri, sildenafil, tadalafil, vardenafil)
- a) WARN (uygulandı): "dikkatli olunmalıdır".
- b) DOSE_LIMIT: partner "mümkün olan en düşük dozla" başlatılır (k166c paliperidon–levodopa için koordinatör (b) seçti).
- Alıntı (§4.4 s.3): "Ayrıca, PDE-5 inhibitörü ile tedaviye mümkün olan en düşük dozla başlanması ve doksazosin alımını takiben 6 saatlik bir zaman aralığı bırakılması tavsiye edilir."
- Neden çözülmüyor: P18 kural 12 ("en düşük doz") karara bağlanmadı. Paliperidon seçimi K kaydına girmedi.

## UÇ 4 · semaglutid_50728fe60cca626c · `bands[0]` ([null,30))
- a) LIMITED_DATA (uygulandı): aynı derecede üç sözel ifade var. K59-1 sırasında klinik DEVRET (LIMITED_DATA), UYAR'ın ve NO_ISSUE'nun üstünde.
- b) WARN: son evre "önerilmemektedir" hükmü şiddetli bandın tamamına yazılır.
- Alıntı (§4.2 s.2): "Hafif, orta veya şiddetli böbrek yetmezliği olan hastalar için doz ayarlaması gerekmemektedir. Şiddetli böbrek yetmezliği olan hastalarda semaglutidin kullanımı ile ilgili deneyim sınırlıdır. Son evre böbrek yetmezliği olan hastalarda RYBELSUS® önerilmemektedir"
- Neden çözülmüyor: kılavuz §5'teki K37 sırası (CI > DOSE_LIMIT > WARN > NO_ISSUE) LIMITED_DATA'yı içermiyor. Son evre [null,30)'un alt kümesi ve sayısız; ayrı bant olamıyor (§5 son madde).

## Not (UÇ değil)
- teofilin: tabanda teofilin yok. Ancak ilaclardb'de teofilin ürünlerinin (POLTEOFILIN, NEOFLEKS ... TEOFILIN) ham etken alanı "Sefaklor Monohidrat" yazılı (ATC R03DA04). Onaylı `sefaklor` ile görünen ATC ortaklığı bu veri hatasından geliyor; MÜKERRER sayılmadı.
