## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 21/27** · Blood 6/27 · Reference 0/27 (Lyren beats Blood 21/27, beats Reference 25/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `c9c01b470587` · Blood 0.0.26 · Apps `f81b16de0509`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **13.163 ± 0.758** | 14.000 ± 0.850 | gawk 111.998 ± 8.259 | 1.06×
`awk/csv_errors` | **Lyren** | **15.152 ± 1.271** | 45.777 ± 0.640 | gawk 144.541 ± 1.177 | 3.02×
`diff/unified50k` | **Lyren** | **4.114 ± 0.140** | 4.349 ± 0.208 | diff 9.672 ± 1.102 | 1.06×
`du/tree_sb_1t` | **Lyren** | **12.107 ± 0.317** | 12.510 ± 0.548 | du 27.348 ± 0.136 | 1.03×
`du/tree_b_1t` | **Lyren** | **13.247 ± 0.669** | 13.855 ± 1.246 | du 29.623 ± 2.481 | 1.05×
`fd/tree_ext` | **Lyren** | **10.207 ± 1.198** | 12.296 ± 0.816 | fd 23.037 ± 1.106 | 1.20×
`fd/tree_match` | **Lyren** | **9.254 ± 0.348** | 10.305 ± 0.367 | fd 18.681 ± 1.119 | 1.11×
`grep/log_count_1t` | **Blood** | 13.806 ± 1.570 | **12.791 ± 0.325** | rg 15.330 ± 0.366 | 0.93×
`grep/log_regex_1t` | **Lyren** | **25.025 ± 2.598** | 26.096 ± 1.897 | rg 68.072 ± 1.726 | 1.04×
`grep/tree_count_1t` | **Blood** | 162.514 ± 38.076 | **126.333 ± 12.719** | rg 140.665 ± 5.069 | 0.78×
`hash/sha256_log50m` | **Blood** | 45.592 ± 1.723 | **37.685 ± 1.836** | sha256sum 245.013 ± 8.528 | 0.83×
`hash/sha256_batch` | **Blood** | 85.235 ± 4.502 | **80.414 ± 2.582** | sha256sum 541.792 ± 6.775 | 0.94×
`hash/blake3_log50m` | **Blood** | 50.239 ± 2.164 | **33.460 ± 1.044** | b3sum 42.765 ± 1.502 | 0.67×
`jq/ndjson_levels` | **Lyren** | **23.465 ± 0.515** | 32.496 ± 3.190 | jq 343.373 ± 20.305 | 1.38×
`jq/ndjson_select` | **Lyren** | **26.717 ± 3.543** | 34.352 ± 4.231 | jq 395.513 ± 33.528 | 1.29×
`jq/json_array_select` | **Lyren** | **28.780 ± 3.136** | 34.154 ± 2.892 | jq 411.392 ± 42.505 | 1.19×
`sed/log_sub` | **Lyren** | **33.537 ± 5.649** | 33.611 ± 3.741 | sed 251.158 ± 20.282 | 1.00×
`sed/log_delete` | **Lyren** | **20.140 ± 1.915** | 25.672 ± 6.904 | sed 229.737 ± 13.562 | 1.27×
`sed/log_filter` | **Lyren** | **15.583 ± 0.608** | 17.905 ± 0.936 | sed 122.434 ± 2.527 | 1.15×
`sed/log_ere_multi` | **Lyren** | **73.102 ± 6.701** | 106.638 ± 8.930 | sed 773.366 ± 16.985 | 1.46×
`sort/lex_1t` | **Lyren** | **119.421 ± 32.135** | 128.501 ± 44.184 | sort 296.822 ± 27.330 | 1.08×
`sort/numeric_1t` | **Lyren** | **17.196 ± 0.361** | 29.324 ± 4.095 | sort 347.451 ± 27.856 | 1.71×
`sort/unique_1t` | **Lyren** | **15.878 ± 3.698** | 20.483 ± 1.311 | sort 173.892 ± 8.294 | 1.29×
`sort/reverse_1t` | **Lyren** | **17.905 ± 2.918** | 26.495 ± 3.681 | sort 190.125 ± 7.428 | 1.48×
`wc/log_lines` | **Lyren** | **8.475 ± 0.289** | 8.972 ± 0.415 | wc 17.496 ± 0.289 | 1.06×
`wc/log_chars` | **Blood** | 2.703 ± 0.353 | **2.621 ± 0.279** | wc 3.747 ± 0.286 | 0.97×
`wc/tsv_words` | **Lyren** | **5.056 ± 0.149** | 5.273 ± 0.118 | wc 28.494 ± 0.205 | 1.04×

Ratios above 1 favour the denominator.
