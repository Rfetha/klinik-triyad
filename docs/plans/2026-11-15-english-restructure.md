# Tam İngilizce Yeniden Adlandırma (K96, K97, K101): BİTTİ

Karar: K97 (kapsam K101 ile tamamlandı). Dosya, klasör, modül, Python adı, JSON anahtarı ve karar etiketleri İngilizce; belge içeriği Türkçe. K89 aynı çalışmada yeni adlarla bitti. Eşleme: `docs/thesis/mapping.md`.

## Durum (2026-11-16)

Tüm katmanlar tamam; her katman sonunda pytest ve ruff temiz.

- A klasör/dosya, B-1 paket/modül, B-2a contracts+verifier, B-2b tools+parsers+test adları+format
- C-1 alan adları ve JSON anahtarları (977ba27)
- C-2 enum/etiket/çıktı biçimi, `run_tools` → `run_checks` (72018e9); mapping.md (9aca9a0)
- C-3 KÜB hattı anahtar/değer/yerel adlar (4e5c816); mapping.md §9 (55f84e3)
- Bağımsız inceleme: kritik 0 (düzeltme 9e97e9b); belgeler 8f5fd16
- Son doğrulama: pytest 1.392 geçti, ruff temiz.

## Bilinçli istisnalar (K101)

- `sources/kub/` dosya ve klasör adları (`hedef*.json`, katalog, `titck_liste`, `KAYNAK.txt`...) kalır.
- KÜB metin sayfa işareti `<<<SAYFA n>>>` kalır (değişirse ayrıştırıcı çıktısı ve kesim ofsetleri değişir; ayrı davranış kararı).
- `rules/kub/{taslak,onayli}/`, `data/altin/`, `reports/kontrol/` henüz yok; ilgili kart açılırken İngilizce yazılır.
- `pilots/` byte byte aynı; donmuş tez metni içerik olarak değişmedi.

İş bitti, plan dosyası silinebilir (kullanıcı onayıyla).
