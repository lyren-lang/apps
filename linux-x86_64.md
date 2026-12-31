## Linux x86_64 · Intel(R) Xeon(R) 6975P-C · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 12/27** · Blood 14/27 · Reference 1/27 (Lyren beats Blood 12/27, beats Reference 23/27).

24 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `c80d55286a34` · Blood 0.0.26 · Apps `8ec2d8f7b468`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 6.957 ± 0.100 | **6.165 ± 0.153** | gawk 73.997 ± 0.136 | 0.89×
`awk/csv_errors` | **Lyren** | **9.601 ± 0.179** | 34.627 ± 0.160 | gawk 96.992 ± 0.247 | 3.61×
`diff/unified50k` | **Blood** | 2.225 ± 0.019 | **1.997 ± 0.012** | diff 6.399 ± 0.035 | 0.90×
`du/tree_sb_1t` | **Blood** | 6.469 ± 0.042 | **6.165 ± 0.031** | du 7.833 ± 0.046 | 0.95×
`du/tree_b_1t` | **Blood** | 6.424 ± 0.039 | **6.174 ± 0.027** | du 8.008 ± 0.037 | 0.96×
`fd/tree_ext` | **Lyren** | **1.787 ± 0.015** | 2.066 ± 0.025 | fd 7.743 ± 0.050 | 1.16×
`fd/tree_match` | **Lyren** | **1.833 ± 0.028** | 1.966 ± 0.030 | fd 7.277 ± 0.052 | 1.07×
`grep/log_count_1t` | **Blood** | 6.388 ± 0.037 | **4.153 ± 0.070** | rg 5.911 ± 0.126 | 0.65×
`grep/log_regex_1t` | **Blood** | 19.169 ± 0.073 | **18.484 ± 0.061** | rg 46.071 ± 0.099 | 0.96×
`grep/tree_count_1t` | **Blood** | 17.450 ± 0.796 | **16.917 ± 1.620** | rg 25.234 ± 0.735 | 0.97×
`hash/sha256_log50m` | **Blood** | 140.785 ± 0.377 | **43.376 ± 0.242** | sha256sum 134.375 ± 0.188 | 0.31×
`hash/sha256_batch` | **Blood** | 315.275 ± 0.674 | **95.612 ± 0.527** | sha256sum 299.815 ± 0.215 | 0.30×
`hash/blake3_log50m` | **b3sum** | 29.628 ± 0.107 | 19.232 ± 0.108 | **b3sum 11.322 ± 0.148** | 0.65×
`jq/ndjson_levels` | **Lyren** | **15.881 ± 0.103** | 21.899 ± 0.158 | jq 221.642 ± 0.561 | 1.38×
`jq/ndjson_select` | **Lyren** | **16.878 ± 0.119** | 22.919 ± 0.227 | jq 267.770 ± 0.756 | 1.36×
`jq/json_array_select` | **Blood** | 20.965 ± 0.364 | **20.731 ± 0.490** | jq 321.660 ± 0.672 | 0.99×
`sed/log_sub` | **Blood** | 17.987 ± 0.158 | **17.756 ± 0.171** | sed 77.356 ± 0.341 | 0.99×
`sed/log_delete` | **Blood** | 18.439 ± 0.162 | **17.819 ± 0.192** | sed 72.526 ± 0.200 | 0.97×
`sed/log_filter` | **Lyren** | **7.063 ± 0.394** | 7.337 ± 0.338 | sed 44.524 ± 0.412 | 1.04×
`sed/log_ere_multi` | **Lyren** | **59.398 ± 0.119** | 71.883 ± 0.238 | sed 374.161 ± 0.618 | 1.21×
`sort/lex_1t` | **Blood** | 94.361 ± 1.941 | **69.123 ± 1.861** | sort 144.413 ± 4.290 | 0.73×
`sort/numeric_1t` | **Lyren** | **11.588 ± 0.220** | 19.619 ± 0.632 | sort 205.957 ± 0.397 | 1.69×
`sort/unique_1t` | **Lyren** | **9.707 ± 0.274** | 17.142 ± 0.453 | sort 116.828 ± 0.778 | 1.77×
`sort/reverse_1t` | **Lyren** | **11.909 ± 0.154** | 15.205 ± 0.363 | sort 118.745 ± 0.282 | 1.28×
`wc/log_lines` | **Lyren** | **3.952 ± 0.053** | 4.096 ± 0.043 | wc 4.689 ± 0.055 | 1.04×
`wc/log_chars` | **Lyren** | **0.172 ± 0.006** | 0.401 ± 0.020 | wc 1.664 ± 0.012 | 2.34×
`wc/tsv_words` | **Blood** | 1.908 ± 0.028 | **1.888 ± 0.041** | wc 21.117 ± 0.031 | 0.99×

Ratios above 1 favour the denominator.
