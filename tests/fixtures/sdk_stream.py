"""FIXTURE: a hand-written Agent SDK message stream built from the real SDK dataclasses.

It imitates a short repo_qa run. Two AssistantMessages share message_id "msg_02" (text then
tool use from one API turn) and repeat that turn's usage, which is the case the usage
dedupe must handle. The ResultMessage usage equals the per-message_id sum by construction.
It also contains a fake API key, an email address and a home path to exercise redaction.
"""

from claude_agent_sdk import (
    AssistantMessage,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)

FAKE_KEY = "sk-ant-api03-FAKEFIXTUREKEY_0123456789abcdef"
FAKE_HOME = "/home/fixtureuser"

U1 = {
    "input_tokens": 900,
    "output_tokens": 120,
    "cache_read_input_tokens": 0,
    "cache_creation_input_tokens": 0,
}
U2 = {
    "input_tokens": 1500,
    "output_tokens": 80,
    "cache_read_input_tokens": 400,
    "cache_creation_input_tokens": 0,
}
U3 = {
    "input_tokens": 2100,
    "output_tokens": 60,
    "cache_read_input_tokens": 400,
    "cache_creation_input_tokens": 0,
}
TOTAL = {k: U1[k] + U2[k] + U3[k] for k in U1}


def messages():
    return [
        SystemMessage(subtype="init", data={"cwd": f"{FAKE_HOME}/repo", "tools": ["x"]}),
        AssistantMessage(
            content=[
                ThinkingBlock(thinking="plan", signature="sig"),
                ToolUseBlock(id="tu_1", name="mcp__repo__list_files", input={"path": "src"}),
            ],
            model="claude-haiku-5-5",
            usage=U1,
            message_id="msg_01",
            stop_reason="tool_use",
        ),
        UserMessage(
            content=[
                ToolResultBlock(
                    tool_use_id="tu_1",
                    content=[{"type": "text", "text": f"src/a.py\n{FAKE_HOME}/repo/src/b.py"}],
                    is_error=False,
                )
            ]
        ),
        AssistantMessage(
            content=[TextBlock(text=f"Reading a.py, contact dev@example.com, key {FAKE_KEY}")],
            model="claude-haiku-5-5",
            usage=U2,
            message_id="msg_02",
        ),
        AssistantMessage(
            content=[
                ToolUseBlock(id="tu_2", name="mcp__repo__read_file", input={"path": "src/a.py"})
            ],
            model="claude-haiku-5-5",
            usage=U2,
            message_id="msg_02",
            stop_reason="tool_use",
        ),
        UserMessage(
            content=[ToolResultBlock(tool_use_id="tu_2", content="x = 1\n" * 1000, is_error=None)]
        ),
        AssistantMessage(
            content=[TextBlock(text="The answer is 1.")],
            model="claude-haiku-5-5",
            usage=U3,
            message_id="msg_03",
            stop_reason="end_turn",
        ),
        ResultMessage(
            subtype="success",
            duration_ms=5400,
            duration_api_ms=5000,
            is_error=False,
            num_turns=3,
            session_id="sess_fixture",
            stop_reason="end_turn",
            total_cost_usd=0.000731,
            usage=dict(TOTAL),
            result="The answer is 1.",
            model_usage={
                "claude-haiku-5-5": {
                    "inputTokens": TOTAL["input_tokens"],
                    "outputTokens": TOTAL["output_tokens"],
                    "cacheReadInputTokens": TOTAL["cache_read_input_tokens"],
                    "cacheCreationInputTokens": 0,
                    "webSearchRequests": 0,
                    "costUSD": 0.000731,
                    "contextWindow": 200000,
                    "maxOutputTokens": 32000,
                }
            },
            terminal_reason="completed",
        ),
    ]


async def stream(msgs=None):
    for m in msgs if msgs is not None else messages():
        yield m
