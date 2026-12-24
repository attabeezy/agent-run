# d5-probe: real-validation-error

Models: claude-haiku-5-5. Date: 2026-12-24. Commit: 341ff9b-dirty. Runs: 1. Source: `doctor results d5-probe --study d5-probe --name real-validation-error`.

Pass: 0 of 1. Cost: $0.000517 total, $0.000517 mean, $0.000517 max per run. Turns: median 2, max 2. Latency: median 3351 ms, max 3351 ms. Runs with detector findings: 1 of 1.

| run_id | passed | turns | tool calls | cost_usd | billed input | cache read | cache write | output | findings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| d5-probe-0 | None | 2 | 1 | 0.000517 | 1263 | 1854 | 1987 | 248 | D5 |

Outcome (recorded before any change to D5): the SDK's own schema validation returned
`Input validation error: 'path' is a required property` for a read_file call without the
required `path`. This text comes from the in-process MCP server in claude_agent_sdk
(`__init__.py`, jsonschema validation), not from a Claude Code `InputValidationError`.
D5_PATTERN matched it and D5 produced one finding at turn 1. Command:
`uv run python scripts/d5_probe.py --live` (1 run, $0.000517).
