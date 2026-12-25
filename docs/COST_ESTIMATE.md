# Cost per run: measured (Haiku) and projected (Sonnet)

Source: `results/probe-5/2026-12-23-baseline-haiku.json` (5 real baseline repo_qa runs on
`claude-haiku-5-5`, tasks t01, t03, t04, t05, t07, commit 77d186a, ledger row 2026-12-23).
Pass 5 of 5. Turns median 3, max 4. Total $0.003974.

## Measured, Haiku 5.5 (n = 5)

| | mean per run | max per run |
| --- | --- | --- |
| cost (ResultMessage.total_cost_usd) | $0.000795 | $0.001314 |
| billed tokens per run (model_usage, mean) | 1,241 input, 3,233 cache write, 5,805 cache read, 417 output | |

Checks:

- Repricing each run's `model_usage` at $0.10 / $0.50 per MTok, cache write 1.25x, cache
  read 0.1x reproduces `total_cost_usd` to the 6th decimal on all 5 runs, so the price table
  in DECISIONS.md holds for these runs.
- `model_usage` counts about 1,240 uncached input tokens per run that `ResultMessage.usage`
  does not (usage shows 4 to 8 input tokens), apparently from a call outside the main
  loop that was not identified.
  The ledger now takes tokens from `model_usage`. The first ledger row (probe-5) was written
  before that fix: its cost is correct, its input_tokens column (30) undercounts.
- The first turn's cached prefix is about 1,840 tokens (system prompt, tool schemas, task
  and harness additions). The char/4 estimate below guessed 1,693 including an assumed
  1,000-token overhead.
- Later runs read the system prefix from cache written by earlier runs (cache read on
  turn 1 of t03 to t07), so back-to-back runs are cheaper than isolated ones.

Reproduce the repricing and prefix figures: `uv run python scripts/cost_checks.py
results/probe-5/raw`. probe-5 ran at f0b81fd, before f8b8771 (pinned
run_tests dependencies, per-model budgets); the baseline prompt and tools were unchanged.

## Measured at scale (2026-12-23/24)

| sweep | runs | total | mean per run | max per run |
| --- | --- | --- | --- | --- |
| baseline, 13 tasks x 3 | 39 | $0.026968 | $0.000691 | $0.001985 |
| fault study, 8 faults x 13 x 3 | 312 | $0.228699 | $0.000733 | $0.003230 |

Faulty runs cost about 1.06x baseline on average, not the 3x assumed above; the early-abort
check (first 20 faulty runs above 3x baseline mean) did not trigger. Sources:
`results/baseline-sweep/`, `results/fault-study/F*.md`, ledger.csv.

## Ledger note

The first ledger row (2026-12-23T21:57:39Z, note `probe-5 baseline`) was written before
the ledger switched to `model_usage` tokens. Its cost_usd ($0.003974, from
`total_cost_usd`) is correct; its input_tokens value (30) omits about 1,240 tokens per run
and should not be summed with later rows. The row is left as written (lead decision,
2026-12-23).

## Cache-read prices (corrected 2026-12-25)

Cache reads are priced per model: Haiku 5.5 $0.01 per MTok (0.1x input) and Sonnet 5.5
$0.10 per MTok (0.05x input). The estimator (`src/doctor/estimate.py`) and
`scripts/cost_checks.py` used 0.1x for both models until 2026-12-25. With the per-model
price, repricing `model_usage` reproduces `total_cost_usd` on all 45 held-out Sonnet traces
(a test checks this). Only estimates and projections were affected. Recorded costs, the
ledger and every results file come from `total_cost_usd` and are unchanged.

## Projected, Sonnet 5.5

Same token counts at $2 / $10, written on 2026-12-23 as "exactly 20x Haiku on every
component": mean $0.0159, max $0.0263 per run. That overstates cache reads, which cost 10x
Haiku, not 20x (see above). Measured on the held-out final, the Sonnet baseline mean was
$0.010532 per run (`results/held-out-final/baseline.md`). Sonnet may take more or fewer turns and think more; a 2x margin gives
about $0.032 per run. This is a projection, not a measurement.

Per-run budget: the char/4 estimate suggested $0.30 for Sonnet. Measured numbers support
`max_budget_usd = 0.10` (about 6x the projected mean, 3.8x the projected max). With 0.30,
the live guard (ledger + runs x max_budget_usd must stay under $9) would refuse any batch of
30 or more Sonnet runs.

## Proposed sweeps (planned 2026-12-23; superseded by what ran)

What actually ran is in the README results table and ledger.csv.

Expected cost uses the measured Haiku mean ($0.000795) or the projected Sonnet mean
($0.0159). Worst case is runs x max_budget_usd, which is what the live guard checks.

| sweep | runs | expected | worst case (budget cap) |
| --- | --- | --- | --- |
| Baseline Haiku: 13 tasks x 3 | 39 | $0.031 | $1.95 at $0.05 |
| Fault study Haiku: 8 faults x 13 tasks x 3 (clean runs = baseline sweep) | 312 | $0.74 (assumes faulty runs cost 3x baseline) | $3.12 at $0.01 per run |
| Fault study Haiku, 2 reps | 208 | $0.50 | $2.08 at $0.01 |
| Final Sonnet held-out: 5 tasks x 3 x 2 arms (baseline, revised). Superseded: 3 arms (baseline, G1, G1R) x 15 = 45 runs ran for $0.590839 (`results/held-out-final/`) | 30 | $0.48 ($0.95 with 2x margin) | $3.00 at $0.10 |
| Optional Sonnet all tasks: 18 x 3 x 2 arms | 108 | $1.72 ($3.43 with 2x margin) | $10.80 at $0.10, must be split |

For the fault study, `max_budget_usd = 0.01` per Haiku run is 7.6x the largest measured
run, but F4 (no stop condition, max_turns 20) and F2 (unpaginated results) are expected to
cost several times a baseline run; some of those runs may hit the cap, which is itself a
D6 signal. The 3x factor for faulty runs is an assumption.

---

# Superseded: char/4 estimate before any run (kept for comparison)


Produced by `uv run doctor estimate --agent repo_qa --turns 10` on 2026-12-23. Token
counts are characters / 4, not tokenizer counts. Per-turn output, per-turn tool-result size
and the 1,000-token harness overhead (API tool-use preamble plus anything the Agent SDK
adds) are assumptions to be replaced by the first 5 measured runs. Prices from
DECISIONS.md: Haiku 5.5 $0.10 / $0.50 per MTok, Sonnet 5.5 $2 / $10 per MTok, cache read
0.1x input, 5-minute cache write 1.25x input.

```
Cost estimate for one repo_qa (baseline) run (ESTIMATE, not measured)
Method: characters / 4 (estimate, not a tokenizer count); assumptions listed
System prompt: 726 chars ~ 181 tokens
Tool schemas (name, description, input_schema as JSON): 1,890 chars ~ 472 tokens
Assumptions: turns=10, output_tokens_per_turn=300, tool_result_tokens_per_turn=1200, task_prompt_tokens=40, harness_overhead_tokens=1000
Prefix per turn incl. task and assumed overhead: 1,693 tokens; largest context: 15,193 tokens
Per run: 84,430 input tokens without caching (15,193 written + 69,237 read with caching), 3,000 output tokens

| model | per run, no cache | per run, with cache | 5-run sample (no cache) |
| --- | --- | --- | --- |
| claude-haiku-5-5 | $0.0099 | $0.0041 | $0.0497 |
| claude-sonnet-5-5 | $0.1989 | $0.0818 | $0.9943 |
```

(This output used 0.1x for Sonnet cache reads. With the corrected $0.10 per MTok, the
current estimator prints $0.0749 for Sonnet with cache.)

Notes:

- The fixed prefix (system prompt + tool schemas, ~650 tokens by this estimate) is small;
  cost is dominated by tool results re-sent on every turn.
- Baseline `max_budget_usd` is $0.05. That covers the Haiku estimate several times over but
  is below the Sonnet estimate without caching ($0.20); Sonnet runs need a higher per-run
  budget (about $0.30) or they will stop with `error_max_budget_usd`.
- First live step proposed: 5 baseline Haiku runs (`doctor record --agent repo_qa --tasks
  evals/tasks.jsonl --limit 5 --live`), estimated $0.02 to $0.05, hard ceiling $0.25
  (5 x $0.05 budget). Then recalculate from the measured `ResultMessage` usage.
