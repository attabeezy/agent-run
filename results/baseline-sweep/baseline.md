# baseline-sweep: baseline

Models: claude-haiku-5-5. Date: 2026-12-23. Commit: 134ca13-dirty. Runs: 39. Source: `doctor results baseline --study baseline-sweep --name baseline`.

Pass: 39 of 39. Cost: $0.026968 total, $0.000691 mean, $0.001985 max per run. Turns: median 3, max 5. Latency: median 5768 ms, max 11175 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-baseline-0 | True | 3 | 2 | 0.000953 | 1246 | 4339 | 5059 | 306 | none |
| t01-baseline-1 | True | 3 | 2 | 0.000734 | 1246 | 6245 | 3147 | 307 | none |
| t01-baseline-2 | True | 3 | 2 | 0.000740 | 1246 | 6245 | 3147 | 319 | none |
| t03-baseline-0 | True | 3 | 2 | 0.000713 | 1244 | 5147 | 3216 | 270 | none |
| t03-baseline-1 | True | 3 | 2 | 0.000676 | 1244 | 5721 | 2645 | 328 | none |
| t03-baseline-2 | True | 3 | 2 | 0.000666 | 1244 | 5725 | 2653 | 305 | none |
| t04-baseline-0 | True | 2 | 1 | 0.000528 | 1232 | 3146 | 1104 | 471 | none |
| t04-baseline-1 | True | 3 | 2 | 0.000987 | 1234 | 6136 | 3684 | 683 | none |
| t04-baseline-2 | True | 3 | 2 | 0.000512 | 1234 | 6671 | 438 | 535 | none |
| t05-baseline-0 | True | 4 | 3 | 0.001239 | 1253 | 10782 | 5598 | 612 | none |
| t05-baseline-1 | True | 4 | 3 | 0.001209 | 1253 | 11399 | 5042 | 678 | none |
| t05-baseline-2 | True | 4 | 3 | 0.000975 | 1253 | 13170 | 3207 | 635 | none |
| t07-baseline-0 | True | 2 | 1 | 0.000339 | 1230 | 3144 | 699 | 195 | none |
| t07-baseline-1 | True | 2 | 1 | 0.000274 | 1230 | 3709 | 135 | 194 | none |
| t07-baseline-2 | True | 2 | 1 | 0.000255 | 1230 | 3844 | 0 | 188 | none |
| t08-baseline-0 | True | 5 | 4 | 0.001985 | 1228 | 5240 | 11914 | 642 | none |
| t08-baseline-1 | True | 5 | 4 | 0.001910 | 1228 | 5805 | 11322 | 627 | none |
| t08-baseline-2 | True | 5 | 4 | 0.001949 | 1228 | 5801 | 11345 | 700 | none |
| t09-baseline-0 | True | 2 | 1 | 0.000372 | 1234 | 3148 | 1045 | 172 | none |
| t09-baseline-1 | True | 2 | 1 | 0.000307 | 1234 | 3710 | 487 | 172 | none |
| t09-baseline-2 | True | 2 | 1 | 0.000253 | 1234 | 4197 | 0 | 175 | none |
| t10-baseline-0 | True | 2 | 1 | 0.000455 | 1234 | 3148 | 1124 | 319 | none |
| t10-baseline-1 | True | 2 | 1 | 0.000253 | 4 | 3720 | 552 | 293 | none |
| t10-baseline-2 | True | 2 | 1 | 0.000392 | 1234 | 3720 | 552 | 324 | none |
| t11-baseline-0 | True | 3 | 2 | 0.001017 | 1245 | 5441 | 5539 | 291 | none |
| t11-baseline-1 | True | 3 | 2 | 0.000940 | 1245 | 6011 | 4948 | 273 | none |
| t11-baseline-2 | True | 3 | 2 | 0.000886 | 1245 | 6476 | 4483 | 272 | none |
| t13-baseline-0 | True | 2 | 1 | 0.000316 | 1222 | 3136 | 641 | 165 | none |
| t13-baseline-1 | True | 2 | 1 | 0.000249 | 1222 | 3692 | 82 | 159 | none |
| t13-baseline-2 | True | 2 | 1 | 0.000252 | 1222 | 3692 | 82 | 165 | none |
| t15-baseline-0 | True | 4 | 3 | 0.001095 | 1242 | 11566 | 4744 | 525 | none |
| t15-baseline-1 | True | 4 | 3 | 0.001060 | 1242 | 12143 | 4348 | 541 | none |
| t15-baseline-2 | True | 4 | 3 | 0.000789 | 1242 | 14432 | 2044 | 529 | none |
| t16-baseline-0 | True | 2 | 1 | 0.000329 | 1228 | 3142 | 664 | 183 | none |
| t16-baseline-1 | True | 2 | 1 | 0.000259 | 1228 | 3724 | 82 | 177 | none |
| t16-baseline-2 | True | 2 | 1 | 0.000257 | 1228 | 3806 | 0 | 193 | none |
| t18-baseline-0 | True | 2 | 1 | 0.000329 | 1231 | 3145 | 675 | 181 | none |
| t18-baseline-1 | True | 2 | 1 | 0.000264 | 1231 | 3722 | 102 | 181 | none |
| t18-baseline-2 | True | 2 | 1 | 0.000252 | 1231 | 3824 | 0 | 181 | none |
