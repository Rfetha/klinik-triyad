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

## K165 sonrası

K165 (kombinasyon ayırıcısı + D01B istisnası) uygulandı; `uv run python -m rxlab.parsers.kub_base_measure` yeniden çalıştırıldı (2026-11-17).

| Ölçü | K162 sonrası | K165 sonrası |
|---|---|---|
| en az bir etkeni kurallı ürün | 2.213 (%31,8) | 2.213 (%31,8) |
| tüm etkenleri kurallı ürün | 1.898 (%27,3) | 1.898 (%27,3) |
| kuralı olan etken kökü | 93 (%6,5) | 93 (%6,5) |
| etkileşim partneri eşleşmeyen | 1.264 / 2.543 (%49,7) | 1.264 / 2.543 (%49,7) |
| kimlikte "ilaç adı belirsiz" KÜB etkeni | 7 | 3 (budesonid, flurbiprofen, metotreksat) |

Notlar:
- Ürün kapsamı değişmedi: ölçüm KÜB etkeninin ürün tablosundaki etken köküne bakar, `IdentityResolver.resolve` çıktısına bakmaz. K165'in kazancı kapsamda değil çözümlemede: ampisilin (J01CA01), kandesartan (C09CA06), verapamil (C08DA01), terbinafin (D01BA02) artık adıyla çözülür, RENAL RULE_MISSING "ilaç adı belirsiz" yerine kural uygulanır.
- Budesonid hâlâ belirsiz, ama aday kümesi daraldı: R03AK07 (budesonid+formoterol) düştü, kalan A07EA06 ve R03BA02. Flurbiprofen (A01AD) ve metotreksat (L04AX03, L01BA01) değişmedi.
- Önce/sonra `resolve` farkı (100 KÜB etkeni): yalnız ampisilin, kandesartan, verapamil, terbinafin çözüldü; budesonid yalnız belirsizlik mesajı; başka etken değişmedi.
