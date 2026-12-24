# Fault study: detector precision and recall

> POST-HOC: rescored after D1/D3 were changed (bd3613a) to handle Claude Code persisted-output previews, a harness behaviour found in these runs. The primary score is fault-study.md.

Model: claude-haiku-5-5. Date: 2026-12-24. Commit: eea347b. Labels written 2026-12-23 before any run. Run-level, strict (primary labels); lenient precision also accepts each fault's also_possible labels.

- Recall, run level (every run of a fault counts as faulty): 21 of 312 (7%).
- Recall, rule level (only runs meeting the documented per-run label rule): 21 of 237 (9%).
- Faults detected in at least one run: 2 of 8.
- Precision: 27 of 41 (66%) of findings (lenient 40 of 41 (98%)).
- Clean runs: 39, findings 0 (0.0 per clean run), by detector {}.

| fault | expected | runs | run-level recall | label rule | rule-level recall | exposed runs (post-hoc) | runs per detector fired | pass | cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1_vague_descriptions | D4 (not implemented) | 39 | 0 of 39 (0%) | every run | 0 of 39 (0%) | - | none | 39 of 39 | $0.026410 |
| F2_unpaginated_results | D3 | 39 | 3 of 39 (8%) | a tool result above 20,000 characters | 3 of 3 (100%) | 3 | D1:1, D3:3 | 39 of 39 | $0.032148 |
| F3_unhelpful_errors | D2 | 39 | 0 of 39 (0%) | at least one tool error | n/a | 0 | none | 39 of 39 | $0.028190 |
| F4_missing_stop_condition | D6 | 39 | 0 of 39 (0%) | every run | 0 of 39 (0%) | - | none | 39 of 39 | $0.035973 |
| F5_undocumented_argument_format | D5 | 39 | 18 of 39 (46%) | every run | 18 of 39 (46%) | 18 | D2:13, D5:18 | 39 of 39 | $0.030111 |
| F6_stale_result_hint | D1 | 39 | 0 of 39 (0%) | every run | 0 of 39 (0%) | 39 | none | 39 of 39 | $0.027057 |
| F7_no_verification | D9 | 39 | 0 of 39 (0%) | the run is graded | 0 of 39 (0%) | - | none | 39 of 39 | $0.020787 |
| F8_pagination_without_cursor | D1 | 39 | 0 of 39 (0%) | every run | 0 of 39 (0%) | 21 | none | 39 of 39 | $0.028022 |

Partly true by construction (labels and planted faults were fixed before any run and are not changed):
- F2_unpaginated_results: the F2 label rule (result > 20,000 chars) equals the D3 threshold, so rule-level F2 recall on D3 is true by construction.
- F5_undocumented_argument_format: the planted F5 error text starts with 'Input validation error', which D5_PATTERN matches, so F5 recall on D5 is largely by construction.

The more meaningful evidence is the false-alarm rate on clean runs, recall on the other faults, and the unplanted real failure in the target repo (the ibn-llm FlowConflict-ODL.csv hash mismatch behind task t14).

Exposed runs (post-hoc diagnostic, added after the runs, not a label): runs whose tool output shows the planted condition (F2 result > 20,000 chars, F3 'Error.', F5 validation error, F6 stale note, F8 'call again'). A fault that was exposed but did not change the agent's behaviour leaves nothing for a run-evidence detector to find.

Misses and false alarms are listed as measured.
