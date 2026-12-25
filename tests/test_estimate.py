from doctor.estimate import Assumptions, run_cost, run_tokens


def test_run_tokens_formula():
    a = Assumptions(
        turns=3,
        output_tokens_per_turn=10,
        tool_result_tokens_per_turn=90,
        task_prompt_tokens=0,
        harness_overhead_tokens=0,
    )
    t = run_tokens(1000, a)
    # turns send 1000, 1100, 1200
    assert t["uncached_input_tokens"] == 3300
    assert t["cache_read_tokens"] == 1000 + 1100
    assert t["cache_write_tokens"] == 1200
    assert t["output_tokens"] == 30


def test_run_cost_prices():
    tokens = {
        "uncached_input_tokens": 1_000_000,
        "output_tokens": 1_000_000,
        "cache_write_tokens": 0,
        "cache_read_tokens": 0,
    }
    assert run_cost(tokens, "claude-haiku-5-5")["no_cache_usd"] == 0.6
    assert run_cost(tokens, "claude-sonnet-5-5")["no_cache_usd"] == 12.0


def test_cache_read_price_is_per_model():
    from doctor.estimate import CACHE_READ_PRICES, PRICES, run_cost

    assert abs(CACHE_READ_PRICES["claude-haiku-5-5"] - PRICES["claude-haiku-5-5"][0] * 0.1) < 1e-12
    assert (
        abs(CACHE_READ_PRICES["claude-sonnet-5-5"] - PRICES["claude-sonnet-5-5"][0] * 0.05) < 1e-12
    )
    tokens = {"uncached_input_tokens": 0, "output_tokens": 0, "cache_write_tokens": 0}
    tokens["cache_read_tokens"] = 1_000_000
    assert run_cost(tokens, "claude-sonnet-5-5")["with_cache_usd"] == 0.10
    assert run_cost(tokens, "claude-haiku-5-5")["with_cache_usd"] == 0.01


def test_repricing_reproduces_recorded_sonnet_cost():
    import json
    from pathlib import Path

    from doctor.estimate import CACHE_READ_PRICES, PRICES

    raw = Path(__file__).resolve().parents[1] / "results" / "held-out-final" / "raw"
    for f in sorted(raw.glob("*.jsonl")):
        res = next(json.loads(x) for x in f.read_text().splitlines() if '"type": "result"' in x)
        total = sum(
            (
                u["inputTokens"] * PRICES[m][0]
                + u["cacheCreationInputTokens"] * PRICES[m][0] * 1.25
                + u["cacheReadInputTokens"] * CACHE_READ_PRICES[m]
                + u["outputTokens"] * PRICES[m][1]
            )
            / 1e6
            for m, u in res["model_usage"].items()
        )
        assert abs(total - res["total_cost_usd"]) < 1e-6, f.name
