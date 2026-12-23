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
