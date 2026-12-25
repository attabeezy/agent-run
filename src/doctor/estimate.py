"""Offline cost estimate for an agent run, from a character count of its fixed prefix.

Token counts here are ESTIMATES: characters / 4, not a tokenizer count. Per-turn output
and tool-result sizes and the harness overhead are stated assumptions, to be replaced by
measurements from the first live sample. Prices are from DECISIONS.md (checked 2026-12-23).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

CHARS_PER_TOKEN = 4
# USD per million tokens: (input, output). 5-minute cache write 1.25x input.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
}
# Cache-read price per million tokens differs by model: Haiku 5.5 $0.01 (0.1x input),
# Sonnet 5.5 $0.10 (0.05x input). Checked 2026-12-25: repricing model_usage with these
# reproduces total_cost_usd on all 45 held-out Sonnet traces (0.1x matches none).
CACHE_READ_PRICES = {"claude-haiku-5-5": 0.01, "claude-sonnet-5-5": 0.10}
CACHE_WRITE_X = 1.25


@dataclass
class Assumptions:
    turns: int = 10
    output_tokens_per_turn: int = 300  # text + thinking + tool call JSON
    tool_result_tokens_per_turn: int = 1200  # paginated results: a 200-line page is ~2,000
    task_prompt_tokens: int = 40
    harness_overhead_tokens: int = 1000  # API tool-use preamble + SDK additions: NOT measured


def prefix_tokens(system_prompt: str, tool_specs: list[dict]) -> dict[str, int]:
    sp = len(system_prompt)
    tools = len(json.dumps(tool_specs, separators=(",", ":")))
    return {
        "system_prompt_chars": sp,
        "tool_schema_chars": tools,
        "system_prompt_tokens_est": sp // CHARS_PER_TOKEN,
        "tool_schema_tokens_est": tools // CHARS_PER_TOKEN,
    }


def run_tokens(prefix: int, a: Assumptions) -> dict[str, int]:
    """Token totals for one run of a.turns turns.

    Turn t (1-based) sends the prefix plus everything from earlier turns:
    input_t = P + (t - 1) * (R + O). Output is O per turn.
    """
    p = prefix + a.task_prompt_tokens + a.harness_overhead_tokens
    step = a.tool_result_tokens_per_turn + a.output_tokens_per_turn
    t = a.turns
    uncached_input = t * p + step * t * (t - 1) // 2
    # With prompt caching: turn 1 writes P; each later turn reads the previous context
    # from cache and writes the newest step.
    cache_write = p + step * (t - 1)
    cache_read = sum(p + step * (k - 2) for k in range(2, t + 1))
    return {
        "prefix_tokens": p,
        "max_context_tokens": p + step * (t - 1),
        "uncached_input_tokens": uncached_input,
        "cache_write_tokens": cache_write,
        "cache_read_tokens": cache_read,
        "output_tokens": a.output_tokens_per_turn * t,
    }


def run_cost(tokens: dict[str, int], model: str) -> dict[str, float]:
    pin, pout = PRICES[model]
    out = tokens["output_tokens"] * pout / 1e6
    no_cache = tokens["uncached_input_tokens"] * pin / 1e6 + out
    cached = (
        tokens["cache_write_tokens"] * pin * CACHE_WRITE_X
        + tokens["cache_read_tokens"] * CACHE_READ_PRICES[model]
    ) / 1e6 + out
    return {"no_cache_usd": round(no_cache, 6), "with_cache_usd": round(cached, 6)}


def estimate(system_prompt: str, tool_specs: list[dict], a: Assumptions | None = None) -> dict:
    a = a or Assumptions()
    pre = prefix_tokens(system_prompt, tool_specs)
    tokens = run_tokens(pre["system_prompt_tokens_est"] + pre["tool_schema_tokens_est"], a)
    return {
        "method": "characters / 4 (estimate, not a tokenizer count); assumptions listed",
        "assumptions": asdict(a),
        "prefix": pre,
        "tokens_per_run": tokens,
        "cost_per_run": {m: run_cost(tokens, m) for m in PRICES},
    }


def render(est: dict, label: str) -> str:
    pre, tok, a = est["prefix"], est["tokens_per_run"], est["assumptions"]
    lines = [
        f"Cost estimate for one {label} run (ESTIMATE, not measured)",
        f"Method: {est['method']}",
        f"System prompt: {pre['system_prompt_chars']:,} chars ~ "
        f"{pre['system_prompt_tokens_est']:,} tokens",
        f"Tool schemas (name, description, input_schema as JSON): "
        f"{pre['tool_schema_chars']:,} chars ~ {pre['tool_schema_tokens_est']:,} tokens",
        "Assumptions: " + ", ".join(f"{k}={v}" for k, v in a.items()),
        f"Prefix per turn incl. task and assumed overhead: {tok['prefix_tokens']:,} tokens; "
        f"largest context: {tok['max_context_tokens']:,} tokens",
        f"Per run: {tok['uncached_input_tokens']:,} input tokens without caching "
        f"({tok['cache_write_tokens']:,} written + {tok['cache_read_tokens']:,} read with "
        f"caching), {tok['output_tokens']:,} output tokens",
        "",
        "| model | per run, no cache | per run, with cache | 5-run sample (no cache) |",
        "| --- | --- | --- | --- |",
    ]
    for m, c in est["cost_per_run"].items():
        lines.append(
            f"| {m} | ${c['no_cache_usd']:.4f} | ${c['with_cache_usd']:.4f} | "
            f"${5 * c['no_cache_usd']:.4f} |"
        )
    return "\n".join(lines)
