# agent-run

Point it at your agent's runs. It tells you what is going wrong, what to change, and whether the change worked.

Status: under construction.

## Results

| study | model | date | runs | pass | cost |
| --- | --- | --- | --- | --- | --- |
| probe-5 (baseline repo_qa, 5 tasks) | claude-haiku-5-5 | 2026-12-23 | 5 | 5 of 5 | $0.003974 total |
| baseline sweep, fault study, before/after | | | | not run | |

Source: `results/probe-5/2026-12-23-baseline-haiku.json`, produced by `doctor results`. Detector findings on these 5 runs: none.

## Quick start

    uv sync
    uv run doctor demo          # offline, analyses a real recorded trace from results/probe-5
    uv run doctor demo --fixture   # hand-written FIXTURE trace that triggers five detectors
    uv run pytest -q
    uv run doctor analyse runs/<sweep>                       # your recorded traces
    uv run doctor record --agent repo_qa --tasks evals/tasks.jsonl   # dry run, no API calls
    uv run doctor eval --study s --configs baseline,F2_unpaginated_results   # dry run
    uv run doctor compare runs/s/baseline runs/s/F2_unpaginated_results
    uv run doctor estimate --agent repo_qa                   # offline cost estimate

`doctor record` and `doctor eval` make no API call unless `--live` is given.

## More

- docs/ARCHITECTURE.md: pipeline, decisions, how this differs from Anthropic's claude-api and skill-creator skills.
- docs/COST_ESTIMATE.md: measured cost per run and projected sweep costs.
- evals/faults/README.md: planted faults and their expected detector labels.
