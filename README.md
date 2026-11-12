# klinik-triyad · TR-RxLab-Agent

Deterministik doğrulayıcılar, değişmezlik etiketli GRPO ve modüler çoklu öğretmen damıtması ile küçük dil modelinin Türkçe akılcı ilaç ve laboratuvar güvenlik ajanına dönüşümü (yüksek lisans tezi, Dokuz Eylül Üniversitesi).

## Kurulum

```bash
uv sync
uv run pytest
```

Python 3.12, paket yöneticisi [uv](https://docs.astral.sh/uv/). ML yığını henüz ortamda yok (pano ÇK.4).

## Belgeler

- Tez önerisi: [`docs/tez/tez_klinik_triyad_v0.md`](docs/tez/tez_klinik_triyad_v0.md)
- İş panosu: [`docs/pano/README.md`](docs/pano/README.md)
- Karar kaydı (K46+): [`docs/kararlar.md`](docs/kararlar.md)
- Çalışma kuralları, belge önceliği, ağaç ve alt paket haritası: [`CLAUDE.md`](CLAUDE.md)
