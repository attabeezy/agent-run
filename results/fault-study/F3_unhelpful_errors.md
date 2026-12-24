# fault-study: F3_unhelpful_errors

Models: claude-haiku-5-5. Date: 2026-12-23. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F3_unhelpful_errors --study fault-study --name F3_unhelpful_errors`.

Pass: 39 of 39. Cost: $0.028190 total, $0.000723 mean, $0.002009 max per run. Turns: median 3, max 5. Latency: median 8197 ms, max 19044 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F3_unhelpful_errors-0 | True | 3 | 2 | 0.000807 | 1246 | 5658 | 3725 | 320 | none |
| t01-F3_unhelpful_errors-1 | True | 3 | 2 | 0.000733 | 1246 | 6242 | 3141 | 307 | none |
| t01-F3_unhelpful_errors-2 | True | 3 | 2 | 0.000656 | 1246 | 6920 | 2467 | 308 | none |
| t03-F3_unhelpful_errors-0 | True | 3 | 2 | 0.000750 | 1244 | 5147 | 3216 | 345 | none |
| t03-F3_unhelpful_errors-1 | True | 3 | 2 | 0.000672 | 1244 | 5725 | 2650 | 319 | none |
| t03-F3_unhelpful_errors-2 | True | 3 | 2 | 0.000673 | 1244 | 5724 | 2645 | 322 | none |
| t04-F3_unhelpful_errors-0 | True | 3 | 2 | 0.001058 | 1234 | 5570 | 4239 | 699 | none |
| t04-F3_unhelpful_errors-1 | True | 5 | 4 | 0.001805 | 1236 | 14226 | 9213 | 775 | none |
| t04-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000373 | 1232 | 4247 | 0 | 415 | none |
| t05-F3_unhelpful_errors-0 | True | 5 | 4 | 0.001283 | 1253 | 10990 | 5803 | 645 | none |
| t05-F3_unhelpful_errors-1 | True | 3 | 2 | 0.000869 | 1251 | 5696 | 3186 | 578 | none |
| t05-F3_unhelpful_errors-2 | True | 4 | 3 | 0.001199 | 1253 | 11386 | 5025 | 663 | none |
| t07-F3_unhelpful_errors-0 | True | 2 | 1 | 0.000332 | 1230 | 3144 | 696 | 181 | none |
| t07-F3_unhelpful_errors-1 | True | 2 | 1 | 0.000273 | 1230 | 3709 | 135 | 193 | none |
| t07-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000262 | 1230 | 3844 | 0 | 201 | none |
| t08-F3_unhelpful_errors-0 | True | 5 | 4 | 0.002009 | 1228 | 5240 | 11907 | 690 | none |
| t08-F3_unhelpful_errors-1 | True | 5 | 4 | 0.001970 | 1228 | 5798 | 11314 | 750 | none |
| t08-F3_unhelpful_errors-2 | True | 5 | 4 | 0.001911 | 1228 | 5798 | 11304 | 634 | none |
| t09-F3_unhelpful_errors-0 | True | 2 | 1 | 0.000378 | 1234 | 3148 | 1045 | 184 | none |
| t09-F3_unhelpful_errors-1 | True | 2 | 1 | 0.000378 | 1234 | 3650 | 1101 | 160 | none |
| t09-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000254 | 1234 | 4751 | 0 | 166 | none |
| t10-F3_unhelpful_errors-0 | True | 2 | 1 | 0.000446 | 1234 | 3148 | 1124 | 301 | none |
| t10-F3_unhelpful_errors-1 | True | 2 | 1 | 0.000383 | 1234 | 3720 | 552 | 306 | none |
| t10-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000321 | 1234 | 4272 | 0 | 309 | none |
| t11-F3_unhelpful_errors-0 | True | 3 | 2 | 0.001009 | 1245 | 5438 | 5536 | 276 | none |
| t11-F3_unhelpful_errors-1 | True | 3 | 2 | 0.000949 | 1245 | 6011 | 4948 | 292 | none |
| t11-F3_unhelpful_errors-2 | True | 3 | 2 | 0.000893 | 1245 | 6476 | 4483 | 287 | none |
| t13-F3_unhelpful_errors-0 | True | 2 | 1 | 0.000313 | 1222 | 3136 | 638 | 160 | none |
| t13-F3_unhelpful_errors-1 | True | 2 | 1 | 0.000248 | 1222 | 3692 | 82 | 157 | none |
| t13-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000248 | 1222 | 3692 | 82 | 158 | none |
| t15-F3_unhelpful_errors-0 | True | 4 | 3 | 0.001125 | 1242 | 11569 | 4916 | 541 | none |
| t15-F3_unhelpful_errors-1 | True | 4 | 3 | 0.001065 | 1242 | 12143 | 4345 | 552 | none |
| t15-F3_unhelpful_errors-2 | True | 4 | 3 | 0.000784 | 1242 | 14432 | 2044 | 519 | none |
| t16-F3_unhelpful_errors-0 | True | 2 | 1 | 0.000329 | 1228 | 3142 | 667 | 182 | none |
| t16-F3_unhelpful_errors-1 | True | 2 | 1 | 0.000261 | 1228 | 3724 | 86 | 180 | none |
| t16-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000266 | 1228 | 3724 | 82 | 192 | none |
| t18-F3_unhelpful_errors-0 | True | 2 | 1 | 0.000353 | 1231 | 3145 | 697 | 223 | none |
| t18-F3_unhelpful_errors-1 | True | 2 | 1 | 0.000280 | 1231 | 3744 | 98 | 214 | none |
| t18-F3_unhelpful_errors-2 | True | 2 | 1 | 0.000273 | 1231 | 3644 | 180 | 181 | none |
