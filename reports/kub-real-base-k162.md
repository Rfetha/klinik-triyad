# Gerçek taban ölçümü: K162 sonrası (50 → 100 etken)

Komut: `uv run python -m rxlab.parsers.kub_base_measure` (taban `rules/kub/kub.json`). Önce: `654f001` tabanı (50 etken), aynı `data/drug_identity.json` ve aynı ölçüm kodu ile yeniden ölçüldü (`reports/kub-real-base.md`'deki 1.461 / 43 rakamları K163 öncesidir; burada ikisi de güncel kimlikle).

| Ölçü | Önce (50 etken) | Sonra (100 etken) |
|---|---|---|
| etkeni olan ürün | 6.957 | 6.957 |
| en az bir etkeni kurallı ürün | 1.202 (%17,3) | 2.213 (%31,8) |
| tüm etkenleri kurallı ürün | 948 (%13,6) | 1.898 (%27,3) |
| kural yok → DEVRET (RENAL RULE_MISSING, etkenli ürünlerin) | %82,7 | %68,2 |
| benzersiz etken kökü | 1.461 | 1.436 |
| kuralı olan etken kökü | 43 (%2,9) | 93 (%6,5) |
| sözel bant etkeni (alt sınır) | 4 / 50 (%8) | 15 / 100 (%15) |
| kimlikte "ilaç adı belirsiz" KÜB etkeni | 2 (metotreksat, verapamil) | 7 (ampisilin, budesonid, flurbiprofen, kandesartan, metotreksat, terbinafin, verapamil) |
| etkileşim partneri eşleşmeyen | 656 / 1.280 (%51,3) | 1.264 / 2.543 (%49,7) |

Notlar:
- "Kural yok → DEVRET" oranı = 1 − (en az bir etkeni kurallı ürün); kombinasyonlu üründe bir bileşenin kuralı varsa o ürün sayılır.
- Sözel bant: kaynak notlarında "sözel" + KDIGO/K143 anahtarı; alt sınırdır. Sonra: emicizumab, pembrolizumab (altın), rosuvastatin, kolekalsiferol (ön-dolum) + 11 K162 etkeni (tadalafil, essitalopram, flurbiprofen, sefotaksim, etodolak, mesalazin, desloratadin, imatinib, glimepirid, sefiksim, metamizol).
- "İlaç adı belirsiz": etken adı `IdentityResolver.resolve` ile çözüldüğünde ATC kümesi birden çok çıkan KÜB etkeni sayısı. K162 ile 5 yeni etken girdi (ürün adlarının farklı ATC'ye dağıldığı etkenler); bu etkenlerde RENAL bulgusu RULE_MISSING "ilaç adı belirsiz" olur. K163 emsali (topikal önek eleme) bu 5 için ayrıca değerlendirilmeli; karar yazarın.
- Etken sayısındaki küçük düşüş (1.461 → 1.436): yeni KÜB etkenleri önek kökü birleştirdiği için (ör. "sefuroksim aksetil" → "sefuroksim").
