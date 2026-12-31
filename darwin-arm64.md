## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 20/27** · Blood 7/27 · Reference 0/27 (Lyren beats Blood 20/27, beats Reference 26/27).

24 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `c80d55286a34` · Blood 0.0.26 · Apps `8ec2d8f7b468`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **12.194 ± 1.430** | 12.678 ± 0.941 | gawk 91.884 ± 3.170 | 1.04×
`awk/csv_errors` | **Lyren** | **14.750 ± 1.718** | 40.504 ± 1.990 | gawk 121.032 ± 5.857 | 2.75×
`diff/unified50k` | **Lyren** | **3.529 ± 0.084** | 3.888 ± 0.145 | diff 7.746 ± 0.140 | 1.10×
`du/tree_sb_1t` | **Blood** | 19.849 ± 0.974 | **10.855 ± 0.676** | du 33.137 ± 3.356 | 0.55×
`du/tree_b_1t` | **Blood** | 19.465 ± 0.991 | **10.126 ± 0.466** | du 34.024 ± 3.185 | 0.52×
`fd/tree_ext` | **Lyren** | **7.254 ± 0.299** | 7.886 ± 0.328 | fd 15.850 ± 0.366 | 1.09×
`fd/tree_match` | **Lyren** | **7.964 ± 0.164** | 8.378 ± 0.146 | fd 16.002 ± 0.166 | 1.05×
`grep/log_count_1t` | **Lyren** | **9.763 ± 0.266** | 10.299 ± 0.228 | rg 11.643 ± 0.186 | 1.05×
`grep/log_regex_1t` | **Lyren** | **21.409 ± 0.915** | 23.445 ± 0.991 | rg 65.480 ± 2.650 | 1.10×
`grep/tree_count_1t` | **Lyren** | **139.998 ± 38.018** | 169.802 ± 51.094 | rg 196.920 ± 65.521 | 1.21×
`hash/sha256_log50m` | **Blood** | 245.811 ± 16.722 | **42.492 ± 3.012** | sha256sum 276.177 ± 10.715 | 0.17×
`hash/sha256_batch` | **Blood** | 409.861 ± 39.719 | **73.201 ± 3.234** | sha256sum 466.311 ± 23.339 | 0.18×
`hash/blake3_log50m` | **Blood** | 44.153 ± 2.232 | **29.180 ± 1.190** | b3sum 40.549 ± 2.262 | 0.66×
`jq/ndjson_levels` | **Lyren** | **21.471 ± 1.624** | 31.923 ± 3.261 | jq 309.841 ± 35.629 | 1.49×
`jq/ndjson_select` | **Lyren** | **23.808 ± 1.853** | 32.863 ± 5.498 | jq 352.046 ± 22.452 | 1.38×
`jq/json_array_select` | **Lyren** | **24.224 ± 1.260** | 27.765 ± 1.874 | jq 321.533 ± 14.264 | 1.15×
`sed/log_sub` | **Lyren** | **21.810 ± 2.266** | 22.794 ± 2.383 | sed 217.069 ± 20.162 | 1.05×
`sed/log_delete` | **Blood** | 26.240 ± 5.238 | **24.239 ± 2.992** | sed 221.971 ± 31.547 | 0.92×
`sed/log_filter` | **Lyren** | **10.630 ± 0.821** | 13.697 ± 1.048 | sed 103.313 ± 5.300 | 1.29×
`sed/log_ere_multi` | **Lyren** | **63.252 ± 3.433** | 88.741 ± 6.386 | sed 637.514 ± 32.496 | 1.40×
`sort/lex_1t` | **Blood** | 63.304 ± 2.304 | **62.781 ± 2.443** | sort 206.382 ± 9.820 | 0.99×
`sort/numeric_1t` | **Lyren** | **13.315 ± 0.735** | 20.136 ± 1.556 | sort 265.657 ± 13.091 | 1.51×
`sort/unique_1t` | **Lyren** | **10.162 ± 0.410** | 17.762 ± 0.504 | sort 139.202 ± 5.352 | 1.75×
`sort/reverse_1t` | **Lyren** | **14.215 ± 1.325** | 16.461 ± 0.785 | sort 159.377 ± 8.495 | 1.16×
`wc/log_lines` | **Lyren** | **8.256 ± 0.558** | 8.297 ± 0.594 | wc 16.766 ± 0.591 | 1.01×
`wc/log_chars` | **Lyren** | **3.312 ± 0.425** | 3.568 ± 0.442 | wc 4.641 ± 0.613 | 1.08×
`wc/tsv_words` | **Lyren** | **4.751 ± 0.249** | 5.033 ± 0.199 | wc 35.866 ± 4.203 | 1.06×

Ratios above 1 favour the denominator.
