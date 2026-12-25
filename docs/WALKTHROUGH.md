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
  findings, so these tasks leave no room to show a fix helping. Five harder dev tasks were
  merged on 2026-12-24; they passed 15 of 15, so the ceiling stayed.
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

## Fault study v2, Eval B and the held-out run

- **v2 was designed after seeing v1.** The faults act on every run or on a fixed share of
  calls. Labels and per-run label rules were committed before any v2 run
  (`evals/faults_v2/`). The planted error text was checked against D5's pattern so recall
  could not be true by construction again.
  - **G1:** stale cache unless `fresh=true`. 46 of 54 passed; 38 runs were exposed. All 8
    failures gave the stale revision's value, and D9 flagged all 8.
  - **G2:** small pages, answer not on page 1. 54 of 54 passed, no findings. Haiku paged
    or narrowed its searches.
  - **G3:** every third call fails with a transient 503. Only 10 runs made 3 or more calls.
    D2 fired on 6 of them, but retrying unchanged was correct, so D2's advice is wrong
    here.
  - **G4:** "Related files" footer and no stop rule. 54 of 54 passed. No run
    over-explored by the label rule.
  - Precision was 14 of 14, with 0 findings on 54 clean runs.
- **Eval B targeted G1.** It was the most common v2 pattern with an agent-side fix; G3
  points at a rule change instead. The revised config adds one sentence to three tool
  descriptions and was committed before any run. Both arms ran back to back on the 18 dev
  tasks x 3 (Haiku):
  - G1 passed 45 of 54; revised passed 54 of 54. Gains on h03, h04 and t04; no regressions.
  - D9 findings fell from 9 to 0, and every cached-tool call in the revised arm passed
    `fresh=true`.
- **Held-out final, run once.** Sonnet, the 5 held-out tasks x 3, frozen configs:
  - Baseline passed 15 of 15, G1 13 of 15 and revised 15 of 15.
  - The gain was on t06, with no regressions. Both G1 failures answered "not found" for an
    exception class missing from the stale file, and D9 correctly left them unflagged.
  - Unplanted: Sonnet passed arguments that read_file does not have. D5 fired on 4 of 15
    baseline runs and 9 of 15 G1 runs, and caught every case. In 12 of them the argument was
    `end_line` (4 baseline, 8 G1); the ninth G1 run passed `"r": "x"`. The revised arm had
    none (`results/derived-facts/`).
- **Model reviewer, live.** It ran on 34 flagged spans, and the builder agent (not a human)
  checked each verdict.
  - With tool descriptions only, its stated cause was correct on 14. It misread F5's
    undocumented `range` argument as one that does not exist.
  - With input schemas added to the request, its cause was correct on 24.
  - In both passes it mostly blamed partial reads for G1, not the stale cache.
  - docs/CASES.md has these three stories with turn numbers.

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
6. **The reviewer was given the wrong context.** It received the baseline tool descriptions
   for every run, and no schemas. It now gets each run's own descriptions and input
   schemas; see the reviewer result above.
7. **A clean-clone test run failed once** (18 failed, 1 error) and could not be reproduced
   in later clones (gate runs 5 of 5 and 3 of 3, plus ad hoc clones). The log was lost,
   so the cause is unknown. The gate is now
   deterministic and keeps its log on failure (`scripts/clean_clone_check.sh`): locked
   install, its own pytest basetemp, no pytest cache, `src` on the path.
8. **The redactor missed user names outside the literal home path.** Claude Code's
   persisted-output notices name a dash-encoded project folder
   (`~/.claude/projects/-home-<user>-Projects-...`), which the home-path replacement did not
   match. It leaked into 6 committed v1 F2 traces. The release check found it. The redactor
   now also covers the dash-encoded form, other `/home/<user>` and `/Users/<user>` paths, and
   `pytest-of-<user>`. A test fails on the old code. The 6 files were re-redacted in place by
   `scripts/reredact_traces.py`. Only the matched substring changed. Detector findings on
   those files are identical. Git history still contains the old text.

## Where it is weak

See the README's limitations section. In short:

- The tasks are too easy for Haiku, and most planted faults left it unaffected.
- Eval B fixes a planted fault, not one found in the wild.
- No human has checked the reviewer's verdicts.
- Two fault recalls are partly true by construction.
- D4, D7, D8 and D10 are not implemented.
- Waste estimates assume 4 characters per token.
- There is only one test agent and one target repository.
