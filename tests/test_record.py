import asyncio
import json

import pytest
from fixtures import sdk_stream

from doctor.record import (
    dedupe_usage,
    record_stream,
    redact_text,
    run_start_fields,
    write_grade,
)

START = run_start_fields(
    task_id="t01",
    config_id="baseline",
    model="claude-haiku-5-5",
    max_turns=10,
    max_budget_usd=0.05,
    system_prompt="sys",
    tools=[{"name": "list_files", "description": "List files."}],
    prompt="What is x?",
)


def _record(tmp_path, msgs=None):
    path = tmp_path / "run.jsonl"
    summary = asyncio.run(
        record_stream(
            sdk_stream.stream(msgs),
            path,
            run_id="r1",
            run_start=START,
            home=sdk_stream.FAKE_HOME,
        )
    )
    lines = [json.loads(x) for x in path.read_text().splitlines()]
    return summary, lines


def test_writes_trace_format_v1(tmp_path):
    summary, lines = _record(tmp_path)
    types = [line["type"] for line in lines]
    assert types == [
        "run_start",
        "system",
        "assistant",
        "tool_call",
        "tool_result",
        "assistant",
        "assistant",
        "tool_call",
        "tool_result",
        "assistant",
        "result",
    ]
    assert [line["seq"] for line in lines] == list(range(len(lines)))
    for line in lines:
        assert line["v"] == 1 and line["run_id"] == "r1" and line["ts"]
    assert summary.lines == len(lines)
    call = lines[3]
    assert call["tool_name"] == "mcp__repo__list_files"
    assert call["message_id"] == "msg_01"
    assert len(call["args_sha256"]) == 64
    assert lines[2]["thinking_blocks"] == 1


def test_tool_result_truncated_but_size_kept(tmp_path):
    _, lines = _record(tmp_path)
    big = lines[8]
    assert big["type"] == "tool_result"
    assert big["content_chars"] == 6000
    assert len(big["content"]) == 4000
    assert big["is_error"] is False


def test_usage_dedupe_matches_result_message(tmp_path):
    """Per-message_id sum equals ResultMessage.usage on the fixture; naive sum does not."""
    summary, lines = _record(tmp_path)
    result = summary.result
    for key, value in summary.usage_from_messages.items():
        assert value == result["usage"][key], key
    naive_input = sum(
        line["usage"]["input_tokens"] for line in lines if line["type"] == "assistant"
    )
    assert naive_input > result["usage"]["input_tokens"]


def test_dedupe_handles_cumulative_and_missing_ids():
    lines = [
        {"message_id": "a", "usage": {"input_tokens": 10, "output_tokens": 1}},
        {"message_id": "a", "usage": {"input_tokens": 10, "output_tokens": 5}},
        {"message_id": None, "usage": {"input_tokens": 3, "output_tokens": 2}},
        {"message_id": None, "usage": None},
    ]
    total = dedupe_usage(lines)
    assert total["input_tokens"] == 13
    assert total["output_tokens"] == 7


def test_redaction_on_fixture(tmp_path):
    _, lines = _record(tmp_path)
    raw = json.dumps(lines)
    assert sdk_stream.FAKE_KEY not in raw
    assert "dev@example.com" not in raw
    assert sdk_stream.FAKE_HOME not in raw
    assert "[REDACTED:anthropic_key]" in raw
    assert "[REDACTED:email]" in raw
    assert "[REDACTED:home]" in raw


@pytest.mark.parametrize(
    "text,kind",
    [
        ("sk-or-v1-abcdef123", "openrouter_key"),
        ("sk-" + "A" * 24, "openai_key"),
        ("ghp_" + "b" * 24, "github_token"),
        ("a.b@c.io", "email"),
    ],
)
def test_redaction_patterns(text, kind):
    assert redact_text(f"x {text} y") == f"x [REDACTED:{kind}] y"


def test_harness_error_is_recorded(tmp_path):
    async def broken():
        yield sdk_stream.messages()[0]
        raise RuntimeError("stream died")

    path = tmp_path / "run.jsonl"
    with pytest.raises(RuntimeError):
        asyncio.run(record_stream(broken(), path, run_id="r2", run_start=START))
    last = json.loads(path.read_text().splitlines()[-1])
    assert last["type"] == "error" and last["where"] == "harness"


def test_write_grade_appends_last_line(tmp_path):
    summary, _ = _record(tmp_path)
    write_grade(summary.path, task_id="t01", passed=False, grader="exact", detail="expected 2")
    last = json.loads(summary.path.read_text().splitlines()[-1])
    assert last["type"] == "grade" and last["passed"] is False and last["seq"] == 11


def test_redacts_dash_encoded_project_dirs_and_pytest_temp_dirs():
    from doctor.record import redact_text

    home = "/home/alice"
    text = (
        "saved to /home/alice/.claude/projects/-home-alice-Projects-x/1.txt; "
        "other -home-bob-Projects-y and /Users/carol/z and /tmp/pytest-of-alice/pytest-3"
    )
    out = redact_text(text, home)
    for name in ("alice", "bob", "carol"):
        assert name not in out
    assert "-[REDACTED:home]-Projects-x/1.txt" in out
    assert "pytest-of-[REDACTED:user]/pytest-3" in out
    assert redact_text(out, home) == out  # idempotent
