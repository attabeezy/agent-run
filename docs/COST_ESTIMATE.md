# Cost estimate for the first live sample (ESTIMATE, not measured)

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

Notes:

- The fixed prefix (system prompt + tool schemas, ~650 tokens by this estimate) is small;
  cost is dominated by tool results re-sent on every turn.
- Baseline `max_budget_usd` is $0.05. That covers the Haiku estimate several times over but
  is below the Sonnet estimate without caching ($0.20); Sonnet runs need a higher per-run
  budget (about $0.30) or they will stop with `error_max_budget_usd`.
- First live step proposed: 5 baseline Haiku runs (`doctor record --agent repo_qa --tasks
  evals/tasks.jsonl --limit 5 --live`), estimated $0.02 to $0.05, hard ceiling $0.25
  (5 x $0.05 budget). Then recalculate from the measured `ResultMessage` usage.
