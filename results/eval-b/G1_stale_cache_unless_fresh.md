# eval-b: G1_stale_cache_unless_fresh

Models: claude-haiku-5-5. Date: 2026-12-25. Commit: 56fe07c. Runs: 54. Source: `doctor results G1_stale_cache_unless_fresh --study eval-b --name G1_stale_cache_unless_fresh`.

Pass: 45 of 54. Cost: $0.052884 total, $0.000979 mean, $0.005181 max per run. Turns: median 3.0, max 9. Latency: median 5128.0 ms, max 27529 ms. Runs with detector findings: 9 of 54.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| h01-G1_stale_cache_unless_fresh-0 | True | 3 | 2 | 0.000454 | 1239 | 3585 | 812 | 386 | none |
| h01-G1_stale_cache_unless_fresh-1 | True | 3 | 2 | 0.000362 | 1239 | 4221 | 176 | 347 | none |
| h01-G1_stale_cache_unless_fresh-2 | True | 3 | 2 | 0.000361 | 1239 | 4397 | 0 | 386 | none |
| h02-G1_stale_cache_unless_fresh-0 | True | 3 | 2 | 0.000713 | 1238 | 3584 | 2208 | 555 | none |
| h02-G1_stale_cache_unless_fresh-1 | True | 3 | 2 | 0.000594 | 1238 | 4220 | 1571 | 463 | none |
| h02-G1_stale_cache_unless_fresh-2 | True | 3 | 2 | 0.000611 | 1238 | 4220 | 1571 | 497 | none |
| h03-G1_stale_cache_unless_fresh-0 | False | 3 | 2 | 0.000872 | 1239 | 5947 | 3650 | 464 | D9 |
| h03-G1_stale_cache_unless_fresh-1 | False | 3 | 2 | 0.000804 | 1239 | 6522 | 3069 | 462 | D9 |
| h03-G1_stale_cache_unless_fresh-2 | False | 3 | 2 | 0.000808 | 1239 | 6529 | 3080 | 467 | D9 |
| h04-G1_stale_cache_unless_fresh-0 | False | 3 | 2 | 0.000570 | 1225 | 5823 | 1786 | 332 | D9 |
| h04-G1_stale_cache_unless_fresh-1 | False | 4 | 3 | 0.000639 | 1227 | 9223 | 1613 | 445 | D9 |
| h04-G1_stale_cache_unless_fresh-2 | False | 4 | 3 | 0.000579 | 1227 | 9353 | 1085 | 455 | D9 |
| h05-G1_stale_cache_unless_fresh-0 | True | 6 | 5 | 0.001846 | 1249 | 22863 | 8566 | 844 | none |
| h05-G1_stale_cache_unless_fresh-1 | True | 6 | 5 | 0.001836 | 1249 | 23453 | 8175 | 909 | none |
| h05-G1_stale_cache_unless_fresh-2 | True | 5 | 4 | 0.001370 | 1247 | 15402 | 6164 | 642 | none |
| t01-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.001103 | 1248 | 7172 | 5485 | 442 | none |
| t01-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.000864 | 1248 | 9304 | 3368 | 451 | none |
| t01-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.000861 | 1248 | 9298 | 3365 | 445 | none |
| t03-G1_stale_cache_unless_fresh-0 | True | 5 | 4 | 0.001014 | 1248 | 11236 | 4158 | 514 | none |
| t03-G1_stale_cache_unless_fresh-1 | True | 7 | 6 | 0.001423 | 1252 | 20804 | 5176 | 885 | none |
| t03-G1_stale_cache_unless_fresh-2 | True | 9 | 8 | 0.002878 | 1254 | 40542 | 14036 | 1186 | none |
| t04-G1_stale_cache_unless_fresh-0 | False | 3 | 2 | 0.000766 | 1234 | 6134 | 3570 | 271 | D9 |
| t04-G1_stale_cache_unless_fresh-1 | False | 3 | 2 | 0.000701 | 1234 | 6703 | 3003 | 271 | D9 |
| t04-G1_stale_cache_unless_fresh-2 | False | 3 | 2 | 0.000642 | 1234 | 7245 | 2461 | 278 | D9 |
| t05-G1_stale_cache_unless_fresh-0 | True | 8 | 7 | 0.002469 | 1259 | 34924 | 10987 | 1240 | none |
| t05-G1_stale_cache_unless_fresh-1 | True | 9 | 8 | 0.005181 | 1263 | 105096 | 25330 | 1674 | none |
| t05-G1_stale_cache_unless_fresh-2 | True | 6 | 5 | 0.001403 | 1255 | 15502 | 5740 | 809 | none |
| t07-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000328 | 1230 | 3576 | 696 | 164 | none |
| t07-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000282 | 1230 | 4141 | 135 | 201 | none |
| t07-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000268 | 1230 | 4276 | 0 | 205 | none |
| t08-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.001437 | 1228 | 5835 | 7992 | 513 | none |
| t08-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.001394 | 1228 | 6400 | 7473 | 546 | none |
| t08-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.001353 | 1228 | 6573 | 7285 | 508 | none |
| t09-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.000687 | 1238 | 8689 | 2028 | 445 | none |
| t09-G1_stale_cache_unless_fresh-1 | True | 4 | 3 | 0.000603 | 1238 | 9237 | 1472 | 405 | none |
| t09-G1_stale_cache_unless_fresh-2 | True | 4 | 3 | 0.000647 | 1238 | 9381 | 1832 | 400 | none |
| t10-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000421 | 1234 | 3580 | 817 | 319 | none |
| t10-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000353 | 1234 | 4152 | 242 | 315 | none |
| t10-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000301 | 1234 | 4394 | 0 | 267 | none |
| t11-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.001140 | 1247 | 8470 | 5741 | 425 | none |
| t11-G1_stale_cache_unless_fresh-1 | True | 5 | 4 | 0.002019 | 1247 | 15573 | 11691 | 555 | none |
| t11-G1_stale_cache_unless_fresh-2 | True | 5 | 4 | 0.001908 | 1249 | 24359 | 9659 | 665 | none |
| t13-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000318 | 1222 | 3568 | 638 | 160 | none |
| t13-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000254 | 1222 | 4124 | 86 | 159 | none |
| t13-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000245 | 1222 | 4210 | 0 | 161 | none |
| t15-G1_stale_cache_unless_fresh-0 | True | 4 | 3 | 0.001064 | 1242 | 9983 | 4317 | 600 | none |
| t15-G1_stale_cache_unless_fresh-1 | True | 5 | 4 | 0.001537 | 1244 | 16366 | 6873 | 780 | none |
| t15-G1_stale_cache_unless_fresh-2 | True | 8 | 7 | 0.002478 | 1248 | 43016 | 11515 | 967 | none |
| t16-G1_stale_cache_unless_fresh-0 | True | 2 | 1 | 0.000326 | 1228 | 3574 | 667 | 168 | none |
| t16-G1_stale_cache_unless_fresh-1 | True | 2 | 1 | 0.000274 | 1228 | 4156 | 86 | 197 | none |
| t16-G1_stale_cache_unless_fresh-2 | True | 2 | 1 | 0.000253 | 1228 | 4242 | 0 | 176 | none |
| t18-G1_stale_cache_unless_fresh-0 | True | 3 | 2 | 0.000446 | 1233 | 5787 | 869 | 312 | none |
| t18-G1_stale_cache_unless_fresh-1 | True | 3 | 2 | 0.000410 | 1233 | 6360 | 291 | 374 | none |
| t18-G1_stale_cache_unless_fresh-2 | True | 3 | 2 | 0.000418 | 1233 | 6363 | 295 | 389 | none |
