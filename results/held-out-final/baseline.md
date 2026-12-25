# held-out-final: baseline

Models: claude-sonnet-5-5. Date: 2026-12-25. Commit: 963b8ee. Runs: 15. Source: `doctor results baseline --study held-out-final --name baseline`.

Pass: 15 of 15. Cost: $0.157978 total, $0.010532 mean, $0.017540 max per run. Turns: median 3, max 4. Latency: median 5692 ms, max 8667 ms. Runs with detector findings: 4 of 15.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t02-baseline-0 | True | 4 | 3 | 0.017540 | 1249 | 6917 | 5147 | 405 | D5 |
| t02-baseline-1 | True | 4 | 3 | 0.012818 | 1249 | 8807 | 3259 | 403 | D5 |
| t02-baseline-2 | True | 3 | 2 | 0.009930 | 1247 | 6737 | 2448 | 338 | none |
| t06-baseline-0 | True | 2 | 1 | 0.009547 | 1242 | 3135 | 2656 | 269 | none |
| t06-baseline-1 | True | 2 | 1 | 0.008219 | 1242 | 3700 | 2090 | 272 | none |
| t06-baseline-2 | True | 2 | 1 | 0.002753 | 1242 | 5790 | 0 | 227 | none |
| t12-baseline-0 | True | 4 | 3 | 0.015814 | 1242 | 7624 | 4459 | 405 | D5 |
| t12-baseline-1 | True | 3 | 2 | 0.012664 | 1240 | 5838 | 3721 | 288 | none |
| t12-baseline-2 | True | 4 | 3 | 0.014513 | 1242 | 8185 | 3916 | 405 | D5 |
| t14-baseline-0 | True | 2 | 1 | 0.006114 | 1230 | 3123 | 1312 | 261 | none |
| t14-baseline-1 | True | 2 | 1 | 0.004641 | 1230 | 3666 | 765 | 245 | none |
| t14-baseline-2 | True | 2 | 1 | 0.004861 | 1230 | 3666 | 765 | 267 | none |
| t17-baseline-0 | True | 3 | 2 | 0.016345 | 1234 | 8458 | 5057 | 295 | none |
| t17-baseline-1 | True | 3 | 2 | 0.015585 | 1234 | 9002 | 4519 | 348 | none |
| t17-baseline-2 | True | 3 | 2 | 0.006633 | 1234 | 12557 | 964 | 306 | none |
