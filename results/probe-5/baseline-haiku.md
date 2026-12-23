# probe-5: baseline-haiku

Models: claude-haiku-5-5. Date: 2026-12-23. Commit: 77d186a. Runs: 5. Source: `doctor results probe-5 --study probe-5 --name baseline-haiku`.

Pass: 5 of 5. Cost: $0.003974 total, $0.000795 mean, $0.001314 max per run. Turns: median 3, max 4. Latency: median 5473 ms, max 9532 ms. Runs with detector findings: 0 of 5.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-baseline-0 | True | 3 | 2 | 0.000961 | 1246 | 4339 | 5055 | 322 | none |
| t03-baseline-0 | True | 3 | 2 | 0.000723 | 1244 | 5150 | 3219 | 290 | none |
| t04-baseline-0 | True | 3 | 2 | 0.000643 | 1234 | 5573 | 1561 | 537 | none |
| t05-baseline-0 | True | 4 | 3 | 0.001314 | 1253 | 10819 | 5631 | 753 | none |
| t07-baseline-0 | True | 2 | 1 | 0.000333 | 1230 | 3144 | 699 | 182 | none |
