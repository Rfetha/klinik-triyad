# Yazar onayında bakılacak noktalar (goal gold-1.6 adım 5)

Kaynaklar: tur 2 ajan raporları, review 2 (review2.md), tur 3 ajan raporları. Belge sırası selection.json.

## pembrolizumab_5575e1b5a8d1c258
- interactions[2] aksitinib WARN (§4.4 s.12): alıntıda eylem fiili yok; "karaciğer enzimleri izlenmelidir" s.13'e taşıyor.
- interactions[0]/[1] kortikosteroid, immünosupresan WARN: kaçınma yalnız başlamadan önce; sonra immün reaksiyon tedavisinde kullanılabilir (notta).
- Aksitinib kombinasyonu kalıcı kesme eşikleri (§4.2 s.7; ALT/AST ≥10 ÜNL ya da >3 ÜNL + bilirubin ≥2 ÜNL) bileşik koşul, lab'e yazılmadı.
- lab ">" ile "≥" ayrımı ve "Derece ≥3" koşulu kodlanmadı (D9: alt sınır katsayı).
- pregnancy WARN ("mutlaka gerektirmedikçe … kullanılmamalıdır"); belgede ayrıca "Gebelik kategorisi: D".

## vilazodon_61f3bbdc40277c3b
- interactions[19-21] itrakonazol/klaritromisin/vorikonazol: alıntı s.11 eylem cümlesi; etken adları yalnız s.8 tablo satırında.
- CYP2C8 substratları D14 ile silindi (yalnız in vitro); kılavuzun "artabilir → WARN" okumasıyla yazılabilirdi.
- mefenitoin silindi: "beklenmez" cümlesi CYP2C19'u başlıkta anıyor.
- Koşullu DOSE_LIMIT: eritromisin (orta CYP3A4), digoksin.
- 1.6.b: "hafif, orta veya şiddetli … doz ayarlaması önerilmez" → [null,90) NO_ISSUE, measure GFR (adım 3).

## risdiplam_98cba75cdc1f03a6
- Partner "MATE1 veya MATE2-K aracılığıyla elimine edilen tıbbi ürünler": belge ifadesinden "metformin gibi" çıkarılmış (D16 sınırı). MATE koşullu DOSE_LIMIT (rule 6).
- normal_max 5 yalnız ≥2 yaş ve ≥20 kg için (D2).

## gefitinib_de8a1e834a802984
- bands[0] bozuk "≤" karakteri (U+F0A3) bağlamdan ≤20 okundu; >20 → 21 (D7).
- CYP2D6 substratları koşullu DOSE_LIMIT.

## alendronik-asit_761683161a003788
- int[3] glukokortikoidler tutuldu (§4.4 s.4 etki bildiriyor, risk listesi değil).

## siklobenzaprin_4de92979c9dc62da
- guanetidin/naproksen notu; alkol partner değil (not).
- normal_max null gerekçesi notu eksikti (K144 denetimi) → eklenecek.

## skopolamin-n-butil_757d6e4f74677c53
- "trisiklik antidepresanlar" ve "tetrasiklik antidepresanlar" belgedeki "trisiklik ve tetrasiklik antidepresanlar" ifadesinden bölündü (D16 sınırı).
- normal_max null gerekçesi notu eksikti (K144 denetimi) → eklenecek.

## Genel
- Yeni SSRI/SNRI/TCA adlarında düz kesme işareti ('), belgede kıvrık (’).

## emicizumab_830aed8ccb5963e4
- K143 grup 2'de uygulandı: [null,30) LIMITED_DATA, [30,60) LIMITED_DATA (alıntı §5.2 s.30; §4.2 cümlesi sayfa bölünmesinde), [60,90) NO_ISSUE.
- measure CrCl §5.2 KrKl'den alındı; §4.2'de ölçü adı yok. Kılavuz §5 "aynı bölümde" dar okunursa GFR olur → yazar kararı.
- TMA risk faktörü sınıfı + siklosporin/kinin/takrolimus D10 ile silindi; cümlede "dikkatli olunmalıdır" eylemi var → yazar çift sayarsa 4 satır WARN geri gelir.
- interactions[0] aPCC §4.4 "kaçınılmalıdır" WARN; U/kg doz sınırı var (DOSE_LIMIT olamaz: mg/gün değil).
- interactions[3] anti-fibrinolitikler (yalnız aPCC/rFVIIa ile), interactions[4] bypass edici ajanlar (başlama zamanlaması): yazar kararı.

## gabapentin_f66466dec0bdbb93 / gabapentin_e0dfc731a44c6c7e
- antasit partneri belgenin ifadesi "magnezyum ya da alüminyum içeren ilaçlar (antasit)" (D16); alıntı s.9 iki cümle.
- f664 opioid DOSE_LIMIT / e0df opioid WARN, morfin DOSE_LIMIT: metin farkı (review 2 doğruladı).
- Bant max_mg_per_day aralığın üst ucu ("600-1.800" → 1800).

## silodosin_a111599e0901358c
- partner adları D16: "bu enzim ve taşıyıcılarını inhibe/indükleyen maddeler" (CYP3A4, ADH, UGT2B7, P-gp adları tek başına yok); "barbiruratlar" belgedeki yazım hatası; "PDE - 5 inhibitörleri".
- Antihipertansif parantezi (beta blokör, kalsiyum antagonisti, diüretik) çalışma eş tedavisi, D3 örneği sayılmadı.
- bands[1] [30,51) WARN: 4 mg başlangıç, 1 hafta sonra 8 mg (titrasyon).

## konestat-alfa-rhc1inh_6d8672f518bbbc45
- tPA "aynı anda uygulanmamalıdır" CONTRAINDICATED; zamanlama kısıtı da olabilir.

## pirazinamid_91152a81ece3cfa8
- D11: ALT [3,5) WARN + [5,∞) CONTRAINDICATED; AST yalnız [5,∞).
- lab[0] "önceden karaciğer yetmezliği (ALT > 3 x ULN) olanlarda mümkünse kaçınılmalıdır" tedavi öncesi eşik → D15 kapsamında sayılırsa silinir.
- interactions[4] OCR "Hepatotoksik daclar" → "hepatotoksik ilaçlar" yazıldı (D16 bozuk biçimi isterse değişir).
- CrCl <30 haftada 3 kez 20-30 mg/kg → WARN (günlük mg yok).

## filgrastim-rekombinant-insan-g_3ef0fa219ff6019a
- melfalan/karmustin/karboplatin silindi (önceki kullanım). interactions[3] partner belgenin uzun ifadesi.
- lityum WARN ("zararlı olduğu yönünde hiçbir veri bulunmamaktadır"; PD, D14 PK için).
- §4.4 s.7 "yüksek doz kemoterapötikler ile tedavi edilirken çok dikkatli olunmalıdır" eklenmedi (D4 adayı).

## ibuprofen_a8468ca7d015bf59 / ibuprofen_466a1c985270dc16
- kolestiramin alıntısı genişletildi; a846 "klinik önemi bilinmemektedir" D14 sayılmadı (bilinmiyor ≠ yok), WARN.
- §4.4 "Oral kortikosteroidler, varfarin gibi antikoagülanlar, SSRI ya da aspirin gibi antitrombosit ilaçlar" farklı yazımları ayrı satır açılmadı.
- 466a "loop-diüretikleri" review 3 ile eklendi (§4.5 s.10 başlık; önceki "yok" notu yanlıştı). Şemsiye sınıf + üyeler (dikumarol/varfarin/antikoagülanlar) birlikte duruyor.
- 3. trimester CONTRAINDICATED (en ağır trimester, K133).

## spironolakton_46b323315df23e19
- D12: §4.3 "aldosteron blokörleri" yinelemesi silindi; aspirin D3 ile eklendi; "kolostiramin" belgedeki yazım.
- Açılmamış D16 yazım varyantları (notta): "Non steroidal antienflamatuar ilaçlar", "ADE inhibitörleri", "antihipertansif ajanlar" (DOSE_LIMIT), "mefanamik asid", §4.4 "Diğer potasyum tutucu diüretiklerin kullanımından kaçınılmalıdır" → yazar: eklensin mi?
- "potasyum-tutucu" / "potasyum tutucu" aynı ad sayıldı.
- interactions[10] potasyum-tutucu diüretikler alıntısı eylemsiz (sayfa bölünmesi); eplerenon alıntısı eylemsiz (§4.3 başlığı s.3, madde s.4).
- SCr [4,∞) ve K [5,∞) CONTRAINDICATED, yalnız şiddetli kalp yetmezliği bağlamı; ">" ama lower=a (D9).

## gentamisin_04e0fa2fed5fa8d2
- "peristaltizmi inhibe eden ilaçlar" CONTRAINDICATED (§4.4 s.5) eklendi.
- bands: [null,6) WARN, [6,10) WARN, [10,31) DOSE_LIMIT 80, [31,71) WARN, [71,∞) NO_ISSUE; tablo başlığı "Kreatinin klirensi (GFR)" → CrCl.

## tamsulosin_d71eacfe08e5078b
- normal_max 0,4: "günde bir kapsül" + §2 gücü (D2). Gebelik null ("kadınlarda endike değildir").

## etanersept_f0b73df9eea482ff
- "anti-diyabetik ilaçlar" silindi (hasta durumu, eylemsiz; D4/D10). Canlı aşılar "verilmemelidir" CONTRAINDICATED.

## pemetrekset-hemipentahidrat_032c4b5e1b1079c3
- lab boşaltıldı (D15); conflicts boşaldı (CrCl ≥45 kür öncesi koşul). "aminogligozid" belgedeki yazım.
- Yeni radyosensitif ajanlar WARN (§4.4 s.6 "özellikle dikkat edilmesi gerekir"); uzun yarılanma ömürlü NSAİİ WARN.
- Sisplatin dehidrasyonu ve "diğer kemoterapötik ajanlar" eklenmedi (eylemsiz/endikasyon eşi).

## venlafaksine_2af1ea7ca1e2472e
- Eş anlamlı sınıf ifadeleri ("serotonerjik ilaçlar", "serotonin metabolizmasını etkileyen ilaçlar") D12 sayıldı, eklenmedi; "serotonerjik ve/veya dopaminerjik …" ayrı satır (D12/D16 sınırı).
- simetidin ("yalnız hafif artış beklenir"), indinavir WARN.
- 1.6.b: §4.4 "orta şiddette veya ciddi renal yetmezlik … düşük doz gerekli olabilir" sayısal [10,71) ile örtüşüyor (adım 3).

## spironolakton_7828cad9b8a8a870
- Eplerenon alıntısı §4.3 başlığından maddeye uzatıldı; koşullu okuma (pediyatrik böbrek yetersizliği) belirsiz.
- 1.6.b: "ciddi böbrek fonksiyon bozukluğunda kontrendike" GFR bandı, kayıttaki SCr ölçüsüyle çatışır → not (adım 3).

## feksofenadin_befb6fbe8994b978
- P-gp inhibitörleri/eritromisin/ketokonazol silindi (D14). "P-gp indükleyicileri" eksiltili ifadeden açılmış ad (D16 sınırı). "antasitler" ayrı satır eklendi.

## levokloperastin-fendizoat_16b3fe37fd077a93
- "merkezi sinir sistemini deprese eden maddeler" eksiltili ifadeden; "papaverin türlerini içeren kas gevşeticiler" bozuk kodlamadan düzeltilmiş ad (D16 sınırı).

## D17 (adım 3) grup B
- vilazodon: [null,90) NO_ISSUE, measure GFR (§4.2 s.2 "Hafif, orta veya şiddetli böbrek yetmezliği olan hastalarda doz ayarlaması önerilmez"); ölçü adı yok → varsayılan GFR. Diyaliz ayrı koşul değil.
- feksofenadin, levokloperastin, risdiplam: derecesiz ifade, bant yok (rule_no 1 notu kalır). gefitinib: sayısal CrCl tüm aralığı kapsıyor.

## D17 (adım 3) grup D
- ibuprofen_466a: bant değişmedi ([null,30) CONTRAINDICATED sayısal). §4.4 "İleri böbrek yetmezliği … önerilmez": "ileri" = şiddetli mi? (sonuç değişmez). §5.2 "hafif" yalnız PK, eylemsiz.
- spironolakton_46b3: SCr ölçüsü nedeniyle KDIGO bandı yazılamadı; çocuklara özgü "orta ila şiddetli … kontrendikedir" ([null,60)) ve "hafif … dikkatli" ([60,90)) notta. Alınacaksa ölçü değişir (SCr >4 bandını etkiler).
- tamsulosin: belge "şiddetli"yi CrCl <10 diye tanımlıyor → sayısal [null,10) WARN esas; [10,30) boş. KDIGO şiddetli ile doldurulsun mu?
- gentamisin: sözel derece yok.

## D17 (adım 3) grup C
- filgrastim: [null,30) NO_ISSUE, measure GFR (§4.2 s.5 "ağır derecede bozulmuş … doz ayarlaması gerekli değildir"). §5.2 "kreatin klerensi 30-60" kıyas grubu → CrCl de seçilebilir. Son dönemde "yüksek maruziyet eğilimi" (eylemsiz) NO_ISSUE içinde kaldı.
- ibuprofen_a846: bant aynı; §5.2 "hafif" yalnız PK, bant yok (WARN mı?); "ileri" sayısal bant içinde.
- siklobenzaprin, skopolamin: K144 normal_max notu eklendi (D2, hesap gerektirir). alendronat değişmedi.

## D17 (adım 3) grup A
- pembrolizumab: measure GFR (varsayılan); [null,30) LIMITED_DATA ("şiddetli … çalışılmamıştır"), [30,90) NO_ISSUE ("hafif veya orta … doz ayarlaması gerekmemektedir"); ≥90 hüküm yok.
- venlafaksin: yeni [null,10) WARN ("orta şiddette veya ciddi … düşük doz gerekli olabilir"; [10,60) kısmı sayısal [10,71) WARN içinde). "ciddi" = şiddetli okundu; koşullu cümle → yazar silebilir.
- spironolakton_7828: SCr ölçüsü; yetişkin "ciddi … kontrendike" ([null,30) CONTRAINDICATED olurdu) ve pediyatrik ifadeler yalnız notta.
- etanersept: derecesiz, bant yok. pemetrekset: sayısal bant tüm aralığı kapsıyor.

## Review 3 (adım 5) — yazara kalanlar
Düzeltilen (KESİN): spironolakton_7828 "nöroadrenalin" WARN eklendi (§4.5 s.6, belgenin yazımı); ibuprofen_466a "loop-diüretikleri" WARN eklendi.
- spironolakton_46b3 ↔ 7828: D12/D16 iki ikizde farklı uygulandı. 46b3'te ARB, NSAİİ, aspirin/ASA, antihipertansif, potasyum takviyesi yazım varyantları ayrı satır; 7828'de tek satır. Hangisi? (Kural sorusu: aynı sınıfın yazım varyantları tek satır mı ayrı satır mı?)
- gentamisin bands: tablo "<5" ve "5 – 10" → kayıtta [null,6) + [6,10); kılavuza göre [null,5) + [5,10) ya da birleşik [null,10). İkisi de WARN, işlevsel fark yok.
- feksofenadin: "P-gp inhibitörleri" silindi (D14), "P-gp indükleyicileri" aynı genel cümleden tutuldu → tutarlı mı?
- vilazodon: "SSS üzerine etkili ilaçlar" belgede aynen yok (D16). CYP2C8 silmesi: kural sorusu "in vivo test edilmedi" + PK artışı WARN mı?
- spironolakton_46b3 interactions[11]: alıntı "anjiyotensin II reseptör" kısmını içermiyor (sayfa bölünmesi).
- venlafaksin: hemodiyaliz notu dayanaksız bulundu → notu oku, gerekirse sil.
