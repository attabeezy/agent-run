# fault-study: F5_undocumented_argument_format

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F5_undocumented_argument_format --study fault-study --name F5_undocumented_argument_format`.

Pass: 39 of 39. Cost: $0.030111 total, $0.000772 mean, $0.002300 max per run. Turns: median 3, max 11. Latency: median 10463 ms, max 27655 ms. Runs with detector findings: 18 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F5_undocumented_argument_format-0 | True | 6 | 5 | 0.001036 | 1252 | 12756 | 3334 | 732 | D2, D5 |
| t01-F5_undocumented_argument_format-1 | True | 6 | 5 | 0.000807 | 1252 | 14604 | 1837 | 613 | D2, D5 |
| t01-F5_undocumented_argument_format-2 | True | 6 | 5 | 0.000716 | 1252 | 15296 | 863 | 660 | D2, D5 |
| t03-F5_undocumented_argument_format-0 | True | 7 | 6 | 0.001041 | 1252 | 14744 | 2317 | 957 | D2, D5 |
| t03-F5_undocumented_argument_format-1 | True | 7 | 6 | 0.000924 | 1252 | 15866 | 1878 | 810 | D2, D5 |
| t03-F5_undocumented_argument_format-2 | True | 8 | 7 | 0.001188 | 1254 | 18531 | 3531 | 872 | D2, D5 |
| t04-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000466 | 1232 | 3102 | 1105 | 348 | none |
| t04-F5_undocumented_argument_format-1 | True | 3 | 2 | 0.000569 | 1234 | 6070 | 996 | 521 | none |
| t04-F5_undocumented_argument_format-2 | True | 3 | 2 | 0.000543 | 1234 | 6605 | 526 | 576 | none |
| t05-F5_undocumented_argument_format-0 | True | 9 | 8 | 0.001924 | 1263 | 34007 | 5725 | 1485 | D5 |
| t05-F5_undocumented_argument_format-1 | True | 10 | 9 | 0.002300 | 1265 | 45128 | 7923 | 1463 | D2, D5 |
| t05-F5_undocumented_argument_format-2 | True | 11 | 10 | 0.002293 | 1267 | 52158 | 6490 | 1666 | D5 |
| t07-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000331 | 1230 | 3100 | 696 | 181 | none |
| t07-F5_undocumented_argument_format-1 | True | 2 | 1 | 0.000311 | 1230 | 3665 | 131 | 269 | none |
| t07-F5_undocumented_argument_format-2 | True | 2 | 1 | 0.000244 | 1230 | 3796 | 0 | 166 | none |
| t08-F5_undocumented_argument_format-0 | True | 10 | 9 | 0.001264 | 1232 | 10932 | 2336 | 1479 | D5 |
| t08-F5_undocumented_argument_format-1 | True | 8 | 7 | 0.001033 | 1230 | 8325 | 1416 | 1300 | D5 |
| t08-F5_undocumented_argument_format-2 | True | 8 | 7 | 0.001040 | 1230 | 8331 | 1517 | 1288 | D5 |
| t09-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000373 | 1234 | 3104 | 1048 | 176 | none |
| t09-F5_undocumented_argument_format-1 | True | 2 | 1 | 0.000451 | 4 | 1803 | 2386 | 269 | none |
| t09-F5_undocumented_argument_format-2 | True | 2 | 1 | 0.000458 | 1234 | 3208 | 1499 | 230 | none |
| t10-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000451 | 1234 | 3104 | 1124 | 312 | none |
| t10-F5_undocumented_argument_format-1 | True | 2 | 1 | 0.000378 | 1234 | 3676 | 552 | 298 | none |
| t10-F5_undocumented_argument_format-2 | True | 2 | 1 | 0.000316 | 1234 | 4228 | 0 | 301 | none |
| t11-F5_undocumented_argument_format-0 | True | 6 | 5 | 0.000855 | 1251 | 13174 | 1886 | 724 | D2, D5 |
| t11-F5_undocumented_argument_format-1 | True | 6 | 5 | 0.000773 | 1251 | 13731 | 1270 | 704 | D2, D5 |
| t11-F5_undocumented_argument_format-2 | True | 6 | 5 | 0.000706 | 1251 | 14217 | 841 | 668 | D2, D5 |
| t13-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000312 | 1222 | 3092 | 638 | 158 | none |
| t13-F5_undocumented_argument_format-1 | True | 2 | 1 | 0.000248 | 1222 | 3648 | 86 | 158 | none |
| t13-F5_undocumented_argument_format-2 | True | 2 | 1 | 0.000239 | 1222 | 3734 | 0 | 158 | none |
| t15-F5_undocumented_argument_format-0 | True | 8 | 7 | 0.001579 | 1250 | 30372 | 5034 | 1043 | D2, D5 |
| t15-F5_undocumented_argument_format-1 | True | 9 | 8 | 0.001825 | 1252 | 37942 | 5290 | 1318 | D2, D5 |
| t15-F5_undocumented_argument_format-2 | True | 8 | 7 | 0.001397 | 1250 | 33329 | 2805 | 1176 | D2, D5 |
| t16-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000334 | 1228 | 3098 | 667 | 194 | none |
| t16-F5_undocumented_argument_format-1 | True | 2 | 1 | 0.000259 | 1228 | 3680 | 89 | 177 | none |
| t16-F5_undocumented_argument_format-2 | True | 2 | 1 | 0.000249 | 1228 | 3769 | 0 | 177 | none |
| t18-F5_undocumented_argument_format-0 | True | 2 | 1 | 0.000329 | 1231 | 3101 | 675 | 182 | none |
| t18-F5_undocumented_argument_format-1 | True | 2 | 1 | 0.000274 | 1231 | 3678 | 102 | 203 | none |
| t18-F5_undocumented_argument_format-2 | True | 2 | 1 | 0.000273 | 1231 | 3678 | 102 | 201 | none |
