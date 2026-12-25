"""Recorder: write Agent SDK messages to TRACE_FORMAT.md v1 JSONL, with redaction.

The recorder consumes any async iterator of claude_agent_sdk messages. The live path
(`record_query`) passes `claude_agent_sdk.query()`; tests pass a fake async iterator built
from the real SDK dataclasses, so no API call is made.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from collections.abc import AsyncIterable, Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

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

TRACE_VERSION = 1
TOOL_RESULT_MAX_CHARS = 4000
SYSTEM_DATA_MAX_CHARS = 2000

USAGE_KEYS = (
    "input_tokens",
    "output_tokens",
    "cache_read_input_tokens",
    "cache_creation_input_tokens",
)

_REDACTIONS: list[tuple[str, re.Pattern[str]]] = [
    ("anthropic_key", re.compile(r"sk-ant-[A-Za-z0-9_-]+")),
    ("openrouter_key", re.compile(r"sk-or-[A-Za-z0-9_-]+")),
    ("openai_key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
]


def _now() -> str:
    return datetime.now(UTC).isoformat()


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# User names also appear outside the literal home path: Claude Code's dash-encoded project
# folders (~/.claude/projects/-home-<user>-Projects-...) and pytest's temp dirs
# (/tmp/pytest-of-<user>/). The generic patterns catch other users' paths too; a dash-encoded
# user name that itself contains dashes is only fully covered by the exact `home` match.
_USER_PATHS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"/(?:home|Users)/[^/\s\"'\\]+"), "[REDACTED:home]"),
    (re.compile(r"(?<![A-Za-z0-9])-(?:home|Users)-[A-Za-z0-9._]+"), "-[REDACTED:home]"),
    (re.compile(r"pytest-of-[A-Za-z0-9._-]+"), "pytest-of-[REDACTED:user]"),
]


def redact_text(text: str, home: str | None = None) -> str:
    """Replace secrets, emails, home paths and user names in paths with [REDACTED:<kind>]."""
    for kind, pattern in _REDACTIONS:
        text = pattern.sub(f"[REDACTED:{kind}]", text)
    if home and len(home) > 1:
        text = text.replace(home, "[REDACTED:home]")
        dashed = home.replace("/", "-")
        if len(dashed) > 1:
            text = text.replace(dashed, "-[REDACTED:home]")
    for pattern, repl in _USER_PATHS:
        text = pattern.sub(repl, text)
    return text


def redact(obj: Any, home: str | None = None) -> Any:
    """Recursively redact every string (keys included) in a JSON-like object."""
    if isinstance(obj, str):
        return redact_text(obj, home)
    if isinstance(obj, dict):
        return {redact(k, home): redact(v, home) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [redact(v, home) for v in obj]
    return obj


def tool_result_text(content: str | list[dict[str, Any]] | None) -> str:
    """Flatten ToolResultBlock.content (str, list of content dicts, or None) to text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    parts = []
    for item in content:
        if isinstance(item, dict) and item.get("type") == "text":
            parts.append(str(item.get("text", "")))
        else:
            parts.append(canonical_json(item))
    return "\n".join(parts)


def _small(data: dict[str, Any]) -> dict[str, Any]:
    """Keep scalar fields and short lists of a system message; drop the rest."""
    out: dict[str, Any] = {}
    for k, v in data.items():
        if isinstance(v, str | int | float | bool) or v is None:
            out[k] = v
        elif isinstance(v, list) and all(isinstance(x, str) for x in v):
            out[k] = v
    text = canonical_json(out)
    if len(text) > SYSTEM_DATA_MAX_CHARS:
        return {"truncated": True, "keys": sorted(out)}
    return out


def dedupe_usage(assistant_lines: Iterable[dict[str, Any]]) -> dict[str, int]:
    """Sum usage once per unique message_id.

    Several AssistantMessages from one API turn share a message_id and repeat its usage
    (DECISIONS.md correction 3). For each message_id we keep the per-field maximum across
    its messages, which equals the turn's usage whether the SDK repeats the same figures
    or reports them cumulatively. Messages without a message_id are counted individually.
    """
    per_id: dict[str, dict[str, int]] = {}
    for i, line in enumerate(assistant_lines):
        usage = line.get("usage") or {}
        key = line.get("message_id") or f"__no_id_{i}"
        cur = per_id.setdefault(key, dict.fromkeys(USAGE_KEYS, 0))
        for k in USAGE_KEYS:
            cur[k] = max(cur[k], int(usage.get(k) or 0))
    total = dict.fromkeys(USAGE_KEYS, 0)
    for usage in per_id.values():
        for k in USAGE_KEYS:
            total[k] += usage[k]
    return total


class TraceWriter:
    """Append TRACE_FORMAT v1 lines to one run file, redacting every line before write."""

    def __init__(self, path: Path, run_id: str, home: str | None = None):
        self.path = Path(path)
        self.run_id = run_id
        self.home = home if home is not None else str(Path.home())
        self.seq = 0
        self.lines: list[dict[str, Any]] = []
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = self.path.open("w", encoding="utf-8")

    def write(self, type_: str, **fields: Any) -> dict[str, Any]:
        line = {"v": TRACE_VERSION, "run_id": self.run_id, "seq": self.seq, "ts": _now()}
        line["type"] = type_
        line.update(fields)
        line = redact(line, self.home)
        self._fh.write(json.dumps(line, ensure_ascii=False) + "\n")
        self._fh.flush()
        self.lines.append(line)
        self.seq += 1
        return line

    def close(self) -> None:
        self._fh.close()


@dataclass
class RecordSummary:
    run_id: str
    path: Path
    lines: int
    result: dict[str, Any] | None
    usage_from_messages: dict[str, int]
    errors: list[str] = field(default_factory=list)


def run_start_fields(
    *,
    task_id: str,
    config_id: str,
    model: str,
    max_turns: int,
    max_budget_usd: float,
    system_prompt: str,
    tools: list[dict[str, str]],
    prompt: str,
) -> dict[str, Any]:
    """Build the run_start fields; tools is a list of {name, description}."""
    try:
        from claude_agent_sdk import __version__ as sdk_version
    except ImportError:  # pragma: no cover
        sdk_version = "unknown"
    return {
        "task_id": task_id,
        "config_id": config_id,
        "model": model,
        "max_turns": max_turns,
        "max_budget_usd": max_budget_usd,
        "system_prompt_sha256": sha256_text(system_prompt),
        "tools": [
            {"name": t["name"], "description_sha256": sha256_text(t["description"])} for t in tools
        ],
        "prompt": prompt,
        "sdk_version": sdk_version,
    }


def _write_message(w: TraceWriter, msg: Any) -> dict[str, Any] | None:
    """Write one SDK message as one or more trace lines. Returns the result dict if any."""
    if isinstance(msg, AssistantMessage):
        texts = [b.text for b in msg.content if isinstance(b, TextBlock)]
        thinking = sum(1 for b in msg.content if isinstance(b, ThinkingBlock))
        w.write(
            "assistant",
            message_id=msg.message_id,
            model=msg.model,
            stop_reason=msg.stop_reason,
            usage=msg.usage,
            text="\n".join(texts),
            thinking_blocks=thinking,
        )
        for b in msg.content:
            if isinstance(b, ToolUseBlock):
                args = redact(b.input, w.home)
                w.write(
                    "tool_call",
                    message_id=msg.message_id,
                    tool_use_id=b.id,
                    tool_name=b.name,
                    args=args,
                    args_sha256=sha256_text(canonical_json(b.input)),
                )
        if msg.error:
            w.write("error", where="sdk", message=str(msg.error))
        return None
    if isinstance(msg, UserMessage):
        if isinstance(msg.content, str):
            w.write("user", text=msg.content)
            return None
        texts = []
        for b in msg.content:
            if isinstance(b, ToolResultBlock):
                text = tool_result_text(b.content)
                w.write(
                    "tool_result",
                    tool_use_id=b.tool_use_id,
                    is_error=bool(b.is_error),
                    content_chars=len(text),
                    content=text[:TOOL_RESULT_MAX_CHARS],
                    content_sha256=sha256_text(text),
                )
            elif isinstance(b, TextBlock):
                texts.append(b.text)
        if texts:
            w.write("user", text="\n".join(texts))
        return None
    if isinstance(msg, SystemMessage):
        w.write("system", subtype=msg.subtype, data=_small(msg.data or {}))
        return None
    if isinstance(msg, ResultMessage):
        fields = {
            "subtype": msg.subtype,
            "is_error": msg.is_error,
            "num_turns": msg.num_turns,
            "duration_ms": msg.duration_ms,
            "duration_api_ms": msg.duration_api_ms,
            "total_cost_usd": msg.total_cost_usd,
            "usage": msg.usage,
            "model_usage": msg.model_usage,
            "stop_reason": msg.stop_reason,
            "result": msg.result,
            "session_id": msg.session_id,
            "terminal_reason": msg.terminal_reason,
        }
        w.write("result", **fields)
        return fields
    # StreamEvent, RateLimitEvent and future types: record the type name only.
    w.write("system", subtype=type(msg).__name__, data={})
    return None


async def record_stream(
    messages: AsyncIterable[Any],
    path: Path,
    *,
    run_id: str | None = None,
    run_start: dict[str, Any],
    home: str | None = None,
) -> RecordSummary:
    """Consume an async iterator of SDK messages and write one JSONL trace file."""
    run_id = run_id or uuid.uuid4().hex
    w = TraceWriter(path, run_id, home=home)
    result: dict[str, Any] | None = None
    errors: list[str] = []
    try:
        w.write("run_start", **run_start)
        async for msg in messages:
            r = _write_message(w, msg)
            if r is not None:
                result = r
    except Exception as exc:  # recorded, then re-raised to the caller
        errors.append(f"{type(exc).__name__}: {exc}")
        w.write("error", where="harness", message=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        w.close()
    usage = dedupe_usage(line for line in w.lines if line["type"] == "assistant")
    return RecordSummary(run_id, w.path, len(w.lines), result, usage, errors)


def write_grade(path: Path, *, task_id: str, passed: bool, grader: str, detail: str) -> None:
    """Append the optional grade line (written by the eval runner, never by the agent)."""
    lines = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x]
    last = lines[-1]
    grade = {
        "v": TRACE_VERSION,
        "run_id": last["run_id"],
        "seq": last["seq"] + 1,
        "ts": _now(),
        "type": "grade",
        "task_id": task_id,
        "passed": passed,
        "grader": grader,
        "detail": redact_text(detail, str(Path.home())),
    }
    with Path(path).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(grade, ensure_ascii=False) + "\n")


QueryFn = Callable[..., AsyncIterable[Any]]
