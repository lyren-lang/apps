## Linux x86_64 · Intel(R) Xeon(R) 6973P-C · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 12/27** · Blood 14/27 · Reference 1/27 (Lyren beats Blood 12/27, beats Reference 24/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `2923ed41eafe` · Blood 0.0.26 · Apps `cafe62f9e54d`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 8.583 ± 0.109 | **7.871 ± 0.121** | gawk 81.312 ± 0.085 | 0.92×
`awk/csv_errors` | **Lyren** | **11.068 ± 0.032** | 38.114 ± 0.073 | gawk 105.749 ± 0.072 | 3.44×
`diff/unified50k` | **Blood** | 2.716 ± 0.065 | **2.462 ± 0.055** | diff 7.523 ± 0.161 | 0.91×
`du/tree_sb_1t` | **Lyren** | **12.960 ± 0.282** | 12.977 ± 0.196 | du 14.639 ± 0.290 | 1.00×
`du/tree_b_1t` | **Blood** | 11.440 ± 0.040 | **11.415 ± 0.106** | du 13.073 ± 0.118 | 1.00×
`fd/tree_ext` | **Lyren** | **2.335 ± 0.036** | 2.796 ± 0.081 | fd 10.045 ± 0.202 | 1.20×
`fd/tree_match` | **Lyren** | **2.371 ± 0.035** | 2.620 ± 0.048 | fd 9.370 ± 0.095 | 1.11×
`grep/log_count_1t` | **Blood** | 10.051 ± 0.146 | **7.962 ± 0.292** | rg 10.722 ± 0.137 | 0.79×
`grep/log_regex_1t` | **Blood** | 20.494 ± 0.031 | **20.317 ± 0.219** | rg 50.001 ± 0.038 | 0.99×
`grep/tree_count_1t` | **Blood** | 27.030 ± 0.176 | **25.704 ± 0.160** | rg 37.955 ± 0.164 | 0.95×
`hash/sha256_log50m` | **Blood** | 157.399 ± 0.554 | **47.450 ± 0.063** | sha256sum 145.449 ± 0.415 | 0.30×
`hash/sha256_batch` | **Blood** | 354.429 ± 0.425 | **104.561 ± 0.233** | sha256sum 326.071 ± 0.259 | 0.30×
`hash/blake3_log50m` | **b3sum** | 32.149 ± 0.243 | 21.112 ± 0.156 | **b3sum 12.757 ± 0.133** | 0.66×
`jq/ndjson_levels` | **Lyren** | **17.732 ± 0.072** | 24.633 ± 0.252 | jq 239.802 ± 0.678 | 1.39×
`jq/ndjson_select` | **Lyren** | **18.930 ± 0.038** | 25.849 ± 0.219 | jq 289.387 ± 0.483 | 1.37×
`jq/json_array_select` | **Blood** | 24.456 ± 0.265 | **23.996 ± 0.159** | jq 358.896 ± 0.456 | 0.98×
`sed/log_sub` | **Blood** | 20.922 ± 0.145 | **20.846 ± 0.103** | sed 86.685 ± 0.709 | 1.00×
`sed/log_delete` | **Blood** | 21.587 ± 0.156 | **20.884 ± 0.133** | sed 82.171 ± 0.192 | 0.97×
`sed/log_filter` | **Lyren** | **10.264 ± 0.081** | 10.826 ± 0.087 | sed 50.447 ± 0.110 | 1.05×
`sed/log_ere_multi` | **Lyren** | **65.924 ± 0.302** | 79.488 ± 0.279 | sed 411.660 ± 1.728 | 1.21×
`sort/lex_1t` | **Blood** | 121.272 ± 0.721 | **91.070 ± 1.281** | sort 179.856 ± 1.801 | 0.75×
`sort/numeric_1t` | **Lyren** | **14.196 ± 0.398** | 25.802 ± 0.467 | sort 228.406 ± 1.063 | 1.82×
`sort/unique_1t` | **Lyren** | **11.764 ± 0.550** | 21.815 ± 0.551 | sort 131.763 ± 0.482 | 1.85×
`sort/reverse_1t` | **Lyren** | **13.641 ± 0.485** | 18.485 ± 0.826 | sort 132.912 ± 0.771 | 1.36×
`wc/log_lines` | **Blood** | 7.214 ± 0.094 | **7.204 ± 0.028** | wc 7.731 ± 0.038 | 1.00×
`wc/log_chars` | **Lyren** | **0.241 ± 0.029** | 0.513 ± 0.031 | wc 1.833 ± 0.022 | 2.13×
`wc/tsv_words` | **Blood** | 3.030 ± 0.047 | **3.017 ± 0.211** | wc 23.579 ± 0.179 | 1.00×

Ratios above 1 favour the denominator.
