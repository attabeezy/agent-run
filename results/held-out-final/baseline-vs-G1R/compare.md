# Compare: baseline vs G1R_fresh_guidance

Runs: 15 vs 15. Configs: baseline vs G1R_fresh_guidance.

| metric | baseline | G1R_fresh_guidance |
| --- | --- | --- |
| pass | 15 of 15 (100%) | 15 of 15 (100%) |
| turns median / max | 3 / 4 | 3 / 3 |
| cost total | $0.157978 | $0.170420 |
| cost mean / max per run | $0.010532 / $0.017540 | $0.011361 / $0.017296 |
| latency median / max (ms) | 5692 / 8667 | 6130 / 7306 |
| input_tokens | 18,587 | 18,581 |
| cache_creation_input_tokens | 41,078 | 45,087 |
| cache_read_input_tokens | 97,205 | 97,581 |
| output_tokens | 4,734 | 4,963 |
| findings D5 | 4 | 0 |

Gains: none. Regressions: none.

| task | baseline pass | G1R_fresh_guidance pass | change |
| --- | --- | --- | --- |
| t02 | 3 of 3 | 3 of 3 | same |
| t06 | 3 of 3 | 3 of 3 | same |
| t12 | 3 of 3 | 3 of 3 | same |
| t14 | 3 of 3 | 3 of 3 | same |
| t17 | 3 of 3 | 3 of 3 | same |

Findings rows count detector findings across all runs in the arm.
