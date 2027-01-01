## Linux x86_64 · AMD EPYC 7763 64-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 10/27** · Blood 17/27 · Reference 0/27 (Lyren beats Blood 10/27, beats Reference 23/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `3954c61d2f05` · Blood 0.0.26 · Apps `4914d2303da8`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 21.930 ± 0.267 | **8.266 ± 0.132** | gawk 114.443 ± 0.321 | 0.38×
`awk/csv_errors` | **Lyren** | **21.476 ± 3.276** | 43.405 ± 0.338 | gawk 151.481 ± 1.279 | 2.02×
`diff/unified50k` | **Lyren** | **3.460 ± 0.138** | 3.516 ± 0.173 | diff 12.641 ± 0.427 | 1.02×
`du/tree_sb_1t` | **Blood** | 24.380 ± 1.449 | **20.163 ± 0.270** | du 21.983 ± 0.410 | 0.83×
`du/tree_b_1t` | **Blood** | 23.506 ± 0.626 | **20.112 ± 0.563** | du 21.755 ± 0.508 | 0.86×
`fd/tree_ext` | **Blood** | 5.931 ± 0.792 | **5.723 ± 0.329** | fd 14.277 ± 0.716 | 0.96×
`fd/tree_match` | **Blood** | 5.788 ± 0.537 | **5.714 ± 0.498** | fd 13.929 ± 1.144 | 0.99×
`grep/log_count_1t` | **Blood** | 15.312 ± 1.549 | **6.983 ± 0.371** | rg 9.136 ± 0.298 | 0.46×
`grep/log_regex_1t` | **Blood** | 28.232 ± 2.245 | **19.754 ± 0.044** | rg 56.366 ± 0.121 | 0.70×
`grep/tree_count_1t` | **Blood** | 52.256 ± 1.153 | **45.966 ± 0.192** | rg 67.263 ± 0.169 | 0.88×
`hash/sha256_log50m` | **Blood** | 42.433 ± 0.618 | **35.651 ± 0.035** | sha256sum 189.060 ± 1.209 | 0.84×
`hash/sha256_batch` | **Blood** | 90.636 ± 0.452 | **78.768 ± 0.083** | sha256sum 420.657 ± 0.738 | 0.87×
`hash/blake3_log50m` | **Blood** | 47.063 ± 0.731 | **18.691 ± 0.241** | b3sum 18.723 ± 0.302 | 0.40×
`jq/ndjson_levels` | **Blood** | 30.041 ± 2.804 | **27.138 ± 0.159** | jq 302.080 ± 0.605 | 0.90×
`jq/ndjson_select` | **Lyren** | **25.595 ± 1.304** | 30.949 ± 0.375 | jq 365.268 ± 1.385 | 1.21×
`jq/json_array_select` | **Lyren** | **22.777 ± 0.449** | 26.231 ± 0.450 | jq 479.531 ± 3.324 | 1.15×
`sed/log_sub` | **Blood** | 28.206 ± 0.183 | **21.037 ± 0.052** | sed 127.407 ± 0.190 | 0.75×
`sed/log_delete` | **Blood** | 25.241 ± 0.376 | **21.751 ± 0.114** | sed 120.656 ± 0.355 | 0.86×
`sed/log_filter` | **Blood** | 12.239 ± 0.346 | **9.015 ± 0.094** | sed 62.611 ± 0.355 | 0.74×
`sed/log_ere_multi` | **Lyren** | **74.275 ± 0.357** | 103.008 ± 0.826 | sed 585.897 ± 2.567 | 1.39×
`sort/lex_1t` | **Blood** | 86.864 ± 2.408 | **77.739 ± 0.135** | sort 235.528 ± 1.548 | 0.89×
`sort/numeric_1t` | **Lyren** | **13.863 ± 0.765** | 23.175 ± 0.336 | sort 275.414 ± 0.721 | 1.67×
`sort/unique_1t` | **Lyren** | **11.544 ± 0.662** | 24.132 ± 0.793 | sort 153.710 ± 0.386 | 2.09×
`sort/reverse_1t` | **Lyren** | **19.650 ± 0.334** | 21.775 ± 0.632 | sort 156.628 ± 0.602 | 1.11×
`wc/log_lines` | **Lyren** | **6.240 ± 0.161** | 23.354 ± 1.366 | wc 7.107 ± 0.275 | 3.74×
`wc/log_chars` | **Blood** | 1.587 ± 0.551 | **0.814 ± 0.043** | wc 2.199 ± 0.205 | 0.51×
`wc/tsv_words` | **Lyren** | **3.562 ± 0.167** | 8.288 ± 0.860 | wc 28.228 ± 0.572 | 2.33×

Ratios above 1 favour the denominator.
