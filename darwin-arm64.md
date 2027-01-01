## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 21/27** · Blood 6/27 · Reference 0/27 (Lyren beats Blood 21/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `23204aa79d7e` · Blood 0.0.26 · Apps `ec2a760b897e`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **10.537 ± 0.299** | 11.596 ± 0.150 | gawk 91.985 ± 4.081 | 1.10×
`awk/csv_errors` | **Lyren** | **17.083 ± 1.811** | 42.280 ± 0.475 | gawk 132.063 ± 4.647 | 2.47×
`diff/unified50k` | **Lyren** | **4.686 ± 0.149** | 5.091 ± 0.269 | diff 10.080 ± 0.697 | 1.09×
`du/tree_sb_1t` | **Lyren** | **11.043 ± 0.163** | 11.899 ± 0.805 | du 25.049 ± 0.886 | 1.08×
`du/tree_b_1t` | **Lyren** | **10.777 ± 0.254** | 11.361 ± 0.209 | du 24.850 ± 0.533 | 1.05×
`fd/tree_ext` | **Lyren** | **7.971 ± 0.078** | 8.676 ± 0.241 | fd 16.701 ± 0.352 | 1.09×
`fd/tree_match` | **Lyren** | **7.821 ± 0.077** | 8.606 ± 0.086 | fd 16.642 ± 0.272 | 1.10×
`grep/log_count_1t` | **Lyren** | **10.519 ± 0.205** | 11.161 ± 0.315 | rg 12.884 ± 0.517 | 1.06×
`grep/log_regex_1t` | **Blood** | 29.885 ± 4.589 | **25.814 ± 2.272** | rg 79.216 ± 6.033 | 0.86×
`grep/tree_count_1t` | **Lyren** | **161.908 ± 20.482** | 205.809 ± 39.580 | rg 198.953 ± 26.496 | 1.27×
`hash/sha256_log50m` | **Blood** | 53.117 ± 5.017 | **48.482 ± 1.128** | sha256sum 272.784 ± 46.094 | 0.91×
`hash/sha256_batch` | **Blood** | 97.452 ± 8.483 | **78.256 ± 2.359** | sha256sum 562.105 ± 29.672 | 0.80×
`hash/blake3_log50m` | **Blood** | 46.590 ± 1.475 | **36.281 ± 1.544** | b3sum 45.941 ± 1.337 | 0.78×
`jq/ndjson_levels` | **Lyren** | **21.588 ± 0.886** | 30.315 ± 1.194 | jq 309.897 ± 3.296 | 1.40×
`jq/ndjson_select` | **Lyren** | **27.913 ± 2.792** | 37.098 ± 1.037 | jq 401.329 ± 15.762 | 1.33×
`jq/json_array_select` | **Lyren** | **22.429 ± 0.442** | 25.846 ± 0.462 | jq 328.860 ± 22.902 | 1.15×
`sed/log_sub` | **Lyren** | **23.848 ± 3.659** | 38.019 ± 18.184 | sed 239.733 ± 18.538 | 1.59×
`sed/log_delete` | **Blood** | 21.969 ± 2.615 | **21.789 ± 0.847** | sed 202.119 ± 8.615 | 0.99×
`sed/log_filter` | **Lyren** | **12.011 ± 0.654** | 14.709 ± 1.878 | sed 115.096 ± 7.676 | 1.22×
`sed/log_ere_multi` | **Lyren** | **75.876 ± 2.199** | 90.568 ± 2.847 | sed 667.707 ± 22.790 | 1.19×
`sort/lex_1t` | **Blood** | 79.785 ± 7.027 | **69.515 ± 3.897** | sort 228.758 ± 19.909 | 0.87×
`sort/numeric_1t` | **Lyren** | **15.330 ± 2.915** | 21.767 ± 1.444 | sort 278.420 ± 7.703 | 1.42×
`sort/unique_1t` | **Lyren** | **10.437 ± 0.120** | 18.092 ± 0.250 | sort 149.312 ± 6.986 | 1.73×
`sort/reverse_1t` | **Lyren** | **12.807 ± 0.573** | 16.506 ± 0.523 | sort 144.173 ± 3.479 | 1.29×
`wc/log_lines` | **Lyren** | **7.903 ± 0.248** | 8.081 ± 0.356 | wc 15.692 ± 0.338 | 1.02×
`wc/log_chars` | **Lyren** | **2.936 ± 0.077** | 3.205 ± 0.089 | wc 4.211 ± 0.234 | 1.09×
`wc/tsv_words` | **Lyren** | **4.792 ± 0.131** | 5.393 ± 0.204 | wc 25.496 ± 0.112 | 1.13×

Ratios above 1 favour the denominator.
