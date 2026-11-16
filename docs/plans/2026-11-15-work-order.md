# İş Sırası (2026-11-15, güncel 2026-11-16): K97 + K89 sonrası her şey

Kaynak: `docs/board/`, `docs/plans/2026-11-12-kart-1.5-1.4-ortak.md`, `docs/decisions.md` (K103'e kadar). Dönemler board README'sinden; tezde olmayan tarih ve saat yazılmadı. Durak = işi bırak, sade özet, kullanıcı "devam" der.

| Sıra | İş | Çıktı / bağlı olduğu | Durak |
|---|---|---|---|
| **BUGÜN** | **Hedef: tek toplu ilaç JSON'u (B2), push (B6), K86 (B7-B9), DUR** | | |
| B1 | [DONE] Ad envanteri, K99 onayı | eşleme listesi onaylı | |
| B2 | [DONE] K89: `data/drug_identity.json` 7.987 ürün, 5 kaynak tablo `rules/archive/`, tek komut `uv run python -m rxlab.parsers.drug_identity` | pytest, ruff temiz | |
| B3 | [DONE] K89 bağımsız inceleme (K98) | kritik 0 | |
| B4 | [DONE] K97 tam İngilizce adlandırma: A, B-1, B-2a, B-2b, C-1 (977ba27), C-2 (72018e9, mapping 9aca9a0), C-3 (4e5c816, 55f84e3) | mapping.md; K101 | |
| B5 | [DONE] Bağımsız inceleme (kritik 0, önemli 3, küçük 5), düzeltme 9e97e9b, belgeler 8f5fd16 | `review-k97.md` | |
| B6 | [DONE] Push fa3b232..55f84e3 | | |
| B7 | [DONE] K86/K100: 60 etken (32833ee, 9ba6c5f), 624 işaretli ürün: 233 denetim dışı + 391 unsourced (37c1989, 9ba6c5f, baf70c1, 135d18b); 568 WHO adayı DEVRET | K102 | |
| B8 | [DONE] Bağımsız doğrulama (kritik 0, önemli 1, küçük 4; hepsi düzeltildi); pytest 1.392 geçti, ruff temiz, `validate_rules` 16 OK / 0 HATA / 3 ATLA | `review-k86.md` | |
| B9 | Belgeler güncellendi; ikinci push (HEAD 135d18b, origin/main'in 5 commit önünde) kullanıcı onayı bekliyor | | **DUR: bugün biter** |
| **BUGÜNDEN SONRA** | **Kullanıcı "devam" dedikçe; bugünden sonrasına başlanmadı** | | |
| 1 | Kart 1.7 board durumu; 1.1.h kural sayısı raporu | B9 | |
| 2 | Faz 4 / Kart 1.8 (4.1 → 4.2 ∥ 4.3 → 4.4; 20 not, 5'i kullanıcı görür; llama-server token ölçümü; 4.5 KÜB onaylarını bekler) | 1 | **DURAK B** |
| 3 | Faz 5 / Kart 1.3.a-f iki çağrılı akış (AskUserQuestion ile) | 2 | **DURAK C** |
| 4 | Kart 1.7 KÜB kural tabanı (K14, K38) + Kart 1.6 insan altın tablo (K24) | KÜB korpusu | kullanıcı kararı |
| 5 | Faz 6: ÇK.4 ML ortamı + Kart 1.4 SFT (ckpt1) | 3 ve kullanıcı kararı | **DURAK** |
| 6 | Faz 7: Kart 1.3.g-h süre ve duman testi | 5 | |
| 7 | Kart 1.9: kontrol noktası, ckpt1 değerlendirme; Kart 1.1-1.3 kapanış | 4, 5, 6 | **KONTROL NOKTASI 2027-02** |
| 8 | Epic 2 (Mar-Haz 2027), Kart 2.8: `reports/2.8-kub-sampling.*` yeniden elle sınıflama (K103) | 7 | **KONTROL NOKTASI 2027-06** |
| 9 | Epic 3 (Tem-Eki 2027) | 8 | **KONTROL NOKTASI 2027-10** |
| 10 | Epic 4 (Kas 2027-Şub 2028) | 9 | |
| ÇK | ÇK.1 değerlendirme setleri, ÇK.2 istatistik, ÇK.3 tez yazımı (2028 tampon), ÇK.4 ortam | boyunca | |

Not: Düşme sırası kararı (CLAUDE.md kural 9) 2027-06'da kullanıcıya bildirilir.
