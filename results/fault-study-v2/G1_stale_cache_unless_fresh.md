# fault-study-v2: G1_stale_cache_unless_fresh

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: 2eea674. Runs: 54. Source: `doctor results G1_stale_cache_unless_fresh --study fault-study-v2 --name G1_stale_cache_unless_fresh`.

Pass: 46 of 54. Cost: $0.054411 total, $0.001008 mean, $0.002883 max per run. Turns: median 3.5, max 9. Latency: median 7309.0 ms, max 18567 ms. Runs with detector findings: 8 of 54.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| h01-G1_stale_cache_unless_fresh-0 | True | 3 | 2 | 0.000470 | 1239 | 3585 | 915 | 392 | none |
| h01-G1_stale_cache_unless_fresh-1 | True | 3 | 2 | 0.000394 | 1239 | 4092 | 308 | 382 | none |
| h01-G1_stale_cache_unless_fresh-2 | True | 3 | 2 | 0.000396 | 1239 | 4221 | 176 | 416 | none |
| h02-G1_stale_cache_unless_fresh-0 | True | 3 | 2 | 0.000697 | 1238 | 3584 | 2208 | 522 | none |
| h02-G1_stale_cache_unless_fresh-1 | True | 3 | 2 | 0.000599 | 1238 | 4220 | 1568 | 474 | none |
| h02-G1_stale_cache_unless_fresh-2 | True | 3 | 2 | 0.000639 | 1238 | 4220 | 1568 | 555 | none |
| h03-G1_stale_cache_unless_fresh-0 | False | 3 | 2 | 0.000873 | 1239 | 5944 | 3647 | 467 | D9 |
| h03-G1_stale_cache_unless_fresh-1 | False | 3 | 2 | 0.000806 | 1239 | 6522 | 3072 | 466 | D9 |
| h03-G1_stale_cache_unless_fresh-2 | False | 3 | 2 | 0.000768 | 1239 | 6854 | 2740 | 466 | D9 |
| h04-G1_stale_cache_unless_fresh-0 | False | 4 | 3 | 0.000663 | 1227 | 8644 | 1808 | 455 | D9 |
| h04-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.000733 | 1227 | 9712 | 1951 | 539 | none |
| h04-G1_stale_cache_unless_fresh-2 | False | 4 | 3 | 0.000593 | 1227 | 9224 | 1220 | 451 | D9 |
| h05-G1_stale_cache_unless_fresh-0 | True | 6 | 5 | 0.001894 | 1249 | 22865 | 8575 | 938 | none |
| h05-G1_stale_cache_unless_fresh-1 | True | 5 | 4 | 0.001304 | 1247 | 14940 | 4813 | 857 | none |
| h05-G1_stale_cache_unless_fresh-2 | True | 6 | 5 | 0.001897 | 1249 | 23428 | 8114 | 1048 | none |
| t01-G1_stale_cache_unless_fresh-0 | True | 6 | 5 | 0.001626 | 1252 | 15786 | 7161 | 896 | none |
| t01-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.000860 | 1248 | 9297 | 3364 | 443 | none |
| t01-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.000847 | 1248 | 9377 | 3276 | 438 | none |
| t03-G1_stale_cache_unless_fresh-0 | True | 9 | 8 | 0.002829 | 1254 | 39920 | 14491 | 987 | none |
| t03-G1_stale_cache_unless_fresh-1 | True | 8 | 7 | 0.002367 | 1252 | 27062 | 12227 | 885 | none |
| t03-G1_stale_cache_unless_fresh-2 | True | 7 | 6 | 0.001318 | 1252 | 21013 | 4984 | 720 | none |
| t04-G1_stale_cache_unless_fresh-0 | False | 3 | 2 | 0.000763 | 1234 | 6134 | 3570 | 264 | D9 |
| t04-G1_stale_cache_unless_fresh-1 | False | 3 | 2 | 0.000710 | 1234 | 6700 | 3000 | 289 | D9 |
| t04-G1_stale_cache_unless_fresh-2 | False | 3 | 2 | 0.000645 | 1234 | 7239 | 2461 | 284 | D9 |
| t05-G1_stale_cache_unless_fresh-0 | True | 5 | 4 | 0.001494 | 1255 | 14724 | 6260 | 877 | none |
| t05-G1_stale_cache_unless_fresh-1 | True | 6 | 5 | 0.002140 | 1257 | 30977 | 9917 | 930 | none |
| t05-G1_stale_cache_unless_fresh-2 | True | 6 | 5 | 0.002303 | 1257 | 31404 | 10557 | 1088 | none |
| t07-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000328 | 1230 | 3576 | 696 | 164 | none |
| t07-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000274 | 1230 | 4141 | 138 | 184 | none |
| t07-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000248 | 1230 | 4279 | 0 | 164 | none |
| t08-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.001431 | 1228 | 5839 | 7990 | 502 | none |
| t08-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.001337 | 1228 | 6393 | 7430 | 444 | none |
| t08-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.001365 | 1228 | 6397 | 7429 | 500 | none |
| t09-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.000646 | 1238 | 8683 | 2027 | 364 | none |
| t09-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.000585 | 1238 | 9368 | 1451 | 373 | none |
| t09-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.000551 | 1238 | 9597 | 1108 | 385 | none |
| t10-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000411 | 1234 | 3580 | 814 | 300 | none |
| t10-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000348 | 1234 | 4152 | 242 | 306 | none |
| t10-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000316 | 1234 | 4394 | 0 | 298 | none |
| t11-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.001146 | 1247 | 8466 | 5759 | 433 | none |
| t11-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.001475 | 1247 | 15081 | 7164 | 607 | none |
| t11-G1_stale_cache_unless_fresh-2 | True | 6 | 5 | 0.002618 | 1249 | 27488 | 14411 | 834 | none |
| t13-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000318 | 1222 | 3568 | 638 | 161 | none |
| t13-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000254 | 1222 | 4124 | 86 | 159 | none |
| t13-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000243 | 1222 | 4210 | 0 | 158 | none |
| t15-G1_stale_cache_unless_fresh-0 | True | 7 | 6 | 0.002148 | 1246 | 30592 | 10334 | 851 | none |
| t15-G1_stale_cache_unless_fresh-1 | True | 8 | 7 | 0.002883 | 1248 | 48282 | 13916 | 1071 | none |
| t15-G1_stale_cache_unless_fresh-2 | True | 8 | 7 | 0.002724 | 1248 | 51219 | 12594 | 1025 | none |
| t16-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000332 | 1228 | 3574 | 664 | 181 | none |
| t16-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000264 | 1228 | 4156 | 86 | 177 | none |
| t16-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000264 | 1228 | 4156 | 86 | 178 | none |
| t18-G1_stale_cache_unless_fresh-0 | True | 3 | 2 | 0.000475 | 1233 | 5783 | 865 | 371 | none |
| t18-G1_stale_cache_unless_fresh-1 | True | 3 | 2 | 0.000393 | 1233 | 6360 | 288 | 341 | none |
| t18-G1_stale_cache_unless_fresh-2 | True | 3 | 2 | 0.000405 | 1233 | 6360 | 288 | 364 | none |
