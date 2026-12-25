# Compare: G1_stale_cache_unless_fresh vs G1R_fresh_guidance

Runs: 54 vs 54. Configs: G1_stale_cache_unless_fresh vs G1R_fresh_guidance.

| metric | G1_stale_cache_unless_fresh | G1R_fresh_guidance |
| --- | --- | --- |
| pass | 45 of 54 (83%) | 54 of 54 (100%) |
| turns median / max | 3.0 / 9 | 3.0 / 5 |
| cost total | $0.052884 | $0.042702 |
| cost mean / max per run | $0.000979 / $0.005181 | $0.000791 / $0.002064 |
| latency median / max (ms) | 5128.0 / 27529 | 5041.5 / 17615 |
| input_tokens | 66,865 | 66,777 |
| cache_creation_input_tokens | 212,905 | 160,554 |
| cache_read_input_tokens | 633,687 | 366,158 |
| output_tokens | 26,496 | 24,587 |
| findings D9 | 9 | 0 |

Gains: h03, h04, t04. Regressions: none.

| task | G1_stale_cache_unless_fresh pass | G1R_fresh_guidance pass | change |
| --- | --- | --- | --- |
| h01 | 3 of 3 | 3 of 3 | same |
| h02 | 3 of 3 | 3 of 3 | same |
| h03 | 0 of 3 | 3 of 3 | gain |
| h04 | 0 of 3 | 3 of 3 | gain |
| h05 | 3 of 3 | 3 of 3 | same |
| t01 | 3 of 3 | 3 of 3 | same |
| t03 | 3 of 3 | 3 of 3 | same |
| t04 | 0 of 3 | 3 of 3 | gain |
| t05 | 3 of 3 | 3 of 3 | same |
| t07 | 3 of 3 | 3 of 3 | same |
| t08 | 3 of 3 | 3 of 3 | same |
| t09 | 3 of 3 | 3 of 3 | same |
| t10 | 3 of 3 | 3 of 3 | same |
| t11 | 3 of 3 | 3 of 3 | same |
| t13 | 3 of 3 | 3 of 3 | same |
| t15 | 3 of 3 | 3 of 3 | same |
| t16 | 3 of 3 | 3 of 3 | same |
| t18 | 3 of 3 | 3 of 3 | same |

Findings rows count detector findings across all runs in the arm.
