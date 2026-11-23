# SFT ölçüm raporu (K188, K189)

## 1. padding_free denkliği (GDN yolu: fla, adaptör: /home/ersoy/code/klinik-triyad/runs/sft-20261120-1034/adapter)

### train_order_first4 (uzunluklar [1198, 540, 780, 702], completion token 1041)
Kayıp ort: {'padded': 0.0025011117442168373, 'free': 0.06809339502702873, 'single': 0.002222383595237242} · |Δ kayıp|: {'free-padded': 0.06559228328281189, 'padded-single': 0.0002787281489795956, 'free-single': 0.06587101143179148}

| çift \| grup | max abs | ort abs | argmax uyuşma | konum |
|---|---|---|---|---|
| padded-single | completion_all | 0.7949 | 0.03267 | 1.0000 | 1041 |
| free-single | completion_all | 24.56 | 0.5684 | 0.9875 | 1041 |
| free-padded | completion_all | 24.59 | 0.5686 | 0.9875 | 1041 |
| padded-single | seq_start | 0.3618 | 0.03365 | 1.0000 | 12 |
| padded-single | seq_start/ex0 | 0.3125 | 0.03368 | 1.0000 | 3 |
| free-single | seq_start | 12.28 | 0.8563 | 0.7500 | 12 |
| free-single | seq_start/ex0 | 0.3125 | 0.03368 | 1.0000 | 3 |
| free-padded | seq_start | 12.28 | 0.8495 | 0.7500 | 12 |
| free-padded | seq_start/ex0 | 0 | 0 | 1.0000 | 3 |
| padded-single | completion_start | 0.3281 | 0.03486 | 1.0000 | 12 |
| padded-single | completion_start/ex0 | 0.3281 | 0.03535 | 1.0000 | 3 |
| free-single | completion_start | 6.277 | 0.4138 | 1.0000 | 12 |
| free-single | completion_start/ex0 | 0.3594 | 0.0376 | 1.0000 | 3 |
| free-padded | completion_start | 6.254 | 0.4132 | 1.0000 | 12 |
| free-padded | completion_start/ex0 | 0.4375 | 0.03557 | 1.0000 | 3 |
| padded-single | seq_start/ex1 | 0.3618 | 0.03211 | 1.0000 | 3 |
| free-single | seq_start/ex1 | 12.28 | 1.134 | 0.6667 | 3 |
| free-padded | seq_start/ex1 | 12.28 | 1.132 | 0.6667 | 3 |
| padded-single | completion_start/ex1 | 0.2812 | 0.03721 | 1.0000 | 3 |
| free-single | completion_start/ex1 | 6.277 | 0.5512 | 1.0000 | 3 |
| free-padded | completion_start/ex1 | 6.254 | 0.5478 | 1.0000 | 3 |
| padded-single | seq_start/ex2 | 0.3438 | 0.02922 | 1.0000 | 3 |
| free-single | seq_start/ex2 | 12.12 | 1.128 | 0.6667 | 3 |
| free-padded | seq_start/ex2 | 12.12 | 1.128 | 0.6667 | 3 |
| padded-single | completion_start/ex2 | 0.25 | 0.0326 | 1.0000 | 3 |
| free-single | completion_start/ex2 | 5.312 | 0.569 | 1.0000 | 3 |
| free-padded | completion_start/ex2 | 5.297 | 0.5678 | 1.0000 | 3 |
| padded-single | seq_start/ex3 | 0.3281 | 0.0396 | 1.0000 | 3 |
| free-single | seq_start/ex3 | 12.03 | 1.129 | 0.6667 | 3 |
| free-padded | seq_start/ex3 | 12.16 | 1.137 | 0.6667 | 3 |
| padded-single | completion_start/ex3 | 0.3125 | 0.03429 | 1.0000 | 3 |
| free-single | completion_start/ex3 | 5.453 | 0.4973 | 1.0000 | 3 |
| free-padded | completion_start/ex3 | 5.469 | 0.5015 | 1.0000 | 3 |

### longest4 (uzunluklar [2620, 2602, 2563, 2463], completion token 2418)
Kayıp ort: {'padded': 0.01936334288371704, 'free': 0.04009859505470771, 'single': 0.0193552504285147} · |Δ kayıp|: {'free-padded': 0.020735252170990676, 'padded-single': 8.09245520233615e-06, 'free-single': 0.02074334462619301}

| çift \| grup | max abs | ort abs | argmax uyuşma | konum |
|---|---|---|---|---|
| padded-single | completion_all | 2.461 | 0.03126 | 0.9992 | 2418 |
| free-single | completion_all | 16.94 | 0.3586 | 0.9897 | 2418 |
| free-padded | completion_all | 17 | 0.358 | 0.9897 | 2418 |
| padded-single | seq_start | 0.1758 | 0.01587 | 1.0000 | 12 |
| padded-single | seq_start/ex0 | 0.1758 | 0.01587 | 1.0000 | 3 |
| free-single | seq_start | 12.94 | 0.9004 | 0.7500 | 12 |
| free-single | seq_start/ex0 | 0.188 | 0.01762 | 1.0000 | 3 |
| free-padded | seq_start | 12.94 | 0.9038 | 0.7500 | 12 |
| free-padded | seq_start/ex0 | 0.1953 | 0.02132 | 1.0000 | 3 |
| padded-single | completion_start | 0.4297 | 0.0404 | 1.0000 | 12 |
| padded-single | completion_start/ex0 | 0.3438 | 0.03783 | 1.0000 | 3 |
| free-single | completion_start | 5.125 | 0.3324 | 1.0000 | 12 |
| free-single | completion_start/ex0 | 0.3594 | 0.03868 | 1.0000 | 3 |
| free-padded | completion_start | 5.25 | 0.3308 | 1.0000 | 12 |
| free-padded | completion_start/ex0 | 0.3281 | 0.03761 | 1.0000 | 3 |
| padded-single | seq_start/ex1 | 0.1758 | 0.01587 | 1.0000 | 3 |
| free-single | seq_start/ex1 | 12.73 | 1.187 | 0.6667 | 3 |
| free-padded | seq_start/ex1 | 12.73 | 1.19 | 0.6667 | 3 |
| padded-single | completion_start/ex1 | 0.4297 | 0.04408 | 1.0000 | 3 |
| free-single | completion_start/ex1 | 5.125 | 0.4478 | 1.0000 | 3 |
| free-padded | completion_start/ex1 | 5.25 | 0.4471 | 1.0000 | 3 |
| padded-single | seq_start/ex2 | 0.1758 | 0.01587 | 1.0000 | 3 |
| free-single | seq_start/ex2 | 12.81 | 1.197 | 0.6667 | 3 |
| free-padded | seq_start/ex2 | 12.81 | 1.2 | 0.6667 | 3 |
| padded-single | completion_start/ex2 | 0.3594 | 0.03663 | 1.0000 | 3 |
| free-single | completion_start/ex2 | 2.844 | 0.4128 | 1.0000 | 3 |
| free-padded | completion_start/ex2 | 3.062 | 0.4104 | 1.0000 | 3 |
| padded-single | seq_start/ex3 | 0.1758 | 0.01587 | 1.0000 | 3 |
| free-single | seq_start/ex3 | 12.94 | 1.201 | 0.6667 | 3 |
| free-padded | seq_start/ex3 | 12.94 | 1.204 | 0.6667 | 3 |
| padded-single | completion_start/ex3 | 0.3672 | 0.04307 | 1.0000 | 3 |
| free-single | completion_start/ex3 | 3.148 | 0.4305 | 1.0000 | 3 |
| free-padded | completion_start/ex3 | 3.039 | 0.428 | 1.0000 | 3 |

### shortest4 (uzunluklar [421, 421, 419, 414], completion token 626)
Kayıp ort: {'padded': 0.0009730739798694373, 'free': 0.1440428422627072, 'single': 0.0009044509845229383} · |Δ kayıp|: {'free-padded': 0.14306976828283777, 'padded-single': 6.862299534649894e-05, 'free-single': 0.14313839127818426}

| çift \| grup | max abs | ort abs | argmax uyuşma | konum |
|---|---|---|---|---|
| padded-single | completion_all | 0.4375 | 0.03294 | 1.0000 | 626 |
| free-single | completion_all | 23.38 | 0.4477 | 0.9712 | 626 |
| free-padded | completion_all | 23.44 | 0.4477 | 0.9712 | 626 |
| padded-single | seq_start | 0.2812 | 0.02997 | 1.0000 | 12 |
| padded-single | seq_start/ex0 | 0.2812 | 0.02997 | 1.0000 | 3 |
| free-single | seq_start | 11.59 | 0.8368 | 0.7500 | 12 |
| free-single | seq_start/ex0 | 0.2812 | 0.02997 | 1.0000 | 3 |
| free-padded | seq_start | 11.53 | 0.8282 | 0.7500 | 12 |
| free-padded | seq_start/ex0 | 0 | 0 | 1.0000 | 3 |
| padded-single | completion_start | 0.3125 | 0.03465 | 1.0000 | 12 |
| padded-single | completion_start/ex0 | 0.3125 | 0.04044 | 1.0000 | 3 |
| free-single | completion_start | 4.875 | 0.3911 | 1.0000 | 12 |
| free-single | completion_start/ex0 | 0.25 | 0.03578 | 1.0000 | 3 |
| free-padded | completion_start | 4.75 | 0.3894 | 1.0000 | 12 |
| free-padded | completion_start/ex0 | 0.2812 | 0.03408 | 1.0000 | 3 |
| padded-single | seq_start/ex1 | 0.2812 | 0.02997 | 1.0000 | 3 |
| free-single | seq_start/ex1 | 11.47 | 1.093 | 0.6667 | 3 |
| free-padded | seq_start/ex1 | 11.44 | 1.092 | 0.6667 | 3 |
| padded-single | completion_start/ex1 | 0.3125 | 0.0363 | 1.0000 | 3 |
| free-single | completion_start/ex1 | 3.375 | 0.4553 | 1.0000 | 3 |
| free-padded | completion_start/ex1 | 3.484 | 0.4505 | 1.0000 | 3 |
| padded-single | seq_start/ex2 | 0.2812 | 0.02997 | 1.0000 | 3 |
| free-single | seq_start/ex2 | 11.56 | 1.107 | 0.6667 | 3 |
| free-padded | seq_start/ex2 | 11.5 | 1.105 | 0.6667 | 3 |
| padded-single | completion_start/ex2 | 0.2578 | 0.03033 | 1.0000 | 3 |
| free-single | completion_start/ex2 | 4.32 | 0.5379 | 1.0000 | 3 |
| free-padded | completion_start/ex2 | 4.164 | 0.5399 | 1.0000 | 3 |
| padded-single | seq_start/ex3 | 0.2812 | 0.02997 | 1.0000 | 3 |
| free-single | seq_start/ex3 | 11.59 | 1.117 | 0.6667 | 3 |
| free-padded | seq_start/ex3 | 11.53 | 1.116 | 0.6667 | 3 |
| padded-single | completion_start/ex3 | 0.25 | 0.03154 | 1.0000 | 3 |
| free-single | completion_start/ex3 | 4.875 | 0.5354 | 1.0000 | 3 |
| free-padded | completion_start/ex3 | 4.75 | 0.5333 | 1.0000 | 3 |

## 2. Hız ve tepe VRAM

| varyant | tekrar | ilk adım s | s/adım (2.+) | tepe alloc GB | tepe rezerv GB | OOM | kayıplar |
|---|---|---|---|---|---|---|---|
| pf0_gc1_random_r1 | | 22.92 | 6.02 | 7.35 | 8.84 | - | [1.2096729278564453, 0.9210590124130249, 0.5230203866958618, 0.4367416799068451, 0.3588103652000427, 0.26929938793182373, 0.15622839331626892, 0.1452932208776474, 0.1554439663887024, 0.12206700444221497, 0.07778940349817276, 0.08892065286636353, 0.055657241493463516, 0.07340867817401886, 0.03740664944052696, 0.0995473861694336, 0.05123607814311981, 0.049544550478458405, 0.05657745897769928, 0.0651889219880104] |
| pf0_gc0_random_r1 | | | | | | json yazmadan OOM (bkz. log) | |
| pf1_gc1_random_r1 | | 101.48 | 4.44 | 6.14 | 6.71 | - | [1.2092689275741577, 0.9203092455863953, 0.5219529867172241, 0.4369170367717743, 0.3579551577568054, 0.2690649628639221, 0.1568986028432846, 0.14511455595493317, 0.15523439645767212, 0.12188999354839325, 0.07782997190952301, 0.08803202211856842, 0.053369536995887756, 0.0739448294043541, 0.0363721027970314, 0.10084644705057144, 0.05051687732338905, 0.04914277791976929, 0.056098923087120056, 0.06573668867349625] |
| pf1_gc0_random_r1 | | 81.99 | 54.7 | 18.08 | 22.31 | OOM adım 3 | [1.2092689275741577, 0.9202132821083069] |
| pf0_gc1_random_r2 | | 46.74 | 5.42 | 7.35 | 8.84 | - | [1.2096729278564453, 0.9195361733436584, 0.5216100811958313, 0.4358407258987427, 0.3589981198310852, 0.2690108120441437, 0.15679748356342316, 0.14600816369056702, 0.15643084049224854, 0.12186375260353088, 0.07773834466934204, 0.08797518908977509, 0.054414112120866776, 0.07371699810028076, 0.037114307284355164, 0.10090328752994537, 0.05175420269370079, 0.049287933856248856, 0.05672278255224228, 0.06699448078870773] |
| pf0_gc0_random_r2 | | 62.47 | None | 21.01 | 21.34 | OOM adım 2 | [1.2096729278564453] |
| pf1_gc1_random_r2 | | 15.6 | 4.16 | 6.14 | 6.77 | - | [1.2092689275741577, 0.9196833968162537, 0.5217285752296448, 0.43718165159225464, 0.3572101294994354, 0.27010077238082886, 0.15649092197418213, 0.14494410157203674, 0.15524615347385406, 0.12103201448917389, 0.07772721350193024, 0.08846548199653625, 0.05362333729863167, 0.07386883348226547, 0.03724903240799904, 0.10082974284887314, 0.051332540810108185, 0.04992339387536049, 0.056145183742046356, 0.0660092905163765] |
| pf1_gc0_random_r2 | | | | | | atlandı: GC kapalı r1'de OOM (WSL'de sistem belleğine taşıyor), yeniden koşulmadı | |
| pf0_gc1_longest | | 27.09 | 8.2 | 7.23 | 7.73 | - | [0.4312126338481903, 0.34282708168029785, 0.2743435204029083, 0.21197259426116943, 0.19247442483901978, 0.17651531100273132] |
| pf0_gc0_longest | | | | | | atlandı: GC kapalı r1'de OOM (WSL'de sistem belleğine taşıyor), yeniden koşulmadı | |
| pf1_gc1_longest | | 25.41 | 10.65 | 7.23 | 7.79 | - | [0.4305232763290405, 0.3422016501426697, 0.2736429274082184, 0.2111484408378601, 0.1920122504234314, 0.17681437730789185] |
| pf1_gc0_longest | | | | | | atlandı: GC kapalı r1'de OOM (WSL'de sistem belleğine taşıyor), yeniden koşulmadı | |

## 3. Profil (fla, GC açık, varsayılan)

{'error': 'durduruldu: K192 kilidiyle gereksiz (kullanıcı, 2026-11-23); bkz. raw/profile.log'}
