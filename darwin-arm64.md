## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 20/27** · Blood 7/27 · Reference 0/27 (Lyren beats Blood 20/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `e6555573cef5` · Blood 0.0.26 · Apps `9df644fa2b9a`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **10.919 ± 0.478** | 11.749 ± 0.215 | gawk 88.103 ± 0.261 | 1.08×
`awk/csv_errors` | **Lyren** | **15.751 ± 1.124** | 43.278 ± 2.062 | gawk 132.457 ± 8.028 | 2.75×
`diff/unified50k` | **Lyren** | **4.222 ± 0.171** | 4.588 ± 0.249 | diff 8.935 ± 0.276 | 1.09×
`du/tree_sb_1t` | **Blood** | 22.077 ± 0.681 | **11.901 ± 0.840** | du 37.086 ± 1.603 | 0.54×
`du/tree_b_1t` | **Blood** | 22.851 ± 0.328 | **12.152 ± 0.126** | du 35.780 ± 2.146 | 0.53×
`fd/tree_ext` | **Lyren** | **7.759 ± 0.032** | 8.397 ± 0.061 | fd 16.175 ± 0.225 | 1.08×
`fd/tree_match` | **Lyren** | **7.806 ± 0.016** | 8.232 ± 0.067 | fd 16.013 ± 0.169 | 1.05×
`grep/log_count_1t` | **Lyren** | **9.749 ± 0.088** | 10.590 ± 0.285 | rg 11.747 ± 0.368 | 1.09×
`grep/log_regex_1t` | **Lyren** | **18.862 ± 0.167** | 20.699 ± 0.233 | rg 58.121 ± 0.547 | 1.10×
`grep/tree_count_1t` | **Lyren** | **92.669 ± 0.729** | 96.245 ± 1.454 | rg 108.108 ± 2.074 | 1.04×
`hash/sha256_log50m` | **Blood** | 154.899 ± 0.534 | **32.498 ± 1.355** | sha256sum 192.911 ± 1.697 | 0.21×
`hash/sha256_batch` | **Blood** | 341.959 ± 2.942 | **67.615 ± 2.244** | sha256sum 414.365 ± 0.793 | 0.20×
`hash/blake3_log50m` | **Blood** | 42.514 ± 0.082 | **28.318 ± 0.095** | b3sum 37.455 ± 0.150 | 0.67×
`jq/ndjson_levels` | **Lyren** | **20.651 ± 0.259** | 25.434 ± 0.760 | jq 258.752 ± 0.847 | 1.23×
`jq/ndjson_select` | **Lyren** | **21.942 ± 1.129** | 27.274 ± 0.695 | jq 326.579 ± 6.294 | 1.24×
`jq/json_array_select` | **Lyren** | **21.829 ± 1.286** | 28.386 ± 3.287 | jq 302.011 ± 29.633 | 1.30×
`sed/log_sub` | **Blood** | 18.074 ± 0.720 | **17.895 ± 0.552** | sed 179.747 ± 4.503 | 0.99×
`sed/log_delete` | **Lyren** | **17.524 ± 0.311** | 18.193 ± 0.511 | sed 171.537 ± 1.213 | 1.04×
`sed/log_filter` | **Lyren** | **9.186 ± 0.036** | 11.413 ± 0.316 | sed 94.510 ± 0.712 | 1.24×
`sed/log_ere_multi` | **Lyren** | **55.065 ± 1.688** | 83.140 ± 2.425 | sed 528.497 ± 5.333 | 1.51×
`sort/lex_1t` | **Blood** | 57.538 ± 2.300 | **55.486 ± 1.690** | sort 176.135 ± 2.177 | 0.96×
`sort/numeric_1t` | **Lyren** | **12.094 ± 0.743** | 17.470 ± 0.365 | sort 251.982 ± 4.504 | 1.44×
`sort/unique_1t` | **Lyren** | **10.864 ± 0.675** | 18.482 ± 0.634 | sort 147.257 ± 5.221 | 1.70×
`sort/reverse_1t` | **Lyren** | **12.251 ± 0.118** | 15.935 ± 0.229 | sort 149.334 ± 1.522 | 1.30×
`wc/log_lines` | **Lyren** | **7.187 ± 0.162** | 7.289 ± 0.223 | wc 23.517 ± 0.359 | 1.01×
`wc/log_chars` | **Lyren** | **2.489 ± 0.046** | 2.780 ± 0.159 | wc 12.506 ± 0.950 | 1.12×
`wc/tsv_words` | **Lyren** | **4.384 ± 0.068** | 4.817 ± 0.150 | wc 32.132 ± 1.514 | 1.10×

Ratios above 1 favour the denominator.
