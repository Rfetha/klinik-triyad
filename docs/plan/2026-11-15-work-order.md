# İş Sırası (2026-11-15): K97 + K89 sonrası her şey

Kaynak: `docs/pano/`, `docs/plan/2026-11-12-kart-1.5-1.4-ortak.md`, `docs/kararlar.md` (K97'ye kadar). Dönemler pano README'sinden; tezde olmayan tarih ve saat yazılmadı. Durak = işi bırak, sade özet, kullanıcı "devam" der.

| Sıra | İş | Çıktı / bağlı olduğu | Durak |
|---|---|---|---|
| **BUGÜN** | **Hedef: tek toplu ilaç JSON'u hazır (B2), push'lan (B6); sonra K86 (B7-B9); sonra DUR** | | |
| B1 | Ad envanteri ajanı bitsin; eşleme listesini kullanıcıya parça parça onaylat | onaylı eşleme listesi | |
| B2 | K89'u bitir: birleşik dosya `data/` altında, 4 kaynak `rules/archive/` altında, tek komutla üretim, `taban` yalnız bunu okur, `onaysiz_tutarsiz_mi` ve `denetim_disi_mi` eski yolla 7.987 üründe birebir | **TOPLU İLAÇ JSON HAZIR**; sayılar `ilac_tutarlilik` ile eşit; pytest, ruff temiz | |
| B3 | K89 için bağımsız inceleme, bulgular düzeltilir | Kritik 0 | |
| B4 | K97 yeniden adlandırma (A klasör/dosya, B modül/Python, C JSON anahtarı ve etiket), `docs/thesis/mapping.md`, JSON yeniden üretilir | aynı vakalarda aynı karar | |
| B5 | Bağımsız inceleme (kalan Türkçe ad taraması); belgeler yeni adlarla (CLAUDE.md, README, pano, plan, günlük, kararlar) | `grep` temiz | |
| B6 | Push (onayla); toplu JSON bu noktada push'lanmış olur | | ara durak (devam: B7) |
| B7 | K86 (Task 2.10, pano 1.1.n): kalan etkeni boş 1.208 + 119 ilaç adı belirsiz; 677 kaynaksız toplu DEVRET işareti, kalan ~531 ve 119 için kanıt alıntılı taslak; senin parça parça onayın; onaylar `rules/archive/` düzeltme dosyasına | onaylı kayıtlar | |
| B8 | K86 bağımsız doğrulama; birleşik JSON yeniden üretilir; kapsam yeniden ölçülür (`kapsam_olcum.py`) | sayılar karşılaştırılır; pytest, ruff temiz | |
| B9 | İkinci push (onayla); SON belge güncellemesi, hepsi: `docs/plan/2026-11-15-work-order.md`, `docs/plan/2026-11-15-english-restructure.md`, `docs/plan/2026-11-12-kart-1.5-1.4-ortak.md`, `docs/pano/` (tüm epic dosyaları ve README), `docs/kararlar.md` (yeni adıyla `docs/decisions.md`), `.is-gunlugu/kart-1.5-1.3.md` ("Şu an", "Sprint panosu", "Sırada" ve **içindeki goal `faz4-5d`**: K96, K97, yeni adlar ve yollar, bugünden sonraki sıra) | tüm belgelerde yollar ve sayılar güncel | **DURAK: bugün biter** |
| **BUGÜNDEN SONRA** | **Kullanıcı "devam" dedikçe** | | |
| 1 | Kart 1.7 pano durumunu güncelle; 1.1.h kural sayısı raporu | B9 | |
| 2 | Faz 4 / Kart 1.8: 4.1 → 4.2 ∥ 4.3 → 4.4; 20 not, 5'ini kullanıcı görür; token ölçümü llama-server; 4.5 KÜB onaylarını bekler; üreticide kültür + zor vakada I kategorisi | B9 | **DURAK B** |
| 3 | Faz 5 / Kart 1.3.a-f iki çağrılı akış (adımlar AskUserQuestion ile) | 2 | **DURAK C** |
| 4 | Kart 1.7 KÜB kural tabanı (K14, K38; taranmış 1.067 belge) ve Kart 1.6 insan altın tablo (K24) | KÜB korpusu | kullanıcı kararı |
| 5 | Faz 6: ÇK.4 ML ortamı + Kart 1.4 SFT (ckpt1) | 3 ve kullanıcı kararı | **DURAK** |
| 6 | Faz 7: Kart 1.3.g-h süre ve duman testi | 5 | |
| 7 | Kart 1.9: kontrol noktası, ckpt1 değerlendirme; Kart 1.1, 1.2, 1.3 kapanış | 4, 5, 6 | **KONTROL NOKTASI 2027-02** |
| 8 | Epic 2 (Mar-Haz 2027): 2.1-2.6 ödül ve doğrulayıcı, 2.7-2.9 GRPO motoru ve zor vaka, 2.10-2.12 T1/T2/T3 öğretmenleri, 2.13 T2′, 2.14 kapanış | 7 | **KONTROL NOKTASI 2027-06** |
| 9 | Epic 3 (Tem-Eki 2027): 3.1-3.3 damıtma, 3.4 TABAN, 3.5 GRPO'suz SFT, 3.6-3.7 kural kayması, 3.8 kıyas | 8 | **KONTROL NOKTASI 2027-10** |
| 10 | Epic 4 (Kas 2027-Şub 2028): 4.1 GGUF, 4.2 demo, 4.3-4.4 test ve metrik, 4.5 LLM'siz taban, 4.6 yazım denetimi, 4.7 gecikme, 4.8 isteğe bağlı, 4.9 yayın | 9 | |
| ÇK | ÇK.1 değerlendirme setleri, ÇK.2 istatistik, ÇK.3 tez yazımı ve yayın (2028 tampon), ÇK.4 ortam | boyunca | |

Not: Dönemler pano README'sindendir; tezde olmayan tarih ve saat yazılmadı. Düşme sırası kararı (CLAUDE.md kural 9) 2027-06'da kullanıcıya bildirilir.
