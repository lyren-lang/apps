## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 17/27** · Blood 10/27 · Reference 0/27 (Lyren beats Blood 17/27, beats Reference 26/27).

24 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `0e4b627640e9` · Blood 0.0.26 · Apps `44e426f29b63`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **12.717 ± 1.377** | 12.938 ± 1.591 | gawk 101.412 ± 8.797 | 1.02×
`awk/csv_errors` | **Lyren** | **17.603 ± 1.952** | 50.496 ± 6.254 | gawk 153.978 ± 8.877 | 2.87×
`diff/unified50k` | **Lyren** | **4.292 ± 0.167** | 4.760 ± 0.345 | diff 9.543 ± 0.580 | 1.11×
`du/tree_sb_1t` | **Blood** | 29.173 ± 2.216 | **16.875 ± 2.763** | du 36.743 ± 3.219 | 0.58×
`du/tree_b_1t` | **Blood** | 24.880 ± 1.061 | **12.981 ± 0.734** | du 35.445 ± 4.387 | 0.52×
`fd/tree_ext` | **Lyren** | **10.075 ± 1.392** | 10.541 ± 0.788 | fd 21.559 ± 2.153 | 1.05×
`fd/tree_match` | **Lyren** | **8.809 ± 0.820** | 9.469 ± 0.894 | fd 18.611 ± 1.206 | 1.07×
`grep/log_count_1t` | **Blood** | 12.080 ± 1.039 | **11.704 ± 0.417** | rg 13.509 ± 0.490 | 0.97×
`grep/log_regex_1t` | **Lyren** | **22.693 ± 2.414** | 25.549 ± 2.384 | rg 69.295 ± 2.890 | 1.13×
`grep/tree_count_1t` | **Blood** | 166.367 ± 16.856 | **160.284 ± 14.540** | rg 192.956 ± 16.136 | 0.96×
`hash/sha256_log50m` | **Blood** | 186.153 ± 14.699 | **36.402 ± 1.455** | sha256sum 226.208 ± 8.606 | 0.20×
`hash/sha256_batch` | **Blood** | 445.962 ± 33.109 | **77.241 ± 2.528** | sha256sum 503.666 ± 40.018 | 0.17×
`hash/blake3_log50m` | **Blood** | 53.571 ± 3.143 | **33.857 ± 1.334** | b3sum 43.237 ± 1.907 | 0.63×
`jq/ndjson_levels` | **Lyren** | **23.495 ± 0.973** | 31.294 ± 2.977 | jq 339.423 ± 21.093 | 1.33×
`jq/ndjson_select` | **Lyren** | **24.676 ± 0.590** | 34.196 ± 2.464 | jq 378.715 ± 16.643 | 1.39×
`jq/json_array_select` | **Lyren** | **24.385 ± 1.489** | 26.697 ± 1.275 | jq 326.652 ± 22.854 | 1.09×
`sed/log_sub` | **Blood** | 22.094 ± 1.883 | **21.489 ± 2.052** | sed 206.759 ± 10.015 | 0.97×
`sed/log_delete` | **Lyren** | **22.053 ± 1.682** | 23.061 ± 2.305 | sed 212.558 ± 7.111 | 1.05×
`sed/log_filter` | **Lyren** | **11.316 ± 0.684** | 13.504 ± 0.641 | sed 104.420 ± 2.797 | 1.19×
`sed/log_ere_multi` | **Lyren** | **71.051 ± 3.218** | 89.741 ± 7.420 | sed 583.948 ± 13.221 | 1.26×
`sort/lex_1t` | **Blood** | 70.234 ± 4.759 | **70.054 ± 4.702** | sort 203.055 ± 9.403 | 1.00×
`sort/numeric_1t` | **Lyren** | **14.824 ± 0.989** | 21.372 ± 0.475 | sort 284.998 ± 10.037 | 1.44×
`sort/unique_1t` | **Lyren** | **12.183 ± 0.687** | 19.297 ± 0.921 | sort 157.047 ± 8.531 | 1.58×
`sort/reverse_1t` | **Lyren** | **15.764 ± 1.091** | 18.858 ± 1.331 | sort 177.625 ± 6.667 | 1.20×
`wc/log_lines` | **Blood** | 8.667 ± 0.410 | **8.531 ± 0.415** | wc 19.197 ± 3.157 | 0.98×
`wc/log_chars` | **Lyren** | **3.142 ± 0.338** | 3.616 ± 0.267 | wc 5.327 ± 1.222 | 1.15×
`wc/tsv_words` | **Lyren** | **5.069 ± 0.216** | 5.919 ± 0.393 | wc 30.419 ± 3.608 | 1.17×

Ratios above 1 favour the denominator.
