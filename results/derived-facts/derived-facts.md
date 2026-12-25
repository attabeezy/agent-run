# Derived facts

Computed by `scripts/derived_facts.py` from committed traces. Commit: e6063c2. Date: 2026-12-25.

| study | arm | runs | passed | runs using fresh | cached calls with fresh | runs exposed to stale content | runs with unknown argument |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fault-study-v2 | G1_stale_cache_unless_fresh | 54 | 46 | 25 | 56 of 145 | 38 | none |
| eval-b | G1_stale_cache_unless_fresh | 54 | 45 | 24 | 50 of 139 | 39 | none |
| eval-b | G1R_fresh_guidance | 54 | 54 | 45 | 95 of 95 | 0 | none |
| held-out-final | baseline | 15 | 15 | 0 | 0 of 25 | n/a | end_line: 4 |
| held-out-final | G1_stale_cache_unless_fresh | 15 | 13 | 4 | 11 of 47 | 12 | end_line: 8, r: 1 |
| held-out-final | G1R_fresh_guidance | 15 | 15 | 12 | 22 of 22 | 0 | none |

Held-out sweep, guard projection after the first 10 runs (reconstructed; the printed line was lost): $0.4946 of new spend, ledger $1.0727. Ledger before the sweep: $0.578106.
