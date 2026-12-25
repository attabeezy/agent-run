# fault-study-v2: G4_related_files_no_stop

Models: claude-haiku-5-5. Date: 2026-12-25. Commit: c9c289e. Runs: 54. Source: `doctor results G4_related_files_no_stop --study fault-study-v2 --name G4_related_files_no_stop`.

Pass: 54 of 54. Cost: $0.041341 total, $0.000766 mean, $0.002043 max per run. Turns: median 3.0, max 5. Latency: median 4642.5 ms, max 7041 ms. Runs with detector findings: 0 of 54.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| h01-G4_related_files_no_stop-0 | True | 3 | 2 | 0.000451 | 1239 | 3059 | 812 | 390 | none |
| h01-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000368 | 1239 | 3695 | 180 | 369 | none |
| h01-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000352 | 1239 | 3695 | 180 | 337 | none |
| h02-G4_related_files_no_stop-0 | True | 3 | 2 | 0.000675 | 1238 | 3058 | 2204 | 491 | none |
| h02-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000594 | 1238 | 3694 | 1568 | 474 | none |
| h02-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000592 | 1238 | 3694 | 1568 | 471 | none |
| h03-G4_related_files_no_stop-0 | True | 3 | 2 | 0.001349 | 1239 | 5645 | 6054 | 823 | none |
| h03-G4_related_files_no_stop-1 | True | 3 | 2 | 0.001236 | 1239 | 6223 | 5439 | 739 | none |
| h03-G4_related_files_no_stop-2 | True | 3 | 2 | 0.001133 | 1239 | 6957 | 4707 | 702 | none |
| h04-G4_related_files_no_stop-0 | True | 4 | 3 | 0.000750 | 1227 | 8481 | 2408 | 483 | none |
| h04-G4_related_files_no_stop-1 | True | 4 | 3 | 0.000691 | 1227 | 8884 | 1997 | 459 | none |
| h04-G4_related_files_no_stop-2 | True | 4 | 3 | 0.000677 | 1227 | 9264 | 1639 | 513 | none |
| h05-G4_related_files_no_stop-0 | True | 3 | 2 | 0.000894 | 1243 | 5089 | 3828 | 481 | none |
| h05-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000837 | 1243 | 5659 | 3253 | 499 | none |
| h05-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000801 | 1243 | 5656 | 3257 | 426 | none |
| t01-G4_related_files_no_stop-0 | True | 3 | 2 | 0.000969 | 1246 | 4312 | 5133 | 319 | none |
| t01-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000755 | 1246 | 6169 | 3274 | 318 | none |
| t01-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000667 | 1246 | 6915 | 2524 | 315 | none |
| t03-G4_related_files_no_stop-0 | True | 3 | 2 | 0.000732 | 1244 | 5067 | 3338 | 279 | none |
| t03-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000683 | 1244 | 5645 | 2768 | 313 | none |
| t03-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000690 | 1244 | 5644 | 2767 | 327 | none |
| t04-G4_related_files_no_stop-0 | True | 5 | 4 | 0.001568 | 1236 | 13736 | 7459 | 749 | none |
| t04-G4_related_files_no_stop-1 | True | 4 | 3 | 0.001158 | 1236 | 11748 | 4362 | 744 | none |
| t04-G4_related_files_no_stop-2 | True | 5 | 4 | 0.001428 | 1236 | 12259 | 6489 | 742 | none |
| t05-G4_related_files_no_stop-0 | True | 3 | 2 | 0.000999 | 1251 | 5101 | 3829 | 689 | none |
| t05-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000935 | 1251 | 5680 | 3250 | 694 | none |
| t05-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000880 | 1251 | 5945 | 2985 | 645 | none |
| t07-G4_related_files_no_stop-0 | True | 2 | 1 | 0.000358 | 1230 | 3050 | 770 | 216 | none |
| t07-G4_related_files_no_stop-1 | True | 2 | 1 | 0.000277 | 1230 | 3615 | 208 | 183 | none |
| t07-G4_related_files_no_stop-2 | True | 2 | 1 | 0.000277 | 1230 | 3823 | 0 | 232 | none |
| t08-G4_related_files_no_stop-0 | True | 5 | 4 | 0.002043 | 1228 | 5167 | 12174 | 694 | none |
| t08-G4_related_files_no_stop-1 | True | 5 | 4 | 0.001976 | 1228 | 5725 | 11621 | 686 | none |
| t08-G4_related_files_no_stop-2 | True | 5 | 4 | 0.001950 | 1228 | 6012 | 11327 | 703 | none |
| t09-G4_related_files_no_stop-0 | True | 2 | 1 | 0.000493 | 1234 | 3054 | 1667 | 262 | none |
| t09-G4_related_files_no_stop-1 | True | 2 | 1 | 0.000433 | 1234 | 3623 | 1101 | 271 | none |
| t09-G4_related_files_no_stop-2 | True | 2 | 1 | 0.000302 | 1234 | 4724 | 0 | 263 | none |
| t10-G4_related_files_no_stop-0 | True | 2 | 1 | 0.000474 | 1234 | 3054 | 1191 | 342 | none |
| t10-G4_related_files_no_stop-1 | True | 2 | 1 | 0.000419 | 1234 | 3626 | 619 | 363 | none |
| t10-G4_related_files_no_stop-2 | True | 2 | 1 | 0.000316 | 1234 | 4245 | 0 | 301 | none |
| t11-G4_related_files_no_stop-0 | True | 3 | 2 | 0.001040 | 1245 | 5386 | 5711 | 295 | none |
| t11-G4_related_files_no_stop-1 | True | 3 | 2 | 0.000970 | 1245 | 5967 | 5142 | 287 | none |
| t11-G4_related_files_no_stop-2 | True | 3 | 2 | 0.000911 | 1245 | 6529 | 4576 | 298 | none |
| t13-G4_related_files_no_stop-0 | True | 2 | 1 | 0.000313 | 1222 | 3042 | 638 | 162 | none |
| t13-G4_related_files_no_stop-1 | True | 2 | 1 | 0.000248 | 1222 | 3598 | 86 | 159 | none |
| t13-G4_related_files_no_stop-2 | True | 2 | 1 | 0.000274 | 1222 | 3598 | 82 | 211 | none |
| t15-G4_related_files_no_stop-0 | True | 4 | 3 | 0.001276 | 1242 | 11598 | 6197 | 522 | none |
| t15-G4_related_files_no_stop-1 | True | 4 | 3 | 0.001249 | 1242 | 12182 | 5625 | 599 | none |
| t15-G4_related_files_no_stop-2 | True | 4 | 3 | 0.001120 | 1242 | 12174 | 4549 | 611 | none |
| t16-G4_related_files_no_stop-0 | True | 2 | 1 | 0.000343 | 1228 | 3048 | 734 | 196 | none |
| t16-G4_related_files_no_stop-1 | True | 2 | 1 | 0.000284 | 1228 | 3630 | 156 | 211 | none |
| t16-G4_related_files_no_stop-2 | True | 2 | 1 | 0.000278 | 1228 | 3786 | 0 | 234 | none |
| t18-G4_related_files_no_stop-0 | True | 2 | 1 | 0.000334 | 1231 | 3051 | 721 | 181 | none |
| t18-G4_related_files_no_stop-1 | True | 2 | 1 | 0.000268 | 1231 | 3628 | 148 | 181 | none |
| t18-G4_related_files_no_stop-2 | True | 2 | 1 | 0.000251 | 1231 | 3776 | 0 | 181 | none |
