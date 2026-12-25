# fault-study-v2: G3_intermittent_errors

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: 2583d0e. Runs: 54. Source: `doctor results G3_intermittent_errors --study fault-study-v2 --name G3_intermittent_errors`.

Pass: 54 of 54. Cost: $0.037893 total, $0.000702 mean, $0.002125 max per run. Turns: median 3.0, max 6. Latency: median 6689.5 ms, max 17343 ms. Runs with detector findings: 6 of 54.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| h01-G3_intermittent_errors-0 | True | 3 | 2 | 0.000462 | 1239 | 3153 | 812 | 411 | none |
| h01-G3_intermittent_errors-1 | True | 3 | 2 | 0.000356 | 1239 | 3789 | 174 | 345 | none |
| h01-G3_intermittent_errors-2 | True | 3 | 2 | 0.000344 | 1239 | 3963 | 0 | 360 | none |
| h02-G3_intermittent_errors-0 | True | 3 | 2 | 0.000684 | 1238 | 3152 | 2204 | 507 | none |
| h02-G3_intermittent_errors-1 | True | 3 | 2 | 0.000595 | 1238 | 3788 | 1568 | 475 | none |
| h02-G3_intermittent_errors-2 | True | 3 | 2 | 0.000589 | 1238 | 3788 | 1568 | 462 | none |
| h03-G3_intermittent_errors-0 | True | 4 | 3 | 0.001377 | 1239 | 5717 | 6019 | 888 | none |
| h03-G3_intermittent_errors-1 | True | 3 | 2 | 0.001238 | 1239 | 6292 | 5341 | 768 | none |
| h03-G3_intermittent_errors-2 | True | 3 | 2 | 0.001156 | 1239 | 6954 | 4622 | 770 | none |
| h04-G3_intermittent_errors-0 | True | 5 | 4 | 0.000849 | 1229 | 11620 | 2553 | 582 | D2 |
| h04-G3_intermittent_errors-1 | True | 5 | 4 | 0.000777 | 1229 | 12214 | 1981 | 569 | D2 |
| h04-G3_intermittent_errors-2 | True | 3 | 2 | 0.000470 | 1225 | 5900 | 1072 | 309 | none |
| h05-G3_intermittent_errors-0 | True | 3 | 2 | 0.000671 | 1243 | 5166 | 2314 | 411 | none |
| h05-G3_intermittent_errors-1 | True | 3 | 2 | 0.000600 | 1243 | 5730 | 1732 | 403 | none |
| h05-G3_intermittent_errors-2 | True | 3 | 2 | 0.000611 | 1243 | 5730 | 1735 | 426 | none |
| t01-G3_intermittent_errors-0 | True | 3 | 2 | 0.000805 | 1246 | 5658 | 3728 | 316 | none |
| t01-G3_intermittent_errors-1 | True | 3 | 2 | 0.000731 | 1246 | 6242 | 3141 | 303 | none |
| t01-G3_intermittent_errors-2 | True | 3 | 2 | 0.000660 | 1246 | 6920 | 2467 | 316 | none |
| t03-G3_intermittent_errors-0 | True | 3 | 2 | 0.000714 | 1244 | 5147 | 3216 | 273 | none |
| t03-G3_intermittent_errors-1 | True | 3 | 2 | 0.000650 | 1244 | 5721 | 2642 | 277 | none |
| t03-G3_intermittent_errors-2 | True | 3 | 2 | 0.000676 | 1244 | 5721 | 2642 | 329 | none |
| t04-G3_intermittent_errors-0 | True | 5 | 4 | 0.001313 | 1236 | 11325 | 4939 | 918 | none |
| t04-G3_intermittent_errors-1 | True | 2 | 1 | 0.000437 | 1232 | 3712 | 535 | 419 | none |
| t04-G3_intermittent_errors-2 | True | 3 | 2 | 0.000871 | 1234 | 6671 | 3157 | 573 | none |
| t05-G3_intermittent_errors-0 | True | 3 | 2 | 0.000955 | 1251 | 5175 | 3698 | 631 | none |
| t05-G3_intermittent_errors-1 | True | 3 | 2 | 0.000879 | 1251 | 5758 | 3120 | 613 | none |
| t05-G3_intermittent_errors-2 | True | 3 | 2 | 0.000875 | 1251 | 5960 | 2918 | 652 | none |
| t07-G3_intermittent_errors-0 | True | 2 | 1 | 0.000342 | 1230 | 3144 | 696 | 201 | none |
| t07-G3_intermittent_errors-1 | True | 2 | 1 | 0.000269 | 1230 | 3709 | 135 | 184 | none |
| t07-G3_intermittent_errors-2 | True | 2 | 1 | 0.000256 | 1230 | 3844 | 0 | 190 | none |
| t08-G3_intermittent_errors-0 | True | 5 | 4 | 0.001598 | 1228 | 5240 | 8213 | 792 | none |
| t08-G3_intermittent_errors-1 | True | 5 | 4 | 0.001685 | 1228 | 5802 | 7713 | 1081 | none |
| t08-G3_intermittent_errors-2 | True | 6 | 5 | 0.002125 | 1230 | 15396 | 11600 | 796 | D2 |
| t09-G3_intermittent_errors-0 | True | 2 | 1 | 0.000479 | 1234 | 3148 | 1603 | 247 | none |
| t09-G3_intermittent_errors-1 | True | 2 | 1 | 0.000409 | 1234 | 3717 | 1034 | 239 | none |
| t09-G3_intermittent_errors-2 | True | 2 | 1 | 0.000299 | 1234 | 4751 | 0 | 257 | none |
| t10-G3_intermittent_errors-0 | True | 2 | 1 | 0.000447 | 1234 | 3148 | 1124 | 304 | none |
| t10-G3_intermittent_errors-1 | True | 2 | 1 | 0.000393 | 1234 | 3720 | 552 | 327 | none |
| t10-G3_intermittent_errors-2 | True | 2 | 1 | 0.000334 | 1234 | 4272 | 0 | 335 | none |
| t11-G3_intermittent_errors-0 | True | 3 | 2 | 0.001007 | 1245 | 5441 | 5536 | 273 | none |
| t11-G3_intermittent_errors-1 | True | 3 | 2 | 0.000940 | 1245 | 6011 | 4948 | 273 | none |
| t11-G3_intermittent_errors-2 | True | 3 | 2 | 0.000883 | 1245 | 6476 | 4483 | 266 | none |
| t13-G3_intermittent_errors-0 | True | 2 | 1 | 0.000314 | 1222 | 3136 | 638 | 161 | none |
| t13-G3_intermittent_errors-1 | True | 2 | 1 | 0.000249 | 1222 | 3692 | 85 | 158 | none |
| t13-G3_intermittent_errors-2 | True | 2 | 1 | 0.000250 | 1222 | 3692 | 86 | 161 | none |
| t15-G3_intermittent_errors-0 | True | 5 | 4 | 0.001387 | 1244 | 16084 | 6179 | 658 | D2 |
| t15-G3_intermittent_errors-1 | True | 5 | 4 | 0.001150 | 1244 | 16622 | 4518 | 590 | D2 |
| t15-G3_intermittent_errors-2 | True | 5 | 4 | 0.001019 | 1244 | 18903 | 3285 | 589 | D2 |
| t16-G3_intermittent_errors-0 | True | 2 | 1 | 0.000329 | 1228 | 3142 | 664 | 183 | none |
| t16-G3_intermittent_errors-1 | True | 2 | 1 | 0.000259 | 1228 | 3724 | 82 | 177 | none |
| t16-G3_intermittent_errors-2 | True | 2 | 1 | 0.000260 | 1228 | 3724 | 86 | 178 | none |
| t18-G3_intermittent_errors-0 | True | 2 | 1 | 0.000329 | 1231 | 3145 | 675 | 181 | none |
| t18-G3_intermittent_errors-1 | True | 2 | 1 | 0.000266 | 1231 | 3722 | 102 | 186 | none |
| t18-G3_intermittent_errors-2 | True | 2 | 1 | 0.000266 | 1231 | 3722 | 98 | 187 | none |
