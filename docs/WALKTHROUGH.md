# Walkthrough

This document covers how agent-run-doctor works, the main decisions behind it, what the
first real runs showed, and the bugs those runs exposed.

## What it does

You point it at recorded runs of a Claude Agent SDK agent. Six deterministic rules look
for known waste and failure patterns. Each finding gives the turns and evidence, an
estimate of the tokens involved, and a suggested change. An optional model review
explains each flagged span. The eval runner and `compare` then check whether a change
helped on the same tasks.

## Pipeline

1. **Record** (`record.py`). Wraps `claude_agent_sdk.query()` and writes one JSONL line per
   message, tool call, tool result, error and final result. Secrets, emails and the home
   path are redacted before anything is written to disk.
2. **Normalize** (`normalize.py`). Converts the lines into Steps (model, tool_call,
   tool_result, error) and one Run (task, config, outcome, cost, tokens). A "model turn" is
   one API message_id; a tool result takes the turn of its call. The SDK's `num_turns`
   counts differently, and evidence says which unit it uses.
3. **Detect** (`detectors.py`). D1 repeated identical call, D2 retry without change, D3
   oversized result, D5 invalid arguments, D6 loop or run ended on a limit, D9 confident
   wrong answer. These are plain Python with thresholds as constants. There are no model
   calls in this step.
4. **Report** (`report.py`). Failed runs (D9) come first, in their own section. Waste
   findings are ranked by estimated tokens. The total is deduplicated by turn, so
   overlapping findings (for example D2 and D5 on the same failed call) are not counted
   twice.
5. **Review** (`review.py`, optional, costs money). Claude reads only the flagged span and
   returns a structured verdict through `output_config.format`: whether it agrees with the
   rule, the cause, and one concrete change.
6. **Evaluate** (`live.py`, `compare.py`, `faultscore.py`).
   - `doctor eval` runs configs over the task suite under spend guards.
   - `compare` reports pass counts, turns, tokens, cost, latency, and gains and regressions
     per task.
   - `score-faults` measures the detectors against planted faults.

## Decisions and trade-offs

- **Rules first, model second.** Rules are cheap, repeatable and checkable. The model only
  explains spans the rules already flagged, so it cannot invent findings, and review costs
  cents.
- **Own recorder.** It gives a stable, documented format that is redacted at write time,
  instead of parsing Claude Code's session files.
- **An isolated test agent.** `repo_qa` uses a custom system prompt and only its four tools
  (no Claude Code built-ins). It loads no user or project settings and always sets
  `max_turns` and `max_budget_usd`. What we measure is the configuration we describe.
- **Labels before runs.** Each planted fault's expected detector was committed before any
  live run and never edited. Where a label rule equals a detector threshold (F2 and D3), or
  the planted error text is what the detector looks for (F5 and D5), the results say the
  recall is partly true by construction.
- **Spend guards.** Every live path checks the ledger and the worst case
  (runs x per-run budget) before starting. Sweeps can hard-stop at a ledger total, and
  they abort early if the first runs cost far more than the baseline.

## What the first real runs showed

- **The baseline was a ceiling.** It passed 39 of 39 (13 tasks x 3) with no detector
  findings, so these tasks leave no room to show a fix helping. Harder dev tasks are
  proposed in `evals/tasks_proposed.jsonl`.
- **Most planted faults did not change Haiku's behaviour.** All 312 faulty runs passed.
  - F6 (a stale-result hint on every result) and F8 ("call again" with no cursor, seen in 21
    runs) produced no repeated calls.
  - F3 (terse errors) never fired, because no run hit a tool error.
  - F4 (no stop condition) still finished in a median of 3 turns.
  - Only F5 (undocumented argument format; 18 runs hit a validation error) and F2 (3 runs
    with a result over 20,000 chars) left evidence, and the detectors found it.
  - Clean runs had 0 false alarms in 39.

  Low recall here mostly means "nothing happened to detect". It does not mean the
  detectors missed visible patterns. See `results/fault-study/fault-study.md`.

## Bugs found and fixed with real runs

1. **Output tokens were undercounted.** Each AssistantMessage's `output_tokens` is an early
   streaming snapshot. For t01 the per-message figures summed to 60, but the ResultMessage
   reported 296. Per-turn output is now rescaled to the ResultMessage total. Input and cache
   figures match exactly once deduped per message_id; a test checks this on every committed
   real trace.
2. **Billed input tokens were missing.** `ResultMessage.usage` showed 4 to 8 input tokens per
   run, but `model_usage` and `total_cost_usd` include about 1,240 more. Repricing
   `model_usage` at list prices reproduces `total_cost_usd` exactly
   (`scripts/cost_checks.py`). The ledger and D9 now use `model_usage`.
3. **The per-run budget override never reached live runs.** `--max-budget-usd` changed only
   the dry-run plan. A test that inspects the options passed to `query()` caught it before
   the fault study ran.
4. **D9 flagged honest answers.** The agent is told to answer "not found" when it cannot
   find the answer, and D9 treated that as a confident claim. Separately, a hedge word
   anywhere in the reply hid a wrong final answer. D9 now reads only the `ANSWER:` line.
5. **Claude Code persists large tool results.** In F2, results above roughly 50 KB were
   saved to a file. The agent got a 2 KB preview headed by a file path that differs on every
   call. Because of that path, D1 missed a real repeated call (the hashes differed), and D3
   undercounted the size. D1 and D3 now recognise the preview. The fault study was
   rescored and the new score is labelled post-hoc
   (`results/fault-study/fault-study-posthoc-persisted.md`); the primary score is unchanged.

## Where it is weak

See the README's limitations section. In short:

- The tasks are too easy for Haiku.
- Two fault recalls are partly true by construction.
- D4, D7, D8 and D10 are not implemented.
- Waste estimates assume 4 characters per token.
- There is only one test agent and one target repository.
