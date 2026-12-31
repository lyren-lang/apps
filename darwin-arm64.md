## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 20/27** · Blood 7/27 · Reference 0/27 (Lyren beats Blood 20/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `2923ed41eafe` · Blood 0.0.26 · Apps `864b1fcb85e6`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **10.273 ± 0.312** | 11.484 ± 0.297 | gawk 90.181 ± 0.948 | 1.12×
`awk/csv_errors` | **Lyren** | **13.645 ± 0.194** | 42.715 ± 0.702 | gawk 132.773 ± 0.976 | 3.13×
`diff/unified50k` | **Lyren** | **4.715 ± 0.416** | 5.497 ± 0.562 | diff 9.246 ± 0.193 | 1.17×
`du/tree_sb_1t` | **Blood** | 22.951 ± 1.310 | **11.011 ± 0.204** | du 32.102 ± 4.335 | 0.48×
`du/tree_b_1t` | **Blood** | 20.671 ± 0.328 | **10.387 ± 0.476** | du 33.062 ± 4.185 | 0.50×
`fd/tree_ext` | **Lyren** | **7.804 ± 0.276** | 8.482 ± 0.290 | fd 16.153 ± 0.224 | 1.09×
`fd/tree_match` | **Lyren** | **7.750 ± 0.108** | 8.179 ± 0.094 | fd 15.800 ± 0.480 | 1.06×
`grep/log_count_1t` | **Lyren** | **11.133 ± 0.261** | 12.247 ± 1.629 | rg 12.759 ± 0.568 | 1.10×
`grep/log_regex_1t` | **Lyren** | **20.114 ± 0.521** | 22.324 ± 0.291 | rg 63.583 ± 0.310 | 1.11×
`grep/tree_count_1t` | **Lyren** | **110.823 ± 9.552** | 118.463 ± 10.119 | rg 141.676 ± 16.913 | 1.07×
`hash/sha256_log50m` | **Blood** | 158.734 ± 3.395 | **32.239 ± 0.604** | sha256sum 200.685 ± 7.557 | 0.20×
`hash/sha256_batch` | **Blood** | 361.335 ± 4.208 | **70.170 ± 1.193** | sha256sum 431.509 ± 6.445 | 0.19×
`hash/blake3_log50m` | **Blood** | 44.631 ± 0.513 | **29.111 ± 0.381** | b3sum 38.905 ± 0.602 | 0.65×
`jq/ndjson_levels` | **Lyren** | **22.438 ± 1.331** | 32.310 ± 3.451 | jq 292.821 ± 18.732 | 1.44×
`jq/ndjson_select` | **Lyren** | **22.313 ± 0.551** | 28.106 ± 2.137 | jq 334.904 ± 12.973 | 1.26×
`jq/json_array_select` | **Lyren** | **26.240 ± 4.566** | 27.220 ± 3.159 | jq 335.881 ± 39.593 | 1.04×
`sed/log_sub` | **Lyren** | **22.115 ± 2.972** | 24.319 ± 3.155 | sed 209.593 ± 17.650 | 1.10×
`sed/log_delete` | **Lyren** | **19.791 ± 1.792** | 26.393 ± 5.489 | sed 215.852 ± 30.826 | 1.33×
`sed/log_filter` | **Lyren** | **10.148 ± 0.579** | 11.884 ± 1.022 | sed 99.192 ± 1.547 | 1.17×
`sed/log_ere_multi` | **Lyren** | **73.317 ± 5.326** | 85.698 ± 2.765 | sed 593.606 ± 31.735 | 1.17×
`sort/lex_1t` | **Blood** | 63.268 ± 7.644 | **58.834 ± 1.889** | sort 214.854 ± 10.296 | 0.93×
`sort/numeric_1t` | **Lyren** | **13.348 ± 0.899** | 18.480 ± 1.303 | sort 264.820 ± 14.774 | 1.38×
`sort/unique_1t` | **Lyren** | **11.294 ± 0.643** | 17.601 ± 0.444 | sort 154.046 ± 4.971 | 1.56×
`sort/reverse_1t` | **Lyren** | **15.607 ± 0.954** | 17.281 ± 1.802 | sort 170.615 ± 6.727 | 1.11×
`wc/log_lines` | **Blood** | 7.685 ± 0.414 | **7.360 ± 0.161** | wc 22.866 ± 3.946 | 0.96×
`wc/log_chars` | **Lyren** | **2.595 ± 0.062** | 3.221 ± 0.222 | wc 9.310 ± 3.866 | 1.24×
`wc/tsv_words` | **Lyren** | **4.582 ± 0.088** | 5.148 ± 0.264 | wc 32.053 ± 4.794 | 1.12×

Ratios above 1 favour the denominator.
