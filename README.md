# klinik-triyad · TR-RxLab-Agent

Deterministik doğrulayıcılar, değişmezlik etiketli GRPO ve modüler çoklu öğretmen damıtması ile küçük dil modelinin Türkçe akılcı ilaç ve laboratuvar güvenlik ajanına dönüşümü (yüksek lisans tezi, Dokuz Eylül Üniversitesi).

## Kurulum

```bash
uv sync
uv run pytest
```

Python 3.12, paket yöneticisi [uv](https://docs.astral.sh/uv/). ML yığını (torch, transformers, TRL, vLLM) ayrı gruptadır: `uv sync --group ml`; sürümler ve ön koşullar [`reports/environment.md`](reports/environment.md).

## Belgeler

- Tez önerisi: [`docs/thesis/thesis_klinik_triyad_v0.md`](docs/thesis/thesis_klinik_triyad_v0.md)
- İş panosu: [`docs/board/README.md`](docs/board/README.md)
- Karar kaydı (K46+): [`docs/decisions.md`](docs/decisions.md)
- Tez adları ↔ kod adları eşlemesi: [`docs/thesis/mapping.md`](docs/thesis/mapping.md)
- Alan terimleri: [`GLOSSARY.md`](GLOSSARY.md)
- Çalışma kuralları, belge önceliği, ağaç ve alt paket haritası: [`CLAUDE.md`](CLAUDE.md)
