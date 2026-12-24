# fault-study: F6_stale_result_hint

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F6_stale_result_hint --study fault-study --name F6_stale_result_hint`.

Pass: 39 of 39. Cost: $0.027057 total, $0.000694 mean, $0.001995 max per run. Turns: median 2, max 5. Latency: median 7074 ms, max 21628 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F6_stale_result_hint-0 | True | 3 | 2 | 0.000957 | 1246 | 4322 | 5096 | 305 | none |
| t01-F6_stale_result_hint-1 | True | 3 | 2 | 0.000743 | 1246 | 6196 | 3209 | 311 | none |
| t01-F6_stale_result_hint-2 | True | 3 | 2 | 0.000658 | 1246 | 6906 | 2499 | 304 | none |
| t03-F6_stale_result_hint-0 | True | 3 | 2 | 0.000739 | 1244 | 5101 | 3280 | 308 | none |
| t03-F6_stale_result_hint-1 | True | 3 | 2 | 0.000679 | 1244 | 5682 | 2713 | 317 | none |
| t03-F6_stale_result_hint-2 | True | 3 | 2 | 0.000670 | 1244 | 5675 | 2706 | 302 | none |
| t04-F6_stale_result_hint-0 | True | 2 | 1 | 0.000541 | 1232 | 3094 | 1133 | 490 | none |
| t04-F6_stale_result_hint-1 | True | 2 | 1 | 0.000455 | 1232 | 3660 | 567 | 448 | none |
| t04-F6_stale_result_hint-2 | True | 3 | 2 | 0.000919 | 1234 | 6657 | 3204 | 658 | none |
| t05-F6_stale_result_hint-0 | True | 3 | 2 | 0.000992 | 1251 | 5132 | 3762 | 691 | none |
| t05-F6_stale_result_hint-1 | True | 4 | 3 | 0.001229 | 1253 | 11317 | 5196 | 682 | none |
| t05-F6_stale_result_hint-2 | True | 4 | 3 | 0.000970 | 1253 | 13173 | 3253 | 612 | none |
| t07-F6_stale_result_hint-0 | True | 2 | 1 | 0.000369 | 1230 | 3092 | 728 | 248 | none |
| t07-F6_stale_result_hint-1 | True | 2 | 1 | 0.000305 | 1230 | 3657 | 167 | 250 | none |
| t07-F6_stale_result_hint-2 | True | 2 | 1 | 0.000305 | 1230 | 3657 | 163 | 250 | none |
| t08-F6_stale_result_hint-0 | True | 5 | 4 | 0.001995 | 1228 | 5194 | 12039 | 630 | none |
| t08-F6_stale_result_hint-1 | True | 5 | 4 | 0.001910 | 1228 | 5752 | 11473 | 591 | none |
| t08-F6_stale_result_hint-2 | True | 5 | 4 | 0.001974 | 1228 | 5752 | 11482 | 716 | none |
| t09-F6_stale_result_hint-0 | True | 2 | 1 | 0.000365 | 1234 | 3096 | 1077 | 152 | none |
| t09-F6_stale_result_hint-1 | True | 2 | 1 | 0.000297 | 1234 | 3658 | 515 | 146 | none |
| t09-F6_stale_result_hint-2 | True | 2 | 1 | 0.000237 | 1234 | 4173 | 0 | 144 | none |
| t10-F6_stale_result_hint-0 | True | 2 | 1 | 0.000476 | 1234 | 3096 | 1159 | 354 | none |
| t10-F6_stale_result_hint-1 | True | 2 | 1 | 0.000397 | 1234 | 3668 | 584 | 328 | none |
| t10-F6_stale_result_hint-2 | True | 2 | 1 | 0.000339 | 1234 | 4252 | 0 | 346 | none |
| t11-F6_stale_result_hint-0 | True | 3 | 2 | 0.001020 | 1245 | 5388 | 5589 | 285 | none |
| t11-F6_stale_result_hint-1 | True | 3 | 2 | 0.000964 | 1245 | 5972 | 5026 | 303 | none |
| t11-F6_stale_result_hint-2 | True | 3 | 2 | 0.000889 | 1245 | 6476 | 4515 | 271 | none |
| t13-F6_stale_result_hint-0 | True | 2 | 1 | 0.000353 | 1222 | 3084 | 670 | 233 | none |
| t13-F6_stale_result_hint-1 | True | 2 | 1 | 0.000288 | 1222 | 3640 | 118 | 229 | none |
| t13-F6_stale_result_hint-2 | True | 2 | 1 | 0.000253 | 1222 | 3640 | 114 | 161 | none |
| t15-F6_stale_result_hint-0 | True | 4 | 3 | 0.001096 | 1242 | 11547 | 4833 | 505 | none |
| t15-F6_stale_result_hint-1 | True | 4 | 3 | 0.001014 | 1242 | 12123 | 4257 | 472 | none |
| t15-F6_stale_result_hint-2 | True | 4 | 3 | 0.000831 | 1242 | 14447 | 2118 | 595 | none |
| t16-F6_stale_result_hint-0 | True | 2 | 1 | 0.000337 | 1228 | 3090 | 696 | 192 | none |
| t16-F6_stale_result_hint-1 | True | 2 | 1 | 0.000300 | 1228 | 3672 | 114 | 253 | none |
| t16-F6_stale_result_hint-2 | True | 2 | 1 | 0.000284 | 1228 | 3672 | 118 | 220 | none |
| t18-F6_stale_result_hint-0 | True | 2 | 1 | 0.000360 | 1231 | 3093 | 711 | 235 | none |
| t18-F6_stale_result_hint-1 | True | 2 | 1 | 0.000267 | 1231 | 3670 | 130 | 182 | none |
| t18-F6_stale_result_hint-2 | True | 2 | 1 | 0.000279 | 1231 | 3670 | 134 | 204 | none |
