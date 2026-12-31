## Linux x86_64 · INTEL(R) XEON(R) PLATINUM 8573C · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 10/27** · Blood 16/27 · Reference 1/27 (Lyren beats Blood 10/27, beats Reference 23/27).

24 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `0e4b627640e9` · Blood 0.0.26 · Apps `44e426f29b63`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 8.621 ± 0.223 | **7.611 ± 0.242** | gawk 95.668 ± 0.390 | 0.88×
`awk/csv_errors` | **Lyren** | **11.876 ± 0.212** | 42.994 ± 0.277 | gawk 126.882 ± 0.667 | 3.62×
`diff/unified50k` | **Blood** | 2.887 ± 0.060 | **2.462 ± 0.058** | diff 8.062 ± 0.128 | 0.85×
`du/tree_sb_1t` | **Blood** | 8.454 ± 0.145 | **8.003 ± 0.070** | du 9.868 ± 0.087 | 0.95×
`du/tree_b_1t` | **Blood** | 8.436 ± 0.120 | **8.112 ± 0.060** | du 9.884 ± 0.064 | 0.96×
`fd/tree_ext` | **Lyren** | **2.656 ± 0.045** | 2.975 ± 0.038 | fd 10.505 ± 0.122 | 1.12×
`fd/tree_match` | **Lyren** | **2.690 ± 0.035** | 2.824 ± 0.062 | fd 9.806 ± 0.099 | 1.05×
`grep/log_count_1t` | **Blood** | 7.986 ± 0.061 | **4.753 ± 0.062** | rg 6.903 ± 0.073 | 0.60×
`grep/log_regex_1t` | **Blood** | 19.825 ± 0.286 | **18.558 ± 0.238** | rg 53.989 ± 0.364 | 0.94×
`grep/tree_count_1t` | **Blood** | 19.818 ± 0.195 | **18.628 ± 0.203** | rg 30.748 ± 0.385 | 0.94×
`hash/sha256_log50m` | **Blood** | 187.355 ± 1.255 | **36.708 ± 0.190** | sha256sum 168.712 ± 0.505 | 0.20×
`hash/sha256_batch` | **Blood** | 421.302 ± 2.874 | **82.385 ± 0.366** | sha256sum 378.226 ± 1.515 | 0.20×
`hash/blake3_log50m` | **b3sum** | 33.270 ± 0.506 | 20.158 ± 0.335 | **b3sum 11.671 ± 0.283** | 0.61×
`jq/ndjson_levels` | **Lyren** | **19.356 ± 0.177** | 25.091 ± 0.432 | jq 286.518 ± 1.277 | 1.30×
`jq/ndjson_select` | **Lyren** | **20.773 ± 0.343** | 27.965 ± 0.419 | jq 351.168 ± 1.209 | 1.35×
`jq/json_array_select` | **Blood** | 25.365 ± 1.034 | **22.710 ± 1.116** | jq 414.120 ± 2.175 | 0.90×
`sed/log_sub` | **Blood** | 22.111 ± 0.176 | **20.277 ± 0.154** | sed 98.144 ± 0.626 | 0.92×
`sed/log_delete` | **Blood** | 21.336 ± 0.134 | **20.335 ± 0.245** | sed 91.704 ± 0.533 | 0.95×
`sed/log_filter` | **Blood** | 7.917 ± 0.224 | **7.767 ± 0.228** | sed 52.968 ± 0.348 | 0.98×
`sed/log_ere_multi` | **Lyren** | **75.157 ± 0.360** | 87.729 ± 0.346 | sed 489.173 ± 2.655 | 1.17×
`sort/lex_1t` | **Blood** | 100.342 ± 2.291 | **73.087 ± 1.671** | sort 158.501 ± 4.043 | 0.73×
`sort/numeric_1t` | **Lyren** | **13.609 ± 0.220** | 24.235 ± 0.571 | sort 260.643 ± 1.506 | 1.78×
`sort/unique_1t` | **Lyren** | **11.274 ± 0.236** | 20.697 ± 0.467 | sort 144.614 ± 0.523 | 1.84×
`sort/reverse_1t` | **Lyren** | **14.059 ± 0.191** | 18.171 ± 0.329 | sort 146.500 ± 0.928 | 1.29×
`wc/log_lines` | **Blood** | 4.894 ± 0.059 | **4.297 ± 0.032** | wc 4.902 ± 0.051 | 0.88×
`wc/log_chars` | **Lyren** | **0.222 ± 0.010** | 0.510 ± 0.013 | wc 1.829 ± 0.030 | 2.30×
`wc/tsv_words` | **Blood** | 2.265 ± 0.031 | **2.131 ± 0.028** | wc 24.713 ± 0.131 | 0.94×

Ratios above 1 favour the denominator.
