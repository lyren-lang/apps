## Linux x86_64 · AMD EPYC 9V74 80-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 13/27** · Blood 13/27 · Reference 1/27 (Lyren beats Blood 13/27, beats Reference 24/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `e6555573cef5` · Blood 0.0.26 · Apps `9df644fa2b9a`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 7.311 ± 0.100 | **6.756 ± 0.114** | gawk 85.107 ± 0.456 | 0.92×
`awk/csv_errors` | **Lyren** | **10.173 ± 0.037** | 36.136 ± 0.144 | gawk 108.546 ± 0.741 | 3.55×
`diff/unified50k` | **Blood** | 2.781 ± 0.046 | **2.779 ± 0.068** | diff 8.518 ± 0.113 | 1.00×
`du/tree_sb_1t` | **Blood** | 19.379 ± 0.135 | **19.003 ± 0.049** | du 21.010 ± 0.079 | 0.98×
`du/tree_b_1t` | **Blood** | 19.399 ± 0.085 | **19.084 ± 0.051** | du 21.072 ± 0.082 | 0.98×
`fd/tree_ext` | **Lyren** | **3.679 ± 0.033** | 4.316 ± 0.061 | fd 11.517 ± 0.247 | 1.17×
`fd/tree_match` | **Lyren** | **3.635 ± 0.034** | 4.099 ± 0.068 | fd 10.898 ± 0.067 | 1.13×
`grep/log_count_1t` | **Blood** | 7.415 ± 0.053 | **5.461 ± 0.052** | rg 7.971 ± 0.024 | 0.74×
`grep/log_regex_1t` | **Blood** | 18.022 ± 0.097 | **16.690 ± 0.268** | rg 50.137 ± 0.346 | 0.93×
`grep/tree_count_1t` | **Blood** | 46.277 ± 0.145 | **43.962 ± 0.084** | rg 63.214 ± 0.164 | 0.95×
`hash/sha256_log50m` | **Blood** | 175.995 ± 0.107 | **32.351 ± 0.019** | sha256sum 139.498 ± 0.092 | 0.18×
`hash/sha256_batch` | **Blood** | 394.444 ± 0.067 | **71.233 ± 0.087** | sha256sum 310.776 ± 0.138 | 0.18×
`hash/blake3_log50m` | **b3sum** | 32.742 ± 0.073 | 17.479 ± 0.033 | **b3sum 14.894 ± 0.060** | 0.53×
`jq/ndjson_levels` | **Lyren** | **16.665 ± 0.141** | 21.671 ± 0.295 | jq 231.927 ± 0.724 | 1.30×
`jq/ndjson_select` | **Lyren** | **17.816 ± 0.126** | 24.562 ± 0.231 | jq 284.422 ± 0.404 | 1.38×
`jq/json_array_select` | **Blood** | 22.577 ± 0.178 | **21.198 ± 0.347** | jq 386.985 ± 3.134 | 0.94×
`sed/log_sub` | **Blood** | 17.823 ± 0.135 | **17.281 ± 0.026** | sed 107.507 ± 0.873 | 0.97×
`sed/log_delete` | **Blood** | 18.039 ± 0.082 | **17.191 ± 0.064** | sed 100.913 ± 0.430 | 0.95×
`sed/log_filter` | **Lyren** | **7.386 ± 0.109** | 7.989 ± 0.144 | sed 52.606 ± 0.132 | 1.08×
`sed/log_ere_multi` | **Lyren** | **62.783 ± 0.056** | 88.854 ± 1.251 | sed 443.160 ± 1.093 | 1.42×
`sort/lex_1t` | **Blood** | 97.117 ± 1.170 | **68.135 ± 0.288** | sort 195.395 ± 2.479 | 0.70×
`sort/numeric_1t` | **Lyren** | **12.385 ± 0.249** | 18.915 ± 0.285 | sort 223.884 ± 0.537 | 1.53×
`sort/unique_1t` | **Lyren** | **9.716 ± 0.139** | 17.425 ± 0.189 | sort 122.477 ± 0.445 | 1.79×
`sort/reverse_1t` | **Lyren** | **12.435 ± 0.163** | 16.147 ± 0.214 | sort 124.640 ± 0.455 | 1.30×
`wc/log_lines` | **Lyren** | **5.211 ± 0.046** | 5.772 ± 0.068 | wc 6.455 ± 0.022 | 1.11×
`wc/log_chars` | **Lyren** | **0.246 ± 0.004** | 0.620 ± 0.018 | wc 1.958 ± 0.008 | 2.52×
`wc/tsv_words` | **Lyren** | **2.097 ± 0.187** | 2.313 ± 0.144 | wc 21.161 ± 0.070 | 1.10×

Ratios above 1 favour the denominator.
