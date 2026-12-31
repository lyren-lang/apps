## Linux x86_64 · AMD EPYC 9V74 80-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 13/27** · Blood 13/27 · Reference 1/27 (Lyren beats Blood 13/27, beats Reference 24/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `c80d55286a34` · Blood 0.0.26 · Apps `8ec2d8f7b468`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 8.052 ± 0.078 | **7.363 ± 0.152** | gawk 92.482 ± 1.058 | 0.91×
`awk/csv_errors` | **Lyren** | **11.420 ± 0.098** | 39.223 ± 0.257 | gawk 119.309 ± 0.566 | 3.43×
`diff/unified50k` | **Blood** | 3.020 ± 0.038 | **2.891 ± 0.046** | diff 9.275 ± 0.208 | 0.96×
`du/tree_sb_1t` | **Blood** | 19.187 ± 0.084 | **18.189 ± 0.213** | du 20.724 ± 0.074 | 0.95×
`du/tree_b_1t` | **Blood** | 18.563 ± 0.357 | **18.131 ± 0.308** | du 19.806 ± 0.894 | 0.98×
`fd/tree_ext` | **Lyren** | **3.947 ± 0.033** | 4.467 ± 0.056 | fd 12.128 ± 0.566 | 1.13×
`fd/tree_match` | **Lyren** | **3.829 ± 0.029** | 4.215 ± 0.040 | fd 11.484 ± 0.281 | 1.10×
`grep/log_count_1t` | **Blood** | 8.126 ± 0.036 | **5.652 ± 0.088** | rg 8.385 ± 0.052 | 0.70×
`grep/log_regex_1t` | **Blood** | 20.329 ± 0.558 | **18.344 ± 0.410** | rg 55.076 ± 0.756 | 0.90×
`grep/tree_count_1t` | **Blood** | 48.985 ± 0.133 | **46.876 ± 0.104** | rg 67.339 ± 0.576 | 0.96×
`hash/sha256_log50m` | **Blood** | 194.825 ± 0.847 | **34.400 ± 0.178** | sha256sum 147.827 ± 0.672 | 0.18×
`hash/sha256_batch` | **Blood** | 422.895 ± 1.772 | **72.024 ± 0.458** | sha256sum 317.053 ± 2.398 | 0.17×
`hash/blake3_log50m` | **b3sum** | 31.651 ± 0.084 | 17.895 ± 0.119 | **b3sum 15.617 ± 0.130** | 0.57×
`jq/ndjson_levels` | **Lyren** | **17.435 ± 0.108** | 22.411 ± 0.469 | jq 238.289 ± 3.965 | 1.29×
`jq/ndjson_select` | **Lyren** | **19.080 ± 0.097** | 25.574 ± 0.198 | jq 288.818 ± 1.997 | 1.34×
`jq/json_array_select` | **Blood** | 23.968 ± 0.213 | **22.218 ± 0.392** | jq 394.904 ± 4.517 | 0.93×
`sed/log_sub` | **Blood** | 17.750 ± 0.059 | **17.278 ± 0.028** | sed 107.959 ± 2.202 | 0.97×
`sed/log_delete` | **Blood** | 18.383 ± 0.078 | **17.398 ± 0.111** | sed 103.178 ± 0.772 | 0.95×
`sed/log_filter` | **Lyren** | **7.576 ± 0.078** | 8.379 ± 0.282 | sed 55.043 ± 0.434 | 1.11×
`sed/log_ere_multi` | **Lyren** | **65.100 ± 0.279** | 89.542 ± 1.982 | sed 448.711 ± 2.123 | 1.38×
`sort/lex_1t` | **Blood** | 99.098 ± 0.446 | **69.070 ± 0.208** | sort 199.131 ± 1.334 | 0.70×
`sort/numeric_1t` | **Lyren** | **13.897 ± 0.199** | 20.659 ± 0.256 | sort 238.721 ± 1.362 | 1.49×
`sort/unique_1t` | **Lyren** | **11.397 ± 0.138** | 19.484 ± 0.213 | sort 132.575 ± 0.743 | 1.71×
`sort/reverse_1t` | **Lyren** | **14.652 ± 0.186** | 18.146 ± 0.091 | sort 134.851 ± 0.757 | 1.24×
`wc/log_lines` | **Lyren** | **5.688 ± 0.046** | 6.407 ± 0.029 | wc 6.998 ± 0.029 | 1.13×
`wc/log_chars` | **Lyren** | **0.276 ± 0.007** | 0.695 ± 0.014 | wc 2.096 ± 0.022 | 2.51×
`wc/tsv_words` | **Lyren** | **2.580 ± 0.029** | 2.920 ± 0.070 | wc 23.635 ± 0.204 | 1.13×

Ratios above 1 favour the denominator.
