# agent-run-doctor

Point it at your agent's runs. It tells you what is going wrong, what to change, and whether the change worked.

Status: under construction. Offline core only. Results: not run (no live agent run has been made).

## Quick start

    uv sync
    uv run doctor demo          # offline, analyses a hand-written FIXTURE trace
    uv run pytest -q
    uv run doctor analyse runs/<sweep>                       # your recorded traces
    uv run doctor record --agent repo_qa --tasks evals/tasks.jsonl   # dry run, no API calls
    uv run doctor estimate --agent repo_qa                   # offline cost estimate

The demo trace in `tests/fixtures/traces/demo.jsonl` is hand-written, not recorded. It will
be replaced by a real trace once live runs are approved.

## More

- docs/ARCHITECTURE.md: pipeline, decisions, how this differs from Anthropic's claude-api and skill-creator skills.
- docs/COST_ESTIMATE.md: estimated cost of the first live sample.
- evals/faults/README.md: planted faults and their expected detector labels.
