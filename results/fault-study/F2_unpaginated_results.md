# fault-study: F2_unpaginated_results

Models: claude-haiku-5-5. Date: 2026-12-23. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F2_unpaginated_results --study fault-study --name F2_unpaginated_results`.

Pass: 39 of 39. Cost: $0.032148 total, $0.000824 mean, $0.003230 max per run. Turns: median 3, max 7. Latency: median 7042 ms, max 18863 ms. Runs with detector findings: 3 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F2_unpaginated_results-0 | True | 3 | 2 | 0.000951 | 1246 | 4339 | 5056 | 303 | none |
| t01-F2_unpaginated_results-1 | True | 3 | 2 | 0.000739 | 1246 | 6242 | 3141 | 318 | none |
| t01-F2_unpaginated_results-2 | True | 3 | 2 | 0.000736 | 1246 | 6242 | 3141 | 313 | none |
| t03-F2_unpaginated_results-0 | True | 3 | 2 | 0.000723 | 1244 | 5147 | 3216 | 290 | none |
| t03-F2_unpaginated_results-1 | True | 3 | 2 | 0.000654 | 1244 | 5725 | 2650 | 282 | none |
| t03-F2_unpaginated_results-2 | True | 3 | 2 | 0.000643 | 1244 | 5908 | 2466 | 302 | none |
| t04-F2_unpaginated_results-0 | True | 2 | 1 | 0.000487 | 1232 | 3146 | 1101 | 389 | none |
| t04-F2_unpaginated_results-1 | True | 3 | 2 | 0.000570 | 1234 | 6136 | 1039 | 510 | none |
| t04-F2_unpaginated_results-2 | True | 3 | 2 | 0.000503 | 1234 | 6671 | 514 | 497 | none |
| t05-F2_unpaginated_results-0 | True | 3 | 2 | 0.001905 | 1251 | 12329 | 10853 | 600 | none |
| t05-F2_unpaginated_results-1 | True | 3 | 2 | 0.001825 | 1251 | 12918 | 10271 | 573 | none |
| t05-F2_unpaginated_results-2 | True | 3 | 2 | 0.000934 | 1251 | 20268 | 2916 | 483 | none |
| t07-F2_unpaginated_results-0 | True | 2 | 1 | 0.000332 | 1230 | 3144 | 696 | 181 | none |
| t07-F2_unpaginated_results-1 | True | 2 | 1 | 0.000272 | 1230 | 3709 | 135 | 190 | none |
| t07-F2_unpaginated_results-2 | True | 2 | 1 | 0.000270 | 1230 | 3844 | 0 | 217 | none |
| t08-F2_unpaginated_results-0 | True | 7 | 6 | 0.003230 | 1232 | 41180 | 17470 | 1023 | D3 |
| t08-F2_unpaginated_results-1 | True | 7 | 6 | 0.003143 | 1232 | 41692 | 16879 | 986 | D3 |
| t08-F2_unpaginated_results-2 | True | 7 | 6 | 0.003107 | 1232 | 41705 | 16886 | 912 | D3 |
| t09-F2_unpaginated_results-0 | True | 2 | 1 | 0.000478 | 1234 | 3148 | 1603 | 246 | none |
| t09-F2_unpaginated_results-1 | True | 2 | 1 | 0.000407 | 1234 | 3717 | 1034 | 234 | none |
| t09-F2_unpaginated_results-2 | True | 2 | 1 | 0.000252 | 1234 | 4751 | 0 | 163 | none |
| t10-F2_unpaginated_results-0 | True | 2 | 1 | 0.000461 | 1234 | 3148 | 1124 | 332 | none |
| t10-F2_unpaginated_results-1 | True | 2 | 1 | 0.000390 | 1234 | 3720 | 552 | 321 | none |
| t10-F2_unpaginated_results-2 | True | 2 | 1 | 0.000325 | 1234 | 4272 | 0 | 318 | none |
| t11-F2_unpaginated_results-0 | True | 3 | 2 | 0.001122 | 1245 | 5438 | 6370 | 294 | none |
| t11-F2_unpaginated_results-1 | True | 3 | 2 | 0.001055 | 1245 | 6011 | 5782 | 296 | none |
| t11-F2_unpaginated_results-2 | True | 3 | 2 | 0.001005 | 1245 | 6476 | 5317 | 303 | none |
| t13-F2_unpaginated_results-0 | True | 2 | 1 | 0.000315 | 1222 | 3136 | 638 | 164 | none |
| t13-F2_unpaginated_results-1 | True | 2 | 1 | 0.000252 | 1222 | 3692 | 82 | 165 | none |
| t13-F2_unpaginated_results-2 | True | 2 | 1 | 0.000250 | 1222 | 3692 | 86 | 160 | none |
| t15-F2_unpaginated_results-0 | True | 4 | 3 | 0.001007 | 1242 | 8341 | 4376 | 505 | none |
| t15-F2_unpaginated_results-1 | True | 4 | 3 | 0.001025 | 1242 | 9014 | 3916 | 642 | none |
| t15-F2_unpaginated_results-2 | True | 4 | 3 | 0.001013 | 1242 | 9007 | 3902 | 621 | none |
| t16-F2_unpaginated_results-0 | True | 2 | 1 | 0.000329 | 1228 | 3142 | 667 | 182 | none |
| t16-F2_unpaginated_results-1 | True | 2 | 1 | 0.000269 | 1228 | 3724 | 82 | 197 | none |
| t16-F2_unpaginated_results-2 | True | 2 | 1 | 0.000269 | 1228 | 3724 | 86 | 197 | none |
| t18-F2_unpaginated_results-0 | True | 2 | 1 | 0.000344 | 1231 | 3145 | 701 | 203 | none |
| t18-F2_unpaginated_results-1 | True | 2 | 1 | 0.000284 | 1231 | 3744 | 98 | 222 | none |
| t18-F2_unpaginated_results-2 | True | 2 | 1 | 0.000273 | 1231 | 3842 | 0 | 223 | none |
