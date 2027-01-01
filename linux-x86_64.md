## Linux x86_64 · AMD EPYC 7763 64-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 11/27** · Blood 16/27 · Reference 0/27 (Lyren beats Blood 11/27, beats Reference 23/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `3954c61d2f05` · Blood 0.0.26 · Apps `d985d02886c2`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 15.064 ± 0.264 | **8.051 ± 0.107** | gawk 114.458 ± 0.524 | 0.53×
`awk/csv_errors` | **Lyren** | **20.538 ± 2.531** | 42.900 ± 0.157 | gawk 152.261 ± 0.723 | 2.09×
`diff/unified50k` | **Lyren** | **3.284 ± 0.231** | 3.463 ± 0.299 | diff 12.516 ± 0.854 | 1.05×
`du/tree_sb_1t` | **Blood** | 22.850 ± 0.325 | **19.293 ± 0.959** | du 20.796 ± 0.872 | 0.84×
`du/tree_b_1t` | **Blood** | 22.879 ± 0.198 | **19.924 ± 0.392** | du 21.746 ± 0.688 | 0.87×
`fd/tree_ext` | **Blood** | 6.562 ± 0.734 | **5.340 ± 0.187** | fd 15.236 ± 1.240 | 0.81×
`fd/tree_match` | **Blood** | 6.415 ± 0.830 | **5.440 ± 0.189** | fd 14.190 ± 1.119 | 0.85×
`grep/log_count_1t` | **Blood** | 14.563 ± 0.256 | **6.680 ± 0.468** | rg 9.146 ± 0.465 | 0.46×
`grep/log_regex_1t` | **Blood** | 27.229 ± 0.436 | **19.610 ± 0.189** | rg 56.133 ± 0.075 | 0.72×
`grep/tree_count_1t` | **Blood** | 51.217 ± 0.608 | **45.545 ± 0.134** | rg 66.602 ± 0.168 | 0.89×
`hash/sha256_log50m` | **Blood** | 43.133 ± 0.891 | **35.354 ± 0.087** | sha256sum 187.998 ± 0.142 | 0.82×
`hash/sha256_batch` | **Blood** | 89.832 ± 0.382 | **78.333 ± 0.043** | sha256sum 419.674 ± 0.681 | 0.87×
`hash/blake3_log50m` | **Blood** | 47.156 ± 0.380 | **18.648 ± 0.157** | b3sum 18.910 ± 0.158 | 0.40×
`jq/ndjson_levels` | **Lyren** | **23.112 ± 0.508** | 26.998 ± 0.286 | jq 302.278 ± 2.238 | 1.17×
`jq/ndjson_select` | **Lyren** | **25.176 ± 0.365** | 31.387 ± 0.799 | jq 367.309 ± 1.406 | 1.25×
`jq/json_array_select` | **Lyren** | **22.804 ± 0.335** | 25.702 ± 0.456 | jq 479.098 ± 1.154 | 1.13×
`sed/log_sub` | **Blood** | 27.799 ± 0.192 | **20.748 ± 0.037** | sed 127.111 ± 0.436 | 0.75×
`sed/log_delete` | **Blood** | 23.895 ± 0.137 | **21.621 ± 0.407** | sed 121.335 ± 0.780 | 0.90×
`sed/log_filter` | **Blood** | 12.686 ± 0.329 | **9.001 ± 0.103** | sed 62.219 ± 0.208 | 0.71×
`sed/log_ere_multi` | **Lyren** | **73.647 ± 0.268** | 102.588 ± 0.430 | sed 584.112 ± 0.673 | 1.39×
`sort/lex_1t` | **Blood** | 83.380 ± 1.101 | **76.014 ± 0.170** | sort 232.139 ± 1.020 | 0.91×
`sort/numeric_1t` | **Lyren** | **14.587 ± 0.688** | 22.137 ± 0.312 | sort 274.966 ± 1.274 | 1.52×
`sort/unique_1t` | **Lyren** | **11.903 ± 0.153** | 23.660 ± 0.583 | sort 154.193 ± 0.984 | 1.99×
`sort/reverse_1t` | **Lyren** | **15.119 ± 0.562** | 21.671 ± 0.405 | sort 155.265 ± 0.741 | 1.43×
`wc/log_lines` | **Lyren** | **6.245 ± 0.096** | 22.026 ± 0.797 | wc 6.821 ± 0.193 | 3.53×
`wc/log_chars` | **Blood** | 1.135 ± 0.395 | **1.122 ± 0.323** | wc 2.712 ± 0.424 | 0.99×
`wc/tsv_words` | **Lyren** | **3.610 ± 0.189** | 7.615 ± 0.292 | wc 27.920 ± 0.834 | 2.11×

Ratios above 1 favour the denominator.
