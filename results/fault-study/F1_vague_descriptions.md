# fault-study: F1_vague_descriptions

Models: claude-haiku-5-5. Date: 2026-12-23. Commit: c6c43e2-dirty. Runs: 39. Source: `doctor results F1_vague_descriptions --study fault-study --name F1_vague_descriptions`.

Pass: 39 of 39. Cost: $0.026410 total, $0.000677 mean, $0.002072 max per run. Turns: median 3, max 5. Latency: median 7157 ms, max 15177 ms. Runs with detector findings: 0 of 39.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t01-F1_vague_descriptions-0 | True | 3 | 2 | 0.000910 | 1246 | 3541 | 4651 | 337 | none |
| t01-F1_vague_descriptions-1 | True | 3 | 2 | 0.000724 | 1246 | 5051 | 3145 | 311 | none |
| t01-F1_vague_descriptions-2 | True | 3 | 2 | 0.000724 | 1246 | 5051 | 3141 | 312 | none |
| t03-F1_vague_descriptions-0 | True | 3 | 2 | 0.000792 | 1244 | 4541 | 3778 | 299 | none |
| t03-F1_vague_descriptions-1 | True | 3 | 2 | 0.000723 | 1244 | 5110 | 3201 | 295 | none |
| t03-F1_vague_descriptions-2 | True | 3 | 2 | 0.000732 | 1244 | 5110 | 3205 | 312 | none |
| t04-F1_vague_descriptions-0 | True | 3 | 2 | 0.000972 | 1234 | 4379 | 4132 | 577 | none |
| t04-F1_vague_descriptions-1 | True | 2 | 1 | 0.000469 | 1232 | 2918 | 539 | 498 | none |
| t04-F1_vague_descriptions-2 | True | 3 | 2 | 0.000853 | 1234 | 5488 | 3329 | 518 | none |
| t05-F1_vague_descriptions-0 | True | 3 | 2 | 0.001019 | 1251 | 5099 | 4787 | 490 | none |
| t05-F1_vague_descriptions-1 | True | 3 | 2 | 0.001000 | 1251 | 5673 | 4209 | 584 | none |
| t05-F1_vague_descriptions-2 | True | 3 | 2 | 0.000953 | 1251 | 5673 | 4205 | 491 | none |
| t07-F1_vague_descriptions-0 | True | 2 | 1 | 0.000326 | 1230 | 2350 | 700 | 184 | none |
| t07-F1_vague_descriptions-1 | True | 2 | 1 | 0.000281 | 1230 | 2915 | 135 | 223 | none |
| t07-F1_vague_descriptions-2 | True | 2 | 1 | 0.000254 | 1230 | 3050 | 0 | 201 | none |
| t08-F1_vague_descriptions-0 | True | 5 | 4 | 0.002072 | 1228 | 4489 | 12377 | 715 | none |
| t08-F1_vague_descriptions-1 | True | 5 | 4 | 0.002009 | 1228 | 5050 | 11820 | 716 | none |
| t08-F1_vague_descriptions-2 | True | 4 | 3 | 0.001511 | 1228 | 5046 | 8199 | 625 | none |
| t09-F1_vague_descriptions-0 | True | 2 | 1 | 0.000373 | 1234 | 2354 | 1045 | 191 | none |
| t09-F1_vague_descriptions-1 | True | 3 | 2 | 0.000421 | 1234 | 2856 | 1280 | 218 | none |
| t09-F1_vague_descriptions-2 | True | 2 | 1 | 0.000301 | 1234 | 2916 | 483 | 176 | none |
| t10-F1_vague_descriptions-0 | True | 2 | 1 | 0.000439 | 1234 | 2354 | 1124 | 304 | none |
| t10-F1_vague_descriptions-1 | True | 2 | 1 | 0.000385 | 1234 | 2926 | 552 | 326 | none |
| t10-F1_vague_descriptions-2 | True | 2 | 1 | 0.000335 | 1234 | 3478 | 0 | 353 | none |
| t11-F1_vague_descriptions-0 | True | 3 | 2 | 0.001000 | 1245 | 4243 | 5525 | 285 | none |
| t11-F1_vague_descriptions-1 | True | 3 | 2 | 0.000933 | 1245 | 4820 | 4948 | 284 | none |
| t11-F1_vague_descriptions-2 | True | 3 | 2 | 0.000881 | 1245 | 5285 | 4483 | 286 | none |
| t13-F1_vague_descriptions-0 | True | 2 | 1 | 0.000313 | 1222 | 2342 | 638 | 175 | none |
| t13-F1_vague_descriptions-1 | True | 2 | 1 | 0.000251 | 1222 | 2898 | 82 | 179 | none |
| t13-F1_vague_descriptions-2 | True | 2 | 1 | 0.000250 | 1222 | 2898 | 86 | 176 | none |
| t15-F1_vague_descriptions-0 | True | 4 | 3 | 0.000955 | 1240 | 5955 | 4304 | 466 | none |
| t15-F1_vague_descriptions-1 | True | 4 | 3 | 0.000889 | 1240 | 6576 | 3678 | 479 | none |
| t15-F1_vague_descriptions-2 | True | 4 | 3 | 0.000679 | 1240 | 8624 | 1769 | 496 | none |
| t16-F1_vague_descriptions-0 | True | 2 | 1 | 0.000327 | 1228 | 2348 | 671 | 193 | none |
| t16-F1_vague_descriptions-1 | True | 2 | 1 | 0.000259 | 1228 | 2930 | 86 | 192 | none |
| t16-F1_vague_descriptions-2 | True | 2 | 1 | 0.000259 | 1228 | 3016 | 0 | 213 | none |
| t18-F1_vague_descriptions-0 | True | 2 | 1 | 0.000322 | 1231 | 2351 | 674 | 183 | none |
| t18-F1_vague_descriptions-1 | True | 2 | 1 | 0.000258 | 1231 | 2927 | 105 | 186 | none |
| t18-F1_vague_descriptions-2 | True | 2 | 1 | 0.000257 | 1231 | 2927 | 98 | 185 | none |
