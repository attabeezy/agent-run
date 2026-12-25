# Architecture

Status: recorder, normalizer, six rule detectors, report, eval runner, compare, fault
scoring (v1 and v2), model reviewer and a Skill are built. Live on Haiku: probe-5, baseline
sweep, harder tasks, fault studies v1 and v2, one D5 check, two reviewer passes and Eval B.
Live on Sonnet: the held-out final (run once). Results are listed in the README.

## Pipeline

    claude_agent_sdk.query() --messages--> record.py --JSONL v1--> normalize.py
        --Step/Run--> detectors.py --Finding--> report.py --> report.md, findings.json
                                          review.py: Claude reads flagged spans only
    evals/tasks.jsonl + evals/faults/*.json --> doctor record --> runs/<sweep>/*.jsonl

| Module | Input | Output | Model calls |
| --- | --- | --- | --- |
| `record.py` | async iterator of SDK messages | one JSONL file per run (docs/TRACE_FORMAT.md v1), redacted | none itself; the live path wraps `query()` |
| `normalize.py` | JSONL | `Run` + list of `Step` | none |
| `detectors.py` | `Trace` | list of `Finding` | none, deterministic |
| `report.py` | traces | `report.md` ranked by estimated waste, `findings.json` | none |
| `live.py` | agent config + tasks | traces, grade lines, one ledger row per batch | yes, only with `--live` |
| `results.py` | a run directory | `results/<study>/` JSON, .md table, redacted raw traces | none |
| `compare.py` | two run directories | `compare.md`, `compare.json` (per arm, per task) | none |
| `estimate.py` | system prompt + tool schemas | per-run cost estimate | none |
| `review.py` | traces + findings | per-finding verdict (cause, change) added to `findings.json` | yes, only with `--live` (Haiku, structured output) |
| `faultscore.py`, `faultscore_v2.py` | fault run dirs + clean runs + labels | precision, run- and rule-level recall | none |

## Decisions

- **Own recorder, not `get_session_messages()`.** A fixed format we control, with redaction
  before anything touches disk.
- **Usage dedupe.** Several `AssistantMessage`s from one API turn share a `message_id` and
  repeat its usage. The recorder and normalizer count usage once per `message_id`, using the
  per-field maximum, which is correct whether the figures repeat or accumulate. Run totals
  come from `ResultMessage.usage`. `tests/test_record.py` checks that the per-message sum
  equals `ResultMessage.usage` on a fixture and that a naive sum does not.
- **Turns.** Turn N is the N-th unique assistant `message_id`. A tool result takes the turn
  of the call that produced it, so one turn number points at both.
- **Output tokens.** Measured on real runs: per-message `output_tokens` is a streaming
  snapshot, so per-turn output is rescaled to `ResultMessage.usage.output_tokens`. Billed
  totals come from `model_usage`, which includes about 1,240 input tokens per run that
  `usage` omits.
- **Failed runs are listed apart from waste.** D9 counts the whole run, so it would always
  top a waste ranking; the report gives it its own section.
- **Waste estimates are lower bounds.** Tool results are counted at 4 characters per token.
  A wasted result is counted once, though it is re-read on every later turn. Each finding
  states its method. D9 counts the whole run, since the run produced no usable answer.
- **Overlap.** A D1 finding inside a high-confidence D6 loop is dropped so the same calls are
  not counted twice. Other overlaps (for example D2 and D5 on the same failed call) are kept
  and the report says that totals can overlap.
- **Test agent isolation.** `repo_qa` uses a custom system prompt string, `tools=[]` (no
  Claude Code built-ins), only its four MCP tools in `allowed_tools`,
  `permission_mode="dontAsk"`, `setting_sources=[]`, `strict_mcp_config=True`, and always
  sets `max_turns` and `max_budget_usd`. The API key goes in `ClaudeAgentOptions(env=...)`.
  `run_tests` gets a minimal environment with no API keys and does not write to the target
  checkout (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`).
- **Live guard.** `doctor record` is a dry run unless `--live` is given. The live path loads
  `.env` only inside that branch, refuses if the ledger total plus the worst case
  (runs x `max_budget_usd`) would pass the $9 project cap, and writes its ledger row in a
  `finally` block so partial batches are still recorded.

## How this differs from existing Anthropic tools (draft for the README)

Source: DECISIONS.md, "Overlap with existing Anthropic material".

- The claude-api skill's `cost-optimize` and `harness-audit` read **source code and
  configuration** and suggest changes from what the code says it will do. Its
  `build-eval`/`hillclimb` build an evaluation for an application. The doctor starts from
  **recorded runs**: it reads what the agent actually did, names a specific failure pattern
  (D1 to D10), and cites the turn numbers and tool calls that show it. It then re-runs the
  task suite to check whether the suggested change helped.
- skill-creator drafts Skills, runs test prompts and benchmarks how a Skill triggers and
  what it outputs. It does not read agent traces or diagnose a run.
- Tracing products show what happened in a run. The doctor adds the diagnosis (which
  pattern, how much it cost, what to change) and the before-and-after check.

- Cookbook check (anthropics/claude-cookbooks at 6456e20, read 2026-12-23):
  `claude_agent_sdk/02_The_observability_agent.ipynb` connects an agent to the Git and
  GitHub MCP servers so it can monitor GitHub Actions and explain CI failures. "Observability"
  there means the agent observes a software system; it does not record or diagnose the
  agent's own runs. `05_Building_a_session_browser.ipynb` lists, reads, tags and forks the
  SDK's stored session transcripts for a UI; it is a possible input source for the doctor
  (instead of our recorder) but does no analysis. The shared `agent_visualizer` utilities
  print activity live. No overlap with pattern detection or fix verification found.

The two approaches are complementary: an audit of the code can find a missing `max_turns`
before any run; the doctor can find that a tool description causes repeated identical
calls, which is only visible in runs.

## Not built yet

Detectors D4, D7, D8 and D10; testing that Claude Code loads and triggers the Skill (its
commands were only run offline); a second test agent.
