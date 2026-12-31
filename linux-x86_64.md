## Linux x86_64 · AMD EPYC 7763 64-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 12/27** · Blood 14/27 · Reference 1/27 (Lyren beats Blood 12/27, beats Reference 24/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `0e4b627640e9` · Blood 0.0.26 · Apps `9fb685cd5592`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 9.012 ± 0.123 | **8.535 ± 0.091** | gawk 116.608 ± 0.347 | 0.95×
`awk/csv_errors` | **Lyren** | **12.438 ± 0.112** | 46.156 ± 0.349 | gawk 154.123 ± 0.366 | 3.71×
`diff/unified50k` | **Blood** | 4.025 ± 0.159 | **3.882 ± 0.130** | diff 12.867 ± 0.127 | 0.96×
`du/tree_sb_1t` | **Blood** | 23.698 ± 0.137 | **22.946 ± 0.319** | du 25.125 ± 0.265 | 0.97×
`du/tree_b_1t` | **Blood** | 22.919 ± 0.342 | **22.543 ± 0.235** | du 24.662 ± 0.144 | 0.98×
`fd/tree_ext` | **Lyren** | **4.997 ± 0.039** | 5.514 ± 0.080 | fd 14.629 ± 0.143 | 1.10×
`fd/tree_match` | **Lyren** | **4.916 ± 0.016** | 5.345 ± 0.047 | fd 14.960 ± 0.130 | 1.09×
`grep/log_count_1t` | **Blood** | 10.046 ± 0.104 | **7.611 ± 0.102** | rg 10.506 ± 0.178 | 0.76×
`grep/log_regex_1t` | **Blood** | 22.645 ± 0.256 | **20.454 ± 0.221** | rg 57.323 ± 0.118 | 0.90×
`grep/tree_count_1t` | **Blood** | 51.555 ± 0.214 | **48.997 ± 0.215** | rg 69.660 ± 0.189 | 0.95×
`hash/sha256_log50m` | **Blood** | 215.450 ± 0.368 | **36.224 ± 0.108** | sha256sum 189.368 ± 0.247 | 0.17×
`hash/sha256_batch` | **Blood** | 483.010 ± 0.643 | **79.801 ± 0.334** | sha256sum 422.167 ± 1.113 | 0.17×
`hash/blake3_log50m` | **b3sum** | 45.314 ± 0.520 | 21.393 ± 1.029 | **b3sum 20.121 ± 0.216** | 0.47×
`jq/ndjson_levels` | **Lyren** | **20.666 ± 0.073** | 28.048 ± 0.431 | jq 308.428 ± 0.586 | 1.36×
`jq/ndjson_select` | **Lyren** | **23.100 ± 0.135** | 32.085 ± 0.323 | jq 370.856 ± 1.251 | 1.39×
`jq/json_array_select` | **Blood** | 28.814 ± 0.298 | **27.167 ± 0.585** | jq 512.631 ± 6.266 | 0.94×
`sed/log_sub` | **Blood** | 29.770 ± 0.141 | **22.040 ± 0.342** | sed 132.459 ± 1.635 | 0.74×
`sed/log_delete` | **Blood** | 26.416 ± 0.263 | **24.012 ± 0.407** | sed 132.336 ± 0.594 | 0.91×
`sed/log_filter` | **Blood** | 10.171 ± 0.025 | **9.819 ± 0.177** | sed 66.052 ± 0.448 | 0.97×
`sed/log_ere_multi` | **Lyren** | **87.204 ± 1.027** | 105.349 ± 0.604 | sed 598.708 ± 0.773 | 1.21×
`sort/lex_1t` | **Blood** | 135.118 ± 5.180 | **90.035 ± 3.447** | sort 268.507 ± 3.235 | 0.67×
`sort/numeric_1t` | **Lyren** | **16.522 ± 0.479** | 22.976 ± 1.275 | sort 283.701 ± 0.891 | 1.39×
`sort/unique_1t` | **Lyren** | **13.812 ± 0.686** | 23.860 ± 0.207 | sort 156.601 ± 0.658 | 1.73×
`sort/reverse_1t` | **Lyren** | **18.618 ± 0.492** | 22.942 ± 0.445 | sort 160.028 ± 1.375 | 1.23×
`wc/log_lines` | **Lyren** | **6.774 ± 0.210** | 21.817 ± 0.225 | wc 7.807 ± 0.065 | 3.22×
`wc/log_chars` | **Lyren** | **0.324 ± 0.018** | 0.819 ± 0.029 | wc 2.229 ± 0.041 | 2.53×
`wc/tsv_words` | **Lyren** | **2.664 ± 0.116** | 7.285 ± 0.080 | wc 28.025 ± 0.257 | 2.73×

Ratios above 1 favour the denominator.
