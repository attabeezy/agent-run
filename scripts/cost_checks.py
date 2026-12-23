"""Checks behind docs/COST_ESTIMATE.md, recomputed from committed raw traces.

1. Repricing: model_usage at the DECISIONS.md prices vs ResultMessage.total_cost_usd.
2. Prefix: first assistant turn's cache write + cache read (the cached prefix size).
Usage: uv run python scripts/cost_checks.py results/probe-5/raw
"""

import json
import sys
from pathlib import Path

PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}


def reprice(mu: dict) -> float:
    total = 0.0
    for model, m in mu.items():
        pin, pout = PRICES[model]
        total += (
            m["inputTokens"] * pin
            + m["cacheCreationInputTokens"] * pin * 1.25
            + m["cacheReadInputTokens"] * pin * 0.1
            + m["outputTokens"] * pout
        ) / 1e6
    return total


def main(d: str) -> int:
    worst = 0.0
    for f in sorted(Path(d).glob("*.jsonl")):
        lines = [json.loads(x) for x in f.read_text().splitlines()]
        res = next(x for x in lines if x["type"] == "result")
        first = next(x for x in lines if x["type"] == "assistant")["usage"]
        prefix = first["cache_creation_input_tokens"] + first["cache_read_input_tokens"]
        diff = abs(reprice(res["model_usage"]) - res["total_cost_usd"])
        worst = max(worst, diff)
        print(
            f"{f.name}: total_cost_usd {res['total_cost_usd']:.9f} repriced "
            f"{reprice(res['model_usage']):.9f}; first-turn prefix {prefix} tokens "
            f"(write {first['cache_creation_input_tokens']}, read "
            f"{first['cache_read_input_tokens']}); usage input {res['usage']['input_tokens']} "
            f"vs model_usage input {sum(m['inputTokens'] for m in res['model_usage'].values())}"
        )
    print(f"largest repricing difference: ${worst:.9f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
