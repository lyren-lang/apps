## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 18/27** · Blood 9/27 · Reference 0/27 (Lyren beats Blood 18/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `2923ed41eafe` · Blood 0.0.26 · Apps `cafe62f9e54d`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **13.160 ± 0.942** | 15.998 ± 1.554 | gawk 114.255 ± 10.423 | 1.22×
`awk/csv_errors` | **Lyren** | **17.875 ± 2.659** | 57.683 ± 7.263 | gawk 161.149 ± 4.587 | 3.23×
`diff/unified50k` | **Lyren** | **7.659 ± 2.514** | 9.732 ± 1.674 | diff 10.307 ± 0.654 | 1.27×
`du/tree_sb_1t` | **Blood** | 29.884 ± 3.683 | **12.421 ± 0.889** | du 33.447 ± 6.052 | 0.42×
`du/tree_b_1t` | **Blood** | 21.511 ± 0.461 | **12.698 ± 1.754** | du 30.945 ± 5.078 | 0.59×
`fd/tree_ext` | **Lyren** | **9.514 ± 0.604** | 11.495 ± 1.309 | fd 25.804 ± 1.604 | 1.21×
`fd/tree_match` | **Blood** | 12.155 ± 3.463 | **10.168 ± 1.017** | fd 18.402 ± 1.304 | 0.84×
`grep/log_count_1t` | **Lyren** | **10.734 ± 0.190** | 11.352 ± 0.224 | rg 14.518 ± 1.768 | 1.06×
`grep/log_regex_1t` | **Lyren** | **20.919 ± 1.045** | 22.482 ± 0.710 | rg 61.158 ± 0.383 | 1.07×
`grep/tree_count_1t` | **Lyren** | **98.438 ± 2.702** | 102.441 ± 4.743 | rg 116.996 ± 3.767 | 1.04×
`hash/sha256_log50m` | **Blood** | 168.074 ± 8.623 | **33.438 ± 0.380** | sha256sum 210.311 ± 1.506 | 0.20×
`hash/sha256_batch` | **Blood** | 448.963 ± 53.032 | **70.040 ± 1.730** | sha256sum 466.400 ± 7.967 | 0.16×
`hash/blake3_log50m` | **Blood** | 45.824 ± 0.749 | **30.269 ± 0.466** | b3sum 39.855 ± 0.536 | 0.66×
`jq/ndjson_levels` | **Lyren** | **21.871 ± 0.848** | 27.819 ± 0.718 | jq 309.000 ± 11.477 | 1.27×
`jq/ndjson_select` | **Lyren** | **26.001 ± 2.927** | 33.493 ± 2.659 | jq 409.376 ± 20.576 | 1.29×
`jq/json_array_select` | **Lyren** | **24.011 ± 1.304** | 25.993 ± 1.636 | jq 335.540 ± 15.887 | 1.08×
`sed/log_sub` | **Blood** | 24.497 ± 2.513 | **22.759 ± 1.854** | sed 196.606 ± 5.172 | 0.93×
`sed/log_delete` | **Lyren** | **20.551 ± 0.388** | 23.067 ± 1.842 | sed 194.092 ± 11.021 | 1.12×
`sed/log_filter` | **Lyren** | **12.250 ± 0.333** | 14.126 ± 0.529 | sed 100.874 ± 2.034 | 1.15×
`sed/log_ere_multi` | **Lyren** | **70.005 ± 6.750** | 96.801 ± 7.538 | sed 664.082 ± 9.214 | 1.38×
`sort/lex_1t` | **Blood** | 77.102 ± 2.769 | **63.594 ± 3.108** | sort 203.929 ± 23.229 | 0.82×
`sort/numeric_1t` | **Lyren** | **15.066 ± 1.893** | 19.723 ± 0.803 | sort 279.551 ± 20.508 | 1.31×
`sort/unique_1t` | **Lyren** | **13.961 ± 3.234** | 19.975 ± 1.249 | sort 143.607 ± 9.531 | 1.43×
`sort/reverse_1t` | **Lyren** | **13.253 ± 0.605** | 16.469 ± 0.697 | sort 164.139 ± 5.857 | 1.24×
`wc/log_lines` | **Blood** | 8.749 ± 0.194 | **8.556 ± 0.292** | wc 20.911 ± 4.715 | 0.98×
`wc/log_chars` | **Lyren** | **3.318 ± 0.218** | 3.717 ± 0.143 | wc 4.372 ± 0.103 | 1.12×
`wc/tsv_words` | **Lyren** | **5.552 ± 0.335** | 5.819 ± 0.178 | wc 26.806 ± 0.811 | 1.05×

Ratios above 1 favour the denominator.
