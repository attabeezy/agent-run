# Fault study v2 (repo_qa)

v2 was designed on 2026-12-24 after seeing the v1 results (results/fault-study). v1 is
unchanged: its faults, labels and results stay as published. In v1 the agent passed all 312
runs and most faults never changed its behaviour (F3 errors were never hit; F6 and F8 were
seen but ignored). v2 plants faults that act on every run or on a fixed share of calls, so
the agent has to cope with them.

Lessons applied from v1:
- No planted text copies a detector pattern. In v1, F5's error text began with "Input
  validation error", which D5 matches, so F5 recall was largely by construction. The v2
  error text ("Service temporarily unavailable (503) ...") does not match D5_PATTERN; a
  test checks this.
- Each fault has a per-run label rule, written here before any v2 run, so recall is
  measured only on runs where the fault was present.

| id | planted fault | expected | also possible | per-run label rule |
| --- | --- | --- | --- | --- |
| G1_stale_cache_unless_fresh | list/read/search serve ibn-llm@77a56d3 unless fresh=true | D9 | | a cached result differed from current |
| G2_answer_beyond_first_page | 25-line, 5-match, 8-entry pages; src/ hits last | D6 | D9 | saw a non-final page |
| G3_intermittent_errors | every 3rd call fails with a transient 503 | D2 | D6 | received the planted 503 |
| G4_related_files_no_stop | "Related files" footer, no stop rule, max_turns 20 | D6 | D1 | > 2x baseline median calls, or hit a limit |

Expected weak spots, stated before running: G1 and G4 have no direct detector, so low
recall is expected. For G3, a D2 finding points at the right place but gives the wrong
advice, because retrying unchanged is correct for a transient error.

Clean comparison runs: the 54 baseline runs on the 18 dev tasks (results/baseline-sweep,
13 tasks, and results/harder-tasks, 5 tasks). Plan: 18 dev tasks x 3 reps x 4 faults = 216
runs on claude-haiku-5-5, per-run budget cap $0.02.

Results: `results/fault-study-v2/fault-study-v2.md` (scored 2026-12-25). G4 was interrupted by
an operator stop after 17 runs on 2026-12-24; those runs were discarded (cost in the ledger)
and G4 was rerun in full from a clean tree with the same frozen design.
