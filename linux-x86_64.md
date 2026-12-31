## Linux x86_64 · AMD EPYC 9V74 80-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 13/27** · Blood 13/27 · Reference 1/27 (Lyren beats Blood 13/27, beats Reference 24/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `2923ed41eafe` · Blood 0.0.26 · Apps `864b1fcb85e6`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 7.510 ± 0.059 | **6.891 ± 0.095** | gawk 86.298 ± 1.008 | 0.92×
`awk/csv_errors` | **Lyren** | **10.547 ± 0.022** | 36.535 ± 0.372 | gawk 108.124 ± 1.530 | 3.46×
`diff/unified50k` | **Blood** | 3.014 ± 0.082 | **2.997 ± 0.126** | diff 8.967 ± 0.264 | 0.99×
`du/tree_sb_1t` | **Blood** | 20.083 ± 0.138 | **19.573 ± 0.045** | du 21.376 ± 0.123 | 0.97×
`du/tree_b_1t` | **Blood** | 20.766 ± 0.186 | **20.553 ± 0.033** | du 22.556 ± 0.492 | 0.99×
`fd/tree_ext` | **Lyren** | **3.692 ± 0.032** | 4.342 ± 0.089 | fd 11.412 ± 0.169 | 1.18×
`fd/tree_match` | **Lyren** | **3.630 ± 0.047** | 4.151 ± 0.053 | fd 11.041 ± 0.187 | 1.14×
`grep/log_count_1t` | **Blood** | 7.665 ± 0.031 | **5.586 ± 0.028** | rg 7.906 ± 0.083 | 0.73×
`grep/log_regex_1t` | **Blood** | 17.317 ± 0.048 | **17.029 ± 0.050** | rg 50.372 ± 0.119 | 0.98×
`grep/tree_count_1t` | **Blood** | 46.521 ± 0.256 | **44.193 ± 0.077** | rg 63.312 ± 0.083 | 0.95×
`hash/sha256_log50m` | **Blood** | 184.378 ± 0.070 | **32.406 ± 0.030** | sha256sum 140.241 ± 0.456 | 0.18×
`hash/sha256_batch` | **Blood** | 413.572 ± 0.178 | **71.927 ± 0.052** | sha256sum 311.927 ± 0.189 | 0.17×
`hash/blake3_log50m` | **b3sum** | 31.418 ± 0.022 | 17.980 ± 0.032 | **b3sum 16.049 ± 0.084** | 0.57×
`jq/ndjson_levels` | **Lyren** | **17.536 ± 0.028** | 22.489 ± 0.086 | jq 230.751 ± 0.199 | 1.28×
`jq/ndjson_select` | **Lyren** | **18.915 ± 0.038** | 25.332 ± 0.188 | jq 281.138 ± 2.241 | 1.34×
`jq/json_array_select` | **Blood** | 23.783 ± 0.016 | **21.779 ± 0.114** | jq 396.081 ± 0.971 | 0.92×
`sed/log_sub` | **Blood** | 17.962 ± 0.141 | **17.475 ± 0.106** | sed 106.447 ± 0.189 | 0.97×
`sed/log_delete` | **Blood** | 18.692 ± 0.235 | **17.468 ± 0.276** | sed 100.689 ± 0.854 | 0.93×
`sed/log_filter` | **Lyren** | **7.727 ± 0.054** | 8.249 ± 0.065 | sed 53.283 ± 0.375 | 1.07×
`sed/log_ere_multi` | **Lyren** | **67.553 ± 0.215** | 87.216 ± 0.158 | sed 445.743 ± 2.585 | 1.29×
`sort/lex_1t` | **Blood** | 102.156 ± 0.597 | **69.740 ± 0.514** | sort 206.256 ± 0.946 | 0.68×
`sort/numeric_1t` | **Lyren** | **14.606 ± 0.580** | 20.935 ± 0.179 | sort 228.620 ± 0.205 | 1.43×
`sort/unique_1t` | **Lyren** | **11.296 ± 0.311** | 18.536 ± 0.077 | sort 125.936 ± 0.467 | 1.64×
`sort/reverse_1t` | **Lyren** | **15.027 ± 0.268** | 17.221 ± 0.061 | sort 129.034 ± 0.501 | 1.15×
`wc/log_lines` | **Lyren** | **5.807 ± 0.038** | 6.314 ± 0.026 | wc 6.825 ± 0.110 | 1.09×
`wc/log_chars` | **Lyren** | **0.257 ± 0.011** | 0.676 ± 0.009 | wc 2.032 ± 0.018 | 2.63×
`wc/tsv_words` | **Lyren** | **2.666 ± 0.038** | 2.916 ± 0.087 | wc 21.850 ± 0.067 | 1.09×

Ratios above 1 favour the denominator.
