# agent-run

Point it at your agent's runs. It tells you what is going wrong, what to change, and whether the change worked.

Status: under construction. Eval B (do fixes help) not run yet.

## Results

All runs: `repo_qa` agent on `claude-haiku-5-5`, target repo ibn-llm @ f425ea5, 2026-12-23/24.

| study | runs | pass | detector findings | cost | source |
| --- | --- | --- | --- | --- | --- |
| probe-5 (baseline, 5 tasks x 1) | 5 | 5 of 5 | none | $0.003974 | `results/probe-5/` |
| baseline sweep (13 dev tasks x 3) | 39 | 39 of 39 | none (0 false alarms) | $0.026968 | `results/baseline-sweep/` |
| fault study (8 planted faults x 13 tasks x 3) | 312 | 312 of 312 | 21 of 312 runs detected (7%); 2 of 8 faults | $0.228699 | `results/fault-study/fault-study.md` |
| real SDK validation error check (D5) | 1 | - | D5 matched | $0.000517 | `results/d5-probe/` |
| before/after fix, held-out final | | not run | | | |

Fault study detail: precision 21 of 34 findings (62%) strict, 34 of 34 lenient, 0
findings on 39 clean runs. Most planted faults did not change Haiku's behaviour on these
tasks (every faulty run passed), so low recall mostly reflects "nothing to detect". F2 and
F5 recall is partly true by construction (see limitations). A post-hoc rescore after a
harness-related detector fix is in `results/fault-study/fault-study-posthoc-persisted.md`.

## Quick start

    uv sync
    uv run doctor demo             # offline, analyses a real recorded trace from results/probe-5
    uv run doctor demo --fixture   # hand-written FIXTURE trace that triggers five detectors
    uv run pytest -q
    uv run doctor analyse runs/<sweep>          # writes doctor-out/<sweep>/report.md
    uv run doctor record --agent repo_qa --tasks evals/tasks.jsonl   # dry run, no API calls
    uv run doctor eval --study s --configs baseline,F2_unpaginated_results   # dry run
    uv run doctor compare runs/s/baseline runs/s/F2_unpaginated_results
    uv run doctor score-faults                  # Eval A from runs/fault-study
    uv run doctor review runs/<sweep>           # model review of flagged spans, dry run

`record`, `eval` and `review` make no API call unless `--live` is given. Final runs use
`--split held-out`, which runs only the 5 held-out tasks.

## How it works

    query() --> record.py (JSONL, redacted) --> normalize.py (Steps, Run)
        --> detectors.py (D1 D2 D3 D5 D6 D9, plain Python) --> report.md / findings.json
        --> review.py (optional: Claude reads only flagged spans, structured output)
    eval runner (doctor eval) --> compare.md (baseline vs revised), score-faults (Eval A)

Anthropic's claude-api skill (`cost-optimize`, `harness-audit`) audits source code and
configuration, and skill-creator benchmarks Skills. This tool starts from recorded runs,
names a pattern with the turns that show it, and re-runs the tasks to check a fix. Details
are in docs/ARCHITECTURE.md and docs/WALKTHROUGH.md.

## Limitations

- The tasks are too easy. The baseline passed 39 of 39, so Eval B has no headroom yet.
  Harder dev tasks are proposed in `evals/tasks_proposed.jsonl` and are not merged.
- Planted faults mostly did not take effect on Haiku. Recall of 21 of 312 runs says more
  about the faults than about the detectors. F3 was never exposed (no run hit an error).
- F2 and F5 recall is partly true by construction. The F2 label rule equals the D3
  threshold, and the planted F5 error text is what D5 matches. The more meaningful
  evidence is 0 false alarms on 39 clean runs, the other faults, and the unplanted real
  failure in the target repo: the committed FlowConflict-ODL.csv does not match its pinned
  hash (task t14).
- D4, D7, D8 and D10 are not implemented, so F1 (vague descriptions, labelled D4) is an
  expected miss.
- Waste estimates assume 4 characters per token and count a wasted result once.
- One agent, one target repo, one model (Haiku) so far. Sonnet figures are projections.
- The model reviewer is tested only with a fake client; it has not been run live.
- probe-5 ran before f8b8771 (pinned run_tests dependencies, per-model budgets). Its
  baseline prompt and tools are the same.

## More

- docs/WALKTHROUGH.md: design decisions, what the runs showed, bugs found and fixed.
- docs/ARCHITECTURE.md: pipeline, decisions, comparison with Anthropic tools.
- docs/COST_ESTIMATE.md: measured cost per run and projected sweep costs.
- evals/faults/README.md: planted faults and their expected labels (written before any run).
- ledger.csv: every dollar spent.
