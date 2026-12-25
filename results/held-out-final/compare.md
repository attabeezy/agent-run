# Compare: G1_stale_cache_unless_fresh vs G1R_fresh_guidance

Runs: 15 vs 15. Configs: G1_stale_cache_unless_fresh vs G1R_fresh_guidance.

| metric | G1_stale_cache_unless_fresh | G1R_fresh_guidance |
| --- | --- | --- |
| pass | 13 of 15 (87%) | 15 of 15 (100%) |
| turns median / max | 4 / 8 | 3 / 3 |
| cost total | $0.262441 | $0.170420 |
| cost mean / max per run | $0.017496 / $0.034942 | $0.011361 / $0.017296 |
| latency median / max (ms) | 6423 / 14132 | 6130 / 7306 |
| input_tokens | 18,625 | 18,581 |
| cache_creation_input_tokens | 67,080 | 45,087 |
| cache_read_input_tokens | 198,214 | 97,581 |
| output_tokens | 7,647 | 4,963 |
| findings D5 | 9 | 0 |

Gains: t06. Regressions: none.

| task | G1_stale_cache_unless_fresh pass | G1R_fresh_guidance pass | change |
| --- | --- | --- | --- |
| t02 | 3 of 3 | 3 of 3 | same |
| t06 | 1 of 3 | 3 of 3 | gain |
| t12 | 3 of 3 | 3 of 3 | same |
| t14 | 3 of 3 | 3 of 3 | same |
| t17 | 3 of 3 | 3 of 3 | same |

Findings rows count detector findings across all runs in the arm.
