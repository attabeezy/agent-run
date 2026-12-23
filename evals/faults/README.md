# Planted faults (repo_qa)

Each file is one variant of the baseline `agents/repo_qa` config with one known fault.
The expected detector label was written on 2026-12-23, before any run. `doctor record
--config <id>` applies a variant. No variant has been run yet.

| id | planted fault | expected | also possible |
| --- | --- | --- | --- |
| F1_vague_descriptions | one-word tool descriptions, no parameter descriptions | D4 (not implemented) | D5, D1 |
| F2_unpaginated_results | whole files, whole tree, all matches | D3 | |
| F3_unhelpful_errors | every error is just "Error." | D2 | D6 |
| F4_missing_stop_condition | stop and "not found" rules removed, max_turns 20 | D6 | D1 |
| F5_undocumented_argument_format | read_file needs `range` as START:END, undocumented | D5 | D2 |
| F6_stale_result_hint | results say they may be stale, call again | D1 | D6 |
| F7_no_verification | evidence rule removed, answer from names and memory | D9 | |
| F8_pagination_without_cursor | "more results, call again" with no page parameter | D1 | D6 |

Known limits before running: F1 targets D4, which is not implemented, so it is an
expected miss. F2, F3 and F7 only show on runs that touch a large file, hit an error, or
are graded, respectively; the per-run label rule is in each file's `rationale`.
