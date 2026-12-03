# Plan B: SFT yeterliyse tez içi pivot (HBYS modülleri)

**Durum:** TASLAK. Karar değildir; onaylanınca `docs/decisions.md`'ye kısa adla (`[ad]`, `[karar-adları]`) yazılır. Tez v0 donmuş, pivot kesinleşirse `thesis_klinik_triyad_v1.md` açılır.

## Tetik (kullanıcı, 2026-11-24)

Kart 1.9 ölçümü (2027-02): OOD karar doğruluğu ID'den en fazla 10 puan düşük (K186-1) ve karar istemlerinde sinyalli adım oranı yeterli değilse (K186-3 eşiği) ya da GRPO'nun SFT'ye katkısı görünmüyorsa Epic 2 ve 3 yerine bu plan değerlendirilir. Okuma GRPO'dan çıkması (K186-2) tek başına tetik değildir.

## Varsayımlar (doğrulanmadı)

- Görsel kule kapalı kalır (`language_model_only`, LoRA yalnız dil modeli; tez §3.7). OCR ayrı bir modeldir, çıktısı metin olarak mevcut 1. çağrıya girer.
- Her modül kendi kural tabanını, doğrulayıcısını ve testini taşır; araç ve doğrulayıcı katmanı model dışıdır (K26).
- Gerçek hasta verisi yok (kural 12). OCR'ı ölçmek için sentetik görüntü gerekir; bu ayrı bir iştir.
- OCR modeli seçimi, doğruluğu ve süresi: tezde belirtilmemiş, ölçülmeden rakam yazılmaz.

## Modül listesi (taslak, seçim kullanıcıda)

Sütun "Örtüşme": bugünkü `src/rxlab` karşılığı. "Yeni": karşılığı yok.

| # | HBYS işlevi | Örtüşme | Not |
|---|---|---|---|
| 1 | Tanı ↔ ilaç uygunluğu (SUT EK-4/D, EK-4/E) | `tools/rule_checks.py` (T1) | Var; `REGULATORY_MISMATCH` ayrı etiket |
| 2 | Lab ↔ ilaç, böbrek dozu | `tools/lab_engine.py`, `rule_checks.py` (T2) | Var |
| 3 | İlaç ↔ ilaç ve hasta etkileşimi, alerji | `tools/rule_checks.py` (T3) | Var |
| 4 | Antibiyogram yorumu (EUCAST) | `tools/antibiogram_engine.py` | Var; K40'a göre düşebilir |
| 5 | Risk skorları | `tools/score_engine.py` | Var; K41'e göre düşebilir |
| 6 | ICD-10 kod doğrulama | `parsers/icd.py` | Kısmen var (doğrulama; kodlama önerisi yok) |
| 7 | Reçete/rapor görüntüsünden giriş (OCR) | Yok | Yeni; giriş adaptörü, çıktı metin |
| 8 | ICD kodlama önerisi (tanı metninden kod) | Yok | Yeni |
| 9 | Epikriz/özet üretimi | Yok | Yeni; üretken görev, doğrulayıcı tanımı gerekir |
| 10 | Sevk / konsültasyon uygunluğu | Yok | Yeni; kural kaynağı (mevzuat) belirsiz |
| 11 | Provizyon / geri ödeme uygunluğu (SUT) | EK-4/D-E kısmen | Yeni kapsam; SUT'un diğer bölümleri |
| 12 | Randevu, kayıt, stok, faturalama, ameliyathane | Yok | Klinik denetim değil, iş akışı; dil modeli katkısı belirsiz |

## Kullanıcı cevapları (2026-11-24)

1. İlk modül: 7 (OCR giriş adaptörü).
2. OCR gürültüsü: `variant` pertürbasyon türü olarak eklenir (metin düzeyi simülasyon; ayrı sentetik görüntü üretimi yok).
3. Tezin ana katkısı ve ölçütleri (HHR üst sınırı, RS1-RS3): şimdi karar verilmez, Kart 1.9 sonucundan sonra.
~~4.~~ **Geçersiz (K206: satır 11-12 kapsam dışı).** 12. satır tez katkısı olacak (mühendislik katmanı değil).
5. Model yapısı: tek final model; modül başına kalıcı adaptör yok. Eğitimin ağırlık merkezi çoklu ayrı dalları birleştiren damıtma: MOPD ve co-evolving policy distillation gibi yöntemler (tez RS1'in yerine geçen ana yöntem). Dallar SFT ile eğitilmiş modül uzmanları da olabilir (GRPO gerekmezse).

6. Hedef: bütün modüller tek final modelde toplanır ve model Türkiye mevzuatına göre çalışan egemen (sovereign) yapay zekâ modeli olarak konumlanır (yerel çıkarım, Türkçe, KÜB/SUT/EUCAST/KVKK uyumu). "Sovereign" tanımı ve ölçütü tezde belirtilmemiş; yazılmadan önce netleşmeli.

7. Soy ağacı (D1-D4 dallar, damıtmayla tek model, OCR girişte) beğenildi; yeni modül ve daha büyük taban eklenebilir.
8. CPU çıkarım ölçümü bırakılır; Q4 GPU'da test edilir. Demo referans senaryosu: bir işletmede Jetson sınıfı ~8 GB VRAM'li kart (kurgusal). Bu, hedef donanım bütçesini belirler (taban + bağlam + KV önbelleği 8 GB içinde kalmalı). Not: Jetson Nano'nun 4 GB'lık eski sürümü var; 8 GB için Orin Nano sınıfı kastediliyor (doğrulanmadı). Bellek CPU ile paylaşımlıdır, kullanılabilir pay 8 GB'dan azdır; token/sn ölçülmedi.
9. Etki (karar bekliyor): tezdeki CPU Q4_0 süre ölçümü (Kart 1.3.g, B8) ve ~22-29 sn/vaka tahmini bu hedefle değişir; tez v1 ve `decisions.md` gerekir.

## Damıtma araştırması (2026-11-24; tam rapor `reports/egitim/mopd_damitma_arastirma.md`)

- **MOPD** (arXiv:2606.30406, Xiaomi ve Peking Üniv., 29 Haz 2026): öğrenci kendi yörüngesinde, alanının öğretmenine karşı token başına reverse KL ile öğrenir; her yörünge tek öğretmene gider. Qwen3-30B-A3B'de normalize skor MOPD 0,9373, Mix-RL 0,8818, off-policy finetune 0,8241, task arithmetic 0,8574, ortalama birleştirme 0,3280. Başlık, tarih ve bu beş rakam birincil sayfadan doğrulandı.
- **CoPD** (arXiv:2604.27083, CAS ve JD.COM, 29 Nis 2026, "work in progress"): dallar RLVR sırasında birbirini on-policy damıtır, sonda "simple parameter merging". Başlık, tarih ve ifade doğrulandı; tablo rakamları (57,71 / 58,12) ve Qwen3-VL-4B doğrulanmadı; birleştirme yönteminin tanımı bulunamadı. RL'li dal gerektirdiği için GRPO'suz Plan B'de en zayıf aday.
- **Tezle fark:** tez v0'da "MOPD" geçmez; tezin damıtması off-policy iz damıtması. Çok bulgulu vakada hangi öğretmenin kullanılacağı kaynaklarda çözülmemiş; klinik ağırlık sırasıyla (K42) birleştirme bu boşlukta tez katkısı adayı.
- **Yok:** 2B + LoRA + tek GPU denemesi, bellek rakamı, çok görevli SFT ile MOPD'un doğrudan kıyası, SFT'li uzmanlarda MOPD üstünlüğü.
- **Asgari kıyas önerisi (Yorum, ölçülmedi):** (a) çok görevli SFT, (b) LoRA task arithmetic/TIES birleşimi, (c) (b)'den başlatılan MOPD.

~~10.~~ **Geçersiz (K206: satır 11-12 kapsam dışı).** 12. satır (iş akışı) çıktı biçimi (kullanıcı, 2026-11-24): yapılandırılmış işlem komutu (JSON); klinik modüllerdeki `[DECISION]/[RATIONALE]` biçimi yerine geçer. Örnek şema yalnız gösterim amaçlıdır (`{"islem":"randevu_olustur",...}`), alanlar uydurmadır, kesin şema karar sonrası yazılır. Doğrulayıcı komutun şemasını ve iş kuralını denetler. Ölçüt ve devretme davranışının (SOR/DEVRET) bu biçimde nasıl yer alacağı açık.

~~11.~~ **Geçersiz (K206: satır 11-12 kapsam dışı).** Kapsam büyürse (kullanıcı, 2026-11-24): ilaç domaini tek başına küçük kalırsa ve proje tüm HBYS'e büyürse çıktı biçimi ilaç denetiminin `[DECISION]/[RATIONALE]` biçiminden farklı, genel bir JSON işlem biçimine kayar. Geçiş eşiği ve şema tezde belirtilmemiş.

## HBYS agentic SLM literatürü (2026-11-24; tam rapor `reports/egitim/hbys_agentic_slm_literatur.md`)

Yöntem sınırı: sayfalar özetleyici model üzerinden okundu, çoğu kaynak yalnız arXiv özet düzeyinde, tarama sistematik değil; ana kaynaklar henüz ayrıca doğrulanmadı.

- **Kıyas kümeleri var:** MedAgentBench (2501.14654), FHIR-AgentBench (2509.19319), PhysicianBench (2605.02240), PhysAssistBench (2606.18613), MedToolFault (2611.09942); idari iş akışı için H-AdminSim (2602.05407; randevu, kabul, bölüm atama; araçlı randevu > 0,93, darboğaz bölüm atama 0,615-0,889).
- **Küçük model:** en yakın kanıt 2605.14126 (FHIR-AgentBench sıfır atış Qwen3-4B %11,1, Qwen3-8B %19,7, Qwen3-8B + GRPO %76,7). ≤ 2B için HBYS/EHR işlem çalışması bulunamadı. JSON: Llama-3.2-3B ayrıştırılabilirlik %73,8 (açık istem), %94,4 (hedefli istem).
- **Doğrulayıcı ve devretme:** TrustEHRAgent (2508.19096), DECIDE/ASK/DEFER (2610.04542, kazanç tek tip değil), MedGuard, PharmGraph-Auditor (2603.10891); hepsi çıkarım zamanı bekçisi. Doğrulayıcıyı SFT etiketi yapan çalışma bulunamadı.
- **Türkiye:** Türkçe tıbbi LLM (Bayram ve ark., TALLIP 2025), Türkçe ICD-10 nöroloji karşılaştırması (51 rapor); e-Nabız, MEDULA, SGK, SUT için LLM çalışması ve Türkçe ajan kıyası bulunamadı; YÖK tez merkezi taranmadı.
- **Boşluk ve risk (Yorum):** özgünlük en sağlam yer Türkiye mevzuatı ve Türkçe ajan kıyası; "ilk" iddiası kırılgan. Riskler: kural motoru yeterli itirazı, ≤ 2B için kanıtın olmaması, sentetik veri, doğrulayıcının hem etiket hem ölçüt olması (döngüsellik).
- **Sovereign gerekçesi (kullanıcı, 2026-11-24):** literatürdeki kıyaslar ABD/Avrupa sistemlerine (FHIR, İngilizce) kurulu; Türkiye kuralları (SUT, MEDULA, e-Nabız, TİTCK, KÜB) ve Türkçe klinik dil bunlarda yok. Egemen YZ iddiası bu boşluğa dayanır. Boşluk iddiası henüz sistematik taramayla doğrulanmadı (YÖK tez merkezi, TÜBİTAK, Türkçe sağlık bilişimi yayınları taranmadı); "ilk" iddiası yazılmadan önce taranmalı.
- **Doğrulanamayanlar:** TurkishMedLLM ve TurkMedNLI sayfaları 403, PMC12032504 açılmadı, AACL makalesi yalnız özet, MedAgentGym model boyutu birincil sayfada yok.

## Plan B katkı ve yayın hedefleri (kullanıcı, 2026-11-24; yalnız Plan B, ana plan Epic 2-3 değişmez)

1. Çıktı yeniden kullanılabilir bir Türkçe/TR kıyası olarak yayımlanır (vaka üretici, kurallar, doğrulayıcı).
2. Genel bir modelle aynı görevde fark ölçülür, boşluk sayıya çevrilir.
3. Doğrulayıcı etiketli SFT yöntem katkısı olarak öne alınır (literatürde bulunamadı; boşluk taraması sürüyor).
4. Gerçeklik sınırı açık yazılır: sentetik veri, tek kurum yok, klinik doğrulama yok.

## Açık sorular

- Hedef donanımda hangi taban boyutu 8 GB'a sığar? (tahmin: 2B bf16 sığar; daha büyük taban yalnız Q4 ile; hepsi ölçülmedi)

- "Sovereign" tanımı (kullanıcı, 2026-11-24): o dilde (Türkçe) ve o ülkenin alanında (Türkiye mevzuatı, kurumları, kaynakları). Ölçüt (kullanıcı, 2026-11-24): yalnız use case verisinin Türkçe ve Türkiye kaynaklı olması (KÜB, SUT, TİTCK, ICD-10 TR, Türkçe not). Yabancı modelle kıyas, yerel çalışma ve veri yerleşimi ölçüte dahil değil.

- 12. satırın tez katkısı olarak ölçütü ne? (Modelin rolü ve doğrulayıcı tanımı belirsiz; araştırma sorusu yazılmalı.)
- Co-evolving policy distillation yöntemi: kaynak makale ve uygulanabilirliği (2B model, tek GPU, Modal) araştırılmadı; tezde belirtilmemiş.
- Dallar nasıl eğitilir: GRPO'lu öğretmen mi, SFT'li uzman mı, ikisi karışık mı?
- 9 (epikriz) için doğrulayıcı tanımı nasıl olur?
- 10 ve 11 için kural kaynağı (mevzuat) hangisi?
- Eksik adaylar: triyaj, radyoloji/patoloji rapor özeti, hasta bilgilendirme metni, reçete ↔ stok.

## Kapsam sınırı (K206, kullanıcı, 2026-12-03)

- Kapsam içi: yalnız klinik karar destek ve doğrulama (satır 1-10). Kapsam dışı: satır 11 (provizyon/SUT geri ödeme) ve 12 (randevu, kayıt, stok, faturalama, ameliyathane).
- Mevcut EK-4/D-E kontrolü ve `REGULATORY_MISMATCH` kalır (tez çekirdeği).
- Hedef: doktorun yerel cihazında küçük yerel model; hastane sunucusunda büyük sürüm bu çalışmanın dışında. Hedef cihaz: 8 GB Jetson sınıfı (kurgusal demo; geliştirme 12 GB RTX 5070 Ti Laptop), `[hedef-cihaz]`.
- Çalışma başlığı (resmî değil): "çok modlu klinik karar destek dil modeli".
- Omurga Qwen3.5-2B; MedGemma 2 E4B yalnız değerlendirme kıyası.

## Dokunulmayanlar

Kart 1.9 eşikleri (K186), Epic 2-3 planı ve test bileşimi bu belgeyle değişmez. Pivot kararı Kart 1.9 sonucundan sonra verilir.
