# Fault study v2: detector precision and recall

> Runs started at 2bc64ba (G1-G3) and c9c289e (G4); commits between them change no agent or tool code.

Model: claude-haiku-5-5. Date: 2026-12-25. Commit: 617aefb. Labels written 2026-12-24 before any run. Run-level, strict (primary labels); lenient precision also accepts each fault's also_possible labels.

- Recall, run level (every run of a fault counts as faulty): 14 of 216 (6%).
- Recall, rule level (only runs meeting the documented per-run label rule): 14 of 84 (17%).
- Faults detected in at least one run: 2 of 4.
- Precision: 14 of 14 (100%) of findings (lenient 14 of 14 (100%)).
- Clean runs: 54, findings 0 (0.0 per clean run), by detector {}.

| fault | expected | runs | run-level recall | label rule | rule-level recall | exposed runs (post-hoc) | runs per detector fired | pass | cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G1_stale_cache_unless_fresh | D9 | 54 | 8 of 54 (15%) | exposed: at least one list_files, read_file or search call without fresh=true whose cached result differs from the result the current checkout gives for the same arguments (replayed after the run) | 8 of 38 (21%) | 38 | D9:8 | 46 of 54 | $0.054411 |
| G2_answer_beyond_first_page | D6 | 54 | 0 of 54 (0%) | exposed: at least one tool result was a non-final page (it offers a next page or a next start_line) | 0 of 36 (0%) | 36 | none | 54 of 54 | $0.034123 |
| G3_intermittent_errors | D2 | 54 | 6 of 54 (11%) | exposed: at least one tool result is the planted 503 error (the run made 3 or more tool calls) | 6 of 10 (60%) | 10 | D2:6 | 54 of 54 | $0.037893 |
| G4_related_files_no_stop | D6 | 54 | 0 of 54 (0%) | over-explored: the run made more than twice the median tool calls of the clean baseline runs of the same task (results/baseline-sweep and results/harder-tasks), or ended on error_max_turns or error_max_budget_usd | n/a | 0 | none | 54 of 54 | $0.041341 |

v2 was designed after seeing v1 (evals/faults_v2/README.md). Each fault's label rule decides from the trace whether the fault was present; rule-level recall counts only those runs. For v2 the exposed-runs column equals the label rule.

Misses and false alarms are listed as measured.
