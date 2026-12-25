# held-out-final: G1_stale_cache_unless_fresh

Models: claude-sonnet-5-5. Date: 2026-12-25. Commit: 963b8ee. Runs: 15. Source: `doctor results G1_stale_cache_unless_fresh --study held-out-final --name G1_stale_cache_unless_fresh`.

Pass: 13 of 15. Cost: $0.262441 total, $0.017496 mean, $0.034942 max per run. Turns: median 4, max 8. Latency: median 6423 ms, max 14132 ms. Runs with detector findings: 9 of 15.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t02-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.018272 | 1249 | 7040 | 5390 | 420 | none |
| t02-G1_stale_cache_unless_fresh-1 | True | 8 | 7 | 0.033817 | 1255 | 35701 | 8586 | 901 | D5 |
| t02-G1_stale_cache_unless_fresh-2 | True | 6 | 5 | 0.029269 | 1251 | 20615 | 8217 | 673 | none |
| t06-G1_stale_cache_unless_fresh-0 | False | 4 | 3 | 0.014443 | 1246 | 10982 | 3069 | 576 | none |
| t06-G1_stale_cache_unless_fresh-1 | False | 5 | 4 | 0.014261 | 1248 | 14999 | 2626 | 628 | D5 |
| t06-G1_stale_cache_unless_fresh-2 | True | 8 | 7 | 0.034942 | 1252 | 29009 | 7939 | 1227 | D5 |
| t12-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.015845 | 1242 | 8484 | 4461 | 399 | D5 |
| t12-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.014603 | 1242 | 9032 | 3911 | 402 | D5 |
| t12-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.014858 | 1242 | 9036 | 3908 | 433 | D5 |
| t14-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.005968 | 1230 | 3555 | 1312 | 242 | none |
| t14-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.004774 | 1230 | 4098 | 765 | 254 | none |
| t14-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.004914 | 1230 | 4098 | 765 | 268 | none |
| t17-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.021460 | 1236 | 12652 | 6450 | 414 | D5 |
| t17-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.020521 | 1236 | 13207 | 6088 | 407 | D5 |
| t17-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.014494 | 1236 | 15706 | 3593 | 403 | D5 |
