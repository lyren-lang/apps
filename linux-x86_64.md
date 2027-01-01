## Linux x86_64 · AMD EPYC 9V45 96-Core Processor · ubuntu-24.04 · 4 visible CPUs

Fastest overall: **Lyren 12/27** · Blood 14/27 · Reference 1/27 (Lyren beats Blood 12/27, beats Reference 24/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `23204aa79d7e` · Blood 0.0.26 · Apps `ec2a760b897e`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Blood** | 6.216 ± 0.364 | **5.022 ± 0.126** | gawk 53.580 ± 0.379 | 0.81×
`awk/csv_errors` | **Lyren** | **7.867 ± 0.146** | 25.639 ± 0.208 | gawk 72.265 ± 0.556 | 3.26×
`diff/unified50k` | **Lyren** | **1.805 ± 0.213** | 2.383 ± 0.131 | diff 7.350 ± 0.459 | 1.32×
`du/tree_sb_1t` | **Blood** | 15.748 ± 0.404 | **13.588 ± 0.944** | du 14.380 ± 0.311 | 0.86×
`du/tree_b_1t` | **Blood** | 19.447 ± 0.706 | **13.889 ± 1.102** | du 14.248 ± 0.590 | 0.71×
`fd/tree_ext` | **Blood** | 4.439 ± 0.133 | **4.015 ± 0.230** | fd 9.307 ± 0.296 | 0.90×
`fd/tree_match` | **Blood** | 3.929 ± 0.250 | **3.730 ± 0.127** | fd 8.848 ± 0.130 | 0.95×
`grep/log_count_1t` | **Blood** | 6.234 ± 0.410 | **5.121 ± 0.311** | rg 6.365 ± 0.352 | 0.82×
`grep/log_regex_1t` | **Lyren** | **12.592 ± 0.139** | 13.312 ± 0.221 | rg 39.753 ± 0.322 | 1.06×
`grep/tree_count_1t` | **Blood** | 37.120 ± 0.550 | **33.527 ± 0.417** | rg 48.985 ± 0.552 | 0.90×
`hash/sha256_log50m` | **Blood** | 32.029 ± 0.102 | **25.961 ± 0.193** | sha256sum 91.040 ± 0.075 | 0.81×
`hash/sha256_batch` | **Blood** | 71.314 ± 0.510 | **57.745 ± 0.037** | sha256sum 202.767 ± 0.116 | 0.81×
`hash/blake3_log50m` | **b3sum** | 25.695 ± 0.077 | 15.168 ± 0.267 | **b3sum 10.147 ± 0.337** | 0.59×
`jq/ndjson_levels` | **Lyren** | **13.378 ± 0.327** | 17.338 ± 0.144 | jq 169.568 ± 0.972 | 1.30×
`jq/ndjson_select` | **Lyren** | **16.692 ± 2.856** | 18.457 ± 0.339 | jq 205.222 ± 1.060 | 1.11×
`jq/json_array_select` | **Blood** | 18.998 ± 0.314 | **16.981 ± 0.241** | jq 291.971 ± 3.668 | 0.89×
`sed/log_sub` | **Blood** | 17.090 ± 0.964 | **14.573 ± 0.046** | sed 83.349 ± 0.300 | 0.85×
`sed/log_delete` | **Blood** | 16.421 ± 1.121 | **14.682 ± 0.056** | sed 79.959 ± 0.349 | 0.89×
`sed/log_filter` | **Lyren** | **5.837 ± 0.109** | 6.018 ± 0.177 | sed 41.554 ± 0.195 | 1.03×
`sed/log_ere_multi` | **Lyren** | **46.466 ± 0.338** | 57.443 ± 0.142 | sed 327.089 ± 0.624 | 1.24×
`sort/lex_1t` | **Lyren** | **55.222 ± 0.972** | 55.732 ± 0.234 | sort 151.844 ± 0.863 | 1.01×
`sort/numeric_1t` | **Lyren** | **9.458 ± 0.409** | 15.305 ± 0.407 | sort 163.323 ± 0.421 | 1.62×
`sort/unique_1t` | **Lyren** | **9.313 ± 0.062** | 14.823 ± 0.282 | sort 93.270 ± 0.864 | 1.59×
`sort/reverse_1t` | **Lyren** | **9.941 ± 0.737** | 13.460 ± 0.254 | sort 97.124 ± 0.667 | 1.35×
`wc/log_lines` | **Lyren** | **3.709 ± 0.285** | 3.983 ± 0.290 | wc 4.451 ± 0.079 | 1.07×
`wc/log_chars` | **Blood** | 0.580 ± 0.113 | **0.571 ± 0.016** | wc 1.878 ± 0.034 | 0.99×
`wc/tsv_words` | **Blood** | 2.044 ± 0.141 | **1.866 ± 0.087** | wc 16.104 ± 0.415 | 0.91×

Ratios above 1 favour the denominator.
