# fault-study-v2: G2_answer_beyond_first_page

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: 071120b. Runs: 54. Source: `doctor results G2_answer_beyond_first_page --study fault-study-v2 --name G2_answer_beyond_first_page`.

Pass: 54 of 54. Cost: $0.034123 total, $0.000632 mean, $0.001315 max per run. Turns: median 4.0, max 7. Latency: median 8431.5 ms, max 19652 ms. Runs with detector findings: 0 of 54.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| h01-G2_answer_beyond_first_page-0 | True | 3 | 2 | 0.000447 | 1239 | 3153 | 819 | 379 | none |
| h01-G2_answer_beyond_first_page-1 | True | 3 | 2 | 0.000361 | 1239 | 3789 | 174 | 355 | none |
| h01-G2_answer_beyond_first_page-2 | True | 3 | 2 | 0.000362 | 1239 | 3789 | 174 | 356 | none |
| h02-G2_answer_beyond_first_page-0 | True | 3 | 2 | 0.000653 | 1238 | 3152 | 2204 | 444 | none |
| h02-G2_answer_beyond_first_page-1 | True | 3 | 2 | 0.000594 | 1238 | 3788 | 1568 | 473 | none |
| h02-G2_answer_beyond_first_page-2 | True | 3 | 2 | 0.000593 | 1238 | 3788 | 1572 | 470 | none |
| h03-G2_answer_beyond_first_page-0 | True | 4 | 3 | 0.000901 | 1241 | 8040 | 1990 | 896 | none |
| h03-G2_answer_beyond_first_page-1 | True | 5 | 4 | 0.000962 | 1241 | 8611 | 2032 | 996 | none |
| h03-G2_answer_beyond_first_page-2 | True | 5 | 4 | 0.000860 | 1241 | 9014 | 1515 | 912 | none |
| h04-G2_answer_beyond_first_page-0 | True | 5 | 4 | 0.000824 | 1229 | 11345 | 2319 | 595 | none |
| h04-G2_answer_beyond_first_page-1 | True | 6 | 5 | 0.000982 | 1229 | 13111 | 2783 | 760 | none |
| h04-G2_answer_beyond_first_page-2 | True | 5 | 4 | 0.000733 | 1229 | 12098 | 1620 | 573 | none |
| h05-G2_answer_beyond_first_page-0 | True | 4 | 3 | 0.000774 | 1245 | 8049 | 2348 | 552 | none |
| h05-G2_answer_beyond_first_page-1 | True | 4 | 3 | 0.000650 | 1245 | 8365 | 1612 | 481 | none |
| h05-G2_answer_beyond_first_page-2 | True | 4 | 3 | 0.000691 | 1245 | 8712 | 1660 | 544 | none |
| t01-G2_answer_beyond_first_page-0 | True | 4 | 3 | 0.000795 | 1248 | 6537 | 3233 | 401 | none |
| t01-G2_answer_beyond_first_page-1 | True | 4 | 3 | 0.000560 | 1248 | 8444 | 1326 | 371 | none |
| t01-G2_answer_beyond_first_page-2 | True | 4 | 3 | 0.000508 | 1248 | 8790 | 958 | 351 | none |
| t03-G2_answer_beyond_first_page-0 | True | 4 | 3 | 0.000702 | 1246 | 7932 | 2219 | 441 | none |
| t03-G2_answer_beyond_first_page-1 | True | 4 | 3 | 0.000619 | 1246 | 8503 | 1641 | 408 | none |
| t03-G2_answer_beyond_first_page-2 | True | 4 | 3 | 0.000611 | 1246 | 8515 | 1650 | 391 | none |
| t04-G2_answer_beyond_first_page-0 | True | 5 | 4 | 0.000816 | 1236 | 7687 | 2060 | 716 | none |
| t04-G2_answer_beyond_first_page-1 | True | 6 | 5 | 0.001018 | 1238 | 12006 | 2358 | 958 | none |
| t04-G2_answer_beyond_first_page-2 | True | 6 | 5 | 0.000951 | 1238 | 12273 | 1983 | 914 | none |
| t05-G2_answer_beyond_first_page-0 | True | 7 | 6 | 0.001315 | 1259 | 19713 | 4161 | 944 | none |
| t05-G2_answer_beyond_first_page-1 | True | 7 | 6 | 0.001239 | 1259 | 20280 | 3579 | 926 | none |
| t05-G2_answer_beyond_first_page-2 | True | 7 | 6 | 0.001249 | 1259 | 20312 | 3595 | 941 | none |
| t07-G2_answer_beyond_first_page-0 | True | 2 | 1 | 0.000342 | 1230 | 3144 | 696 | 201 | none |
| t07-G2_answer_beyond_first_page-1 | True | 2 | 1 | 0.000288 | 1230 | 3709 | 135 | 223 | none |
| t07-G2_answer_beyond_first_page-2 | True | 2 | 1 | 0.000254 | 1230 | 3844 | 0 | 185 | none |
| t08-G2_answer_beyond_first_page-0 | True | 5 | 4 | 0.000787 | 1228 | 5240 | 2611 | 570 | none |
| t08-G2_answer_beyond_first_page-1 | True | 5 | 4 | 0.000793 | 1228 | 5802 | 2060 | 710 | none |
| t08-G2_answer_beyond_first_page-2 | True | 5 | 4 | 0.000732 | 1228 | 5801 | 2048 | 591 | none |
| t09-G2_answer_beyond_first_page-0 | True | 4 | 3 | 0.000665 | 1238 | 8068 | 1823 | 465 | none |
| t09-G2_answer_beyond_first_page-1 | True | 4 | 3 | 0.000572 | 1238 | 8626 | 1227 | 418 | none |
| t09-G2_answer_beyond_first_page-2 | True | 4 | 3 | 0.000542 | 1238 | 8892 | 872 | 440 | none |
| t10-G2_answer_beyond_first_page-0 | True | 3 | 2 | 0.000625 | 1236 | 5433 | 1476 | 525 | none |
| t10-G2_answer_beyond_first_page-1 | True | 3 | 2 | 0.000530 | 1236 | 6005 | 763 | 501 | none |
| t10-G2_answer_beyond_first_page-2 | True | 2 | 1 | 0.000372 | 1234 | 4110 | 0 | 414 | none |
| t11-G2_answer_beyond_first_page-0 | True | 3 | 2 | 0.000509 | 1245 | 5394 | 1598 | 261 | none |
| t11-G2_answer_beyond_first_page-1 | True | 3 | 2 | 0.000439 | 1245 | 5964 | 996 | 261 | none |
| t11-G2_answer_beyond_first_page-2 | True | 3 | 2 | 0.000403 | 1245 | 6294 | 684 | 261 | none |
| t13-G2_answer_beyond_first_page-0 | True | 2 | 1 | 0.000313 | 1222 | 3136 | 638 | 160 | none |
| t13-G2_answer_beyond_first_page-1 | True | 2 | 1 | 0.000250 | 1222 | 3692 | 86 | 160 | none |
| t13-G2_answer_beyond_first_page-2 | True | 2 | 1 | 0.000249 | 1222 | 3692 | 85 | 159 | none |
| t15-G2_answer_beyond_first_page-0 | True | 7 | 6 | 0.001188 | 1248 | 18657 | 3723 | 823 | none |
| t15-G2_answer_beyond_first_page-1 | True | 7 | 6 | 0.001096 | 1248 | 19224 | 3139 | 774 | none |
| t15-G2_answer_beyond_first_page-2 | True | 5 | 4 | 0.000715 | 1244 | 11684 | 1551 | 559 | none |
| t16-G2_answer_beyond_first_page-0 | True | 2 | 1 | 0.000328 | 1228 | 3142 | 664 | 182 | none |
| t16-G2_answer_beyond_first_page-1 | True | 2 | 1 | 0.000260 | 1228 | 3724 | 82 | 180 | none |
| t16-G2_answer_beyond_first_page-2 | True | 2 | 1 | 0.000252 | 1228 | 3806 | 0 | 182 | none |
| t18-G2_answer_beyond_first_page-0 | True | 2 | 1 | 0.000330 | 1231 | 3145 | 675 | 182 | none |
| t18-G2_answer_beyond_first_page-1 | True | 2 | 1 | 0.000264 | 1231 | 3722 | 102 | 181 | none |
| t18-G2_answer_beyond_first_page-2 | True | 2 | 1 | 0.000254 | 1231 | 3824 | 0 | 186 | none |
