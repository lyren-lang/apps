## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 18/27** · Blood 9/27 · Reference 0/27 (Lyren beats Blood 18/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `0e4b627640e9` · Blood 0.0.26 · Apps `9fb685cd5592`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **14.075 ± 0.852** | 14.592 ± 1.221 | gawk 107.978 ± 2.474 | 1.04×
`awk/csv_errors` | **Lyren** | **15.004 ± 0.235** | 45.440 ± 0.726 | gawk 140.838 ± 2.078 | 3.03×
`diff/unified50k` | **Lyren** | **4.243 ± 0.085** | 4.769 ± 0.231 | diff 10.113 ± 0.955 | 1.12×
`du/tree_sb_1t` | **Blood** | 24.877 ± 0.384 | **12.743 ± 0.266** | du 27.040 ± 0.709 | 0.51×
`du/tree_b_1t` | **Blood** | 24.080 ± 0.521 | **12.805 ± 0.134** | du 31.658 ± 5.282 | 0.53×
`fd/tree_ext` | **Lyren** | **8.900 ± 0.207** | 9.619 ± 0.541 | fd 17.643 ± 1.315 | 1.08×
`fd/tree_match` | **Lyren** | **8.751 ± 0.188** | 9.336 ± 0.190 | fd 17.996 ± 0.216 | 1.07×
`grep/log_count_1t` | **Lyren** | **11.379 ± 0.655** | 11.912 ± 0.220 | rg 13.028 ± 0.869 | 1.05×
`grep/log_regex_1t` | **Lyren** | **21.860 ± 0.792** | 24.230 ± 1.707 | rg 67.845 ± 1.855 | 1.11×
`grep/tree_count_1t` | **Blood** | 114.892 ± 3.239 | **112.447 ± 1.397** | rg 131.800 ± 11.794 | 0.98×
`hash/sha256_log50m` | **Blood** | 182.922 ± 8.729 | **35.567 ± 0.426** | sha256sum 226.920 ± 5.400 | 0.19×
`hash/sha256_batch` | **Blood** | 461.350 ± 7.553 | **83.248 ± 6.081** | sha256sum 561.228 ± 37.048 | 0.18×
`hash/blake3_log50m` | **Blood** | 51.478 ± 2.013 | **32.391 ± 1.406** | b3sum 45.043 ± 3.959 | 0.63×
`jq/ndjson_levels` | **Lyren** | **32.419 ± 4.125** | 42.297 ± 4.511 | jq 365.787 ± 6.892 | 1.30×
`jq/ndjson_select` | **Lyren** | **29.679 ± 3.517** | 38.480 ± 3.685 | jq 413.041 ± 35.373 | 1.30×
`jq/json_array_select` | **Lyren** | **28.473 ± 3.266** | 30.350 ± 3.007 | jq 382.989 ± 22.083 | 1.07×
`sed/log_sub` | **Lyren** | **24.533 ± 3.657** | 26.829 ± 1.576 | sed 236.460 ± 6.980 | 1.09×
`sed/log_delete` | **Lyren** | **23.863 ± 2.522** | 24.830 ± 1.426 | sed 248.689 ± 11.570 | 1.04×
`sed/log_filter` | **Lyren** | **13.087 ± 1.195** | 17.064 ± 2.392 | sed 148.647 ± 3.887 | 1.30×
`sed/log_ere_multi` | **Lyren** | **89.170 ± 16.422** | 102.762 ± 5.441 | sed 774.667 ± 75.242 | 1.15×
`sort/lex_1t` | **Blood** | 82.469 ± 6.340 | **80.914 ± 5.763** | sort 269.163 ± 19.994 | 0.98×
`sort/numeric_1t` | **Lyren** | **17.045 ± 1.669** | 24.462 ± 1.892 | sort 339.472 ± 22.442 | 1.44×
`sort/unique_1t` | **Lyren** | **13.796 ± 0.867** | 21.989 ± 2.073 | sort 169.256 ± 6.980 | 1.59×
`sort/reverse_1t` | **Lyren** | **15.839 ± 0.977** | 21.458 ± 2.748 | sort 190.753 ± 4.593 | 1.35×
`wc/log_lines` | **Blood** | 10.653 ± 0.861 | **10.239 ± 0.728** | wc 20.445 ± 2.620 | 0.96×
`wc/log_chars` | **Blood** | 3.971 ± 0.609 | **3.687 ± 0.233** | wc 7.497 ± 2.289 | 0.93×
`wc/tsv_words` | **Lyren** | **5.914 ± 0.229** | 5.961 ± 0.127 | wc 34.268 ± 3.224 | 1.01×

Ratios above 1 favour the denominator.
