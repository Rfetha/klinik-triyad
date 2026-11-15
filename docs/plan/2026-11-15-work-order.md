# İş Sırası (2026-11-15): K97 + K89 sonrası her şey

Kaynak: `docs/pano/`, `docs/plan/2026-11-12-kart-1.5-1.4-ortak.md`, `docs/kararlar.md` (K97'ye kadar). Dönemler pano README'sinden; tezde olmayan tarih ve saat yazılmadı. Durak = işi bırak, sade özet, kullanıcı "devam" der.

## BUGÜN (hedef: tek toplu ilaç JSON'u hazır; sonra DUR)

| Sıra | İş | Çıktı / kabul | Durak |
|---|---|---|---|
| B1 | Ad envanteri ajanı bitsin (çalışıyor); eşleme listesini kullanıcıya AskUserQuestion ile parça parça onaylat (dosya, alan, karar etiketi) | onaylı eşleme listesi | |
| B2 | K89 yarım işi (commit'siz birleşik dosya, `taban.py`, şema; 3 commit `6f7833f` `9739fe8` `532fa13`) bitir: birleşik dosya `data/` altında, 4 kaynak `rules/archive/` altında, tek komutla üretim, `taban` yalnız birleşik dosyayı okur, `onaysiz_tutarsiz_mi` / `denetim_disi_mi` eski yolla 7.987 üründe birebir | **TOPLU İLAÇ JSON HAZIR**: 7.987 satır, sayılar `ilac_tutarlilik` ile eşit (tutarlı 4.873, tutarsız 391, belirsiz 143, denetim dışı 345, denetlenmedi 2.164), pytest ve ruff temiz | |
| B3 | Bağımsız inceleme (ayrı sonnet) K89 için; bulgular düzeltilir | Kritik 0 | |
| B4 | K97 yeniden adlandırma, katman katman: A klasör/dosya (`git mv`), B modül/Python, C JSON anahtarı/etiket + `docs/thesis/mapping.md`; JSON yeniden üretilir, davranış karşılaştırma testi | aynı vakalarda aynı karar; pytest, ruff temiz | |
| B5 | Bağımsız inceleme (kalan Türkçe ad taraması, atıf bütünlüğü); belgeler yeni adlarla (CLAUDE.md harita, README, pano, plan, günlük, kararlar) | `grep` Türkçe ad yok | |
| B6 | Push (onayla) | | **DURAK: bugün biter** |

## BUGÜNDEN SONRA (kullanıcı "devam" dedikçe)

| Sıra | İş | Bağlı olduğu | Durak |
|---|---|---|---|
| 1 | (bugün, B1-B5) İngilizce ad envanteri, kullanıcı onayı, yeniden adlandırma (A klasör/dosya, B modül/Python, C JSON anahtarı/etiket, mapping.md) + K89 birleşik dosya (`data/`, archive kaynak, taban okur) | K96, K97 | |
| 2 | (bugün) Test, ruff, bağımsız inceleme, kalan Türkçe ad taraması; belgeler (CLAUDE.md harita, README, pano, plan, günlük, kararlar) yeni adlarla | 1 | |
| 3 | (bugün, B6) Push (onayla) | 2 | **DURAK** |
| 4 | K86 (Task 2.10, pano 1.1.n): etkeni boş 1.208 + 119 ilaç adı belirsiz; kanıt alıntılı, parça parça onay; kapsamı yeniden ölç | 3 | |
| 5 | Kart 1.7 pano durumu güncelle; 1.1.h (poliklinikte sık etkenler için kural sayısı raporu) | 4 | |
| 6 | Faz 4 / Kart 1.8: 4.1 → 4.2 ∥ 4.3 → 4.4 (not üreticisi, ek yazımlar, etiketleyici); 20 notu ajan okur, 5'ini kullanıcı görür; token ölçümü llama-server; 4.5 (600/400 veri) KÜB onaylarını bekler; üreticide kültür + zor vakada I kategorisi | 4 (birleşik dosya) | **DURAK B** |
| 7 | Faz 5 / Kart 1.3.a-f iki çağrılı akış (adımlar AskUserQuestion ile onaylı) | 6 | **DURAK C** |
| 8 | Kart 1.7 KÜB kural tabanı (K14 taslak + onay, K38; taranmış 1.067 belge, birikmiş not listesi) ve Kart 1.6 insan altın tablo (K24) | KÜB korpusu hazır; 1.7 ↔ 4.5 bağı | kullanıcı kararı |
| 9 | Faz 6: ÇK.4 ML ortamı (sürüm sabitleme) + Kart 1.4 SFT (ckpt1) | 7 ve kullanıcı kararı | **DURAK** |
| 10 | Faz 7: Kart 1.3.g-h süre ve uçtan uca duman testi | 9 | |
| 11 | Kart 1.9: kontrol noktası 2027-02 (ckpt1 değerlendirme ve karar); Kart 1.3, 1.1, 1.2 kapanış | 8, 9, 10 | **KONTROL NOKTASI 2027-02** |
| 12 | Epic 2 (Mar-Haz 2027): 2.1-2.6 ödül ve doğrulayıcı, 2.7-2.9 GRPO motoru ve zor vaka, 2.10-2.12 T1/T2/T3 öğretmenleri, 2.13 T2′, 2.14 kapanış | 11 | **KONTROL NOKTASI 2027-06** |
| 13 | Epic 3 (Tem-Eki 2027): 3.1-3.3 damıtma, 3.4 TABAN, 3.5 GRPO'suz SFT, 3.6-3.7 kural kayması, 3.8 kıyas | 12 | **KONTROL NOKTASI 2027-10** |
| 14 | Epic 4 (Kas 2027-Şub 2028): 4.1 GGUF, 4.2 demo, 4.3-4.4 test ve metrik, 4.5 LLM'siz taban, 4.6 yazım denetimi, 4.7 gecikme, 4.8 isteğe bağlı, 4.9 yayın | 13 | |
| ÇK | ÇK.1 değerlendirme setleri, ÇK.2 istatistik, ÇK.3 tez yazımı ve yayın (2028 tampon), ÇK.4 ortam | boyunca | |

Not: Faz 8'in kalan parçaları ve 4.5'in bağımlılığı sıra 6 ve 8'de ele alınır; düşme sırası kararı (CLAUDE.md kural 9) 2027-06'da kullanıcıya bildirilir.
