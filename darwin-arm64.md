## Darwin arm64 · Apple M1 (Virtual) · macos-15 · 3 visible CPUs

Fastest overall: **Lyren 18/27** · Blood 9/27 · Reference 0/27 (Lyren beats Blood 18/27, beats Reference 26/27).

6 timed runs after 1 warm-up(s). Times are median ± MAD in ms. Lower is better. Bold marks the fastest time.

Lyren `c80d55286a34` · Blood 0.0.26 · Apps `8ec2d8f7b468`

Case | Fastest | Lyren | Blood | Reference | Blood / Lyren
--- | --- | ---: | ---: | ---: | ---:
`awk/tsv_sum` | **Lyren** | **10.035 ± 0.145** | 11.413 ± 0.111 | gawk 87.868 ± 0.589 | 1.14×
`awk/csv_errors` | **Lyren** | **13.252 ± 0.089** | 41.220 ± 0.576 | gawk 127.598 ± 1.554 | 3.11×
`diff/unified50k` | **Lyren** | **4.150 ± 0.076** | 4.437 ± 0.150 | diff 8.744 ± 0.228 | 1.07×
`du/tree_sb_1t` | **Blood** | 20.215 ± 0.111 | **10.515 ± 0.261** | du 30.873 ± 4.061 | 0.52×
`du/tree_b_1t` | **Blood** | 20.553 ± 0.541 | **10.588 ± 0.348** | du 32.409 ± 3.324 | 0.52×
`fd/tree_ext` | **Lyren** | **7.999 ± 0.272** | 8.021 ± 0.129 | fd 15.995 ± 0.089 | 1.00×
`fd/tree_match` | **Lyren** | **7.864 ± 0.178** | 8.266 ± 0.168 | fd 15.874 ± 0.043 | 1.05×
`grep/log_count_1t` | **Lyren** | **9.915 ± 0.130** | 10.820 ± 0.193 | rg 12.137 ± 0.055 | 1.09×
`grep/log_regex_1t` | **Lyren** | **20.195 ± 0.389** | 21.808 ± 0.560 | rg 62.137 ± 1.277 | 1.08×
`grep/tree_count_1t` | **Lyren** | **97.001 ± 2.214** | 98.564 ± 2.302 | rg 114.234 ± 4.104 | 1.02×
`hash/sha256_log50m` | **Blood** | 160.312 ± 4.401 | **32.366 ± 1.002** | sha256sum 202.332 ± 2.341 | 0.20×
`hash/sha256_batch` | **Blood** | 363.440 ± 9.538 | **68.672 ± 0.754** | sha256sum 435.943 ± 6.485 | 0.19×
`hash/blake3_log50m` | **Blood** | 43.735 ± 0.384 | **29.118 ± 0.111** | b3sum 38.331 ± 0.487 | 0.67×
`jq/ndjson_levels` | **Lyren** | **20.549 ± 0.383** | 27.177 ± 1.379 | jq 278.747 ± 13.048 | 1.32×
`jq/ndjson_select` | **Lyren** | **22.830 ± 0.929** | 29.760 ± 1.945 | jq 337.959 ± 5.818 | 1.30×
`jq/json_array_select` | **Lyren** | **21.922 ± 0.325** | 24.730 ± 0.687 | jq 285.007 ± 3.526 | 1.13×
`sed/log_sub` | **Lyren** | **18.766 ± 0.423** | 19.362 ± 0.915 | sed 200.675 ± 5.722 | 1.03×
`sed/log_delete` | **Blood** | 20.241 ± 1.287 | **18.367 ± 0.511** | sed 190.274 ± 13.451 | 0.91×
`sed/log_filter` | **Lyren** | **9.204 ± 0.282** | 11.698 ± 0.249 | sed 95.967 ± 1.291 | 1.27×
`sed/log_ere_multi` | **Lyren** | **57.908 ± 0.921** | 83.029 ± 6.462 | sed 567.847 ± 43.518 | 1.43×
`sort/lex_1t` | **Blood** | 63.203 ± 3.064 | **59.115 ± 4.868** | sort 200.809 ± 8.082 | 0.94×
`sort/numeric_1t` | **Lyren** | **13.279 ± 0.305** | 20.724 ± 1.182 | sort 295.539 ± 11.241 | 1.56×
`sort/unique_1t` | **Lyren** | **15.642 ± 3.053** | 23.670 ± 5.409 | sort 161.916 ± 15.795 | 1.51×
`sort/reverse_1t` | **Lyren** | **20.447 ± 1.395** | 24.407 ± 2.854 | sort 181.652 ± 5.123 | 1.19×
`wc/log_lines` | **Blood** | 12.024 ± 2.063 | **9.384 ± 0.542** | wc 23.620 ± 2.838 | 0.78×
`wc/log_chars` | **Blood** | 5.064 ± 0.666 | **4.599 ± 0.918** | wc 7.553 ± 2.352 | 0.91×
`wc/tsv_words` | **Lyren** | **5.740 ± 0.347** | 8.887 ± 1.139 | wc 36.293 ± 3.981 | 1.55×

Ratios above 1 favour the denominator.
