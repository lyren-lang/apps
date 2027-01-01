## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 22/27** · Blood 5/27 · Reference 0/27 (Lyren beats Blood 22/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `3954c61d2f05` · Blood 0.0.26 · Apps `d985d02886c2`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **10.161 ± 0.429** | 11.626 ± 0.513 | gawk 90.959 ± 2.659 | 1.14×
`awk/csv_errors` | **Lyren** | **12.846 ± 0.182** | 38.186 ± 0.393 | gawk 120.438 ± 3.124 | 2.97×
`diff/unified50k` | **Lyren** | **3.660 ± 0.056** | 3.802 ± 0.076 | diff 7.849 ± 0.119 | 1.04×
`du/tree_sb_1t` | **Lyren** | **9.379 ± 0.447** | 9.850 ± 0.405 | du 32.972 ± 1.600 | 1.05×
`du/tree_b_1t` | **Lyren** | **8.957 ± 0.237** | 9.247 ± 0.085 | du 29.763 ± 2.398 | 1.03×
`fd/tree_ext` | **Lyren** | **6.617 ± 0.164** | 7.061 ± 0.221 | fd 13.860 ± 0.169 | 1.07×
`fd/tree_match` | **Lyren** | **6.565 ± 0.069** | 6.758 ± 0.084 | fd 13.740 ± 0.090 | 1.03×
`grep/log_count_1t` | **Lyren** | **8.710 ± 0.022** | 9.168 ± 0.093 | rg 10.410 ± 0.068 | 1.05×
`grep/log_regex_1t` | **Lyren** | **17.725 ± 0.428** | 18.887 ± 0.237 | rg 55.216 ± 1.054 | 1.07×
`grep/tree_count_1t` | **Lyren** | **84.242 ± 0.403** | 86.010 ± 0.284 | rg 99.177 ± 0.753 | 1.02×
`hash/sha256_log50m` | **Blood** | 32.498 ± 0.873 | **29.919 ± 0.399** | sha256sum 190.890 ± 3.496 | 0.92×
`hash/sha256_batch` | **Blood** | 65.599 ± 0.433 | **63.482 ± 1.210** | sha256sum 407.533 ± 3.368 | 0.97×
`hash/blake3_log50m` | **Blood** | 39.965 ± 0.231 | **26.743 ± 0.282** | b3sum 35.510 ± 0.328 | 0.67×
`jq/ndjson_levels` | **Lyren** | **18.314 ± 0.116** | 26.165 ± 0.698 | jq 247.341 ± 3.198 | 1.43×
`jq/ndjson_select` | **Lyren** | **19.264 ± 0.135** | 26.836 ± 0.653 | jq 296.808 ± 6.001 | 1.39×
`jq/json_array_select` | **Lyren** | **19.305 ± 0.135** | 21.987 ± 0.269 | jq 258.510 ± 2.284 | 1.14×
`sed/log_sub` | **Lyren** | **16.562 ± 0.822** | 18.815 ± 2.714 | sed 175.562 ± 7.920 | 1.14×
`sed/log_delete` | **Blood** | 17.226 ± 0.988 | **17.068 ± 0.497** | sed 171.184 ± 3.353 | 0.99×
`sed/log_filter` | **Lyren** | **9.914 ± 0.185** | 12.082 ± 0.430 | sed 97.573 ± 0.666 | 1.22×
`sed/log_ere_multi` | **Lyren** | **56.921 ± 3.861** | 75.172 ± 3.333 | sed 545.260 ± 41.994 | 1.32×
`sort/lex_1t` | **Blood** | 58.528 ± 2.845 | **55.740 ± 1.080** | sort 179.637 ± 9.751 | 0.95×
`sort/numeric_1t` | **Lyren** | **13.466 ± 1.468** | 19.508 ± 1.813 | sort 252.247 ± 6.406 | 1.45×
`sort/unique_1t` | **Lyren** | **11.832 ± 0.783** | 19.457 ± 0.740 | sort 148.099 ± 10.921 | 1.64×
`sort/reverse_1t` | **Lyren** | **14.172 ± 0.691** | 15.216 ± 0.327 | sort 156.384 ± 1.507 | 1.07×
`wc/log_lines` | **Lyren** | **7.066 ± 0.055** | 7.082 ± 0.041 | wc 20.782 ± 2.485 | 1.00×
`wc/log_chars` | **Lyren** | **2.278 ± 0.113** | 2.551 ± 0.069 | wc 12.036 ± 0.390 | 1.12×
`wc/tsv_words` | **Lyren** | **4.739 ± 0.283** | 4.930 ± 0.057 | wc 34.292 ± 4.781 | 1.04×

Ratios above 1 favour the denominator.
