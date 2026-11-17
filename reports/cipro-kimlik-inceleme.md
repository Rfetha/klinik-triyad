# Siprofloksasin kimlik çözümleme incelemesi (K160-2, K161-4)

Yalnız inceleme ve öneri; kod, test ve karar dosyası değişmedi. Karar kullanıcıya aittir. Ölçüm: `uv run python -I` ile salt okuma, gerçek taban (`rules/kub/kub.json`, 50 etken) ve `data/drug_identity.json`; tarih 2026-11-17.

## 1. Hata nerede oluşuyor

`src/rxlab/tools/identity.py`, `IdentityResolver.resolve`, 128-130. satırlar:

```
pairs = {self._atc_ingredients(u) for u in candidates}
if len(pairs) > 1:
    return resolution(f"ilaç adı belirsiz: ATC {sorted(...)}")
```

Zincir: okunan ad "Siprofloksasin" hiçbir ürün adıyla birebir ya da önekle eşleşmez; `_candidates` (56-67) üçüncü dala, "etken adı" dalına düşer ve kökü `siprofloksasin` olan tek etkenli bütün ürünleri döndürür. K60/K64/K69 süzgeçleri (onaysız tutarsız, denetim dışı, çoğunluk tutarsız) bu ürünleri elemez. Geriye kalan kümede iki farklı (atc, kökler) çifti vardır, `resolve` etkeni çözmez, `RULE_MISSING` IDENTITY bulgusu verir; ardından antibiyogram bulgusu üretilmez.

Neden "artık" oluyor: `_root` (24-30) yalnız `kub_ingredients()` içindeki kökü tanır. Fikstürde siprofloksasin KÜB'ü yoktu, kök tanınmıyordu; gerçek tabanda var, dolayısıyla tanınan kök topikal ve sistemik ürünleri aynı kümeye toplar.

Siprofloksasin ürünlerinin dağılımı (tek etkenli, süzgeçten geçen aday): 21 ürün; J01MA02 (sistemik, oral ve IV) 18, S01AE03 (göz damlası: FLOXIMED, SIPLONE, SIPROGUT) 3. Ek olarak SIPROGUT PLUS kulak damlası (S02CA06) kombinasyondur (iki kök), tek etkenli süzgecine girmediği için adayda yoktur. J01MA02 ürünlerinin `strength_mg` değerleri: 2, 200, 250, 400, 500, 750, boş; göz damlalarında `strength_mg` boş.

## 2. Davranış güvenli mi, kaç etken etkileniyor

Güvenli: belirsizlik → `RULE_MISSING` → klinik DEVRET. Yanlış kurala sessiz bağlanma yok; K60/K64/K69'daki "kanıt yoksa DEVRET" çizgisiyle aynı. Maliyet yalnız kapsam kaybıdır (tezin ölçtüğü HHR'yi artırmaz, gereksiz DEVRET artar). Mevcut birim test aynı davranışı bilerek sabitliyor: `tests/tools/test_identity*.py` verapamil (C08DA01 tekli, C09BB10 kombinasyon) için `ingredients == ()` ve `RULE_MISSING` bekler.

Ölçüm (gerçek tabandaki 50 etkenin her biri adıyla çözüldü):

- `resolve` sonucu "ilaç adı belirsiz" olan etken: **7 / 50** (%14).
- Başka nedenle çözülmeyen: 7 (kimlik tablosunda ad yok: filgrastim..., konestat alfa, levokloperastin, pemetrekset, skopolamin n butil, venlafaksine, vilazodon; bunlar başka bir iş, burada konu dışı).
- Ambiguous 7 etken ve aday ATC dağılımı (ürün sayısı):

| Etken | ATC (ürün) | Tür |
|---|---|---|
| siprofloksasin | J01MA02 (18), S01AE03 (3) | sistemik / göz |
| levofloksasin | J01MA12 (17), S01AE05 (1) | sistemik / göz |
| gentamisin | J01GB03 (9), S03AA06 (2) | sistemik / kulak-göz |
| deksketoprofen | M01AE17 (23), M02AA27 (5) | sistemik / topikal |
| diklofenak | M01AB05 (30), M02AA15 (20), D11AX18 (2), S01BC03 (2) | sistemik / topikal / göz |
| metotreksat | L04AX03 (25), L01BA01 (4) | ikisi de sistemik (endikasyon ayrımı) |
| verapamil | C08DA01 (4), C09BB10 (4) | ikisi de sistemik (tekli / kombinasyon düzeltmesi) |

Not: `atc_set` (alerji, mükerrer tedavi tarafı) 8 etkende ≥2 ATC döndürür (ibuprofen C01EB16/M01AE01/M02AA13 dahil) ama ibuprofen adı `resolve`'da ürün adı eşleşmesiyle çözülür; `atc_set` ayrı bir yüzeydir ve bu incelemenin konusu değildir.

Testlere etkisi: yalnız siprofloksasin tez satırı testleri (4) bu yüzden xfail. Levofloksasin, gentamisin, diklofenak, deksketoprofen aynı kusura sahip ama test satırı yok; yani sorun gizli, tek örneğe özgü değil. Ölçüldü: `uv run pytest tests/tools/test_thesis_rows_end_to_end.py` 57 geçti, 9 xfail.

## 3. Seçenekler

**(a) Etken adı çözümünde sistemik ATC'yi önceliklendir.** J (ya da "topikal olmayan") ATC varsa onu seç.
- Etki: siprofloksasin, levofloksasin, gentamisin çözülür. Genel "topikal olmayan" kuralı (D, S, M02 dışı) deksketoprofen ve diklofenakı da çözer: 5/7. Metotreksat ve verapamil kalır (ikisi de sistemik).
- Risk: yalnız göz damlası reçetelenmiş ama generik adla yazılmışsa sistemik KÜB kuralı (CrCl DOSE_LIMIT, antibiyogram R → KONTRENDİKASYON) topikal ürüne uygulanır: yanlış sistemik eşleşme, yanlış sert durak. Çözümün ATC'si de sistemik görünür (çıktıda yanıltıcı). Çoğunluk (diklofenak 30 vs 20 sistemik/topikal) ya da kod harfi "sistemik" tanımı gerekir; `M02AA` ayırımı elle liste olur (tezde yok).
- Test: 4 xfail kalkar; yeni birim testleri gerekir (topikal-only reçete, levofloksasin).
- İş: küçük (resolve'a 5-10 satır + 4-6 test), ama "sistemik" tanımı yeni karar (K gerektirir).

**(b) Ürün formu / ATC 1. düzey ile ayır (ya da doz ile ayır).** Okuma `DrugReading` içinde form alanı yok (`ad`, `doz_mg`, `kez_gun`); ayırt edici yalnız doz var: göz damlalarında `strength_mg` boş, J01MA02'de 200-750 dolu. `doz_mg` doluysa `strength_mg` boş olan adayları (topikal) ele, doz boşsa belirsiz kalsın.
- Etki: tez satırı testlerinde doz 500 var, 4 test geçer; doz yoksa DEVRET kalır. Genel etki ürün verisinin `strength_mg` doluluğuna bağlı (ölçülmedi; yalnız siprofloksasin için doğrulandı).
- Risk: `strength_mg` boşluğunu "topikal" saymak dolaylı çıkarım; sistemik ürünün gücü ayrıştırılamadıysa (J01MA02 içinde de 1 boş) yanlış elenir. Form alanı yok, ATC 1. düzeyi dolaylı bir yol, ürün adındaki "goz damlasi" sözcüğüne bakmak ise bulanık eşleme (kodda "bulanık eşleme yapılmaz").
- Test: 4 xfail kalkar; yeni testler gerekir.
- İş: orta (doz yoluna ve yeni invariant'a dokunur; 15-30 satır + test), ayrıca doz alanı boşken davranış kararı.

**(c) Belirsizi DEVRET bırak, testi fikstüre özgü say (mevcut durum).**
- Etki: kod değişmez; siprofloksasin, levofloksasin vb. gerçek tabanda ad-çözümüyle DEVRET (7/50 etken, %14, yalnız etken adı yazılan reçetelerde; marka adı yazılanlar çözülür).
- Risk: yok (güvenli taraf); maliyet: 7 etkenin generik adla yazıldığı reçetelerde kapsam kaybı, gereksiz DEVRET. Antibiyogram öğretmeni için dikkat çekici: antibiyotikler (siprofloksasin, levofloksasin, gentamisin) tam bu kümede, yani T2 antibiyogram kapsamının 3 antibiyotiği generik adla DEVRET'e düşer (ölçüm: kümede 3 antibiyotik; kaç reçetede olacağı ölçülmedi).
- Test: 4 strict xfail kalır, gerekçesi zaten yazılı.
- İş: sıfır.

**(d) Tez ve kararlar ne diyor.**
- Tez §3.2 / P10: KÜB tabanı "sistemik etken madde" kapsamlıdır (satır 493; "sistemik kök" 1.699); topikal ürün için KÜB kuralı yoktur. Bu, topikal ürüne sistemik kuralı bağlamanın (a'daki risk) tez kapsamıyla uyuşmadığını gösterir, ama topikal adaylarını eleme kuralı tezde yazılı değildir; "tezde belirtilmemiş" (CLAUDE.md kural 3).
- K60/K64/K69: kanıt yetersizse aday süzülür, hepsi elenirse DEVRET. Sayım/çoğunluk önceliği (K69) yalnız tutarsızlık içindir, sistemik tercihi için emsal değil.
- K67/K72 (decisions.md satır 100): yalnız topikal kodlu etkene ALERJI/KURAL_EKSIK, "sessiz geçiş olmaz". Çizgi (c) lehine; (a) o çizgiyi çözümleme katmanında gevşetir.
- K75: kombinasyon bileşenleri ayrı kök; (a) ve (b)'nin ihtiyaç duyduğu "form" bilgisi için K kararı yok.
- K160-2: "fikstüre özgü kalır, durağı bloklamaz" (c ile uyumlu); K161-4: önerinin getirilmesi.
- Sonuç: kararlar (c)'yi destekler; (a)/(b) yeni karar ister (K162 benzeri).

## Öneri (tek cümle)

Şimdilik (c): davranışı olduğu gibi bırakıp 7 etkenlik ölçümü kapsam notu olarak karta yazmak; çözmek istenirse yalnız doz-eşleşmesine dayalı (b) en az riskli yoldur, (a) ise topikal-only reçetede yanlış sistemik kural riski taşıdığı için ayrı K kararı olmadan önerilmez.

## Ölçülmeyenler

- Gerçek reçete akışında (sentetik not üretimi, İP1) generik ad sıklığı ve dolayısıyla DEVRET maliyeti.
- `strength_mg` doluluğu siprofloksasin dışındaki 6 ambiguous etken için.
- (a)/(b) denenmedi; etkileri kod okumasından ve ürün dağılımından çıkarıldı.
