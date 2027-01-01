## Linux x86_64 · INTEL(R) XEON(R) PLATINUM 8573C · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 8/27** · Blood 18/27 · Reference 1/27 (Lyren beats Blood 8/27, beats Reference 22/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `c9c01b470587` · Blood 0.0.26 · Apps `f81b16de0509`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 9.693 ± 0.401 | **7.524 ± 0.208** | gawk 84.564 ± 0.291 | 0.78×
`awk/csv_errors` | **Lyren** | **13.857 ± 1.208** | 38.808 ± 0.257 | gawk 112.841 ± 0.364 | 2.80×
`diff/unified50k` | **Blood** | 3.448 ± 0.398 | **2.589 ± 0.179** | diff 7.967 ± 0.522 | 0.75×
`du/tree_sb_1t` | **Blood** | 9.737 ± 0.682 | **7.745 ± 0.415** | du 9.300 ± 0.179 | 0.80×
`du/tree_b_1t` | **Blood** | 9.543 ± 0.847 | **7.934 ± 0.336** | du 9.283 ± 0.101 | 0.83×
`fd/tree_ext` | **Blood** | 3.739 ± 0.100 | **2.951 ± 0.219** | fd 10.293 ± 0.491 | 0.79×
`fd/tree_match` | **Blood** | 3.522 ± 0.255 | **2.621 ± 0.009** | fd 9.429 ± 0.456 | 0.74×
`grep/log_count_1t` | **Blood** | 10.632 ± 1.218 | **5.206 ± 0.328** | rg 7.537 ± 0.342 | 0.49×
`grep/log_regex_1t` | **Blood** | 20.927 ± 0.473 | **18.320 ± 0.252** | rg 48.742 ± 0.170 | 0.88×
`grep/tree_count_1t` | **Blood** | 23.461 ± 0.298 | **20.647 ± 0.553** | rg 32.159 ± 0.279 | 0.88×
`hash/sha256_log50m` | **Blood** | 40.017 ± 0.181 | **33.060 ± 0.089** | sha256sum 150.340 ± 0.189 | 0.83×
`hash/sha256_batch` | **Blood** | 85.454 ± 0.404 | **72.668 ± 0.053** | sha256sum 331.628 ± 0.493 | 0.85×
`hash/blake3_log50m` | **b3sum** | 33.391 ± 0.503 | 19.732 ± 0.197 | **b3sum 11.215 ± 0.180** | 0.59×
`jq/ndjson_levels` | **Lyren** | **22.243 ± 3.340** | 23.564 ± 0.160 | jq 252.539 ± 1.151 | 1.06×
`jq/ndjson_select` | **Lyren** | **19.891 ± 0.431** | 25.920 ± 0.166 | jq 314.860 ± 1.734 | 1.30×
`jq/json_array_select` | **Lyren** | **21.417 ± 0.727** | 22.493 ± 0.307 | jq 371.185 ± 0.461 | 1.05×
`sed/log_sub` | **Blood** | 21.217 ± 0.182 | **19.139 ± 0.095** | sed 88.288 ± 0.313 | 0.90×
`sed/log_delete` | **Blood** | 22.742 ± 0.254 | **19.696 ± 0.065** | sed 83.241 ± 0.263 | 0.87×
`sed/log_filter` | **Blood** | 13.278 ± 0.445 | **9.165 ± 0.224** | sed 49.064 ± 0.308 | 0.69×
`sed/log_ere_multi` | **Lyren** | **69.017 ± 4.695** | 79.348 ± 0.377 | sed 434.840 ± 1.163 | 1.15×
`sort/lex_1t` | **Blood** | 82.967 ± 2.845 | **71.360 ± 0.991** | sort 153.189 ± 1.156 | 0.86×
`sort/numeric_1t` | **Lyren** | **13.810 ± 0.516** | 27.407 ± 1.753 | sort 236.219 ± 0.852 | 1.98×
`sort/unique_1t` | **Lyren** | **15.681 ± 1.721** | 21.083 ± 0.568 | sort 131.844 ± 0.790 | 1.34×
`sort/reverse_1t` | **Lyren** | **13.093 ± 0.293** | 17.819 ± 1.361 | sort 132.632 ± 0.288 | 1.36×
`wc/log_lines` | **Blood** | 6.065 ± 0.709 | **4.667 ± 0.369** | wc 5.175 ± 0.325 | 0.77×
`wc/log_chars` | **Blood** | 1.004 ± 0.024 | **0.627 ± 0.010** | wc 1.946 ± 0.026 | 0.62×
`wc/tsv_words` | **Blood** | 3.426 ± 0.667 | **2.260 ± 0.099** | wc 22.918 ± 0.311 | 0.66×

Ratios above 1 favour the denominator.
