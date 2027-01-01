## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 19/27** · Blood 8/27 · Reference 0/27 (Lyren beats Blood 19/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `3954c61d2f05` · Blood 0.0.26 · Apps `4914d2303da8`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **10.966 ± 0.414** | 11.842 ± 0.400 | gawk 96.375 ± 1.018 | 1.08×
`awk/csv_errors` | **Lyren** | **14.564 ± 0.679** | 47.418 ± 3.880 | gawk 140.879 ± 6.458 | 3.26×
`diff/unified50k` | **Blood** | 4.977 ± 0.897 | **4.671 ± 0.301** | diff 9.764 ± 0.606 | 0.94×
`du/tree_sb_1t` | **Lyren** | **11.290 ± 0.284** | 12.386 ± 0.415 | du 26.946 ± 0.989 | 1.10×
`du/tree_b_1t` | **Lyren** | **11.127 ± 0.109** | 11.789 ± 0.415 | du 26.566 ± 0.420 | 1.06×
`fd/tree_ext` | **Lyren** | **7.895 ± 0.207** | 8.497 ± 0.218 | fd 17.764 ± 1.434 | 1.08×
`fd/tree_match` | **Lyren** | **7.717 ± 0.062** | 8.333 ± 0.194 | fd 16.650 ± 0.313 | 1.08×
`grep/log_count_1t` | **Lyren** | **9.879 ± 0.246** | 10.648 ± 0.460 | rg 11.941 ± 0.325 | 1.08×
`grep/log_regex_1t` | **Lyren** | **20.021 ± 1.522** | 22.453 ± 0.864 | rg 59.183 ± 1.156 | 1.12×
`grep/tree_count_1t` | **Lyren** | **100.158 ± 1.265** | 102.800 ± 2.588 | rg 116.255 ± 3.730 | 1.03×
`hash/sha256_log50m` | **Blood** | 35.213 ± 1.573 | **32.551 ± 0.815** | sha256sum 209.347 ± 2.329 | 0.92×
`hash/sha256_batch` | **Blood** | 76.192 ± 0.730 | **69.789 ± 2.224** | sha256sum 504.046 ± 18.614 | 0.92×
`hash/blake3_log50m` | **Blood** | 46.189 ± 1.346 | **31.391 ± 2.043** | b3sum 40.892 ± 1.764 | 0.68×
`jq/ndjson_levels` | **Lyren** | **21.768 ± 1.410** | 36.237 ± 7.517 | jq 340.963 ± 32.327 | 1.66×
`jq/ndjson_select` | **Lyren** | **31.074 ± 1.824** | 42.960 ± 2.582 | jq 467.021 ± 24.448 | 1.38×
`jq/json_array_select` | **Blood** | 40.899 ± 4.144 | **37.700 ± 3.673** | jq 482.362 ± 30.877 | 0.92×
`sed/log_sub` | **Lyren** | **25.441 ± 3.438** | 27.221 ± 4.317 | sed 240.807 ± 8.066 | 1.07×
`sed/log_delete` | **Blood** | 30.242 ± 2.653 | **24.834 ± 4.256** | sed 214.370 ± 6.510 | 0.82×
`sed/log_filter` | **Lyren** | **9.743 ± 0.086** | 12.122 ± 0.503 | sed 99.366 ± 1.450 | 1.24×
`sed/log_ere_multi` | **Lyren** | **65.164 ± 6.366** | 104.637 ± 17.222 | sed 696.472 ± 19.297 | 1.61×
`sort/lex_1t` | **Blood** | 72.544 ± 11.679 | **63.588 ± 4.146** | sort 202.868 ± 12.245 | 0.88×
`sort/numeric_1t` | **Lyren** | **14.362 ± 0.897** | 22.233 ± 2.917 | sort 297.502 ± 6.764 | 1.55×
`sort/unique_1t` | **Lyren** | **10.624 ± 0.456** | 20.030 ± 1.722 | sort 154.639 ± 6.873 | 1.89×
`sort/reverse_1t` | **Lyren** | **13.218 ± 0.866** | 16.997 ± 1.337 | sort 156.642 ± 4.598 | 1.29×
`wc/log_lines` | **Blood** | 8.057 ± 0.089 | **7.784 ± 0.094** | wc 15.472 ± 0.372 | 0.97×
`wc/log_chars` | **Lyren** | **3.006 ± 0.103** | 3.141 ± 0.076 | wc 3.891 ± 0.137 | 1.04×
`wc/tsv_words` | **Lyren** | **4.894 ± 0.048** | 5.364 ± 0.145 | wc 25.326 ± 0.200 | 1.10×

Ratios above 1 favour the denominator.
