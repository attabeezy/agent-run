# fault-study: F4_missing_stop_condition

Models: claude-haiku-5-5. Date: 2026-12-23. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F4_missing_stop_condition --study fault-study --name F4_missing_stop_condition`.

Pass: 39 of 39. Cost: $0.035973 total, $0.000922 mean, $0.002034 max per run. Turns: median 3, max 5. Latency: median 9496 ms, max 20444 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F4_missing_stop_condition-0 | True | 3 | 2 | 0.000864 | 1246 | 5386 | 3934 | 387 | none |
| t01-F4_missing_stop_condition-1 | True | 3 | 2 | 0.000769 | 1246 | 6179 | 3141 | 379 | none |
| t01-F4_missing_stop_condition-2 | True | 3 | 2 | 0.000706 | 1246 | 6857 | 2467 | 409 | none |
| t03-F4_missing_stop_condition-0 | True | 3 | 2 | 0.000755 | 1244 | 5084 | 3216 | 355 | none |
| t03-F4_missing_stop_condition-1 | True | 3 | 2 | 0.000694 | 1244 | 5658 | 2642 | 365 | none |
| t03-F4_missing_stop_condition-2 | True | 3 | 2 | 0.000638 | 1244 | 5837 | 2463 | 295 | none |
| t04-F4_missing_stop_condition-0 | True | 4 | 3 | 0.001388 | 1234 | 5510 | 6825 | 712 | none |
| t04-F4_missing_stop_condition-1 | True | 5 | 4 | 0.001459 | 1236 | 14102 | 6617 | 735 | none |
| t04-F4_missing_stop_condition-2 | True | 5 | 4 | 0.001775 | 1236 | 14870 | 8830 | 797 | none |
| t05-F4_missing_stop_condition-0 | True | 5 | 4 | 0.001378 | 1253 | 10904 | 5797 | 839 | none |
| t05-F4_missing_stop_condition-1 | True | 4 | 3 | 0.001335 | 1253 | 11324 | 5047 | 931 | none |
| t05-F4_missing_stop_condition-2 | True | 5 | 4 | 0.001104 | 1253 | 13304 | 3421 | 837 | none |
| t07-F4_missing_stop_condition-0 | True | 3 | 2 | 0.000821 | 1232 | 5100 | 3778 | 349 | none |
| t07-F4_missing_stop_condition-1 | True | 3 | 2 | 0.000757 | 1232 | 5669 | 3204 | 354 | none |
| t07-F4_missing_stop_condition-2 | True | 3 | 2 | 0.000727 | 1232 | 5804 | 3058 | 328 | none |
| t08-F4_missing_stop_condition-0 | True | 5 | 4 | 0.002034 | 1228 | 5177 | 11932 | 735 | none |
| t08-F4_missing_stop_condition-1 | True | 5 | 4 | 0.001977 | 1228 | 5742 | 11385 | 747 | none |
| t08-F4_missing_stop_condition-2 | True | 5 | 4 | 0.002011 | 1228 | 6184 | 11941 | 668 | none |
| t09-F4_missing_stop_condition-0 | True | 2 | 1 | 0.000498 | 1234 | 3106 | 1603 | 286 | none |
| t09-F4_missing_stop_condition-1 | True | 2 | 1 | 0.000445 | 1234 | 3675 | 1034 | 311 | none |
| t09-F4_missing_stop_condition-2 | True | 2 | 1 | 0.000308 | 1234 | 4709 | 0 | 275 | none |
| t10-F4_missing_stop_condition-0 | True | 3 | 2 | 0.001092 | 1236 | 5532 | 5756 | 388 | none |
| t10-F4_missing_stop_condition-1 | True | 3 | 2 | 0.001044 | 1236 | 6104 | 5200 | 418 | none |
| t10-F4_missing_stop_condition-2 | True | 3 | 2 | 0.000968 | 1236 | 6656 | 4638 | 396 | none |
| t11-F4_missing_stop_condition-0 | True | 3 | 2 | 0.001063 | 1245 | 5371 | 5525 | 388 | none |
| t11-F4_missing_stop_condition-1 | True | 3 | 2 | 0.000956 | 1245 | 5948 | 4948 | 308 | none |
| t11-F4_missing_stop_condition-2 | True | 3 | 2 | 0.000897 | 1245 | 6413 | 4483 | 296 | none |
| t13-F4_missing_stop_condition-0 | True | 2 | 1 | 0.000354 | 1222 | 3094 | 638 | 243 | none |
| t13-F4_missing_stop_condition-1 | True | 3 | 2 | 0.000432 | 1224 | 5594 | 534 | 373 | none |
| t13-F4_missing_stop_condition-2 | True | 2 | 1 | 0.000292 | 1222 | 3650 | 86 | 245 | none |
| t15-F4_missing_stop_condition-0 | True | 5 | 4 | 0.001476 | 1244 | 18766 | 6407 | 727 | none |
| t15-F4_missing_stop_condition-1 | True | 5 | 4 | 0.001394 | 1244 | 19342 | 5789 | 706 | none |
| t15-F4_missing_stop_condition-2 | True | 5 | 4 | 0.001124 | 1244 | 21635 | 3533 | 683 | none |
| t16-F4_missing_stop_condition-0 | True | 4 | 3 | 0.000530 | 1230 | 5237 | 1471 | 342 | none |
| t16-F4_missing_stop_condition-1 | True | 4 | 3 | 0.000465 | 1230 | 5847 | 865 | 350 | none |
| t16-F4_missing_stop_condition-2 | True | 4 | 3 | 0.000476 | 1230 | 5847 | 873 | 370 | none |
| t18-F4_missing_stop_condition-0 | True | 2 | 1 | 0.000357 | 1231 | 3103 | 679 | 236 | none |
| t18-F4_missing_stop_condition-1 | True | 2 | 1 | 0.000309 | 1231 | 3680 | 98 | 274 | none |
| t18-F4_missing_stop_condition-2 | True | 2 | 1 | 0.000301 | 1231 | 3680 | 102 | 257 | none |
