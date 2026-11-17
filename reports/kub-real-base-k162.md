# Gerçek taban genişletmesi sonrası kapsam (K162, Kart 1.7, 1.10)

Taban: `rules/kub/kub.json` 100 etken (17 altın + 33 ön-dolum K153 + 50 ön-dolum K162; `rules/kub/onayli/`). Önceki ölçüm: `reports/kub-real-base.md` (50 etken). Komut: `uv run python -m rxlab.parsers.kub_base_measure` (ölçüm betiği K162 not dizinini okuyacak biçimde düzeltildi). Ölçüm tarihi 2026-11-17.

| Ölçü | Önce (50 etken) | Sonra (100 etken) |
|---|---|---|
| etkeni olan ürün | 6957 | 6957 |
| en az bir etkeni KÜB kuralı olan ürün (ürün kapsamı) | 1202 (%17,3) | 2213 (%31,8) |
| tüm etkenleri KÜB kuralı olan ürün | 948 (%13,6) | 1898 (%27,3) |
| benzersiz etken kökü | 1461 | 1436 |
| kuralı olan etken kökü (etken kapsamı) | 43 (%2,9) | 93 (%6,5) |
| "kural yok → DEVRET" oranı (etkeni olan ürünlerde RENAL RULE_MISSING; 1 - ürün kapsamı) | ~%82,7 | ~%68,2 |
| sözel bant oranı (kaynak notlarında "sözel" + KDIGO/K143) | 4/50 (%8) | 15/100 (%15) |
| kimlik "ilaç adı belirsiz" etken sayısı (aşağıda tanım) | 1 / 37 | 1 / 81 |
| etkileşim partneri toplamı / eşleşmeyen benzersiz | 1280 / 518 | 2543 / 874 |
| partner: sınıf / etken / eşleşmeyen | 116 / 508 / 656 | 251 / 1028 / 1264 |

Notlar:
- Etken kökü sayısı 1461 → 1436 düştü: artık KÜB etkeni olan bir kök, öneki paylaşan uzun adların kökünü birleştirir (`_root` en uzun bilinen önek).
- DEVRET oranı ürün düzeyinde tahmindir (önceki raporla aynı tanım); not bazında gerçek DEVRET dağılımı ölçülmedi.
- Kimlik belirsiz ölçümü: tabandaki her etken kökü için o köke düşen ürün adları `IdentityResolver.resolve` ile çözüldü; "ilaç adı belirsiz" bulgusu veren en az bir adı olan etken sayısı. Paydalar ilaç kimliğinde ürünü olan etken sayısıdır (önce 37, sonra 81; önceki rapordaki 43/93 ölçüsünden farklı kaynak alanı kullanır). Tüm adları belirsiz olan etken: 0 / 0. "Önce" değeri yeni betikle `HEAD`'deki 50 etkenlik `kub.json` üzerinde yeniden ölçüldü. Betik repoya eklenmedi (tek seferlik).
- Sözel banttaki yeni 11 etken: tadalafil, essitalopram, flurbiprofen, sefotaksim, etodolak, mesalazin, desloratadin, imatinib, glimepirid, sefiksim, metamizol. Ölçüm notlardaki anahtara dayanır, alt sınırdır.
- Devam/dur kararı (K162) yazara aittir; ölçülmeyen: ürün düzeyinde gerçek DEVRET oranı, T1-T3 kapsamının etkene göre dağılımı (ölçülmedi).

Test etkisi: `tests/tools/test_thesis_rows_end_to_end.py::test_t3_no_rule_defer[real]` fikstüre özgü oldu (esomeprazol K162 ile tabana girdi; strict xfail, beklenti değişmedi). xfail 5 → 6. Gerçek tabanda RULE_MISSING → DEFER, tabanda olmayan dabigatran ile `tests/tools/test_real_base_scenarios.py`'de sınanmaya devam ediyor. Diğer tez satırı sonuçları değişmedi.
