# Qwen3.5 için static cache ve torch.compile araştırması

Kaynak: transformers 5.22.2 (`.venv/lib/python3.12/site-packages/transformers`, aşağıda `T/`), torch 2.14.0+cu130, causal-conv1d 1.7.0. Hiçbir şey çalıştırılmadı; yalnız kaynak okundu.

## 1. Önbellek sınıfı ve bayraklar

- Varsayılan önbellek `DynamicCache(config=...)`: `T/models/qwen3_5/modeling_qwen3_5.py:1243-1244`; `generate` de aynısını kurar (`T/generation/utils.py:2301-2302`, `else` dalı).
- `Qwen3_5PreTrainedModel`: `_is_stateful = True`, `_can_compile_fullgraph = True` (`modeling_qwen3_5.py:917-918`). `_supports_static_cache` bayrağı 5.22.2'de yok (grep boş); static desteği önbellek katman eşlemesinden gelir.
- Katman türleri `linear_attention` / `full_attention` (`configuration_qwen3_5.py:112-115`). Static eşleme: `linear_attention` -> `LinearAttentionLayer`, `full_attention` -> `StaticLayer` (`T/cache_utils.py:1403-1405`; dinamik karşılığı `:1383-1385`). `StaticCache` bunu `STATIC_LAYER_TYPE_MAPPING` ile kurar (`cache_utils.py:2049-2053`).
- `LinearAttentionCacheLayerMixin.is_compileable = True` ("şekiller zaten statik", `cache_utils.py:1036-1038`); `StaticLayer.is_compileable = True` (`:412`); `Cache.is_compileable` hepsinin `and`'i (`:1837-1842`). Yani `StaticCache` bu model için derlenebilir sayılır. Dinamik tarafta `DynamicLayer.is_compileable = False` (`:25`), bu yüzden `DynamicCache` derlenebilir değildir.
- `cache_implementation="static"` geçerli değerdir (`T/generation/configuration_utils.py:47`); `generate` `StaticCache(config=text_config, max_cache_len=...)` kurar (`utils.py:2157-2179`, `2283-2296`). Model "desteklenmiyor" hatası vermez: `_supports_default_dynamic_cache` yalnız reformer/minimax/xlnet/rwkv/xlstm'i dışlar (`utils.py:2207-2226`), qwen3_5 listede yok. Hata/uyarı beklenmez.
- Static maske: `create_causal_mask` önbellek `is_compileable` ise 4B maske kurar (`modeling_qwen3_5.py:1250-1274` akışı; GDN katmanları için `create_recurrent_attention_mask`, `T/masking_utils.py:1443-1473`).

## 2. Otomatik derleme koşulu

`_valid_auto_compile_criteria` (`utils.py:2430-2492`) şunların hepsi doğruysa derler:
1. `generation_config.disable_compile` yok (`:2437`).
2. Cihaz cuda/xpu/neuron/tpu (`:2443-2445`).
3. Önbellek `is_compileable` ve türü tam `DynamicCache` değil (`:2451`).
4. Nicemleme/CPU-disk offload istisnaları yok (`:2454-2466`).

Sonuç: varsayılan (dynamic) ile derleme KAPALI. `cache_implementation="static"` verilince koşul 3 sağlanır, cuda'da derleme otomatik AÇILIR; ayrıca `compile_config` vermek gerekmez (varsayılan `CompileConfig`: inductor, `mode="reduce-overhead"`, `fullgraph=False`, `T/generation/configuration_utils.py:1668-1672`; `_default_compile_config` `modeling_utils.py:4715-4725`). Kapatmak için `disable_compile=True`. Derlenen çağrı `torch.compile(self.__call__)` (`modeling_utils.py:4727-4743`). Yalnız karar adımları derlenir: prefill `self(...)` ile derlenmeden koşar (`utils.py:4305-4312`), `model_forward` döngüde `prefill_consumed` sonrası kullanılır (`utils.py:3193-3228`).

## 3. Sol dolgu + referans GDN yolunda engeller

- Derlenen yol yalnız decode (seq_len=1). GDN decode dalı: `torch_recurrent_gated_delta_rule` (`modeling_qwen3_5.py:593-604`); gövdesi `range(sequence_length)` = 1 adım, Python döngüsü açılır (`:137-150` civarı, `T/.../modeling_qwen3_5.py:423+`). Veriye bağlı kontrol akışı yok. fla engelliyken `wrapped` torch işlevine düşer (`T/integrations/hub_kernels.py:1008-1020, 1028-1049`); `is_torchdynamo_compiling()` iken uyarı atlanır (`:1041`).
- Dolgu maskesi: tek token decode'da `create_recurrent_attention_mask` `None` döner, "büyüyen 2B maske grafiğe girmez" (`masking_utils.py:1467-1468`); dolgu yalnız prefill'de uygulanır (`apply_mask_to_padding_states`, `modeling_qwen3_5.py:223-232`), prefill derlenmez. Sol dolgu bu yüzden derleme engeli değil.
- Python tarafı bayraklar: `get_conv_state` `has_previous_state` Python bool'una bakar (`cache_utils.py:1542-1555`), `update_*` yerinde `copy_` kullanır, `mark_static_address` `is_torchdynamo_compiling` korumalı (`:1177-1195`). Statik adres için tasarlanmış.
- KRİTİK bulgu: engellenen yalnız fla. `causal_conv1d` 1.7.0 KURULU (`site-packages/causal_conv1d`), yani decode'da `causal_conv1d_update` (`modeling_qwen3_5.py:565`) CUDA paketine çözülür, torch referansına değil (K191 yalnız fla'yı kapsıyor). Bu çağrı `torch.library.custom_op` (`causal_conv1d/cpp_functions.py:71`, `mutates_args={"out","conv_state"}`) üzerinden gider; ama pakette `register_fake` yok (grep boş). Dynamo'nun bunu graph break olmadan ya da hatasız izleyip izlemediği KAYNAKTAN KESİNLEŞMİYOR; doğrulanmadı.
- Başka ihtimaller: `kwargs.pop("cu_seq_lens_q", None)` (`:597,613`) ve `**kwargs` aktarımı Python düzeyinde; graph break kaynağı olarak beklenmiyor. `fullgraph=False` olduğundan graph break hata değil, yavaşlama üretir.
- Yeniden derleme: static önbellek boyutu = prompt uzunluğu + `max_new_tokens`, çağrılar arası `_previous_max_cache_length` ile yalnız büyür (`utils.py:2169-2172, 2202`). Her yeni (batch boyutu, cache boyu) şekli yeniden derleme getirir; eval_sft'te son kısmi batch ve OOM bölünmeleri farklı batch boyutu üretir. `generation_config.max_cache_len` ile tavan sabitlenebilir (`utils.py:2287-2292`, "yeniden derlemeyi önler").

## 4. Greedy çıktı riski

Kaynakta "derlenmiş çıktı eager ile bit-bit aynıdır" ifadesi YOK (grep). Nedenler (çıkarım, kaynak sözü değil): inductor işlemleri kaynaştırır/yeniden sıralar, bf16 matmul ve fp32 kayan nokta toplama sırası değişir; ayrıca static önbellekte SDPA'ya 4B tam maske gider (dinamikte maske yoluna göre kernel seçimi farklı olabilir). K191 deneyi iki yolun yalnız kendi içinde deterministik olduğunu gösterdi (karar metni 36/40); derlenmiş yol için aynı kapı (etiket 40/40, metin eşitliği) yeniden ölçülmeli.

## 5. Sonuç

Karar: DENEME DEĞER, ama kapıyla (varsayılan yola dokunmadan, ayrı bayrak).
- Ayar: `model.generate(..., cache_implementation="static")` (+ isteğe bağlı `generation_config.max_cache_len=<tavan prompt + 1280>` ya da `compile_config=CompileConfig(fullgraph=False)`). Karşılaştırma için `disable_compile=True` ile aynı static önbellek, derlemesiz.
- Beklenen engeller: (a) `causal_conv1d_update` custom_op'unun fake impl'siz izlenmesi (hata ya da graph break); (b) batch/cache boyu değişince yeniden derleme (son partiyi ya da OOM bölünmelerini aynı şekle doldurmak gerekebilir); (c) `reduce-overhead` CUDA graph'ları bellek tutar, OOM bölme mantığıyla çakışabilir; (d) ilk derleme süresi.
- Kazanç: kaynakta ölçüm yok; ölçüm yok. Decode döngüsü 18 GDN katmanında ince Python işleridir, kazanç beklenir ama rakam verilemez.
- Önce küçük deneme: 8 vaka, static+derlemesiz, sonra static+derleme; token düzeyinde eager ile karşılaştır (K191 kapısı).
