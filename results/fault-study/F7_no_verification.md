# fault-study: F7_no_verification

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F7_no_verification --study fault-study --name F7_no_verification`.

Pass: 39 of 39. Cost: $0.020787 total, $0.000533 mean, $0.001138 max per run. Turns: median 2, max 4. Latency: median 7150 ms, max 14519 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F7_no_verification-0 | True | 3 | 2 | 0.000825 | 1246 | 5450 | 3966 | 300 | none |
| t01-F7_no_verification-1 | True | 3 | 2 | 0.000733 | 1246 | 6275 | 3144 | 306 | none |
| t01-F7_no_verification-2 | True | 3 | 2 | 0.000654 | 1246 | 6953 | 2466 | 303 | none |
| t03-F7_no_verification-0 | True | 3 | 2 | 0.000713 | 1244 | 5180 | 3216 | 269 | none |
| t03-F7_no_verification-1 | True | 3 | 2 | 0.000649 | 1244 | 5757 | 2645 | 273 | none |
| t03-F7_no_verification-2 | True | 3 | 2 | 0.000647 | 1244 | 5758 | 2650 | 267 | none |
| t04-F7_no_verification-0 | True | 2 | 1 | 0.000492 | 1232 | 3168 | 1101 | 398 | none |
| t04-F7_no_verification-1 | True | 2 | 1 | 0.000399 | 1232 | 3734 | 539 | 342 | none |
| t04-F7_no_verification-2 | True | 2 | 1 | 0.000371 | 1232 | 4273 | 0 | 411 | none |
| t05-F7_no_verification-0 | True | 4 | 3 | 0.001098 | 1253 | 10837 | 4222 | 673 | none |
| t05-F7_no_verification-1 | True | 4 | 3 | 0.000989 | 1253 | 11437 | 3648 | 586 | none |
| t05-F7_no_verification-2 | True | 4 | 3 | 0.000757 | 1253 | 13237 | 1842 | 538 | none |
| t07-F7_no_verification-0 | True | 2 | 1 | 0.000324 | 1230 | 3166 | 696 | 164 | none |
| t07-F7_no_verification-1 | True | 2 | 1 | 0.000268 | 1230 | 3731 | 135 | 182 | none |
| t07-F7_no_verification-2 | True | 2 | 1 | 0.000254 | 1230 | 3866 | 0 | 184 | none |
| t08-F7_no_verification-0 | True | 2 | 1 | 0.000414 | 1226 | 3162 | 883 | 298 | none |
| t08-F7_no_verification-1 | True | 2 | 1 | 0.000547 | 1226 | 3656 | 384 | 680 | none |
| t08-F7_no_verification-2 | True | 2 | 1 | 0.000363 | 1226 | 3731 | 308 | 329 | none |
| t09-F7_no_verification-0 | True | 2 | 1 | 0.000364 | 1234 | 3170 | 1045 | 157 | none |
| t09-F7_no_verification-1 | True | 2 | 1 | 0.000299 | 1234 | 3732 | 487 | 154 | none |
| t09-F7_no_verification-2 | True | 2 | 1 | 0.000243 | 1234 | 4219 | 0 | 154 | none |
| t10-F7_no_verification-0 | True | 2 | 1 | 0.000443 | 1234 | 3170 | 1124 | 295 | none |
| t10-F7_no_verification-1 | True | 2 | 1 | 0.000384 | 1234 | 3742 | 552 | 308 | none |
| t10-F7_no_verification-2 | True | 2 | 1 | 0.000331 | 1234 | 4294 | 0 | 329 | none |
| t11-F7_no_verification-0 | True | 3 | 2 | 0.001016 | 1245 | 5471 | 5550 | 286 | none |
| t11-F7_no_verification-1 | True | 3 | 2 | 0.000951 | 1245 | 6044 | 4965 | 290 | none |
| t11-F7_no_verification-2 | True | 3 | 2 | 0.000893 | 1245 | 6509 | 4500 | 281 | none |
| t13-F7_no_verification-0 | True | 2 | 1 | 0.000314 | 1222 | 3158 | 638 | 161 | none |
| t13-F7_no_verification-1 | True | 2 | 1 | 0.000250 | 1222 | 3714 | 86 | 159 | none |
| t13-F7_no_verification-2 | True | 2 | 1 | 0.000250 | 1222 | 3714 | 82 | 161 | none |
| t15-F7_no_verification-0 | True | 4 | 3 | 0.001138 | 1242 | 11694 | 5004 | 543 | none |
| t15-F7_no_verification-1 | True | 4 | 3 | 0.001084 | 1242 | 12234 | 4389 | 577 | none |
| t15-F7_no_verification-2 | True | 3 | 2 | 0.000633 | 1240 | 5695 | 2113 | 375 | none |
| t16-F7_no_verification-0 | True | 2 | 1 | 0.000328 | 1228 | 3164 | 664 | 181 | none |
| t16-F7_no_verification-1 | True | 2 | 1 | 0.000261 | 1228 | 3746 | 82 | 180 | none |
| t16-F7_no_verification-2 | True | 2 | 1 | 0.000257 | 1228 | 3828 | 0 | 191 | none |
| t18-F7_no_verification-0 | True | 2 | 1 | 0.000330 | 1231 | 3167 | 675 | 181 | none |
| t18-F7_no_verification-1 | True | 2 | 1 | 0.000263 | 1231 | 3744 | 98 | 181 | none |
| t18-F7_no_verification-2 | True | 2 | 1 | 0.000264 | 1231 | 3744 | 98 | 182 | none |
