# K162 inceleme B: paketler 17..33 (17 belge)

Ölçüt: `src/rxlab/parsers/prompts/kub_extract.md` (D1-D21), K140-K143, K146, K149-2, K155-K158. Alıntıların sayfa/metin eşleşmesi 17 belgenin hepsinde betikle doğrulandı (alıntı hatası 0).

Not: değerlendirme sırasında bağlam sıkıştırıldı; Important bulguları metinden yeniden doğrulandı, Minor bulgu listesi eksik olabilir (yalnız yeniden doğrulananlar yazıldı).

## 17 budesonid_907a2c0fdffc460f
Bulgu yok.

## 18 flurbiprofen_840c73b07b7960b9
- Minor | interactions[7] `antikoagülanlar` | taslakta `oral antikoagülanlar` (interactions[2], §4.4 s.8) ile ayrı partner | tek partner (eş ad) olmalı | §4.5 s.8 "Doktorlar, varfarin veya diğer antikoagülanları kullanan hastalara ... dikkatli olmalıdırlar" | K156-6.

## 19 paklitaksel_115865206ef995a9
- Important | interactions[13] `antihistaminler` WARN | yazılmamalı | §4.4 s.6 (Pediyatrik kullanım) yüksek doz paklitaksel çalışmasında MSS toksisitesi için: "Antihistaminlerin eşzamanlı kullanımı bu etkiyi yoğunlaştırabilir." Cümle pediyatrik hasta koşuluna bağlı, eylem fiili yok; hasta koşulu maddesi | K156-2, K140-4. (Premedikasyon antihistaminikleri zaten ilaç önerisi, etkileşim değil.)

## 20 sefotaksim_c01d0381e4b14a53
Bulgu yok (yeniden doğrulamada eşleşmeyen madde bulunmadı).

## 21 valsartan_5273f5fc3ddfb711
Bulgu yok.

## 22 ondansetron_7b9c6515971f1d18
Bulgu yok.

## 23 etodolak_cbc6a09aa5671fbf
Bulgu yok (yeniden doğrulamada eşleşmeyen madde bulunmadı).

## 24 mesalazin_250368e4d150beb0
Bulgu yok.

## 25 esomeprazol_e87fc562b8b19ea9
Bulgu yok (yeniden doğrulamada eşleşmeyen madde bulunmadı).

## 26 levotiroksin_012799901fc17853
- Important | pregnancy `WARN` | `null` | §4.6 s.8 genel hüküm izin veriyor: "Levotiroksin tedavisine gebelik döneminde devam edilmelidir"; "VOTRYXE gebelik döneminde kullanılabilir" (kategori A). Tek sınırlama hipertiroidizmde antitiroid kombinasyonu ("gebelikte verilmez"), bu zaten interactions[0] olarak yazılı; gebelik alanında çift yazım ve koşullu hükümle gebelik alanını daraltma | K156-4, K156-11 (en ağır hüküm genel hükümdür), K140-4. Okuyucu UÇ'u (null da savunulabilir) null yönünde karara bağlanmalı.

## 27 moksifloksasin_afdbaacc2da42422
- Important | interactions[39] `peristaltizmi inhibe eden ilaçlar` WARN | yazılmamalı | §4.4 s.8 "Ciddi diyare gelişen hastalarda peristaltizmi inhibe eden ilaçların kullanımı kontrendikedir." Cümle hasta durumuna (ciddi diyare) bağlı; ilaç sınıfı ad olarak partner değil, hasta koşulu maddesi. Okuyucu da "yazılmaması savunulabilir" dedi | K156-2, K140-4 (yazılacaksa K156-4 ile WARN doğru).

## 28 sultamisilin_a754c6ac410ab96a
Bulgu yok (yeniden doğrulamada eşleşmeyen madde bulunmadı).

## 29 desloratadi-n_3f012f52d74efc93
Bulgu yok.

## 30 i-matinib-mesilat_42054e3db5e905bd
Bulgu yok.

## 31 karboplatin_36f0ec2b383ef001
Bulgu yok. CrCl bantları, DOSE_LIMIT miyelosüpresif, gebelik CI, aşılar metinle uyumlu.

## 32 olmesartan-medoksomil_6ed37d9861e10e07
Bulgu yok. Bantlar [null,20) WARN ve [20,61) DOSE_LIMIT 20 (§4.2 s.2), normal_max 40, gebelik CI, aliskiren koşullu CI'nin WARN yazımı (§4.3 s.3, K156-4/K157-1) doğru.

## 33 zoledroni-k-asi-t-monohi-drat_1d08d3d77876e327
Bulgu yok. CrCl bantları (<30; 30-39; 40-49; 50-60) §4.2 s.3 ile uyumlu, bifosfonat eşzamanlı yasağı CI, gebelik CI (K156-11), HCM serum kreatinin ölçüsünün yazılmaması kabul edilebilir.
