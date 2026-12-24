# fault-study: F8_pagination_without_cursor

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F8_pagination_without_cursor --study fault-study --name F8_pagination_without_cursor`.

Pass: 39 of 39. Cost: $0.028022 total, $0.000719 mean, $0.002049 max per run. Turns: median 3, max 6. Latency: median 7433 ms, max 22785 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F8_pagination_without_cursor-0 | True | 3 | 2 | 0.000905 | 1246 | 3925 | 4702 | 306 | none |
| t01-F8_pagination_without_cursor-1 | True | 3 | 2 | 0.000692 | 1246 | 5771 | 2862 | 303 | none |
| t01-F8_pagination_without_cursor-2 | True | 3 | 2 | 0.000649 | 1246 | 6170 | 2467 | 308 | none |
| t03-F8_pagination_without_cursor-0 | True | 3 | 2 | 0.000738 | 1244 | 4955 | 3216 | 325 | none |
| t03-F8_pagination_without_cursor-1 | True | 3 | 2 | 0.000663 | 1244 | 5529 | 2646 | 306 | none |
| t03-F8_pagination_without_cursor-2 | True | 3 | 2 | 0.000660 | 1244 | 5529 | 2642 | 300 | none |
| t04-F8_pagination_without_cursor-0 | True | 5 | 4 | 0.001433 | 1236 | 7449 | 6994 | 722 | none |
| t04-F8_pagination_without_cursor-1 | True | 6 | 5 | 0.001629 | 1238 | 16080 | 6755 | 1000 | none |
| t04-F8_pagination_without_cursor-2 | True | 5 | 4 | 0.000946 | 1236 | 8346 | 3380 | 632 | none |
| t05-F8_pagination_without_cursor-0 | True | 4 | 3 | 0.001062 | 1253 | 7844 | 4320 | 637 | none |
| t05-F8_pagination_without_cursor-1 | True | 4 | 3 | 0.000960 | 1253 | 8279 | 3588 | 607 | none |
| t05-F8_pagination_without_cursor-2 | True | 4 | 3 | 0.000909 | 1253 | 8751 | 3119 | 612 | none |
| t07-F8_pagination_without_cursor-0 | True | 2 | 1 | 0.000338 | 1230 | 3016 | 699 | 195 | none |
| t07-F8_pagination_without_cursor-1 | True | 2 | 1 | 0.000266 | 1230 | 3581 | 131 | 182 | none |
| t07-F8_pagination_without_cursor-2 | True | 2 | 1 | 0.000255 | 1230 | 3712 | 0 | 190 | none |
| t08-F8_pagination_without_cursor-0 | True | 5 | 4 | 0.002049 | 1228 | 5055 | 11927 | 770 | none |
| t08-F8_pagination_without_cursor-1 | True | 5 | 4 | 0.001914 | 1228 | 5610 | 11323 | 640 | none |
| t08-F8_pagination_without_cursor-2 | True | 5 | 4 | 0.001926 | 1228 | 5606 | 11314 | 666 | none |
| t09-F8_pagination_without_cursor-0 | True | 2 | 1 | 0.000349 | 1234 | 3020 | 929 | 158 | none |
| t09-F8_pagination_without_cursor-1 | True | 2 | 1 | 0.000282 | 1234 | 3582 | 370 | 154 | none |
| t09-F8_pagination_without_cursor-2 | True | 2 | 1 | 0.000239 | 1234 | 3952 | 0 | 152 | none |
| t10-F8_pagination_without_cursor-0 | True | 2 | 1 | 0.000429 | 1234 | 3020 | 952 | 313 | none |
| t10-F8_pagination_without_cursor-1 | True | 2 | 1 | 0.000346 | 1234 | 3592 | 380 | 279 | none |
| t10-F8_pagination_without_cursor-2 | True | 2 | 1 | 0.000351 | 1234 | 3972 | 0 | 376 | none |
| t11-F8_pagination_without_cursor-0 | True | 3 | 2 | 0.000993 | 1245 | 5151 | 5434 | 275 | none |
| t11-F8_pagination_without_cursor-1 | True | 3 | 2 | 0.000925 | 1245 | 5728 | 4857 | 273 | none |
| t11-F8_pagination_without_cursor-2 | True | 3 | 2 | 0.000880 | 1245 | 6102 | 4483 | 268 | none |
| t13-F8_pagination_without_cursor-0 | True | 2 | 1 | 0.000315 | 1222 | 3008 | 638 | 165 | none |
| t13-F8_pagination_without_cursor-1 | True | 2 | 1 | 0.000251 | 1222 | 3564 | 82 | 166 | none |
| t13-F8_pagination_without_cursor-2 | True | 2 | 1 | 0.000249 | 1222 | 3564 | 82 | 161 | none |
| t15-F8_pagination_without_cursor-0 | True | 5 | 4 | 0.001010 | 1242 | 7480 | 3918 | 642 | none |
| t15-F8_pagination_without_cursor-1 | True | 4 | 3 | 0.000905 | 1242 | 8037 | 3492 | 527 | none |
| t15-F8_pagination_without_cursor-2 | True | 5 | 4 | 0.000853 | 1242 | 8345 | 2885 | 570 | none |
| t16-F8_pagination_without_cursor-0 | True | 2 | 1 | 0.000311 | 1228 | 3014 | 663 | 150 | none |
| t16-F8_pagination_without_cursor-1 | True | 2 | 1 | 0.000248 | 1228 | 3569 | 111 | 151 | none |
| t16-F8_pagination_without_cursor-2 | True | 2 | 1 | 0.000249 | 1228 | 3569 | 108 | 155 | none |
| t18-F8_pagination_without_cursor-0 | True | 2 | 1 | 0.000328 | 1231 | 3017 | 679 | 180 | none |
| t18-F8_pagination_without_cursor-1 | True | 2 | 1 | 0.000263 | 1231 | 3594 | 105 | 182 | none |
| t18-F8_pagination_without_cursor-2 | True | 2 | 1 | 0.000251 | 1231 | 3699 | 0 | 182 | none |
