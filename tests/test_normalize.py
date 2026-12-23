import asyncio

from fixtures import sdk_stream
from fixtures.traces import Call, Turn, build

from doctor.normalize import load_trace, load_traces, normalize, outcome_for
from doctor.record import record_stream, run_start_fields

FIX = __import__("pathlib").Path(__file__).parent / "fixtures" / "traces"


def test_recorded_fixture_normalizes(tmp_path):
    start = run_start_fields(
        task_id="t01",
        config_id="baseline",
        model="claude-haiku-5-5",
        max_turns=10,
        max_budget_usd=0.05,
        system_prompt="s",
        tools=[],
        prompt="p",
    )
    path = tmp_path / "r.jsonl"
    asyncio.run(record_stream(sdk_stream.stream(), path, run_id="r", run_start=start))
    tr = load_trace(path)
    kinds = [(s.turn, s.kind) for s in tr.steps]
    assert kinds == [
        (1, "model"),
        (1, "tool_call"),
        (1, "tool_result"),
        (2, "model"),
        (2, "tool_call"),
        (2, "tool_result"),
        (3, "model"),
    ]
    # turn 2 had two AssistantMessages sharing msg_02: usage counted once
    assert tr.model_step(2).input_tokens == sdk_stream.U2["input_tokens"]
    assert sum(s.input_tokens for s in tr.steps) == sdk_stream.TOTAL["input_tokens"]
    assert tr.steps[5].result_chars == 6000
    assert tr.steps[5].tool_name == "mcp__repo__read_file"
    run = tr.run
    assert (run.task_id, run.num_turns, run.outcome) == ("t01", 3, "ungraded")
    assert run.cost_usd == 0.000731 and run.duration_ms == 5400
    assert run.usage["input_tokens"] == sdk_stream.TOTAL["input_tokens"]


def test_outcomes():
    ok = {"subtype": "success", "is_error": False}
    assert outcome_for(ok, {"passed": True}) == "pass"
    assert outcome_for(ok, {"passed": False}) == "fail"
    assert outcome_for(ok, None) == "ungraded"
    assert outcome_for({"subtype": "error_max_budget_usd"}, {"passed": True}) == "budget"
    assert outcome_for({"subtype": "error_max_turns"}, None) == "error"
    assert outcome_for(None, None) == "error"


def test_tool_result_takes_call_turn():
    lines = build(
        "x",
        [
            Turn([Call("search", {"pattern": "a"}, "r1"), Call("list_files", {}, "r2")]),
            Turn(text="done"),
        ],
    )
    tr = normalize(lines)
    results = [s for s in tr.steps if s.kind == "tool_result"]
    assert [r.turn for r in results] == [1, 1]
    assert [r.tool_name for r in results] == ["mcp__repo__search", "mcp__repo__list_files"]


def test_load_directory():
    traces = load_traces(FIX)
    assert len(traces) == len(list(FIX.glob("*.jsonl")))


def test_output_tokens_reconciled_to_result():
    """Real SDK output_tokens per message are streaming snapshots; the result is the truth."""
    lines = build(
        "x", [Turn([Call("search", {"pattern": "a"}, "r")], out=20), Turn(text="ok", out=10)]
    )
    result = next(x for x in lines if x["type"] == "result")
    result["usage"]["output_tokens"] = 300
    tr = normalize(lines)
    outs = [s.output_tokens for s in tr.steps if s.kind == "model"]
    assert outs == [200, 100]
    assert tr.run.usage["output_tokens"] == 300
